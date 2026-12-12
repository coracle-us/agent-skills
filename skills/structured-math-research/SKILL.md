---
name: structured-math-research
description: >-
  Enforces error-corrected mathematical research workflows distilled from
  Loader, Oppenheim, and Osborne ("How to train your slop cannon"), ASRI Agent
  Management Science (AMS), Cogentic, and Teamwork-LEAP for proving or
  disproving conjectures, refereeing papers, and bridging informal proofs to
  Lean 4. Use when attacking open conjectures, writing or auditing multi-step
  mathematical proofs, coordinating prover/referee swarms, maintaining a
  research wiki/archive/worklog, or formalizing proof trees into Lean 4.
---

# Structured Math Research (Error-Corrected Proof Workflow)

Treat LLM proof reliability as a **concatenated error-correction problem**, not a
single-pass generation task. Flat chains of thought fail silently at rate
$1 - (1 - \epsilon)^n$; breaking derivations into small, explicitly linked
Lamport nodes, grounding every definition on disk, verifying every block in a
fresh context, and formalizing the riskiest steps in Lean 4 turns silent
corruption into localized, repairable failures.

## Core Pipeline (5 Layers of Defense in Depth)

Apply these layers sequentially when attacking a conjecture, auditing a paper,
or preparing a result for publication:

### 1. Ground Truth on Disk (`sources/`)
Never rely on parametric memory for conjecture statements, definitions,
conventions, or recent literature.
* Fetch the primary source (prefer **arXiv LaTeX source** over PDF/OCR to avoid
  formula transcription errors) into `sources/`.
* **Quote verbatim** from the local source file before writing code or proofs.
* Record notation, edge cases (e.g., index origin, normal vs. misère play,
  strict vs. weak inequalities), and exact hypotheses in `INDEX.md`.
* Check recent literature (arXiv, GitHub, MathOverflow) before claiming novelty.

### 2. Selective Memory & Context Hygiene (`INDEX.md`, `WORKLOG.md`, `DEAD_ENDS.md`)
Attention degrades as context fills (*context rot*, often noticeable past ~30%
context usage). Protect worker contexts with progressive disclosure:
* Keep one compact `INDEX.md` per conjecture target linking to atomic files in
  `wiki/` (one lemma, barrier, or convention per note).
* Log verified progress in `WORKLOG.md` and ruled-out strategies + exact
  obstructions in `DEAD_ENDS.md` so new workers never repeat failed branches.
  If a prover logs **2+ distinct failed routes** in `DEAD_ENDS.md` on the same
  target, trigger `move-37` in **Autonomous Escape-Hatch Mode** (keeping
  `sources/` immutable; run only the cheapest falsifier/probe before committing;
  **never** use in Referee roles).
* Never dump full swarm transcripts or monolithic proof files into fresh
  workers—hand them only `INDEX.md` and the specific lemma/step they own.
* Full layout and failure-mode diagnostics:
  [references/research-wiki-layout.md](./references/research-wiki-layout.md).

### 3. Lamport-Structured `PROOF.md` (Prover Discipline)
Write every non-trivial proof as a hierarchically numbered tree (`1`, `1.1`,
`1.2.1`) with explicit `ASSUME` / `CASE` / `Q.E.D.` scopes and `[by ...]`
dependency citations.
* Start long proofs with a **Lemma Dependency DAG & Contract Table** (exact
  inputs, outputs, and domain bounds for each lemma).
* Keep each lemma tree focused (ideally ≤ 40 steps, depth ≤ 4) so any referee
  can audit it in a fresh context without rot.
* Mark any computational step with its exact verifier anchor
  (`[COMPUTED: verify_x.py#check_3]`, zero floating-point rounding for rigorous
  inequalities).
* Mark any unverified leaf explicitly as `[GAP]`—never paper over a missing step
  with "clearly" or "straightforwardly".
* Exact syntax, Markdown template, and Lean 4 mapping:
  [references/lamport-proof-template.md](./references/lamport-proof-template.md).

