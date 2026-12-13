#!/usr/bin/env bash
set -euo pipefail

# Portable multi-harness installer for coracle/agent-skills
# Targets: Antigravity (~/.gemini/config/skills), Claude Code (~/.claude/skills),
#          Codex CLI (~/.agents/skills by default; override with --codex-dir)

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
SKILLS_SRC="${REPO_ROOT}/skills"

ANTIGRAVITY_DIR="${HOME}/.gemini/config/skills"
CLAUDE_DIR="${HOME}/.claude/skills"
CODEX_DIR="${HOME}/.agents/skills"

MODE="symlink"          # symlink | copy | status | uninstall
TARGETS="antigravity,claude,codex"
ALL_SKILLS=0
REPLACE=0
PRUNE_LEGACY=0
REGISTER_MCP=0

LEGACY_SKILLS=("fable-5-2-prompt-audit")

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Install, verify, or uninstall Coracle agent skills across Antigravity,
Claude Code, and Codex CLI from this single repository.

Options:
  --copy                 Copy skill folders instead of symlinking (Colab/Docker)
  --only LIST            Comma-separated harnesses: antigravity,claude,codex
  --codex-dir PATH       Override Codex skills dir (default: ~/.agents/skills)
  --all-skills           Install self-family review skills too (fable-review in
                         Claude Code, astra-review in Codex)
  --replace              Back up and replace pre-existing local copies of
                         managed skills (never touches unrelated skills)
  --prune-legacy         Archive/remove superseded skills (fable-5-2-prompt-audit)
  --mcp                  Register/update codex-astra MCP in ~/.gemini/config/mcp_config.json
  --status               Read-only status & YAML frontmatter validation across harnesses
  --uninstall            Remove only symlinks/copies managed by this repo
  -h, --help             Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --copy) MODE="copy"; shift ;;
    --only) TARGETS="$2"; shift 2 ;;
    --codex-dir) CODEX_DIR="$2"; shift 2 ;;
    --all-skills) ALL_SKILLS=1; shift ;;
    --replace) REPLACE=1; shift ;;
    --prune-legacy) PRUNE_LEGACY=1; shift ;;
    --mcp) REGISTER_MCP=1; shift ;;
    --status) MODE="status"; shift ;;
    --uninstall) MODE="uninstall"; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $1" >&2; usage >&2; exit 2 ;;
  esac
done

exec python3 - "$REPO_ROOT" "$SKILLS_SRC" "$ANTIGRAVITY_DIR" "$CLAUDE_DIR" "$CODEX_DIR" \
  "$MODE" "$TARGETS" "$ALL_SKILLS" "$REPLACE" "$PRUNE_LEGACY" "$REGISTER_MCP" <<'PY'
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

(
    repo_root,
    skills_src,
    antigravity_dir,
    claude_dir,
    codex_dir,
    mode,
    targets_csv,
    all_skills_s,
    replace_s,
    prune_legacy_s,
    register_mcp_s,
) = sys.argv[1:12]

REPO_ROOT = Path(repo_root).resolve()
SKILLS_SRC = Path(skills_src).resolve()
ALL_SKILLS = all_skills_s == "1"
REPLACE = replace_s == "1"
PRUNE_LEGACY = prune_legacy_s == "1"
REGISTER_MCP = register_mcp_s == "1"

HARNESS_DIRS = {
    "antigravity": Path(antigravity_dir).expanduser(),
    "claude": Path(claude_dir).expanduser(),
    "codex": Path(codex_dir).expanduser(),
}
# Skip self-escalation skill per harness unless --all-skills is passed
HARNESS_SKIP = {
    "antigravity": set(),
    "claude": {"fable-review"},
    "codex": {"astra-review"},
}
LEGACY_SKILLS = ["fable-5-2-prompt-audit"]
MARKER_NAME = ".coracle-agent-skills-source"

selected = [t.strip() for t in targets_csv.split(",") if t.strip()]
for t in selected:
    if t not in HARNESS_DIRS:
        print(f"ERROR: unknown harness '{t}' (expected antigravity, claude, codex)", file=sys.stderr)
        sys.exit(2)

skills = sorted(p.name for p in SKILLS_SRC.iterdir() if p.is_dir() and (p / "SKILL.md").is_file())
if not skills:
    print(f"ERROR: no skills found under {SKILLS_SRC}", file=sys.stderr)
    sys.exit(1)

backup_root = None
def get_backup_root():
    global backup_root
    if backup_root is None:
        ts = time.strftime("%Y%m%d-%H%M%S")
        backup_root = Path.home() / ".cache" / "agent-skills-backups" / ts
        backup_root.mkdir(parents=True, exist_ok=True)
    return backup_root

