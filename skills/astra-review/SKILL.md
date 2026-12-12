---
name: astra-review
description: >-
  Hand off a difficult proof, experimental design, architecture decision, or
  code diff to GPT-6.2 Astra via Codex for independent external review
  (third-family error decorrelation alongside Gemini and Claude). Uses the
  global `codex-astra` MCP server (`codex` / `codex-reply`) by default for
  clean read-only multi-turn reviews, with an async `codex exec` / `codex
  review` CLI fallback for long `xhigh` audits or sessions where MCP has not
  reloaded. USE WHEN: /astra-review, "ask Astra", "get a GPT-6.2 Astra review",
  "hand off to Codex", "external review with Astra", "third-family referee".
  NEVER USE: inside automated benchmark sweeps, high-volume batch pipelines, or
  autonomous background swarm loops.
---

# Astra Review (GPT-6.2 Astra Handoff via Codex)

Escalate complex, high-stakes problems to **GPT-6.2 Astra** through the local
Codex CLI (`codex` `0.172.0+`, `Logged in using ChatGPT`) for independent
cross-family verification and critique. Works from **Antigravity** (Path A MCP
or Path B CLI) and **Claude Code** (Path B CLI); do not self-invoke from inside
Codex.

## Hard Guardrails

1. **Human-initiated escalations only (ToS & quota hygiene):** Invoke only when
   the user explicitly requests an Astra/Codex handoff or approves escalating a
   high-stakes review. **Never** call Codex from automated benchmark evaluation
   loops, batch scripts, or autonomous background swarm daemons—ChatGPT Pro/Work
   and Codex CLI draw from a shared unified token allowance, and automated
   benchmarks must stay on commercial API keys.
2. **Read-only by default:** Always keep `sandbox: "read-only"` for reviews,
   audits, and refereeing. Only pass `sandbox: "workspace-write"` if the user
   explicitly asks Astra to edit workspace files.
3. **Valid reasoning effort:** Pass `reasoning_effort` as `"low"`, `"medium"`,
   `"high"` (default), or `"xhigh"` (`gpt-6.2-astra` rejects `"none"`).
4. **Blind-referee isolation:** For math proofs, Lean checks, and methodology
   audits, hand Astra **only** ground-truth artifacts (verbatim `sources/`,
   numbered `PROOF.md`, Lean files, git diff, or a self-contained `reviews/`
   brief) with *"Assume this is wrong until you have independently verified
   every step."* Never include your own scratchpad, confidence claims, or
   preferred answer.

## Choosing the Transport (Hybrid MCP + Async CLI)

### Path A — Default: `codex-astra` MCP Server (`codex` & `codex-reply`)

Backed by [codex_astra_mcp.py](./scripts/codex_astra_mcp.py) registered in
`~/.gemini/config/mcp_config.json`. Prefer this whenever `codex-astra` is
listed in `<mcp_servers>` and expected runtime is under ~3 minutes (`medium` /
`high` effort):

1. Call `call_mcp_tool` with `ServerName: "codex-astra"`, `ToolName: "codex"`:
   ```json
   {
     "model": "gpt-6.2-astra",
     "cwd": "<absolute-workspace-dir>",
     "sandbox": "read-only",
     "reasoning_effort": "high",
     "developer_instructions": "You are an independent, adversarial reviewer. Assume the artifact has errors until you verify every step directly from the files. Be blunt, concise, and cite exact file:line or step IDs.",
     "prompt": "<self-contained review brief naming exact files to inspect>"
   }
   ```
2. Save the returned `threadId`. For follow-up questions or re-auditing a patch,
   continue in the same Astra reasoning thread via `call_mcp_tool` with
   `ServerName: "codex-astra"`, `ToolName: "codex-reply"`:
   ```json
   {
     "threadId": "<threadId>",
     "cwd": "<absolute-workspace-dir>",
     "reasoning_effort": "high",
     "prompt": "<follow-up question or patched step IDs to re-verify>"
   }
   ```

### Path B — Async CLI Fallback (`xhigh` Deep Audits, Git Diffs, or Pre-Reload Sessions)

Use Path B when:
- running a deep **`xhigh`** proof or architecture audit that could take 3–15+
  minutes and hit an MCP RPC timeout;
- running inside an already-open session started before `codex-astra` MCP
  loaded; or
- running a quick native git diff review (`codex review`).

Write the prompt to a scratch file first (`<artifact_dir>/scratch/astra_prompt.md`)
to avoid shell-quoting bugs, then run it (in sandboxed harnesses, try sandboxed
first and retry outside the sandbox if network access to `chatgpt.com` is
blocked; allow 5+ minutes for `xhigh` audits):

- **Read-only general / proof / design audit (ephemeral, clean output file; works in Antigravity and Claude Code):**
  ```bash
  codex exec --ephemeral -m gpt-6.2-astra -c 'model_reasoning_effort="high"' -c 'approval_policy="never"' -s read-only -C <workspace_dir> -o <output_md> - < <prompt_file>
  ```
  *(Use `model_reasoning_effort="xhigh"` for hardest proofs/designs; add
  `--skip-git-repo-check` if `<workspace_dir>` is outside a git repo.)*

- **Native git diff review:**
  ```bash
  codex review --uncommitted -c 'model="gpt-6.2-astra"' -c 'model_reasoning_effort="high"'
  ```
  *(Or `--base main` / `--commit <SHA>`.)*

## Handoff Brief Templates (Pick One)

1. **Blind Math / Lean Referee (`conjectures`):**
   - Point Astra at `sources/`, `PROOF.md`, and any `.lean` files.
   - Ask for: (a) verbatim statement fidelity vs. `sources/`, (b) step-ID
     verdicts (`PASS` / `EXPAND(id, question)` / `FAIL(id, counterexample)`),
     (c) axiom/forbidden-token audit, and (d) independent check of boundary
     cases.
2. **Experimental & Benchmark Audit (`formal-oversight`):**
   - Point Astra at the `reviews/` packet, relevant runner/oracle files, and
     summary metrics.
   - Ask for: confounders, oracle loopholes, statistical/cutoff leakage,
     budget traps, and the single sharpest objection a skeptical reviewer would
     raise.
3. **Code & Architecture Review:**
   - Point Astra at the diff or target modules + key invariants.
   - Ask for: correctness/concurrency/security bugs ranked by severity with
     exact `file:line` citations and concrete failure scenarios (skip style
     nitpicks).

## Verification Before Acting

Treat Astra's reply as an independent expert critique, not an oracle:
1. Verify every cited `file:line`, counterexample, or Lean claim directly in the
   workspace before patching code or proofs.
2. Present a concise synthesis to the user highlighting confirmed issues,
   any points where Gemini and GPT-6.2 Astra disagree, and proposed next edits.
