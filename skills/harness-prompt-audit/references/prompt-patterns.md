# Prompt Audit — Anti-Pattern Catalog (`Group 1–4`)

Reference for Step 3 of [`SKILL.md`](../SKILL.md). Check every candidate match
against [`keep-lists.md`](./keep-lists.md) before recording a finding. Run
**Signals** case-insensitively except all-caps signals (`MUST|NEVER|ALWAYS|CRITICAL|IMPORTANT`, `STEP [0-9]`, `OCR`).

---

## Group 1 — Dated Prompt Text

### 1a. Pressure Language (Boosters & Hedges)
Frontier models follow system instructions closely; shouting causes
over-triggering and extra tool calls, while hedges (`"try to"`, `"if possible"`)
on real requirements are read as optional.
* `CRITICAL: You MUST use this tool...` → `Use this tool when...`
* Repeated `IMPORTANT: NEVER do X` → state the 1–2 real constraints plainly with their reason.
* `Be thorough. Do not be lazy.` → delete generic boosters (keep concrete steps-to-try lines per Keep List #11).
* `Try to include X if possible` (required) → `Include X.`
* `Be extra cautious` / `A demanding editor will read this` → name the real risk/action or real audience.
* *Note in report (not diff):* if reasoning looks shallow after dropping boosters, raise `effort` on evals instead of re-adding shouting.

### 1b. Scaffolds Replaced by API / Model Features
* `"Think step by step"`, `<scratchpad>`/`<brainstorm>` tags → native thinking + `effort`.
* `"Use the think tool to plan"` / `"plan before acting"` → delete (frontier models plan natively).
* Prose steering thinking depth (`"think harder"`, `"think less"`, `"do not think"`) → provider `effort` parameter.
* `"Show your thinking"` / required internal-reasoning JSON fields → read API thinking blocks or ask for concise answer justification (avoids `reasoning_extraction` refusals).
* Trailing assistant prefills & JSON regex/retry stacks → native structured outputs (`response_format` / `output_config.format`); remove dead parsers together.
* `"Summarize progress every N tool calls"` / hard word-per-sentence caps → qualitative audience/conciseness guidance.
* Inline arithmetic rubrics/lookup tables computed by the model → code/tools for math, model for judgment.
* Deprecated sampling/reasoning fields (`budget_tokens`, stale beta headers) & forced `tool_choice` JSON hacks → check current provider docs; use `tool_choice: auto` or native structured outputs.

### 1c. Over-Specification (Goal > Method)
* Prescriptive `STEP 1... STEP N` scripts on open-ended judgment work → outcomes, constraints, and completion criteria (keep exact order only for fragile ops).
* Long `Do not / Never / Avoid` clusters → keep demonstrated failures; restate the rest positively.
* Single stale gold few-shot output → 2–3 varied illustrative examples or delete if model already owns the judgment.
* Padding (`"be accurate, thorough, clear"`), scattered repetition, grader vocabulary (`"you will be graded on..."`), and soft strategy coaching beside hard rules → say real requirements once, cleanly.

### 1d. Fossils (Text That Outlived Its Model)
* Model-version workarounds, date-conditional rules, migration-relative phrasing (`"X now works differently"`, `"no longer"`).
* Tool-use discouragement (`"minimize tool calls"`, `"only use tools when strictly necessary"`).
* Standing delegation mandates (`"always delegate to a sub-agent"`, `"fan out by default"`) → rewrite into criteria for when delegation pays vs. direct work (never a flat ban).
* Generic verification rituals (`"double-check your work"`, repeating a lookup whose tool result already confirmed success) → remove; keep specific checks catching hidden tool failures and written completion-criteria checks.
* Settled-answer lines (`"treat earlier answers as done"`) → flag/remove where self-correction matters.
* Visual pre-pass scripts (`OCR`, mandatory crop/zoom rituals) → remove prose pre-pass, keep image tools available.
* Update suppressors (`"don't narrate"`, `"hold all findings"`), anti-formatting bans (`"never use bullets"`), periodic `"reminder:"` re-insertions, and unbacked prompt time/token limits (`"you have 10 minutes"` with no code backing).
* Unenforced instructions silently violated in logs → enforce in code/lints or delete.

### 1e–1g. Prohibition Clusters, Output Choreography & Code-Ownership Framing
* **1e Prohibition clusters:** Keep policy/risk constraints with their reason; drop unsourced style tic-lists (keep specific named UI/visual anti-patterns over vague `"avoid generic AI look"`).
* **1f Output choreography:** Remove fixed update cadences + numeric length clamps + cut-the-detail rules *together* as one hunk and replace with audience framing.
* **1g Code-ownership framing:** Flag contradictions between `"treat this as your code"` and `"minimal diffs / no drive-by refactors"`; remove ownership framing where minimal diffs are wanted.

---

## Group 2 — Brittle Skill & Instruction Files

Applies to `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `SKILL.md`,
rules, and sub-agent specs:
* **Verbose basics** the model already knows → apply deletion rule; move branch-specific tables into `references/`.
* **Wrong degrees of freedom** → prose heuristics for open work; exact commands only for fragile ops.
* **Recency trap** (one-off incident turned permanent rule) → keep only rules helping most sessions.
* **Blanket approval gates** (`"ask before any change affecting others"`) → narrow to concrete destructive, irreversible, outward-facing, or shared-resource actions (backed by code permissions where hard).
* **Volatile specifics** (hardcoded absolute paths, broken relative paths, stale CLI flags/versions, claims contradicting repo code) → verify relative paths & manifests statically; High-confidence `rewrite`/`remove` when contradicted.
* **Cross-file or intra-file contradictions** → quote both; fix the stale/code-contradicted one or `flag` if safety/approval/policy is affected.
* **Time-sensitive conditionals, history narratives, and trigger-phrase walls** → state current rules plainly; use crisp intent categories in skill frontmatter descriptions.

---

## Group 3 — Tool Descriptions

Precision and contract accuracy beat brevity (most tools are *under*-described):
* **Under-described** (<3 sentences, missing parameter semantics, caveats, limits, or what the tool does *not* return) → `add` contract detail.
* **Over-steered** (`CRITICAL: You MUST use this tool`) → dial back to plain trigger criteria.
* **Misplaced tutorials/examples/protocols** inside tool schemas → `move` to skills/references.
* **Scolding cross-references** (`ALWAYS use X, NEVER Y`) or **behavior-smuggling** → state X's role inside X's own description only.
* **Tool names duplicated as prose lists in the system prompt** → `remove` so toggling tools never leaves dangling references.
* **Overlapping tools / bloated always-loaded catalogs** → merge, sharpen boundaries, or defer rarely used schemas.

---

## Group 4 — Request Config & Architecture (Mark `not applicable` if no request/agent code)

* **API fossils:** deprecated/rejected params, headers, or model IDs.
* **Misconfigured thinking / `max_tokens`:** deprecated thinking budgets or `max_tokens` too tight when internal reasoning counts toward output.
* **History-editing / cache-hostile ordering:** mutating `system`/`tools`/prior turns, or dynamic timestamps above static prefix.
* **Rendered context countdowns:** remaining-context bars during compaction, or unmeasured prompt token countdowns.
* **LLM executor for deterministic steps:** pure routing/tallying/normalizing/formatting → plain code.
* **Redundant specialist sub-agents:** duplicate prompts/tools differing by one filter → merge into one parameterized agent (keep splits for context isolation, parallelism, permissions, or blind grading).
* **Missing token accounting:** note adding billing-class usage logging as prerequisite for measurement.