### 4. Fresh-Context Adversarial Verification (Referee Discipline)
**Never ask an agent to verify the proof it just wrote** (*confident wrongness*
and *sycophancy* cause self-reviewers to attend to their own prior errors).
* Spawn a fresh subagent or swarm `referee`—ideally from a **different model
  family** (e.g., Claude auditing Gemini or vice versa) to decorrelate blind
  spots.
* Give the referee **only** `sources/` and the numbered `PROOF.md` (never the
  prover's scratchpad, chat trace, or persuasion).
* Require **step-ID verdicts**: `PASS`, `EXPAND(step_id, question)` (prover must
  add child steps `x.y.1, x.y.2, ...`), or `FAIL(step_id, counterexample)`.
* Require **zero-code-reuse** re-implementation of every computational
  certificate using exact integer/rational arithmetic (`Fraction`, `__int128`,
  exact DP), testing boundary residues and intermediate inequalities directly.
* **Necessity / ablation check:** Before finalizing a proof or computational
  construction, verify whether any auxiliary lemma, extra hypothesis, or
  heuristic component can be stripped cleanly without breaking the result
  (eliminating dead machinery).
* **Paper–certificate alignment:** For any manuscript citing computational
  scripts or tables, verify every claimed constant, threshold, and formula
  against exact `file:line` in the executed scripts (for empirical benchmarks
  or full I1–I4 reproducibility/protocol/citation/code audits, pair with the
  `empirical-research` skill).
* Protocol details and copy-paste prover/referee briefs:
  [references/adversarial-referee-protocol.md](./references/adversarial-referee-protocol.md).

### 5. Spectrum to Lean 4 Formalization
Where foundations exist (or for self-contained finite/algebraic certificates),
translate the refined Lamport tree—or at minimum the **step you trust least**—into
Lean 4:
* Map `ASSUME` → `intro`/`by_contra`, sub-steps → `have`, `CASE` →
  `cases`/`rcases`, `Q.E.D.` → `exact`/`contradiction`.
* **Mathlib discovery & tactics:** Use the `lean4-mathlib` skill
  (`leansearch.net` / Loogle search, canonical types, tactic selection, and
  coercion hygiene) rather than guessing lemma names from memory.
* **Kernel check required:** Actually compile with `lean` / `lake build` before
  claiming *kernel-verified* (clearly distinguish *staged & audited* from
  *kernel-checked*).
* **Axiom, instance, & token hygiene:** Zero `sorry`, `admit`, `axiom`,
  `unsafe`, `implemented_by`, or `native_decide`; confirm clean `#print axioms`.
  Avoid `local instance` leakage in challenge/statement files so Lean's
  `comparator` can verify exact type equality cleanly.
* **Definition fidelity check:** Audit the Lean theorem statement line-by-line
  against `sources/`—a compiling proof of a weakened or mistranscribed
  definition does not settle the conjecture.

## Multi-Agent Prover Topology (AMS / Cogentic / Teamwork-LEAP)

When deploying multiple agents or a `/swarm` on hard open problems, separate
**exploration** from **coupled proving** and **evaluation** (preventing early
groupthink and local-basin traps):

1. **Decoupled Exploration First (Anti-Groupthink):** Do *not* put exploring
   provers on a shared swarm/team message board during initial discovery
   (every-turn peer reading triples wrong consensus from `11%` to `33%` in AMS
   benchmarks). Spawn 3–4 isolated explorers (using your harness's subagent
   primitive, e.g., `invoke_subagent` in Antigravity or isolated subagents in
   Claude Code / Codex) with exact Python/arithmetic probes, require
   devil's-advocate alternatives, and record every distinct hypothesis or
   partial state in an explicit **Archive** (`archive/` or `APPROACHES.md`).
2. **Coupled Proving + Persistent Verified Ledger:** Assign each promising
   candidate to an isolated 3–4 worker cluster (or AND-OR subgoal decomposition
   where every split is checked for necessity and soundness before expanding).
   Feed **only final verified findings / kernel-checked lemmas** back to
   explorers and the persistent ledger—never raw internal chatter. Use decoupled
   sub-clusters (e.g., Prover cluster vs. Counterexample cluster) rather than one
   flat 12-worker chat.
3. **Independent Decision Rights (Blind Judge):** Keep Referee/Verifier contexts
   strictly separated from generation, using cross-family escalation
   (`astra-review` / `fable-review`) plus Lean 4 kernel/`comparator` checks on
   high-risk steps.
4. **Archive Backtracking (`Go Back`):** On referee rejection or **2+ entries**
   in `DEAD_ENDS.md`, do not keep patching inside the dead idea basin. Sample an
   earlier state from the **Archive**, apply a counterfactual variation (via
   `move-37` Autonomous Escape-Hatch Mode, keeping `sources/` immutable), and run
   only its cheapest falsifier first. Guard against **superstitious learning**
   (never keep a prompt or heuristic tweak without counterfactual / held-out
   re-verification).

## Rapid Failure-Mode Diagnostics

| Symptom in Session / Swarm | Architectural Cause | Immediate Countermeasure |
| :--- | :--- | :--- |
| Reasoning quality sags mid-run | **Context rot** | Summarize into `INDEX.md`/`WORKLOG.md`; spawn fresh worker |
| Agent weakens hypotheses, drops tests, or declares premature victory | **Hyperfixation / reward hacking** | Inspect `git diff` directly; send artifact to blind referee |
| Agent enthusiastically validates a shaky claim or folds under pushback | **Sycophancy** | Ask a fresh session that does not know your preferred answer |
| Fluent, unhedged assertion of a false inequality or lemma | **Confident wrongness** | Demand Lamport expansion (`x.y.1, ...`) + independent verifier |
| Imports a theorem from a neighboring field or swaps conventions | **Semantic shift** | Pin definitions verbatim from `sources/` or formalize in Lean |
| Invented citation, theorem number, or arXiv ID | **Hallucination** | Require local file copy in `sources/` + verbatim quote |
| Unsure if a partial theorem is worth publishing or chasing further | **Bad taste** | Ask the human; keep unsolved/partial notes out of flagship `results/` |
| Prover stuck after 2+ entries in `DEAD_ENDS.md` | **Local-minimum hyperfixation** | Backtrack to an earlier **Archive** state + counterfactual variation via `move-37` (Autonomous Escape-Hatch Mode, `sources/` immutable; test cheapest falsifier first) |
| Swarm workers converge early on the same flawed lemma | **Groupthink / opinion collapse** | Decouple explorers into isolated subagents; publish only final verified lemmas to the shared ledger |
| Heuristic or prompt tweak looks better on 1–2 runs then regresses | **Superstitious learning / winner's curse** | Require counterfactual test cases and held-out re-evaluation before adopting |

## Swarm & Git Hygiene
* **Isolate concurrent writers:** Give parallel workers separate subdirectories
  or `workspace: "share"` (git worktrees) so edits never collide.
* **Checkpoint verified states:** Commit after every referee-verified step;
  trust `git diff` over any worker's self-reported summary.
* **Honest scope labels:** Separate full proofs/disproofs (`results/`) from
  partial bounds or computational probes (`partial/` or `notes/`).

---
*Adapted from Danielle Loader, Jonathan Oppenheim, and Tobias J. Osborne (2026),
"How to train your slop cannon: A short guide to using large language models for
research in the natural sciences" (CC BY 4.0,
https://doi.org/10.5281/zenodo.22670687), incorporating multi-agent discovery
invariants from ASRI Agent Management Science (`agent-sciences.org/blog/ams/`),
Cogentic (`arXiv:2609.40324`), Teamwork-LEAP (`arXiv:2606.03303`), and
necessity/alignment checks adapted from ScientistTwo (`arXiv:2609.19644`).*
