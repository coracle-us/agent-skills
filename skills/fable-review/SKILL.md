---
name: fable-review
description: >-
  Hand off a difficult proof, Lean 4 audit, experimental design, or code diff
  to Claude Fable 5.2 via local Claude Code CLI in strict API-key `--bare` mode
  (never touches consumer Claude Pro/Max OAuth or macOS Keychain; bills cleanly
  against ANTHROPIC_API_KEY with hard `--max-budget-usd` caps). Read-only by
  default (`--restricted --tools Read,Grep,Glob`). USE WHEN: /fable-review,
  "ask Fable", "get a Fable 5.2 review", "hand off to Claude Code", "escalate
  to Claude Fable 5.2". NEVER USE: with consumer subscription OAuth (always
  require `--bare`), inside automated `formal-oversight` benchmark loops (use
  the repo's own ledger/batch runner instead), or without `--max-budget-usd`.
---

# Fable Review (Claude Fable 5.2 Handoff via Claude Code `--bare`)

Escalate complex, high-stakes proofs, Lean 4 formalizations, research designs,
or code diffs to **Claude Fable 5.2** through the local Claude Code CLI
(`claude` on `PATH`, typically `~/.local/bin/claude`), billed strictly to your
commercial `ANTHROPIC_API_KEY` (never consumer Pro/Max OAuth). Designed to run
from **Antigravity** or **Codex** for cross-family review (do not self-invoke
from inside Claude Code).

## Hard Guardrails

1. **Commercial API key only (`--bare` is mandatory):** Always pass `--bare`.
   Claude Code's `--bare` mode strictly authenticates via `ANTHROPIC_API_KEY`
   and never reads consumer OAuth tokens or macOS Keychain—guaranteeing full
   compliance with Anthropic's Consumer Terms of Service and your
   `formal-oversight` compliance guardrails.
2. **Always enforce a hard dollar cap (`--max-budget-usd`):** Never invoke
   without `--max-budget-usd` (default `2.00` for `medium`/`high` reviews,
   `5.00` for `xhigh`/`max` deep proof/architecture audits).
3. **Read-only by default:** Lock down tools with `--restricted`,
   `--tools Read,Grep,Glob`, `--permission-mode dontAsk`,
   `--permission-prompts none`, and `--strict-mcp-config` (zero shell execution,
   zero writes, zero extra MCP overhead, never hangs waiting on TTY prompts).
   Only broaden `--tools` if the user explicitly requests edits.
4. **No automated benchmark sweeps:** Use for human-initiated escalations and
   peer reviews only. Automated experiments in `formal-oversight` must go
   through that repo's Batch API + SQLite telemetry ledger so all spend and
   responses are logged.
5. **Blind-referee isolation & R9 hygiene:** Pass only ground-truth artifacts
   (`sources/`, `PROOF.md`, Lean files, git diff, or `reviews/` packet) with
   *"Assume this is wrong until you verify every step from the files."* Never
   ask Fable 5.2 to reproduce its internal step-by-step thinking in visible
   output (triggers `reasoning_extraction` refusals)—ask for concrete findings,
   step-ID verdicts, and `file:line` citations.

## Invocation Protocol

Write the review brief to a scratch file (`<artifact_dir>/scratch/fable_prompt.md`)
to avoid shell-quoting bugs, then run in the target workspace (`cd <workspace>`)
(in sandboxed harnesses, try sandboxed first and retry outside the sandbox if
`api.anthropic.com` is blocked; allow 5+ minutes for `xhigh`/`max` runs):

### Mode A — Ephemeral Single-Shot Review (Default)

```bash
claude -p --bare --restricted --strict-mcp-config \
  --model claude-fable-5-2 --effort high \
  --max-budget-usd 2.00 \
  --tools Read,Grep,Glob \
  --permission-mode dontAsk --permission-prompts none \
  --no-session-persistence \
  --system-prompt "You are an independent adversarial reviewer. Assume the target contains errors until you verify every claim directly against the workspace files. Be blunt, concise, and cite exact file:line references or proof step IDs." \
  < <prompt_file>
```

*(Pass `--add-dir <dir>` if Fable needs read access to an additional directory
outside `cwd`. For ultra-hard math proofs or major architecture reviews, raise
`--effort xhigh` and `--max-budget-usd 5.00`.)*

### Mode B — Stateful Multi-Turn Review (Follow-Up on Same Session)

Omit `--no-session-persistence` and add `--output-format json` on Turn 1 to
capture `session_id` (and exact USD cost from the JSON envelope), then send
follow-ups in the same Fable 5.2 conversation with `--resume <session_id>`:

```bash
# Turn 1
claude -p --bare --restricted --strict-mcp-config \
  --model claude-fable-5-2 --effort high --max-budget-usd 3.00 \
  --tools Read,Grep,Glob --permission-mode dontAsk --permission-prompts none \
  --output-format json < <prompt_file>

# Turn 2+ (same Fable 5.2 session; note --max-budget-usd is cumulative across resumes)
claude -p --bare --restricted --strict-mcp-config \
  --resume <session_id> --model claude-fable-5-2 --effort high --max-budget-usd 5.00 \
  --tools Read,Grep,Glob --permission-mode dontAsk --permission-prompts none \
  --output-format json < <followup_file>
```

*(Per Anthropic's Fable 5.2 preserved-thinking rule, keep `--system-prompt` and
`--tools` identical across resumed turns.)*

## Handoff Templates

1. **Blind Math / Lean Referee (`conjectures`):** Point at `sources/`,
   `PROOF.md`, and `.lean` files; request verbatim statement check +
   `PASS`/`EXPAND`/`FAIL` step-ID verdicts + axiom/forbidden-token check.
2. **Research Design / Paper Audit (`formal-oversight`):** Point at `reviews/`
   packet and harness files; request confounders, oracle gaps, and sharpest
   reviewer objections.
3. **Code / Diff Review:** Point at changed files or saved `git diff`; request
   correctness/security/soundness bugs ranked by severity with `file:line`.

## Verification Before Acting

Verify every cited `file:line`, lemma gap, or counterexample locally before
patching files, and report exact cost (when `--output-format json` is used)
plus any disagreements between Gemini, GPT-6.3 Astra, and Claude Fable 5.2.
