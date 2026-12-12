# Harness Audit — Anti-Pattern Catalog (`H1–H4` & Missing Signals)

Reference for Step 3 of [`SKILL.md`](../SKILL.md). Check every candidate match
against [`keep-lists.md`](./keep-lists.md) before recording a finding. Signals
are greppable starting points, not findings on their own.

---

## Group H1 — Guards the target model no longer needs

| Pattern | Stale assumption | Why it no longer holds | Fix |
| :--- | :--- | :--- | :--- |
| **Read-before-edit gate** on file tools (not staleness checks when file changed since read, which are Class 4) | Model edits blind | Frontier models judge preconditions; hard gates force extra precautionary reads | `remove` where eval holds; keep truthful tool descriptions |
| **Forced `todo`/`plan`/`think` tool** or injected checklists for open-ended work | Model loses the plan or cannot reason between tool calls | Frontier models plan and reason natively; forced tools burn turns and drift stale | `remove` forced tool/reminder (keep only if a UI renders it); state goal + completion criteria |
| **Context resets, session rotation, or fixed sprint loops** | Model degrades immediately as context grows | Discards working state; continuous sessions + compaction preserve context | `rewrite` to one continuous session with compaction |
| **Fixed step chains in code** for open-ended judgment work *(not deterministic steps, safety classifiers, or model-tier routing)* | Model cannot sequence open-ended work | Hard-coded chains block better plans | `rewrite` to one agent loop with goal, tools, completion criteria, and final verification |
| **Per-step / per-tool-call reviewer** at or below lead tier on single-context work *(not final completion-criteria checks, blind research referees, or written safety policies)* | Second look on every step improves accuracy | Multiplies cost (+50–90%) and vetoes valid steps with zero gain | `remove` per-step review; verify finished work once at completion (keep safety checks where they run) |
| **Org-chart specialist sub-agents** with routers or sequential specialists reading the same data | One model cannot hold multiple domains' procedures | Cold specialists re-read context and return lossy summaries (+50%+ cost) | `rewrite` toward one loop + on-demand skills; keep sub-agents only for context isolation, true parallelism, blind verification, or permission boundaries |
| **All tools always loaded** (20–30+ schemas), **near-duplicate tools**, large pre-fetched blobs, or per-edit pushed diagnostics | More upfront context = more capability | Unused schemas/blobs bill every turn and hurt tool selection | Defer/lazy-load rarely used tools (~10K+ tokens); merge near-duplicates; retrieve just-in-time |
| **Narrow single-action tools** wrapping actions a general tool (`shell`, `SQL`, code execution) handles *(not security/approval boundaries)* | Model needs every action pre-packaged | Caps capability and dumps intermediates through context | `flag`, proposing a sandboxed general tool (`shell`/`SQL`) to test |

**Signals:** `readBefore|hasBeenRead|must.*read.*first`; `todo|task_list|plan|think` with "always call"; `reset|rotate|new_session` near token counts; reviewer calls inside the tool loop; 20+ always-loaded tool schemas; per-section prompt chains; one agent per org-chart role.

---

## Group H2 — Per-model settings (re-set, never remove wholesale)

Locate each setting, name the model it was tuned for, and re-set for the target
(or report as `measure` if no target guidance exists):
* **Delegation:** Replace standing mandates (`"always spawn a sub-agent"`) with
  criteria for when delegation pays vs. working directly; enforce spawn caps in
  code (Class 3), not prose; make optional sub-agents callable tools rather than
  unconditional spawns.
* **Verification:** Remove generic `"double-check"` nudges that have no criteria
  of their own; keep deterministic checks, written completion-criteria checks,
  and safety checks.
* **Progress updates:** Keep Class 4 facts (what the user sees); re-set only
  narration cadence/suppressors.
* **Autonomy:** Scope stop/ask-first rules to concrete destructive,
  irreversible, outward-facing, or permissioned actions (`flag` overly broad
  gates).
* **Tool-use triggers & batching:** Keep triggers only where still needed,
  phrased as literal conditions; measure multi-call turn share before adding
  batching reminders.

---

## Group H3 — Mechanics that break on frontier models

