# Coracle Agent Skills

Portable, provider-agnostic research and verification skills following the open
Agent Skills (`SKILL.md`) layout. One repository installs cleanly across
**Google Antigravity**, **Claude Code**, and **OpenAI Codex CLI** on macOS,
Linux, and remote machines (MacBook, Mac Mini, Colab).

## Quickstart

```bash
git clone https://github.com/coracle-us/agent-skills.git
cd agent-skills

# Symlink into Antigravity (~/.gemini/config/skills), Claude Code (~/.claude/skills),
# and Codex CLI (~/.agents/skills). Use --replace if migrating existing local copies.
./install.sh --replace --prune-legacy

# Optional: also register the codex-astra MCP server in Antigravity
./install.sh --mcp

# Verify symlinks, YAML frontmatter, relative links, and local CLIs
./install.sh --status
```

* **Updating on another machine (e.g., Mac Mini):** `git pull && ./install.sh --status`
  *(symlinked directories pick up edits automatically; re-run `./install.sh` only when adding/removing skills).*
* **Containers / Google Colab (no symlinks):** `./install.sh --copy --only antigravity` (or `claude`, `codex`).
* **Codex alternate path:** pass `--codex-dir ~/.codex/skills` if your environment does not scan `~/.agents/skills`.
* **Clean uninstall (only removes repo-managed links/copies):** `./install.sh --uninstall`.

---

## Included Skills (12)

| Skill | Purpose | Antigravity | Claude Code | Codex |
| :--- | :--- | :---: | :---: | :---: |
| **`move-37`** | Lateral reframing (Direct-Move trap check, immutable spec lock, high-prior ban, 5-axis search & 4-rule kill log; Interactive + Autonomous Escape-Hatch modes) | Yes | Yes | Yes |
| **`be-ambitious`** | Vertical rigor booster (expert moves, rawest primary sources, external pass/fail check without expanding scope) | Yes | Yes | Yes |
| **`be-delusional`** | Order-of-magnitude forcing function (10×–100× leap, 50%+ radical subtraction, universal sweep, or exhaustive proof/counterexample locked to an ironclad invariant & honest ceiling bar) | Yes | Yes | Yes |
| **`structured-math-research`** | Error-corrected math & Lean 4 workflow (`sources/`, Lamport `PROOF.md`, `DEAD_ENDS.md`, blind referees, necessity pruning, AMS/Cogentic decoupled exploration) | Yes | Yes | Yes |
| **`empirical-research`** | CoE 4-Way Integrity Audit (`I1–I4`) + budgeted ScientistTwo-Lite loop, `IMPOSSIBLE.md` ceiling log, and stigmergic ledger routing | Yes | Yes | Yes |
| **`harness-prompt-audit`** | Unified provider-agnostic harness + prompt audit (git-blame provenance, 4-class sorting, binding Keep Lists, plus live-verified Claude Fable 5.2 `R1–R9` & `[BENCHMARK-SHARED]` hygiene) | Yes | Yes | Yes |
| **`lean4-mathlib`** | Lean 4 / Mathlib theorem discovery (`leansearch.net` + Loogle zero-dependency CLI), tactic selection, coercion hygiene, and formalization manuals | Yes | Yes | Yes |
| **`socratic-tutor`** | Structured Socratic tutoring & adversarial defense drilling (diagnostic, 0–5 skill map, spaced review, local artifact grounding) | Yes | Yes | Yes |
| **`astra-review`** | Read-only cross-family review handoff to **GPT-6.3 Astra** via Codex CLI (or `codex-astra` MCP in Antigravity) | Yes | Yes | Skipped* |
| **`fable-review`** | Read-only cross-family review handoff to **Claude Fable 5.2** via Claude Code `--bare` mode (`ANTHROPIC_API_KEY` + hard `--max-budget-usd`) | Yes | Skipped* | Yes |
| **`oeis-submission`** | Strict OEIS house style drafting, auditing, and editor review workflow | Yes | Yes | Yes |
| **`zenodo-upload`** | Programmatic Zenodo draft/DOI uploader (`zenodo_upload.py`, MD5-verified, `~/.env` only) | Yes | Yes | Yes |

*\*Self-family review skills are skipped by default in their home harness so Claude Code escalates to Astra (`astra-review`), Codex escalates to Fable (`fable-review`), and Antigravity can escalate to both. Pass `--all-skills` to override.*

---

## License & Attributions

Original additions and packaging are dedicated under [CC0 1.0 Universal](./LICENSE).
Several skills adapt third-party open-source/open-access works (Apache-2.0,
CC BY 4.0, MIT); see [THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md) for
complete upstream attributions and license terms.
