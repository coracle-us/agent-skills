---
name: move-37
description: >-
  Step back from a proposed solution, proof route, or experimental design to
  the underlying goal, check for Direct-Move traps, lock immutable constraints
  (verbatim specs, proof oracles, budget/ToS guardrails), ban high-prior
  obvious answers, run a 5-axis orthogonal search with a 4-rule adversarial
  kill log, and surface a low-prior, high-leverage "Move 37" with a bounded
  first cheap test. Supports Interactive Mode (stops for user choice) and
  Autonomous Escape-Hatch Mode (for stuck research/swarm provers after 2+
  DEAD_ENDS.md failures). USE WHEN: /move-37, "give me a Move 37", "reframe
  this problem", "what am I missing", stuck proof routes, or major
  architecture/experiment pivots. NEVER USE: inside Referee/Audit roles,
  routine mechanical edits, settled formalization steps, or uncontrolled
  mid-benchmark prompt changes.
---

# Move 37 (v2 — Research & Formal-Engineering Edition)

Named after AlphaGo's 37th move against Lee Sedol: a move with a <1-in-10,000
human prior that reshaped the board and won the game. AlphaGo did not "think
creatively" in one pass—it knew the human policy prior, searched orthogonal
branches outside it, and used a value function to keep only moves that actually
won. This skill reproduces that mechanism before you commit code, proof effort,
or API compute.

## Hard Exclusions (When NEVER to Use)

- **Never in Referee, Verification, or Audit roles:** Referees must audit
  verbatim statements and exact logic. "Reframing" a source theorem or spec
  induces *semantic shift* and invalidates verification.
- **Not for routine execution:** Skip for mechanical edits, formatting,
  boilerplate, settled Lean formalizations, or inside controlled benchmark
  evaluation loops (where ad-hoc prompt changes confound scaling curves unless
  isolated as a named experimental arm).

## Operating Modes

- **Interactive Mode (default when invoked by the user via `/move-37`):**
  Complete the calibration check and Steps 1–5, then **stop**. Do not write
  code, submit batches, or modify proofs until the user chooses a move.
- **Autonomous Escape-Hatch Mode (background / swarm provers only):** Triggered
  when a prover hits **≥ 2 distinct failed branches** in `DEAD_ENDS.md` without
  progress. Run Steps 1–5 concisely (keeping the 5-axis kill log to 5 crisp
  one-liners), append the chosen move, banned priors, and broken assumption to
  `WORKLOG.md`, and execute **only the First Cheap Test** of the winning move.
  Commit to the new route only if that cheap test passes; otherwise record the
  obstruction in `DEAD_ENDS.md`.

## Input & Pre-Flight Grounding

Use whatever follows `/move-37` (or the most recent user request / stuck target
obstruction). If no problem is specified, ask in one line and stop.

Before proposing moves, inspect local ground truth briefly so every option is
anchored in reality:
- **Math / conjecture work:** Read `sources/` (verbatim statement & conventions)
  and `DEAD_ENDS.md` (every failed branch belongs in the Banned set).
- **Research / systems engineering:** Read the active research plan, latest
  review/audit notes, and compute/budget constraints.

## Calibration Check: Is This a Direct-Move Trap?

Before searching for novelty, check whether the request is a **Direct-Move
trap**: a small deterministic bug fix, standard security/compliance flag, fixed
external protocol contract (e.g., RFC escaping, Lean axiom hygiene, API schema
compliance), or straightforward local lemma fix where the conventional approach
is already tiny, deterministic, and near-optimal.

If it **is** a Direct-Move trap:
- State the real problem and why the conventional fix dominates.
- Name one brief upstream check (lint rule, regression test, static guard, or
  oracle check) so the class of bug does not recur.
- Explicitly decline to manufacture a contrived Move 37, recommend the Direct
  Move, and stop for confirmation (in Autonomous Mode, simply execute the Direct
  Move).

## Steps (for Non-Trap Problems)

### 1. Separate the Real Goal from the Proposed Path

In 2–3 sentences, state the **underlying scientific or engineering outcome**
(and measurable bottleneck) without mentioning the proposed mechanism.

### 2. Pin Immutable Constraints (Cannot Be Reframed)

Explicitly list what **cannot** be relaxed, weakened, or deleted—preventing
*semantic shift* and reward hacking:
- *Math / formal proofs:* Exact statement and conventions in `sources/`, zero
  `sorry`/custom axioms, kernel verification requirements.
- *Empirical / safety research:* Mechanical ground-truth oracles, unconfounded
  splits, budget caps, and ToS/compliance boundaries.
- *Systems engineering:* Non-negotiable API/data/security invariants.

### 3. Surface Hidden Assumptions & Ban the High-Prior Set

- **Hidden assumptions (2–3):** Name the unspoken defaults baked into the
  framing or repeated across `DEAD_ENDS.md` (timing, polarity, representation,
  ownership, trust boundary, or who/what does the computation).
