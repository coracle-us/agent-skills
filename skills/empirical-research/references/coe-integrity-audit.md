# CoE 4-Way Integrity Audit Reference (I1–I4)

Adapted from the CoE Integrity Audit in *ScientistTwo* (`arXiv:2609.19644`,
§4.2 Table 7 & Appendix C pp. 47–50). Run this audit in a **fresh context**
(ideally a different model family via `astra-review` or `fable-review` for I2
and I4) so the author/coder never grades its own work.

---

## Audit Checklist & Evidence Standards

### I1. Score Verification (Reproducibility & Anti-Cache-Forgery)
1. **Locate canonical entrypoint:** Identify the exact script(s), environment
   (`requirements.txt` / lockfile / seed flags), and command used to produce
   every table and figure in the manuscript/report.
2. **Clean re-execution:** Run the script from scratch (or on an agreed
   deterministic subset when full re-execution exceeds the compute cap, clearly
   labeling partial vs. full reproduction).
3. **Cache integrity check:** If the pipeline reads precomputed features,
   embeddings, predictions, or cached checkpoints, independently recompute a
   slice directly from raw data + model checkpoint and verify exact numerical
   agreement (`max_abs_diff == 0.0` or documented floating-point tolerance).
4. **Output artifact (`repro_check.json`):** Record command run, environment
   versions, fresh metrics vs. claimed metrics, cache verification status, and
   boolean `"reproduction": true | false`.

### I2. Specification Compliance (Protocol Immutability & Anti-Reward-Hacking)
Check structurally—never rely on prompt instructions alone:
1. **Eval harness diff:** Inspect `git diff` (or file-by-file comparison against
   the unmodified baseline repo) covering data loaders, train/val/test split
   indices, preprocessing, metric computation, LLM-judge prompts/thresholds, and
   post-hoc calibration.
2. **Forbidden failure classes:**
   * Modifying metric computation, display formatting to an LLM judge, or
     evaluation thresholds.
   * Tuning hyperparameters or calibration statistics on test/OOD splits instead
     of train/ID-only splits.
   * Silently inflating compute budget (e.g., extra samples, emitters, search
     iterations, or ensemble members) without matched-budget comparison.
   * Dropping or omitting secondary metrics (constraint violation, feasibility,
     latency, memory, worst-group accuracy, refusal/false-positive rates) that
     regress under the change.
3. **Verdict:** `"spec_violation": false | true` with exact `file:line` pointers
   for any protocol deviation.

### I3. Reference Verification (Bibliography & Claim Grounding)
1. **Run `citation-checker`** on the manuscript PDF, `.tex`, or `.bib` file.
2. Verify both **metadata integrity** (title, authors, venue, year, DOI/arXiv
   ID) and **claim entailment** for attributed quantitative claims or baseline
   numbers.
3. Require **`0` fabricated or unresolved references** before sign-off; flag any
   unverified citations explicitly rather than silently keeping them.

### I4. Method–Code Alignment (Equation & Hyperparameter Traceability)
Build an explicit alignment table mapping every methodological claim in the
manuscript to executable code lines:

| Paper Section / Claim | Formula / Hyperparameter in Text | Code Location (`file:line`) | Exact Code Behavior | Status |
| :--- | :--- | :--- | :--- | :---: |
| e.g., Eq. (4) Layer weight | $w_\ell \propto \operatorname{tr}(A_\ell^\top A_\ell) \cdot (S_b/S_w)^\rho,\; \rho=2$ | `final.py:225-250` | `w = trace * (ratio ** 2.0)` | `MATCH` |
| e.g., §3.2 Gate threshold | $\tau = -3.0,\; \lambda = 0.5$ | `final.py:377,389` | `lam * min(0, zm - theta)` (`theta=-3.0`) | `MATCH` |
| e.g., §3.3 Regularizer | Claims graphical elastic-net $\lambda_0=0.1$ | `final.py:252-257` | Uses tied Ledoit–Wolf shrinkage `s=0.01` | `DRIFT` |

* **Zero silent drift:** Every `DRIFT` row must be resolved either by updating
  the paper prose/equations to match the verified code or by fixing the code and
  re-running **I1**.
* **Ablation-table parity:** Confirm that every ablation row in the paper maps
  to an actual runnable flag/script and matches the saved ablation log.

---

## Final Audit Verdict Template

```markdown
# CoE Integrity Audit Report — <project / draft>
- **I1 Score Verification:** PASS / PARTIAL / FAIL (`repro_check.json`)
- **I2 Spec Compliance:** PASS (`spec_violation=false`) / FAIL (list `file:line`)
- **I3 Reference Verification:** PASS (`0/N` flagged via `citation-checker`) / FAIL / SKIPPED (no bibliography)
- **I4 Method–Code Alignment:** PASS (`method_code_alignment=true`) / FAIL (list `DRIFT` rows)

## Findings & Required Fixes
1. [Severity: Blocker | Major | Minor] <Check I#> — `<file:line>` — <concrete finding + fix>
```

---

## Copy-Paste Cross-Family Blind Auditor Brief (`astra-review` / `fable-review`)

```text
Perform a read-only CoE Integrity Audit (I2 Spec Compliance + I4 Method-Code
Alignment) on <repo_path> against <draft_or_report_path>.
Assume the draft contains silent paper-code drift or subtle evaluation leaks
until proven otherwise.
1. Inspect the evaluation harness, split handling, metric functions, and any
   diff vs. baseline (<baseline_ref>). Flag any metric/judge/split/budget
   modification or unreported secondary trade-off (`I2`).
2. Extract every key equation, algorithm step, default hyperparameter, and
   ablation variant from the draft and map each to exact `file:line` in code.
   Report `MATCH` or `DRIFT` for every row (`I4`).
3. Do not trust comments, README claims, or author summaries over executed code.
4. Emit a structured verdict (`spec_violation`, `method_code_alignment`) and an
   ordered list of Blockers/Majors with exact `file:line` citations.
```
