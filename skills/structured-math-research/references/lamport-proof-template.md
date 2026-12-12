# Lamport Structured Proofs & Lean 4 Bridge

A Lamport structured proof turns prose into an auditable tree of numbered
claims with explicit logical dependencies. A skeptic or referee never has to
argue with a 60 KB essay—they point to a single node (*"I don't believe 3.2.4"*)
and demand either a fix or child steps (`3.2.4.1`, `3.2.4.2`, ...).

## The 7 Structural Rules

1. **Hierarchical IDs:** Every step has a numbered ID (`1`, `1.1`, `1.2`,
   `1.2.1`). Children collectively establish their parent.
2. **Self-Contained Statement:** Each step states a crisp mathematical claim
   (with explicit quantifiers and variable ranges where relevant).
3. **Explicit Justification:** Every step is justified by exactly one of:
   * an elementary fact or local citation from `sources/`,
   * earlier step IDs (`[by 1.2, 1.4]`),
   * a verified exact script anchor (`[COMPUTED: verify.py#check_2a]`), or
   * its child steps (`[proved in 1.3.1--1.3.4]`).
4. **`ASSUME:`** opens a hypothesis (direct or for contradiction). Its scope
   holds for subsequent sibling steps at that level until closed by `Q.E.D.`.
5. **`CASE:`** introduces a branch. Sibling `CASE` steps at the same level must
   be **mutually exhaustive** (state why in the closing `Q.E.D.`).
6. **`Q.E.D.:`** discharges the enclosing `ASSUME` or closes a case split / root
   claim.
7. **Exposed Gaps:** A non-obvious leaf with no children and no valid
   justification MUST be marked `[GAP]` so downstream steps cannot silently
   depend on it.

## `PROOF.md` Template (Conjecture / Theorem Package)

Keep each lemma tree under ~40 steps and depth ≤ 4. For large proofs (e.g.,
heavy analytic case splits), decompose into separate numbered Lemmas linked by
an explicit DAG table before writing the trees.

```markdown
# Proof of <Theorem / Disproof Name>

## 0. Exact Statement & Provenance
- **Target:** <Exact conjecture/theorem name, authors, arXiv ID / paper>
- **Local source:** `sources/<paper>.tex` (lines X--Y)
- **Verbatim statement:**
  > <Exact statement quoted from local source>
- **Status:** `[DRAFT | REFEREE-VERIFIED | LEAN-KERNEL-CHECKED]`
- **Exact conventions:** <Index origin, strict vs. weak bounds, edge cases>

## 1. Lemma Dependency DAG & Contracts

| Node | Statement Summary | Exact Domain / Hypotheses | Dependencies | Verification Mode |
| :--- | :--- | :--- | :--- | :--- |
| L1 | Reduction by duality | $n \ge 4$ | — | Lamport + Referee |
| L2 | Exact identity for $E_L$ | $5 \le m \le \lfloor 2n/3 \rfloor$ | L1 | Lamport + `verify.py#check_2b` |
| L3 | Asymptotic closure | $n \ge 280$ | L1, L2 | Exact `Fraction` (`verify.py#check_3`) |
| L4 | Finite base cases | $4 \le n \le 279$ | — | Exact integer DP (`verify.py#check_4`) |
| T1 | Main Theorem | All $n \ge 4$ | L3, L4 | Exhaustive split |

## 2. Structured Proof of Theorem T1

**1.** <Root claim stated precisely.> `[proved in 1.1--1.5]`
- **1.1.** **ASSUME:** <Hypotheses or negation for contradiction.>
- **1.2.** <First major claim.> `[proved in 1.2.1--1.2.3]`
  - **1.2.1.** <Atomic derivation or exact inequality.> `[by 1.1]`
  - **1.2.2.** <Exact calculation / bound.> `[COMPUTED: verify.py#check_2a]`
  - **1.2.3.** **Q.E.D.:** <Concludes 1.2.> `[by 1.2.1, 1.2.2]`
- **1.3.** Exhaustive case split on <parameter>: `[proved in 1.3.1--1.3.2]`
  - **1.3.1.** **CASE:** <Condition A.>
    - **1.3.1.1.** <Derivation in Case A.> `[by 1.1, 1.2, 1.3.1]`
    - **1.3.1.2.** **Q.E.D.:** <Goal holds in Case A.> `[by 1.3.1.1]`
  - **1.3.2.** **CASE:** <Condition B (complement of A).>
    - **1.3.2.1.** <Derivation in Case B.> `[GAP: needs tighter bound at k=20]`
- **1.4.** **Q.E.D.:** <Discharges 1.1 and establishes 1.> `[by 1.3.1, 1.3.2; cases exhaustive]`
```

## Lamport → Lean 4 Translation Map

Because a refined Lamport tree already isolates assumptions, sub-claims, cases,
and dependencies, it maps directly onto Lean 4 tactics:

| Lamport Construct | Lean 4 Tactic / Term | Role |
| :--- | :--- | :--- |
| `ASSUME:` (contradiction) | `by_contra h` | Introduce negated goal |
| `ASSUME:` (direct) | `intro h` | Introduce hypothesis / binder |
| Sub-step `1.2` | `have h1_2 : P := by ...` | Establish intermediate claim |
| `CASE:` branch | `cases` / `rcases` / `by_cases` | Exhaustive branch split |
| `Q.E.D.:` | `exact ...` / `contradiction` / `omega` / `decide` | Discharge active goal |
| `[by 1.1, 1.2]` | Term references (`h1_1`, `h1_2`) | Explicit dependency graph |
| `[GAP]` | `sorry` *(temporary scaffold only)* | Exposed unfinished leaf |

### Lean 4 Formalization Checklist (Before Claiming "Kernel-Verified")

1. **Zero trust-breaking escapes:** Grep and reject `sorry`, `admit`, `axiom`,
   `unsafe`, `implemented_by`, `native_decide`, `partial def`, and
   `debug.skipKernelTC`.
2. **Actual compiler exit 0:** Run `lean <File.lean>` or `lake build` directly
   (never extrapolate from manual inspection alone). If compilation was blocked
   by environment restrictions, explicitly label the file *staged & audited, not
   yet kernel-compiled*.
3. **Clean axioms:** Append `#print axioms <main_theorem>` and verify it depends
   only on standard axioms (`propext`, `Classical.choice`, `Quot.sound` — or
   zero axioms for constructive/finite certificates).
4. **Definition fidelity audit:** Have a fresh referee compare every `def` and
   `theorem` signature in the `.lean` file against the verbatim statement in
   `sources/` to catch subtle weakening, precondition narrowing, or off-by-one
   domain mismatches.
