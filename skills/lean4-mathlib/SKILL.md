---
name: lean4-mathlib
description: >-
  Lean 4 and Mathlib theorem discovery, live search (leansearch.net + Loogle),
  tactic selection, coercion/cast hygiene, and error-directed formalization
  guide. Use when searching Mathlib for canonical structures or lemma
  signatures, selecting Lean 4 tactics (omega, linarith, ring, nlinarith,
  field_simp, gcongr, grind, aesop, decide), debugging Lean compiler errors,
  or structuring Lean 4 proofs.
---

# Lean 4 & Mathlib Discovery and Tactics

Mathlib organizes knowledge by **canonical types, namespaces, and grammatical
naming conventions**, not by informal textbook names. Read the exact elaborated
proof state literally, make one semantically justified transformation, and
compile against the project's pinned Lean/Mathlib toolchain immediately.

---

## 1. Three-Stage Mathlib Search Funnel

Never hallucinate or guess lemma names across Mathlib versions. Run this funnel:

1. **Stage 1 — Live Semantic & Type-Pattern Search (`lean_search_tool.py`):**
   Query `leansearch.net` (semantic natural-language search) with automatic
   fallback to `loogle.lean-lang.org` (name / type-pattern search) using this
   skill's bundled `./scripts/lean_search_tool.py` (resolved from the directory
   containing this `SKILL.md`):
   ```bash
   python3 <skill_dir>/scripts/lean_search_tool.py \
     --query="fiberwise sum of finite set" --num_results=5

   # Type-pattern search directly via Loogle:
   python3 <skill_dir>/scripts/lean_search_tool.py \
     --query="Real.sqrt, Irrational" --backend=loogle --num_results=5
   ```
   - Prefer operational/structural phrases (`"cardinality of Equiv.Perm"`,
     `"ConvexOn sum Jensen"`) over mathematician names.
   - Supports `--json_output` and optional `--subagent_quota N` (automatically
     keyed by `ANTIGRAVITY_CONVERSATION_ID` or `LEAP_AGENT_ID` to stop swarm
     workers from burning turns on endless searches).

2. **Stage 2 — Multi-Angle Query Reformulation (Never Surrender on 1 Query):**
   If a query misses, pivot across three dimensions:
   - **Structure:** Carrier type (`Equiv.Perm`, `Finpartition`, `Sym`,
     `Pointwise`, `Nat.digits`, `SimpleGraph`).
   - **Operation:** Algebraic/set action (`sum_comm`, `sum_fiberwise`,
     `card_image_of_injective`, `bUnion`).
   - **Property:** Naming suffix (`_iff`, `_eq`, `_le`, `_of_`, `_mono`,
     `_injective`, `_bij`).
   - Full canonical-structure lookup table & naming grammar:
     [`references/mathlib_search_guide.md`](./references/mathlib_search_guide.md).

3. **Stage 3 — Live In-Project Probing:**
   Always confirm exact signatures and instances in the project's pinned Lean
   environment before relying on them:
   - `#check @declaration_name` — inspect all explicit and implicit parameters.
   - `#synth Typeclass Carrier` — verify typeclass instance synthesis.
   - `exact?`, `apply?`, `simp?` — probe live Mathlib matches in a scratch
     `example`, then replace with the explicit lemma for proof stability.

---

## 2. High-Value Tactics by Goal Class

Confirm tactic availability against the project's `lean-toolchain` and imports:

| Goal Class | Primary Tactics | Key Requirement / Caveat |
| :--- | :--- | :--- |
| Linear `ℕ` / `ℤ` arithmetic | `omega` | Presburger arithmetic only; no nonlinear products |
| Linear `ℝ` / `ℚ` inequalities | `linarith` | Linear over ordered semiring/ring/field |
| Polynomial ring identities | `ring`, `ring_nf` | Identities only; prove sign facts separately |
| Nonlinear real inequalities | `nlinarith` | Supply explicit square/product facts (e.g., `sq_nonneg`) |
| Rational denominators | `field_simp` → `ring`/`linarith` | Prove nonzero denominator side goals first |
| Monotonicity & congruence | `gcongr`, `congr` | Propagates `≤`, `<`, `=` through monotone ops |
| Structured SMT-style local automation | `grind`, `grind?` | Lean 4.27+; expose key local facts first |
| Structural / inductive search | `aesop` | Best on small structured leaves, not unstructured goals |
| Closed finite / numeric goals | `decide`, `norm_num` | Respect project bans on `native_decide` |

---

## 3. Core Formalization Invariants

- **Canonical types > raw encodings:** Use `Finset`, `Fintype`, `Equiv.Perm`,
  `SimpleGraph`, `MeasureTheory`, bundled maps, etc., so Mathlib's lemma library
  applies instead of manual boilerplate.
- **Localize coercions & casts:** Do calculations in one ambient type (`Int` for
  ordinary subtraction, `Nat` for cardinality, `ENNReal` for nonnegative measure
  integrals) and bridge at the boundary once.
- **Comparator-safe statements:** Avoid `local instance` declarations in public
  statement files when proofs will be checked by Lean's `comparator` (prefer
  instance-free predicates such as `Nat.card (g.neighborSet v)` over local
  `Fintype` instances).
- **Zero-trust verification:** Never claim a proof compiles without running
  `lean` / `lake build` on the exact target file, confirming zero `sorry`,
  `admit`, `axiom`, `unsafe`, `implemented_by`, or `native_decide`, and
  checking `#print axioms`.

## 4. On-Demand Reference Guides

Read these only when stuck on a representation, coercion, induction, or
compiler-error pattern:
- [`references/mathlib_search_guide.md`](./references/mathlib_search_guide.md) —
  Canonical Mathlib types table, naming suffixes, and scratch probing snippets.
- [`references/mathlib_tactics_guide.md`](./references/mathlib_tactics_guide.md) —
  18-section Lean 4 formalization manual (coercions, equality kinds, induction
  traps, failure-loop escapes, error-directed debugging, domain advice).

---
*Adapted from Google DeepMind / LEAP-CLI (`billkunghappy/LEAP-CLI`,
`arXiv:2606.03303`, Apache License 2.0): unified `lemma_mathlib_search` and
`lemma_mathlib_tactics` with a zero-dependency stdlib port of
`lean_search_tool.py`.*