| Pattern | Mechanism | Fix |
| :--- | :--- | :--- |
| **Stale caps, hidden limits, or tight request timeouts** | Model cannot pace around unseen caps; tight timeouts abort long reasoning replies | Class 3: `measure` steps/durations; log `"capped"`/`"timed out"`; show real limits where appropriate; stream long calls |
| **Uncalibrated effort / mid-session effort churn** | Effort scales differ across models; mutating top-level effort mid-session breaks prompt cache | Class 3: sweep **cost per completed task**; use cache-preserving per-turn effort if mixed |
| **Undersized `max_tokens`** | Internal thinking counts toward output caps, silently truncating replies | Class 3: track truncation rate as its own failure class; treat `max_tokens` as backstop |
| **Broken thinking/reasoning config** | Dropping partial thinking or sending deprecated `budget_tokens` breaks continuity or 400s | Replace rejected fields with target provider's current reasoning/effort config |
| **History edits between requests** (tail-slicing, mutating `system`/`tools`, stripping earlier turns/thinking) | Invalidates prompt caches and triggers 400 prefix errors / lost thinking | `rewrite` to append-only history; keep `system` and `tools` stable across turns |
| **Remaining-context countdown during compaction** | Model treats countdown as a hard stop and wraps up early | `remove` countdown; state once that compaction is active |
| **Undersized or unresumable shown token budget** | Models obey visible budgets, writing premature hand-offs when low | Class 3 (`measure` exhaustion/relaunch rates & p99 spend; `re-set` only if unenforced & below viable minimum); `add` clean resume path |
| **Harness reminders injected into `tool_result`** *(not untrusted-content delimiters or elapsed clocks)* | Inherits tool trust boundary and multiplies tokens when repeated per call | Move harness notices to system/developer message or post-tool text block without mutating prior turns |
| **Forced re-extraction call** (`tool_choice` + retry loop) | Extra full-context call; conflicts with thinking modes | Read native tool call or structured output (`response_format` / `output_config.format`); delete retry loop |
| **Fire-then-poll tools** or fake notification promises | Burns turns polling or stops early waiting for an unsent event | `rewrite` to real blocking wait or true event delivery |
| **Misleading or overbroad guard denials** | Fake approval claims stall the agent; overly broad bans block allowed routes | `rewrite` denial to state exactly what was blocked and why (never weaken the guard) |
| **Behavioral-only security guardrails** | Capable agents find paths around prose-only bans | `add`/`flag` structural boundary (sandbox, vault/proxy, code permission check) while keeping prose |

---

## Group H4 — Model-independent harness bugs

| Pattern | Mechanism | Fix |
| :--- | :--- | :--- |
| **Cache-breaking habits** (timestamps/UUIDs in `system`, unordered tool maps, short TTL, mid-session model swap) | Re-bills full prefix every turn | Move dynamic values out of stable prefix; sort tools deterministically; isolate secondary models in separate sub-agent contexts |
| **Silent truncation or disguised failures** (unmarked slices, catch-all returning success, silent empty searches/rate limits) | Model proceeds blind on missing data | Add explicit truncation markers + paging/file-save; return structured errors (`is_error: true`) |
| **Per-line formatting bloat** (ANSI codes, progress bars, repeated absolute paths) | Re-paid on every subsequent turn | Strip ANSI/progress noise; compact headers/paths |
| **Prompt-parsed tool calls** (regex/XML/JSON parsing prose) | Brittle; no schema enforcement | `rewrite` to native provider `tools` with strict schema |
| **Over-aggressive compaction trigger** (below provider default or tight fixed-prefix headroom) | Frequent lossy summaries / compaction loops | `re-set` to default if below default and unmeasured; shrink fixed prefix |
| **Unhandled empty stop replies** | Loop terminates with no answer | Fix injected reminders; keep empty replies out of history; record `"empty reply"` |
| **Prompt-vs-code drift** | Model plans around behavior the harness doesn't actually implement | `rewrite` text to match code or surface silent events |
| **Non-idempotent start/resume hooks** | Duplicates entries/branches/rows or clobbers edits on resume/compaction | `rewrite` to check before appending and key resources by session/task ID |

---

## Worth Adding (Missing Pieces — Medium-Confidence `add`, Behavioral Hunk)

1. **Broken-task / broken-environment report tool** *(unattended harnesses only: evals, batch jobs, background agents)*: lets the agent report missing files, bad credentials, or silent tool failures (without secret values) to a human-monitored sink, returning a fixed acknowledgment that nobody will reply mid-run.
2. **Date / elapsed-time clock** *(only when tasks depend on dates or have a named latency target on long/multi-agent runs)*: inject dates once via tool output or first user turn (never mutating `system`); show shared elapsed time (`elapsed 340s / 1200s`) without mutating earlier turns, and verify both latency and accuracy.
