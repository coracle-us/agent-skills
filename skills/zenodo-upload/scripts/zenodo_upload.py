#!/usr/bin/env python3
"""Zenodo REST API v1 uploader for Left to Solve publication bundles.

Reads ZENODO_TOKEN from ~/.env (never prints or logs the token), creates or
updates a Zenodo deposition, uploads files via the bucket API with MD5
verification, and leaves the record as a draft unless --publish is passed.

Usage:
    zenodo_upload.py --metadata zenodo_metadata.json --files main.pdf main.tex [--publish]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

PROD_API = "https://zenodo.org/api"
SANDBOX_API = "https://sandbox.zenodo.org/api"


def load_zenodo_token(env_path: Path) -> str:
    """Load ZENODO_TOKEN from ~/.env (falling back to process environment)."""
    if env_path.is_file():
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export ") :].strip()
            if "=" not in line:
                continue
            key, val = line.split("=", 1)
            if key.strip() == "ZENODO_TOKEN":
                val = val.strip()
                if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
                    val = val[1:-1]
                if val:
                    return val
    env_val = os.environ.get("ZENODO_TOKEN", "").strip()
    if env_val:
        return env_val
    raise RuntimeError(
        f"ZENODO_TOKEN not found in {env_path} or environment variables."
    )


def sanitize(text: str, token: str) -> str:
    """Ensure the token never appears in any error output or log."""
    if token and token in text:
        return text.replace(token, "[REDACTED]")
    return text


def api_json(
    method: str,
    url: str,
    token: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 120,
) -> dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    }
    data: bytes | None = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    for attempt in range(5):
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                body = resp.read().decode("utf-8")
                return json.loads(body) if body.strip() else {}
        except urllib.error.HTTPError as exc:
            err_body = ""
            try:
                err_body = exc.read().decode("utf-8", errors="replace")
            except Exception:
                pass
            if exc.code in (429, 500, 502, 503, 504) and attempt < 4:
                time.sleep(3 * (attempt + 1))
                continue
            raise RuntimeError(
                f"Zenodo API HTTP {exc.code} on {method} {url}: "
                f"{sanitize(err_body[:2000], token)}"
            ) from None
        except urllib.error.URLError as exc:
            if attempt < 4:
                time.sleep(3 * (attempt + 1))
                continue
            raise RuntimeError(
                f"Zenodo API network error on {method} {url}: "
                f"{sanitize(str(exc.reason), token)}"
            ) from None
    raise RuntimeError("Unreachable")


def file_digests(path: Path) -> tuple[int, str, str]:
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    size = 0
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            md5.update(chunk)
            sha256.update(chunk)
    return size, md5.hexdigest(), sha256.hexdigest()


def upload_file_to_bucket(
    bucket_url: str,
    path: Path,
    token: str,
    timeout: int = 600,
) -> dict[str, Any]:
    size, local_md5, local_sha256 = file_digests(path)
    encoded_name = urllib.parse.quote(path.name, safe="")
    url = f"{bucket_url.rstrip('/')}/{encoded_name}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/octet-stream",
        "Content-Length": str(size),
        "Accept": "application/json",
    }
    info: dict[str, Any] = {}
    for attempt in range(5):
        with path.open("rb") as fh:
            req = urllib.request.Request(url, data=fh, headers=headers, method="PUT")
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    body = resp.read().decode("utf-8")
                    info = json.loads(body) if body.strip() else {}
                    break
            except urllib.error.HTTPError as exc:
                err_body = ""
                try:
                    err_body = exc.read().decode("utf-8", errors="replace")
                except Exception:
                    pass
                if exc.code in (429, 500, 502, 503, 504) and attempt < 4:
                    time.sleep(4 * (attempt + 1))
                    continue
                raise RuntimeError(
                    f"Upload HTTP {exc.code} for {path.name}: "
                    f"{sanitize(err_body[:2000], token)}"
                ) from None
            except urllib.error.URLError as exc:
                if attempt < 4:
                    time.sleep(4 * (attempt + 1))
                    continue
                raise RuntimeError(
                    f"Upload network error for {path.name}: "
                    f"{sanitize(str(exc.reason), token)}"
                ) from None

    remote_checksum = str(info.get("checksum", ""))
    expected_checksum = f"md5:{local_md5}"
    if remote_checksum and remote_checksum != expected_checksum:
        raise RuntimeError(
            f"Checksum mismatch for {path.name}: "
            f"expected {expected_checksum}, got {remote_checksum}"
        )
    return {
        "filename": path.name,
        "size": size,
        "md5": local_md5,
        "sha256": local_sha256,
        "remote_checksum": remote_checksum or expected_checksum,
    }


def load_metadata(metadata_path: Path) -> dict[str, Any]:
    if not metadata_path.is_file():
        raise RuntimeError(f"Metadata file not found: {metadata_path}")
    raw = json.loads(metadata_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise RuntimeError("Metadata JSON must be a JSON object.")
    meta = raw["metadata"] if isinstance(raw.get("metadata"), dict) else raw
    if not meta.get("title"):
        raise RuntimeError("Metadata JSON is missing required field 'title'.")
    if not meta.get("upload_type"):
        raise RuntimeError("Metadata JSON is missing required field 'upload_type'.")
    return meta


def validate_files(file_args: list[str]) -> list[Path]:
    paths: list[Path] = []
    seen_names: set[str] = set()
    for raw in file_args:
        p = Path(raw).expanduser().resolve()
        if not p.is_file():
            raise RuntimeError(f"File not found or not a regular file: {raw}")
        if p.name in seen_names:
            raise RuntimeError(
                f"Duplicate upload filename '{p.name}' (Zenodo bucket keys must be unique)."
            )
        seen_names.add(p.name)
        paths.append(p)
    return paths


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Upload a publication bundle to Zenodo via REST API v1 (draft by default)."
    )
    parser.add_argument(
        "--check-auth",
        action="store_true",
        help="Verify ZENODO_TOKEN via GET /api/deposit/depositions?size=1 and exit.",
    )
    parser.add_argument(
        "--metadata",
        default=None,
        help="Path to Zenodo metadata JSON file (supports {'metadata': {...}} or flat {...}).",
    )
    parser.add_argument(
        "--files",
        default=None,
        nargs="+",
        help="One or more files to upload to the deposition.",
    )
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Publish the deposition and mint its DOI (default: leave as draft).",
    )
    parser.add_argument(
        "--sandbox",
        action="store_true",
        help="Use Zenodo Sandbox (https://sandbox.zenodo.org/api) instead of production.",
    )
    parser.add_argument(
        "--deposition-id",
        type=int,
        default=None,
        help="Existing draft deposition ID to update instead of creating a new draft.",
    )
    parser.add_argument(
        "--env-file",
        default="~/.env",
        help="Path to .env file containing ZENODO_TOKEN (default: ~/.env).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate metadata, files, and token presence without making network calls.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help="Emit machine-readable JSON summary to stdout.",
    )
    args = parser.parse_args(argv)
    if not args.check_auth and (not args.metadata or not args.files):
        parser.error("--metadata and --files are required unless --check-auth is set.")
    return args


def check_auth(base_url: str, token: str, timeout: int = 30) -> tuple[int, int]:
    """Call GET /deposit/depositions?size=1 and return (http_status, count)."""
    url = f"{base_url}/deposit/depositions?size=1"
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            body = resp.read().decode("utf-8")
            parsed = json.loads(body) if body.strip() else []
            count = len(parsed) if isinstance(parsed, list) else 0
            return status, count
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        raise RuntimeError(
            f"Zenodo auth check HTTP {exc.code}: {sanitize(err_body[:1000], token)}"
        ) from None
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Zenodo auth check network error: {sanitize(str(exc.reason), token)}"
        ) from None


def main(argv: list[str]) -> int:
    args = parse_args(argv)
    env_path = Path(args.env_file).expanduser().resolve()
    token = load_zenodo_token(env_path)
    base_url = SANDBOX_API if args.sandbox else PROD_API

    if args.check_auth:
        http_status, sample_count = check_auth(base_url, token)
        if args.json_output:
            print(
                json.dumps(
                    {
                        "ok": http_status == 200,
                        "http_status": http_status,
                        "api_base": base_url,
                        "sample_depositions_returned": sample_count,
                    },
                    indent=2,
                )
            )
        else:
            print(
                f"Zenodo auth OK: HTTP {http_status} ({base_url}/deposit/depositions?size=1, "
                f"returned {sample_count} item(s))"
            )
        return 0 if http_status == 200 else 1

    metadata_path = Path(args.metadata).expanduser().resolve()
    metadata = load_metadata(metadata_path)
    files = validate_files(args.files)

    if args.dry_run:
        file_summaries = []
        for p in files:
            size, md5_hex, sha256_hex = file_digests(p)
            file_summaries.append(
                {
                    "filename": p.name,
                    "path": str(p),
                    "size": size,
                    "md5": md5_hex,
                    "sha256": sha256_hex,
                }
            )
        summary = {
            "mode": "dry-run",
            "api_base": base_url,
            "token": "loaded (redacted)",
            "deposition_id": args.deposition_id,
            "publish": bool(args.publish),
            "title": metadata.get("title"),
            "files": file_summaries,
        }
        if args.json_output:
            print(json.dumps(summary, indent=2))
        else:
            print(f"[dry-run] API: {base_url}")
            print(f"[dry-run] Token: loaded (redacted) from {env_path}")
            print(f"[dry-run] Action: {'PUBLISH' if args.publish else 'DRAFT ONLY'}")
            print(f"[dry-run] Title: {metadata.get('title')}")
            for item in file_summaries:
                print(
                    f"[dry-run] File: {item['filename']} "
                    f"({item['size']} bytes, sha256={item['sha256'][:12]}...)"
                )
        return 0

    if args.deposition_id is not None:
        dep = api_json(
            "PUT",
            f"{base_url}/deposit/depositions/{args.deposition_id}",
            token,
            payload={"metadata": metadata},
        )
    else:
        dep = api_json(
            "POST",
            f"{base_url}/deposit/depositions",
            token,
            payload={"metadata": metadata},
        )

    dep_id = dep.get("id")
    links = dep.get("links") or {}
    bucket_url = links.get("bucket")
    if not dep_id or not bucket_url:
        raise RuntimeError(
            "Zenodo API response missing deposition 'id' or 'links.bucket'."
        )

    uploaded = [upload_file_to_bucket(bucket_url, path, token) for path in files]

    status = "draft"
    final_record = dep
    if args.publish:
        publish_url = links.get(
            "publish", f"{base_url}/deposit/depositions/{dep_id}/actions/publish"
        )
        final_record = api_json("POST", publish_url, token)
        status = "published"

    final_links = final_record.get("links") or {}
    final_meta = final_record.get("metadata") or {}
    prereserved_doi = (final_meta.get("prereserve_doi") or {}).get("doi")
    doi = final_record.get("doi") or prereserved_doi or ""
    record_url = (
        final_links.get("record_html")
        or final_links.get("html")
        or final_links.get("latest_draft_html")
        or ""
    )

    result = {
        "status": status,
        "deposition_id": dep_id,
        "doi": doi,
        "url": record_url,
        "files": uploaded,
    }
    if args.json_output:
        print(json.dumps(result, indent=2))
    else:
        print(f"Status:        {status}")
        print(f"Deposition ID: {dep_id}")
        if doi:
            print(f"DOI:           {doi}")
        if record_url:
            print(f"URL:           {record_url}")
        for item in uploaded:
            print(
                f"Uploaded:      {item['filename']} "
                f"({item['size']} bytes, {item['remote_checksum']})"
            )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except RuntimeError as err:
        print(f"error: {err}", file=sys.stderr)
        raise SystemExit(1)
