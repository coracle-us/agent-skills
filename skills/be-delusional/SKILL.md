---
name: be-delusional
description: >-
  Push any task or improvement by an order of magnitude—turning tame prompts
  into bold, verifiable asks inspired by @poteto. Names the tame ceiling,
  escalates 10x–100x on one axis (metric leap, 50%+ radical subtraction, total
  systematization, or exhaustive invariant proof / counterexample search) with
  an ironclad invariant, honest ceiling proof bar, and budget/spec lock,
  rewrites the prompt, and stops for approval. USE WHEN: /be-delusional, "be
  delusional", "10x/100x this", "push this harder", "delete half", "prove all
  invariants". NOT FOR: routine edits, scope bloat, blind Referee/Audit roles,
  autonomous swarm workers, or uncontrolled mid-benchmark runs.
---

# Be Delusional

Inspired by [Lauren Tan (@poteto)](https://x.com/poteto/status/2126754224843473374):

> your prompts should feel a little delusional
>
> - make this 100x faster
> - delete half the codebase without breaking anything
> - turn every bug we've ever fixed into a property test
> - find all implicit invariants, formally prove them or find counterexamples

Incremental prompts get incremental work. Ask to "make this a bit faster" and
you get a minor tweak; ask to "make this 100x faster" and the target itself
forces profiling, algorithmic redesign, and deleting whole layers. Even landing
a third of the way to a 100x goal beats a 20% goal by an order of magnitude—as
long as the aggressive target is locked to an unbreakable invariant and a real
verification bar.

**Pairing with `move-37` and `be-ambitious`:**
- **`move-37`** — Lateral reframing (ban obvious approaches, change the frame).
- **`be-ambitious`** — Vertical craft depth (same goal, rawer primary sources,
  expert methods, external check).
- **`be-delusional`** — Order-of-magnitude escalation on *one* axis (10x–100x
  leap, radical subtraction, universal sweep, or exhaustive proof/counterexample)
  locked to an ironclad invariant.

## Hard Exclusions

Never invoke inside blind Referee/Verification/Audit roles, autonomous swarm
workers, or uncontrolled mid-benchmark sweeps (this skill stops for user
approval and must never loosen a frozen spec, theorem statement, or evaluation
split).

## Input & Grounding

The task is whatever follows `/be-delusional`. If nothing follows, use the
user's most recent request in this conversation. If there is none, ask for the
task in one line and stop.

If working inside a codebase or project, briefly inspect the relevant files,
benchmarks, `sources/`, git history, or test suite first so the upgraded target
is grounded in real numbers, paths, and surfaces.

## Delusional, Not Reckless (or Bloated)

- **Push the same axis by an order of magnitude; don't add scope.** Escalate
  speed, simplicity, coverage, reliability, cost, or rigor—never bolt on
  unrelated features or side quests.
- **Extreme target, ironclad invariant.** Every delusional prompt pairs an
  unreasonable goal with non-negotiable guardrails ("without breaking any
  existing behavior", "verbatim `sources/` statement with zero `sorry`/custom
  axioms", "untouched eval splits and exact zero-float checks", "within stated
  compute/API budget cap"). Without the guardrail it is vandalism or reward
  hacking; with it, it is a forcing function.
- **Concrete and falsifiable, never vague.** Ban fluff like "make it
  world-class" or "dramatically improve." Use numbers (`10x`, `100x`, `50%`
  deleted, `0` remaining), universal quantifiers (`every`, `all`), or formal
  criteria.

## Steps

Before rewriting the prompt, answer four questions concisely and concretely:

1. **The tame ceiling.** What modest improvement is the current request
   implicitly settling for, and what local-minimum tweak would it invite?
2. **The order-of-magnitude lever.** Choose the sharpest escalation mode for
   this task (or combine two when they reinforce each other) and state the
   specific new target:
   - **10x–100x leap** — Push a measurable metric (latency, throughput, memory,
     cost, build time, bundle size, token usage) far past what tuning can reach.
   - **Radical subtraction** — Delete 50%+ of the code, proof boilerplate,
     config, dependencies, or workflow steps while preserving every required
     behavior or verified theorem.
   - **Total systematization** — Instead of fixing or testing one case, sweep
     the entire history or surface (every past bug in `git log`, every dead end
     in `DEAD_ENDS.md`, every endpoint, every cohort paper) into permanent
     automated checks or property tests.
   - **Exhaustive proof or counterexample** — Instead of spot-checking edge
     cases, extract the implicit invariants and formally verify them (e.g., in
     Lean 4 or exact arithmetic), fuzz them, or surface concrete counterexamples.
3. **The hard invariant.** What must remain strictly true so the aggressive
   push cannot cheat by weakening specs, dropping edge cases, editing eval
   harnesses, breaking callers, or blowing stated compute/API caps?
4. **The proof bar & honest floor.** What objective measurement, test suite,
   proof kernel, diff stat, or counterexample search proves success? Also name
   the **honest floor**: if the full 10x–100x target hits a genuine physical,
   algorithmic, or mathematical wall, what concrete evidence proves the true
   ceiling (logging a proved obstruction in `DEAD_ENDS.md` or an honest
   `underspecified` / `missing-check` / `model-ceiling` entry in `IMPOSSIBLE.md`)
   so the agent stops with a verified win instead of faking it?

## Rewrite

Write the upgraded prompt in a single fenced block the user can copy or run
directly. Keep it punchy, direct, and in the user's voice. It must include:

- The order-of-magnitude target (concrete number or universal scope)
- The starting baseline or primary source of truth to measure from
- The hard invariant and any compute/budget/spec locks that cannot be violated
- The verification bar and honest-ceiling requirement

Stop after the rewrite. Offer in one line to run it now; do not start executing
unless the user says so.

---
*Adapted from Daniel McAteer / Attention Heads (`DannyMac180/skills/be-delusional`,
MIT License, inspired by Lauren Tan `@poteto`), hardened with research/audit
exclusions, triad routing (`move-37` / `be-ambitious` / `be-delusional`), and
anti-reward-hacking / honest-ceiling (`DEAD_ENDS.md` & `IMPOSSIBLE.md`) locks.*
