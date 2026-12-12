---
name: be-ambitious
description: >-
  Turn a task or prompt into a deeper version of itself, not a bigger one.
  Grounds briefly in local project files first, then names (1) what a top
  practitioner would add, (2) the rawest primary source material, (3) exact
  methods and tools, and (4) an external pass/fail check other than the user
  or model—while respecting stated budget, timeline, and benchmark locks.
  Rewrites the prompt and stops for user approval. USE WHEN: /be-ambitious,
  "be ambitious", "make this prompt deeper", "what would an expert do here",
  "raise the bar on this task", "rewrite my prompt like a pro would ask it".
  NOT FOR: expanding scope, adding features, routine edits, Referee audits
  mid-flight, or autonomous swarm workers.
---

# Be Ambitious

Adapted from a prompt shared by Felix Rieseberg (Anthropic):

> I want a deeper version of this task, not a bigger one. Before rewriting it:
> (1) say what a top professional in this field would do here that I'm not
> asking for; (2) name the rawest material they would start from instead of
> what has already been digested for me; (3) name the specific methods and
> tools they would use; (4) say what, other than you or me, would show the
> result is right. Then rewrite my prompt to ask for exactly that.

**Pairing with `move-37`:** Use `/move-37` *first* when the framing or strategy
itself might be wrong (3 distinct architectures). Use `/be-ambitious` once the
task is settled and you want expert-grade depth, primary sources, and an
external verification gate. Do **not** invoke inside blind Referee audits or
autonomous swarm workers (this skill stops for user review).

## Input & Grounding

The task is whatever follows `/be-ambitious`. If nothing follows, use the
user's most recent request in this conversation. If there is none, ask for the
task in one line and stop.

If you are inside a project or repository, briefly inspect the relevant local
files (e.g., active plan, `sources/`, ledger/data paths, or installed toolchains)
before answering so Questions 2–4 name **real local paths, raw files, and
installed tools** rather than generic placeholders.

## Deeper, Not Bigger (Hard Scope & Budget Lock)

Keep the user's goal, scope, and resource ceiling intact. Depth means a higher
standard for the **same** outcome: rawer primary sources, sharper methodology,
and a decisive external check.
- **Do not expand deliverables, add features, or invent side quests.**
- **Respect stated compute/budget/time caps and benchmark hygiene** (e.g.,
  never turn a capped micro-pilot into an uncapped sweep, and never break
  held-out splits or unconfounded designs). If an expert move would make the
  job larger or costlier rather than more rigorous, drop it or bound it tightly.

## Steps

Name the field first (e.g., "formal verification & AI safety benchmarking",
"combinatorial number theory", "SRE incident response"), then answer the four
questions concretely—naming the actual source, method, or check, not a category:

1. **What a top professional would do that wasn't asked for.** The 2–3 moves
   that separate publishable/expert work from merely competent work (e.g.,
   checking base rates or confounders, auditing upstream benchmark specs before
   running, pinning exact statistical tests, reproducing before patching, or
   writing the strongest counter-argument).
2. **The rawest material.** Primary sources instead of digested summaries: the
   arXiv LaTeX source (`sources/`), not the PDF summary; the SQLite/Parquet
   ledger and Lean stdout, not the summary chart; the actual Lean interface
   files, not the README. Name the exact path or URL when known.
3. **Specific methods and tools.** Concrete techniques, statistical tests,
   exact-arithmetic verifiers, proof kernels, libraries, or commands—and why
   each fits this task.
4. **What, other than the user or the model, would show it is right.** An
   independent, external verification gate: a Lean 4 kernel check with clean
   `#print axioms`, a zero-code-reuse exact script, held-out frozen-cutoff
   generalization, a test suite, a ground-truth oracle, or a domain reviewer's
   specific criterion. State explicitly what counts as **pass** vs. **fail**.

If you don't know something in the field well enough to answer, say so plainly
rather than inventing a source or tool.

## Rewrite & Stop

Write the rewritten prompt inside a single fenced block the user can copy or
approve directly. It must ask for exactly what the four answers describe: start
from the raw material, apply the named methods within stated resource bounds,
and end with the external check and its pass/fail criterion. Keep it tight and
in the user's voice.

Stop after the rewrite. Offer in one line to run it now; do not start executing
until the user says so.

---
*Adapted from Daniel McAteer / Attention Heads (`DannyMac180/skills/be-ambitious`,
after Felix Rieseberg), extended with local repo grounding, hard budget/scope
locks, and pairing guidance alongside `move-37` and `structured-math-research`.*
