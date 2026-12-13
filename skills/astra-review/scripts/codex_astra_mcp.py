#!/usr/bin/env python3
"""Minimal zero-dependency stdio MCP server bridging Antigravity to Codex CLI (GPT-6.3 Astra).

Exposes two tools compatible with Antigravity's `mcp_config.json`:
  - `codex`: Start a read-only (by default) GPT-6.3 Astra review/handoff via `codex exec --json`.
  - `codex-reply`: Continue an existing Codex thread via `codex exec resume <threadId> --json`.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def _codex_version_tuple(bin_path: str) -> tuple[int, ...]:
    try:
        out = subprocess.check_output([bin_path, "--version"], text=True, stderr=subprocess.STDOUT, timeout=5)
        m = re.search(r"(\d+(?:\.\d+)+)", out)
        if m:
            return tuple(int(p) for p in m.group(1).split("."))
    except Exception:
        pass
    return (0,)


def _resolve_codex_bin() -> str:
    env_bin = os.environ.get("CODEX_BIN", "").strip()
    if env_bin and os.access(env_bin, os.X_OK):
        return env_bin
    candidates = [
        "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex",
        shutil.which("codex") or "",
        "/opt/homebrew/bin/codex",
        "/usr/local/bin/codex",
    ]
    seen: list[str] = []
    for c in candidates:
        if c and c not in seen and os.access(c, os.X_OK):
            seen.append(c)
    if not seen:
        return env_bin or "codex"
    return max(seen, key=_codex_version_tuple)


CODEX_BIN = _resolve_codex_bin()
DEFAULT_MODEL = (
    os.environ.get("CODEX_ASTRA_MODEL")
    or os.environ.get("CODEX_DEFAULT_MODEL")
    or "gpt-6.3-astra"
)
DEFAULT_EFFORT = (
    os.environ.get("CODEX_ASTRA_EFFORT")
    or os.environ.get("CODEX_DEFAULT_EFFORT")
    or "high"
)
ALLOWED_EFFORTS = ("low", "medium", "high", "xhigh", "max")
ALLOWED_SANDBOXES = ("read-only", "workspace-write")

SERVER_INFO = {
    "name": "codex-astra",
    "title": "Codex GPT-6.3 Astra",
    "version": "1.1.0",
}

TOOLS = [
    {
        "name": "codex",
        "title": "Codex (GPT-6.3 Astra)",
        "description": (
            "Run a GPT-6.3 Astra handoff/review session through local Codex CLI. "
            "Defaults to read-only sandbox and high reasoning effort; returns threadId for codex-reply."
        ),
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "prompt": {
                    "type": "string",
                    "description": "Self-contained review brief or task prompt.",
                },
                "cwd": {
                    "type": "string",
                    "description": "Absolute workspace directory for Codex to inspect.",
                },
                "model": {
                    "type": "string",
                    "description": "Codex model slug (default: gpt-6.3-astra).",
                    "default": DEFAULT_MODEL,
                },
                "reasoning_effort": {
                    "type": "string",
                    "enum": list(ALLOWED_EFFORTS),
                    "description": "Reasoning effort (low, medium, high, xhigh, max; default: high).",
                    "default": DEFAULT_EFFORT,
                },
                "sandbox": {
                    "type": "string",
                    "enum": list(ALLOWED_SANDBOXES),
                    "description": "Codex sandbox mode (default: read-only).",
                    "default": "read-only",
                },
                "developer_instructions": {
                    "type": "string",
                    "description": "Optional role/reviewer instructions prepended ahead of the user prompt.",
                },
                "ephemeral": {
                    "type": "boolean",
                    "description": "If true, do not persist thread on disk (disables codex-reply). Default: false.",
                    "default": False,
                },
                "skip_git_repo_check": {
                    "type": "boolean",
                    "description": "Allow running outside a git repository (default: true).",
                    "default": True,
                },
                "timeout_seconds": {
                    "type": "integer",
                    "description": "Subprocess timeout in seconds (default: 600).",
                    "default": 600,
                },
            },
            "required": ["prompt"],
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "threadId": {"type": "string"},
                "content": {"type": "string"},
                "model": {"type": "string"},
                "reasoning_effort": {"type": "string"},
            },
            "required": ["threadId", "content"],
        },
    },
    {
        "name": "codex-reply",
        "title": "Codex Reply (GPT-6.3 Astra)",
        "description": "Continue an existing GPT-6.3 Astra Codex session using its threadId.",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "threadId": {
                    "type": "string",
                    "description": "Thread/session ID returned by a prior `codex` call.",
                },
                "prompt": {
                    "type": "string",
                    "description": "Follow-up prompt for the existing Astra thread.",
                },
                "cwd": {
                    "type": "string",
                    "description": "Working directory (should match the initial call).",
                },
                "model": {
                    "type": "string",
                    "description": "Optional model override (default: gpt-6.3-astra).",
                    "default": DEFAULT_MODEL,
                },
                "reasoning_effort": {
                    "type": "string",
                    "enum": list(ALLOWED_EFFORTS),
                    "description": "Reasoning effort (default: high).",
                    "default": DEFAULT_EFFORT,
                },
                "skip_git_repo_check": {
                    "type": "boolean",
                    "description": "Allow running outside a git repository (default: true).",
                    "default": True,
                },
                "timeout_seconds": {
                    "type": "integer",
                    "description": "Subprocess timeout in seconds (default: 600).",
                    "default": 600,
                },
            },
            "required": ["threadId", "prompt"],
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "threadId": {"type": "string"},
                "content": {"type": "string"},
                "model": {"type": "string"},
                "reasoning_effort": {"type": "string"},
            },
            "required": ["threadId", "content"],
        },
    },
]


def _extract_jsonl_info(stdout: str) -> tuple[str, str, list[str]]:
    thread_id = ""
    last_agent_text = ""
    errors: list[str] = []
    for raw_line in stdout.splitlines():
        line = raw_line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        if not thread_id:
            tid = (
                ev.get("thread_id")
                or ev.get("session_id")
                or (ev.get("thread") or {}).get("id")
            )
            if isinstance(tid, str) and tid:
                thread_id = tid
        ev_type = ev.get("type", "")
        if ev_type in ("error", "turn.failed"):
            msg = ev.get("message") or (ev.get("error") or {}).get("message") or json.dumps(ev)
            errors.append(str(msg))
        item = ev.get("item")
        if isinstance(item, dict) and item.get("type") in ("agent_message", "message"):
            text = item.get("text")
            if isinstance(text, str) and text.strip():
                last_agent_text = text.strip()
    return thread_id, last_agent_text, errors


def _run_codex(tool_name: str, args: dict[str, Any]) -> dict[str, Any]:
    prompt = str(args.get("prompt", "")).strip()
    if not prompt:
        return {"isError": True, "content": [{"type": "text", "text": "prompt is required"}]}

    dev_inst = str(args.get("developer_instructions") or "").strip()
    full_prompt = f"[Reviewer Instructions]\n{dev_inst}\n\n[Task]\n{prompt}" if dev_inst else prompt

    model = str(args.get("model") or DEFAULT_MODEL)
    effort = str(args.get("reasoning_effort") or DEFAULT_EFFORT)
    if effort not in ALLOWED_EFFORTS:
        return {
            "isError": True,
            "content": [{"type": "text", "text": f"Invalid reasoning_effort {effort!r}; use {ALLOWED_EFFORTS}"}],
        }

    cwd = str(args.get("cwd") or os.getcwd())
    if not Path(cwd).is_dir():
        return {"isError": True, "content": [{"type": "text", "text": f"cwd does not exist: {cwd}"}]}

    skip_git = bool(args.get("skip_git_repo_check", True))
    timeout_s = max(30, min(int(args.get("timeout_seconds") or 600), 1800))

    with tempfile.NamedTemporaryFile(prefix="codex_astra_", suffix=".md", delete=False) as tf:
        out_path = Path(tf.name)

    try:
        if tool_name == "codex":
            sandbox = str(args.get("sandbox") or "read-only")
            if sandbox not in ALLOWED_SANDBOXES:
                return {
                    "isError": True,
                    "content": [{"type": "text", "text": f"Invalid sandbox {sandbox!r}; use {ALLOWED_SANDBOXES}"}],
                }
            cmd = [
                CODEX_BIN,
                "exec",
                "--json",
                "-m",
                model,
                "-c",
                f'model_reasoning_effort="{effort}"',
                "-c",
                'approval_policy="never"',
                "-s",
                sandbox,
                "-C",
                cwd,
                "-o",
                str(out_path),
            ]
            if skip_git:
                cmd.append("--skip-git-repo-check")
            if bool(args.get("ephemeral", False)):
                cmd.append("--ephemeral")
            cmd.append("-")
            run_cwd = cwd
            expected_tid = ""
        else:
            expected_tid = str(args.get("threadId") or "").strip()
            if not expected_tid:
                return {"isError": True, "content": [{"type": "text", "text": "threadId is required"}]}
            cmd = [
                CODEX_BIN,
                "exec",
                "resume",
                "--json",
                "-m",
                model,
                "-c",
                f'model_reasoning_effort="{effort}"',
                "-c",
                'approval_policy="never"',
                "-o",
                str(out_path),
            ]
            if skip_git:
                cmd.append("--skip-git-repo-check")
            cmd.extend([expected_tid, "-"])
            run_cwd = cwd

        env = dict(os.environ)
        env.pop("TERM", None)

        proc = subprocess.run(
            cmd,
            input=full_prompt + "\n",
            cwd=run_cwd,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )

        tid, jsonl_text, errors = _extract_jsonl_info(proc.stdout)
        thread_id = tid or expected_tid
        file_text = out_path.read_text(encoding="utf-8", errors="replace").strip() if out_path.exists() else ""
        reply_text = file_text or jsonl_text

        if proc.returncode != 0 or not reply_text:
            err_detail = "; ".join(errors) if errors else (proc.stderr.strip() or proc.stdout.strip())
            return {
                "isError": True,
                "content": [
                    {
                        "type": "text",
                        "text": f"Codex exited with code {proc.returncode}: {err_detail[:2000]}",
                    }
                ],
                "structuredContent": {
                    "threadId": thread_id,
                    "content": err_detail[:2000],
                    "model": model,
                    "reasoning_effort": effort,
                },
            }

        header = f"[GPT-6.3 Astra | model={model} | effort={effort} | threadId={thread_id}]\n\n"
        return {
            "isError": False,
            "content": [{"type": "text", "text": header + reply_text}],
            "structuredContent": {
                "threadId": thread_id,
                "content": reply_text,
                "model": model,
                "reasoning_effort": effort,
            },
        }
    except subprocess.TimeoutExpired:
        return {
            "isError": True,
            "content": [{"type": "text", "text": f"Codex timed out after {timeout_s}s."}],
        }
    except Exception as exc:
        return {
            "isError": True,
            "content": [{"type": "text", "text": f"codex-astra MCP error: {exc}"}],
        }
    finally:
        try:
            out_path.unlink(missing_ok=True)
        except OSError:
            pass


def _write_msg(obj: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> int:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue

        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params") or {}

        if method == "notifications/initialized" or req_id is None:
            continue

        if method == "initialize":
            proto = params.get("protocolVersion") or "2024-11-05"
            _write_msg({
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": proto,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": SERVER_INFO,
                },
            })
        elif method == "ping":
            _write_msg({"jsonrpc": "2.0", "id": req_id, "result": {}})
        elif method == "tools/list":
            _write_msg({"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}})
        elif method == "tools/call":
            tool_name = params.get("name")
            tool_args = params.get("arguments") or {}
            if tool_name in ("codex", "codex-reply"):
                result = _run_codex(tool_name, tool_args)
                _write_msg({"jsonrpc": "2.0", "id": req_id, "result": result})
            else:
                _write_msg({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
                })
        else:
            _write_msg({
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            })
    return 0


if __name__ == "__main__":
    sys.exit(main())
