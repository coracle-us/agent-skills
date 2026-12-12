# Checklist: Claude Fable 5.2 / Mythos 5.2 Prompt & Harness Audit

Source: Anthropic, "Prompting Claude Fable 5.2",
[prompting-claude-fable-5-2](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2).
Verified live: **2026-11-27**.

Every check paraphrases Anthropic's official guide and stores 12-character
SHA-256 fingerprints of the backing sentences. To print the live source
sentences or verify whether Anthropic updated the guide since 2026-11-27, run:

```bash
python3 scripts/source_check.py show references/fable-5-2-checklist.md \
  https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5-2.md
```

Premise (`d225489108c3`): instructions and harness interventions written for
earlier Claude models—or harnesses that drop preserved thinking or ask for
reasoning text—can raise cost, trigger preventable refusals/400 errors, or have
no effect on Claude Fable 5.2 and Claude Mythos 5.2. Surfaces to inspect
(`0b19ff226428`): system prompts, skills, agent files, memory files, notes,
and harness code.

Only **R1–R9** are findings. Respect each check's action verb (`remove`, `test`,
`rewrite`, or `fix harness`).

## R1. Standing instructions to delegate

- **Flag:** a line in a system prompt, skill, or agent file that urges spawning
  subagents as a standing default ("always delegate", "spawn a subagent for
  each X", "prefer subagents for Y").
- **Do not flag:** lines that *limit* delegation or explain its cost; a plain
  tool description with no standing urge to delegate; a dedicated orchestrator
  whose entire purpose is routing (report as "test", not "remove").
- **Action:** test whether Fable 5.2 spawns more subagents than needed; if so,
  remove unneeded delegation lines before rewriting tool descriptions.
- **Source:** `6e80c9307d7e` `1f846508e36f` `d763adb63845` `fa88a8617d1b`.

## R2. A token budget shown to the model in prompt text

- **Flag:** prompt text—often interpolated in harness code—telling the model
  how many tokens the task/attempt has (`max_tokens=...`) or how many remain.
- **Do not flag:** API request parameters like `max_tokens`, or Anthropic's
  beta API `task_budgets` feature. This check applies to prompt text only.
- **Action:** test without the prompt-text budget. In Anthropic's testing at
  `high` and `xhigh`, removing large prompt-text budgets lowered cost with
  equivalent performance.
- **Source:** `1ac84c6ccbc9` `9b10e64bbe31` `0d3eede85c8b` `b8056a78e5e0`
  `636aeaef214d`.

## R3. Harness code that edits earlier turns

- **Flag:** harness code that mutates `system`, `tools`, or an earlier message
  between requests in the same conversation (trimming/rewriting old tool
  results in place, injecting per-request timestamps into `system`, toggling
  tools mid-conversation, or rewording earlier reminders).
- **Do not flag:** appending new turns; the API's `context_editing`;
  `compaction` that drops all earlier turns after the summary; a `system`
  prompt constructed once per conversation.
- **Action:** fix harness to keep conversation history append-only apart from
  official compaction/context editing. Otherwise the Messages API rejects
  requests with a 400 prefix-check error and the Message Batches API silently
  drops invalidated thinking blocks, increasing output tokens.
- **Source:** `7a9fc1152e93` `587c649164c1` `964f08cfce70` `6b905e19874b`
  `db68c1258bb5` `690533b03c7b` `18ace7165185`.

## R4. The "treat that answer as done" lines

- **Flag:** chat system-prompt lines (carried over from the Claude Opus 5.5
  guide) telling the model to treat its earlier answers as finished and focus
  thinking only on the latest message. Match by meaning, not only exact words.
- **Do not flag:** task-completion criteria or workflow stopping conditions
  that aren't about ignoring the model's own earlier answers.
- **Action:** leave out wherever the model should re-examine or self-correct
  prior answers (especially iterative proofs, repair loops, and debates).
  Elsewhere, test whether Fable 5.2 still catches its own mistakes before
  keeping the lines.
- **Source:** `abba9500482e` `f00053cb70d4` `265ddc8f3674` `27e729eeb14b`
  `586716734d76` `22e04a3f4ef3`.

## R5. Instructions to think less

- **Flag:** prompt lines telling the model not to deliberate, to skip thinking,
  or to emit immediately without reasoning (e.g., on retry/truncation turns).
- **Do not flag:** instructions controlling the *length*, *tone*, or *format*
  of the visible assistant reply—the guide explicitly says prompting is the
  right place for reply length and tone.
- **Action:** remove the think-less instruction and lower the API `effort`
  level instead; prompt instructions do not stop Fable 5.2 from thinking at
  `medium` effort and above.
- **Source:** `8a054ef9fb32` `ca6aecbd55d5` `6b976e6d7641` `78d61608c414`
  `f94e65967cbd`.

## R6. Hard style limits on prose

- **Flag:** rigid, mechanical sentence-shape caps (e.g., "one instruction per
  sentence, in 20 words or fewer", exact words-per-sentence rules). Fable 5.2
  follows them literally, producing choppy prose.
- **Do not flag:** high-level style/audience guidance, JSON schemas, or coarse
  total-reply length caps (e.g., `<= 250 words` per debate round) that do not
  constrain sentence structure.
- **Action:** remove unneeded mechanical prose limits before adopting clearer
  report instructions.
- **Source:** `3b1d3bae5e9a` `fe8db667f575`.

## R7. Rules, notes, and memories that have built up

- **Flag:** in memory files, notes, worklogs, and instruction files: (a) stale
  cautions whose original reason no longer holds, and (b) bare absolute rules
  ("never", "always", "do not ever") with no stated scope, reason, or
  exception—Fable 5.2 treats "never" literally and stalls or over-asks.
- **Do not flag:** rules that clearly state scope, reason, and exception;
  explicit confirmation gates for risky or irreversible actions.
- **Action:** delete obsolete cautions; rewrite absolute rules with explicit
  scope, reason, and exception. If the reason cannot be verified from the
  project, ask the user rather than proposing deletion.
- **Source:** `922c3693c18d` `88db41099b1d` `e00e32080159` `e46dcb7e9af9`
  `8173714a6820` `ce74f9e98b1f` `cf62e25136f6`.

## R8. Preserved-thinking stripping & mid-turn effort churn (Multi-Turn Harnesses)

- **Flag:** multi-turn API harness loops (repair loops, multi-round agents,
  batched turn-by-turn runners) that:
  1. append assistant turns using **text-only** (`{"role": "assistant", "content": text}`)
     while stripping returned `thinking` / `redacted_thinking` blocks, or
     insert synthetic placeholder assistant strings on truncation; or
  2. change top-level `output_config.effort` mid-conversation without using
     per-message effort (`mid-conversation-output-config-2026-07-01`),
     invalidating cached prefixes.
- **Do not flag:** single-turn (one-shot) API calls; turns where thinking is
  explicitly disabled on older models (`4.x`/`5.5` no-CoT); fresh-context
  referee/judge calls that intentionally isolate prior reasoning.
- **Action:** fix harness (and test token delta) to preserve raw assistant
  content blocks (including signed `thinking`/`redacted_thinking` blocks) on
  multi-turn Fable 5.2 / Mythos 5.2 loops, and use per-message effort if
  adjusting effort mid-conversation. Dropping thinking blocks forces Fable 5.2
  to re-think from scratch, inflating output tokens and `max_tokens` cutoffs.
- **Source:** `7a9fc1152e93` `f25bfdb67430` `fe4c103dadec` `abab0aec4f6b`.

## R9. `reasoning_extraction` triggers & missing `stop_details.category` logging

- **Flag:**
  1. prompts, JSON schemas, skills, or tool descriptions asking Fable 5.2 to
     write out, dump, or reproduce its internal step-by-step reasoning/CoT in
     the visible response text (can trigger `stop_reason: "refusal"` under
     `stop_details.category: "reasoning_extraction"`); and
  2. API client / telemetry ledger code that detects `stop_reason == "refusal"`
     without capturing and persisting `stop_details.category` (`cyber`, `bio`,
     `frontier_llm`, `reasoning_extraction`, `general_harms`, `null`),
     obscuring whether refusals stem from prompt framing vs. safety classifiers.
- **Do not flag:** short technical justification/citation fields (e.g., citing
  exact code lines or a counterexample witness) that do not ask the model to
  reproduce its internal thinking process—unless live runs actually return
  `reasoning_extraction` refusals.
- **Action:** remove instructions asking the model to print internal reasoning
  in visible text (use `thinking.display: "summarized"` instead), and fix
  harness telemetry to persist `stop_details.category` verbatim on every
  refusal (essential for security/CVP ablations comparing Fable 5.2 vs.
  Mythos 5.2).
- **Source:** `253d8e136aa8` `0d8a6dc978e1` `36b2e7aebbe5` `50ab64c95046`
  `cea638517bb5`.

## Applying an accepted finding

Apply prompt, tool, and note changes in **new conversations only**
(`fee4e60bc586` `bd3ce92b75b8` `4aefc26abd9e`). Changing `system`, `tools`, or
earlier messages on a resumed Fable 5.2 conversation triggers a 400 prefix-check
error; mid-conversation adjustments must be appended in the newest turn
(`dd5fcf737b6e`). Include this note whenever a finding touches a live harness.