- **Banned from Move 37 (the high-prior set):** Explicitly list the 3–4 obvious
  textbook / senior-engineer / Hacker-News-top-comment answers—plus every route
  already killed in `DEAD_ENDS.md` (not just the user's initial idea). Move 37
  is **forbidden** from being any of these or a thin reskin of them.

### 4. Orthogonal 5-Axis Search & Adversarial Kill Log

Generate **one concrete candidate per axis** across all five structural axes,
then apply the 4 kill rules ruthlessly. Keep each entry to 1–2 lines
(`Axis -> Candidate -> Verdict`):

1. **Binding time & phase shift** — Move work to a different lifecycle stage
   (compile-time, ingest-time, pre-computation, post-hoc mechanical audit, or
   offline certificate generation instead of runtime/online—or vice versa).
2. **Representation, substrate, & compute swap** — Change the encoding, data
   structure, or execution engine so the hard problem collapses (e.g.,
   generating functions, invariants, dual graphs, decidable finite certificates,
   interface-level vs. repo-level specs, or swapping long LLM reasoning for
   exact C++/SAT/SMT/ILP/Lean search).
3. **Agency, control-flow, & polarity inversion** — Flip *who* initiates,
   *which direction* authority/verification flows, or **polarity** (prove ↔
   disprove / targeted counterexample search, pull vs. push, optimistic-with-
   receipt vs. pessimistic-gate, independent re-formalization vs. direct review).
4. **Malleable boundary & upstream dissolution** — Change an *unconstrained*
   upstream framing, target selection, decomposition (`reduce`), experimental
   confounder, or product rule so the expensive bottleneck stops existing
   (strictly preserving every Step 2 Immutable Constraint).
5. **Asymmetric mechanism / cross-domain transplant** — Borrow a battle-tested
   mechanism from another field (compilers, double-entry ledgers, algebraic/
   modular lifts, differential shadow replay, capability tokens, property/formal
   proofs, epidemiology, aviation checklists).

**Kill rules (apply ruthlessly):**
- **Constraint / Oracle kill:** Kill anything that weakens a `sources/`
  statement, relaxes a mechanical oracle, confounds a benchmark split, or
  violates budget/ToS locks.
- **Cliché kill:** Kill anything in the Banned set, any generic *"put an LLM /
  AI agent in the loop"*, or any buzzword rewrite unless it uniquely collapses
  complexity.
- **Leverage kill:** Kill anything that does not beat the Direct Move by a step
  change (deletes a subsystem/failure class, breaks a mathematical barrier, or
  shifts cost/effort/latency by ~10×).
- **Grounding kill:** Kill anything vague, sci-fi, untestable within the cheap
  test ceiling, or dressed in borrowed jargon/pseudo-math that doesn't fit.

Promote the single sharpest survivor to **Move 37**.

### 5. Present the Three Moves

1. **The Direct Move (Baseline)** — Cleanest, strongest version of the
   conventional approach so novelty must earn its keep.
2. **The Upstream / Elimination Move** — Dissolve the bottleneck upstream
   without relaxing any Step 2 Immutable Constraint.
3. **Move 37 (The Low-Prior, High-Leverage Move)** — The winning survivor from
   Step 4. Must be surprising to an experienced practitioner yet immediately
   defensible once explained.

For each move, include:
- **Core move:** Concrete mechanism (name actual files, lemmas, algorithms,
  protocols, or data shapes—never hand-waving).
- **Assumption it breaks:** *(Moves 2 & 3)* Which specific default from Step 3
  it rejects.
- **Constraints preserved:** Confirm zero weakening of Step 2 invariants.
- **Why it beats the baseline:** Exact structural leverage unlocked.
- **Sharpest failure mode:** Most realistic way it breaks or backfires.
- **First cheap test:** One bounded, falsifiable check before committing
  (prefer `< 60s` exact-arithmetic probe for math/conjectures, `< $20` / `N ≤ 5`
  micro-pilot for API experiments, and never more than `<= 1 day` for systems).

### 6. Recommend and Gate

Give a crisp 2–3 sentence recommendation on which move (or hybrid) wins and
why. If the Direct Move or Upstream Move genuinely wins, say so plainly.

- **Interactive Mode:** Stop here and ask which move the user wants to pursue;
  do not write code or start executing until they choose.
- **Autonomous Escape-Hatch Mode:** Append the compact kill log and chosen move
  to `WORKLOG.md` and execute *only* the chosen move's **First Cheap Test**
  before committing to full implementation or formalization.

---
*Adapted from Daniel McAteer / Attention Heads (`DannyMac180/skills/move-37`
v2, commit `8663f84b`), merging Direct-Move trap calibration, explicit
high-prior banning, 5-axis orthogonal search, and adversarial kill logging with
immutable-constraint locking, research/formal-methods lenses, and non-blocking
swarm escape-hatch support to complement `structured-math-research`.*
