# Adversarial Prover–Referee Verification Protocol

Never ask the session that generated a proof to verify it. Attention to its own
prior text reinforces *confident wrongness*, and RLHF post-training induces
*sycophancy*. Reliability comes from **context-isolated adversarial
verification** coupled with **recursive step expansion**.

## 1. Strict Information Isolation

| Give to the Referee | NEVER Give to the Referee |
| :--- | :--- |
| Local `sources/` (verbatim conjecture & definitions) | Prover's conversation trace or scratchpad |
| Numbered `PROOF.md` (Lamport tree + Lemma DAG) | Prover's confidence claims or persuasive summary |
| Public claim interface (what exact statement is claimed) | Prover's helper scripts before independent re-implementation |
| Explicit request: *"Assume the proof is wrong until proven otherwise"* | Hints about which answer the user hopes is true |

* **Cross-model decorrelation:** Whenever available (e.g., via `/swarm`
  `model:` parameter), run the **Referee** on a different model family than the
  **Prover** (e.g., Claude auditing Gemini or Gemini auditing Claude). Blind
  spots shared across fresh sessions of one model are often caught immediately
  by another.

## 2. Recursive Verification Loop

1. **Prover** produces `PROOF.md` (Lamport format, zero `[GAP]` tags) plus any
   exact-arithmetic verification scripts and optional `.lean` certificates.
2. **Referee** audits bottom-up and top-down without seeing prover reasoning:
   * **Statement check:** Does the proved theorem match `sources/` verbatim,
     with no silent extra hypotheses or convention shifts?
   * **DAG check:** Is the lemma dependency graph acyclic, with matching
     domains/hypotheses at every handoff?
   * **Step check:** Emit a verdict for every challenged node:
     * `PASS(step_id)` — logically follows from cited dependencies.
     * `EXPAND(step_id, question)` — jump is too big or unclear; prover must
       elaborate into child steps (`x.y.1`, `x.y.2`, ...).
     * `FAIL(step_id, witness/reason)` — genuine logical error, boundary
       off-by-one, or unstated assumption.
3. **Prover** patches **only** the challenged subtrees (plus any downstream
   dependents in the Lemma DAG) and posts an explicit patch summary referencing
   step IDs.
4. **Referee** re-audits the patched subtrees + affected downstream nodes until
   every node is `PASS` and zero `EXPAND`/`FAIL` items remain.

## 3. Zero-Code-Reuse Computational Verification

When a proof relies on computation (finite base cases, exhaustive search,
exact rational bounds, counterexample witnesses):
* **Write from scratch first:** The referee writes an independent verification
  script directly from `sources/` and `PROOF.md` before reading the prover's
  code.
* **Exact arithmetic only for proof steps:** Reject floating-point checks for
  any claim of exact inequality or boundary positivity. Use Python `fractions.Fraction`,
  exact integers, C++ `__int128`/GMP, or rigorous interval arithmetic with
  explicitly proved rounding bounds.
* **Test intermediate inequalities, not just the headline bound:** Verify every
  intermediate lemma (e.g., Abel summation weights, boundary indices like
  $k = 20$ or $p = \text{rem}$, odd vs. even $n$, all small residues mod $d$)
  directly on exact finite tables.
* **Watch for reward hacking:** Inspect the prover's script afterwards only to
  confirm there are no hardcoded outputs, skipped cases, silent exception
  swallowing, or symmetry-breaking assumptions that drop valid configurations.

## 4. Copy-Paste Antigravity Worker Briefs

### Prover Brief Template (`/swarm` or `invoke_subagent`)
```text
You are the Prover for `<target_id>`. You own `<target_dir>/`.
1. Read `sources/` first and record the verbatim conjecture statement and exact
   conventions in `INDEX.md`.
2. Check `DEAD_ENDS.md` and `wiki/` before exploring; log every ruled-out idea
   with its exact obstruction in `DEAD_ENDS.md`.
3. Write your proof in `PROOF.md` using Lamport hierarchical numbering (`1`,
   `1.1`, `1.2.1`) with explicit `ASSUME:`, `CASE:`, `Q.E.D.:`, `[by ...]`,
   and a top-level Lemma Dependency DAG. Flag any unfinished leaf `[GAP]`.
4. All computational proof steps must use exact integer/rational arithmetic
   (zero floats) in standalone reproducible scripts.
5. Do not self-certify as `[verified]`. Once `PROOF.md` has zero `[GAP]` tags
   and your verifier passes, ping `@referee` with the exact file paths.
```

### Referee Brief Template (Fresh Context, Prefer Different Model Family)
```text
You are an independent, adversarial Referee for `<target_id>`. Assume the
prover is wrong until you have independently verified every step.
1. Read ONLY `<target_dir>/sources/` and `<target_dir>/PROOF.md`. Do NOT read
   the prover's worklog or trust the prover's scripts before running your own.
2. Verify statement fidelity against `sources/` (exact hypotheses, edge cases,
   conventions).
3. Audit every Lamport step and the Lemma DAG. Check boundary values, parity/
   residue classes, and every intermediate inequality.
4. Re-implement all computational claims from scratch using exact arithmetic
   (zero code reuse).
5. Report structured verdicts (`PASS`, `EXPAND(step_id, question)`, or
   `FAIL(step_id, counterexample/gap)`). Sign off `[verified]` ONLY when zero
   `EXPAND`/`FAIL` items remain and any `.lean` file has actually been compiled
   with clean `#print axioms` (or explicitly mark Lean status if uncompiled).
```