def ignore_junk(_dir, names):
    return [n for n in names if n in ("__pycache__", ".DS_Store") or n.endswith(".pyc")]

def validate_skills():
    errors = []
    for name in skills:
        skill_md = SKILLS_SRC / name / "SKILL.md"
        text = skill_md.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        if not m:
            errors.append(f"{name}: missing YAML frontmatter")
            continue
        fm = m.group(1)
        nm = re.search(r'^name:\s*"?([a-z0-9-]+)"?\s*$', fm, re.MULTILINE)
        if not nm:
            errors.append(f"{name}: missing valid frontmatter 'name'")
        elif nm.group(1) != name:
            errors.append(f"{name}: frontmatter name '{nm.group(1)}' != dir name '{name}'")
        if not re.search(r"^description:", fm, re.MULTILINE):
            errors.append(f"{name}: missing frontmatter 'description'")
        # Check relative markdown links exist
        for link in re.findall(r"\[[^\]]+\]\((\./[^)#]+)\)", text):
            target = (skill_md.parent / link).resolve()
            if not target.exists():
                errors.append(f"{name}: broken relative link {link}")
    return errors

def skill_applies(harness, name):
    if ALL_SKILLS:
        return True
    return name not in HARNESS_SKIP[harness]

def do_status():
    print(f"Repository: {REPO_ROOT}")
    print(f"Managed skills ({len(skills)}): {', '.join(skills)}\n")
    errs = validate_skills()
    if errs:
        print("Frontmatter / link issues:")
        for e in errs:
            print(f"  FAIL  {e}")
    else:
        print(f"Validation: PASS ({len(skills)}/{len(skills)} valid SKILL.md frontmatter & links)")

    print("\nHarness installation status:")
    for h in selected:
        hdir = HARNESS_DIRS[h]
        print(f"  [{h}] {hdir}")
        for name in skills:
            if not skill_applies(h, name):
                print(f"    - {name:26s} skipped (self-harness default)")
                continue
            dst = hdir / name
            src = SKILLS_SRC / name
            if dst.is_symlink():
                tgt = Path(os.readlink(dst))
                ok = tgt.resolve() == src.resolve()
                state = "OK (symlink)" if ok else f"OTHER symlink -> {tgt}"
            elif dst.exists():
                marker = dst / MARKER_NAME
                if marker.is_file() and marker.read_text().strip() == str(src):
                    state = "OK (managed copy)"
                else:
                    state = "LOCAL DIR (not linked; use --replace)"
            else:
                state = "NOT INSTALLED"
            print(f"    - {name:26s} {state}")
        for leg in LEGACY_SKILLS:
            lp = hdir / leg
            if lp.exists() or lp.is_symlink():
                print(f"    ! {leg:26s} LEGACY PRESENT (use --prune-legacy)")

    print("\nLocal CLI prerequisites:")
    py_found = shutil.which("python3")
    print(f"  - {'python3':10s} {py_found or 'MISSING'}")
    best_codex, codex_ver = find_best_codex()
    ver_tag = f" (v{'.'.join(map(str, codex_ver))})" if best_codex and codex_ver != (0,) else ""
    warn_tag = "  [WARN: < 0.177.1 may reject gpt-6.3-astra]" if best_codex and codex_ver < (0, 177, 1) else ""
    print(f"  - {'codex':10s} {(best_codex + ver_tag + warn_tag) if best_codex else 'MISSING'}")
    claude_found = shutil.which("claude") or (
        str(Path.home() / ".local/bin/claude")
        if (Path.home() / ".local/bin/claude").exists()
        else None
    )
    print(f"  - {'claude':10s} {claude_found or 'MISSING'}")
    print(f"  - ANTHROPIC_API_KEY {'SET' if os.environ.get('ANTHROPIC_API_KEY') else 'NOT_SET'}")
    mcp_cfg = Path.home() / ".gemini/config/mcp_config.json"
    if mcp_cfg.is_file():
        try:
            servers = list(json.loads(mcp_cfg.read_text()).get("mcpServers", {}).keys())
            print(f"  - Antigravity MCP servers: {', '.join(servers) if servers else 'none'}")
        except Exception as exc:
            print(f"  - Antigravity MCP config parse error: {exc}")
    sys.exit(1 if errs else 0)

