---
name: zenodo-upload
description: >-
  Programmatically create, update, dry-run, and publish Zenodo preprint or
  software depositions (minting DOIs with MD5-verified bucket uploads) via
  `zenodo_upload.py` using `ZENODO_TOKEN` from `~/.env`. Use whenever the user
  asks to upload to Zenodo, create a Zenodo draft, reserve or mint a Zenodo
  DOI, or publish a new preprint version — ALWAYS prefer this CLI over the
  browser UI.
---

# Programmatic Zenodo Upload (`zenodo_upload.py`)

Use the bundled REST API v1 uploader (`./scripts/zenodo_upload.py`, mirrored
from `conjectures/lefttosolve/tools/zenodo_upload.py`) for all Zenodo
submissions, draft creation, and DOI minting. Do **not** fall back to the
browser UI unless the API uploader itself fails or the user explicitly asks to
use the browser.

## Hard Guardrails

1. **Credentials (`~/.env` only, never print):** `zenodo_upload.py` reads
   `ZENODO_TOKEN` from `~/.env` (default `--env-file ~/.env`, falling back to
   process `ZENODO_TOKEN`). Never `cat`, `echo`, or print `~/.env` or the token.
2. **Draft-first safety:** Never pass `--publish` unless the user has explicitly
   approved publishing a live, immutable Zenodo DOI (without `--publish`, the
   script leaves the deposition as a safe draft and returns its prereserved DOI).
3. **Sandbox execution:** Because `zenodo_upload.py` reads `~/.env` and calls
   `https://zenodo.org/api`, run the upload command by itself (never chained
   with unrelated prep commands) outside the sandbox / with network approval if
   your harness sandbox blocks `~/.env` or network access. Keep zip/PDF prep
   steps sandboxed.

## Standard Workflow

*(Resolve `<skill_dir>` to the directory containing this `SKILL.md`.)*

### 1. Verify Auth (Optional First Check)
```bash
python3 <skill_dir>/scripts/zenodo_upload.py --check-auth --json
```

### 2. Stage Clean Upload Files (Sandboxed)
- Put the compiled PDF (e.g., `mcbee-2026-<slug>.pdf`) and any clean supplement
  archive (excluding `.lake/`, `__pycache__/`, `.git/`, scratch logs) in place.
- Ensure all filenames passed to `--files` are unique (Zenodo bucket keys must
  be unique).

### 3. Write `zenodo_metadata.json`
Supports either `{"metadata": {...}}` or a flat JSON object. Required fields:
`title`, `upload_type`. Standard preprint template:

```json
{
  "metadata": {
    "title": "<Full Preprint Title>",
    "upload_type": "publication",
    "publication_type": "preprint",
    "publication_date": "YYYY-MM-DD",
    "version": "1.0",
    "creators": [
      {
        "name": "McBee, Jon",
        "affiliation": "Independent Researcher (Coracle)",
        "orcid": "0009-0000-7524-4470"
      }
    ],
    "description": "<p>HTML or plain-text abstract.</p>",
    "access_right": "open",
    "license": "cc-by-4.0",
    "language": "eng",
    "keywords": ["..."],
    "related_identifiers": [
      {
        "identifier": "https://github.com/coracle-us/conjectures",
        "relation": "isSupplementedBy",
        "scheme": "url"
      }
    ]
  }
}
```

### 4. Validate Offline with `--dry-run`
```bash
python3 <skill_dir>/scripts/zenodo_upload.py \
  --metadata zenodo_metadata.json \
  --files main.pdf supplement.zip \
  --dry-run --json
```
Confirms token presence (redacted), metadata validity, file sizes, and
MD5/SHA-256 digests with zero network calls.

### 5. Create Draft or Publish
- **Create draft (safe default; returns prereserved DOI & draft URL):**
  ```bash
  python3 <skill_dir>/scripts/zenodo_upload.py \
    --metadata zenodo_metadata.json \
    --files main.pdf supplement.zip \
    --json
  ```
- **Update an existing draft:** add `--deposition-id <ID>`.
- **Publish and mint live DOI (only after explicit user approval):** add
  `--publish` (or test first against Zenodo Sandbox with `--sandbox`).

### 6. Post-Publish Verification & Wiring
1. Confirm the JSON output reports `"status": "published"`, the minted version
   DOI (`10.5281/zenodo.<id>`), and matching remote `md5:` checksums for every
   uploaded file.
2. Fetch `https://zenodo.org/api/records/<id>` if needed to retrieve the
   `conceptdoi` (`Cite all versions`).
3. Wire the minted Version DOI, Concept DOI, and Record URL into the preprint's
   `README.md`, `email_to_authors.md`, and repo `.zenodo.json` (if applicable).