def do_uninstall():
    removed = 0
    for h in selected:
        hdir = HARNESS_DIRS[h]
        for name in skills + LEGACY_SKILLS:
            dst = hdir / name
            src = SKILLS_SRC / name
            if dst.is_symlink():
                tgt = Path(os.readlink(dst))
                try:
                    resolved = tgt.resolve()
                except Exception:
                    resolved = tgt
                if resolved == src or str(tgt).startswith(str(SKILLS_SRC)):
                    dst.unlink()
                    print(f"REMOVED symlink [{h}] {dst}")
                    removed += 1
            elif dst.is_dir():
                marker = dst / MARKER_NAME
                if marker.is_file() and marker.read_text().strip().startswith(str(SKILLS_SRC)):
                    shutil.rmtree(dst)
                    print(f"REMOVED copy    [{h}] {dst}")
                    removed += 1
    print(f"Done. Removed {removed} managed entries.")

def do_install():
    errs = validate_skills()
    if errs:
        print("Aborting install due to skill validation errors:", file=sys.stderr)
        for e in errs:
            print(f"  {e}", file=sys.stderr)
        sys.exit(1)

    for h in selected:
        hdir = HARNESS_DIRS[h]
        hdir.mkdir(parents=True, exist_ok=True)
        print(f"=== Installing to {h} ({hdir}) [{mode}] ===")
        for name in skills:
            if not skill_applies(h, name):
                print(f"  SKIP  {name} (self-harness; pass --all-skills to include)")
                continue
            src = SKILLS_SRC / name
            dst = hdir / name

            if dst.is_symlink():
                if Path(os.readlink(dst)).resolve() == src.resolve() and mode == "symlink":
                    print(f"  OK    {name} (already linked)")
                    continue
                dst.unlink()
            elif dst.exists():
                marker = dst / MARKER_NAME
                is_managed_copy = marker.is_file() and marker.read_text().strip() == str(src)
                if is_managed_copy:
                    shutil.rmtree(dst)
                elif REPLACE:
                    bdir = get_backup_root() / h / name
                    bdir.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(dst), str(bdir))
                    print(f"  BACK  {name} -> {bdir}")
                else:
                    print(f"  KEEP  {name} (pre-existing dir; re-run with --replace to link)")
                    continue

            if mode == "symlink":
                os.symlink(str(src), str(dst))
                print(f"  LINK  {name} -> {src}")
            else:
                shutil.copytree(src, dst, ignore=ignore_junk)
                (dst / MARKER_NAME).write_text(str(src) + "\n", encoding="utf-8")
                print(f"  COPY  {name} -> {dst}")

        if PRUNE_LEGACY:
            for leg in LEGACY_SKILLS:
                lp = hdir / leg
                if lp.is_symlink():
                    lp.unlink()
                    print(f"  PRUNE {leg} (removed symlink)")
                elif lp.exists():
                    bdir = get_backup_root() / h / leg
                    bdir.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(lp), str(bdir))
                    print(f"  PRUNE {leg} -> {bdir}")

    if REGISTER_MCP:
        register_codex_astra_mcp()

    if backup_root is not None:
        print(f"\nBackups saved in: {backup_root}")

def _codex_version_tuple(bin_path):
    try:
        out = subprocess.check_output([bin_path, "--version"], text=True, stderr=subprocess.STDOUT, timeout=5)
        m = re.search(r"(\d+(?:\.\d+)+)", out)
        if m:
            return tuple(int(p) for p in m.group(1).split("."))
    except Exception:
        pass
    return (0,)

def find_best_codex():
    candidates = [
        "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex",
        shutil.which("codex") or "",
        "/opt/homebrew/bin/codex",
        "/usr/local/bin/codex",
    ]
    seen = []
    for c in candidates:
        if c and c not in seen and os.access(c, os.X_OK):
            seen.append(c)
    if not seen:
        return None, (0,)
    best = max(seen, key=_codex_version_tuple)
    return best, _codex_version_tuple(best)

def register_codex_astra_mcp():
    cfg_path = Path.home() / ".gemini/config/mcp_config.json"
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    servers = cfg.setdefault("mcpServers", {})
    py = shutil.which("python3") or "/usr/bin/python3"
    codex_bin, ver = find_best_codex()
    codex_bin = codex_bin or "/opt/homebrew/bin/codex"
    script = str(SKILLS_SRC / "astra-review" / "scripts" / "codex_astra_mcp.py")
    servers["codex-astra"] = {
        "command": py,
        "args": [script],
        "env": {
            "CODEX_BIN": codex_bin,
            "CODEX_ASTRA_MODEL": "gpt-6.3-astra",
            "CODEX_ASTRA_EFFORT": "high",
        },
    }
    cfg_path.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    ver_str = ".".join(map(str, ver)) if ver != (0,) else "unknown"
    print(f"\nRegistered codex-astra MCP -> {cfg_path} (codex={codex_bin} v{ver_str}, model=gpt-6.3-astra)")

if mode == "status":
    do_status()
elif mode == "uninstall":
    do_uninstall()
else:
    do_install()
PY
