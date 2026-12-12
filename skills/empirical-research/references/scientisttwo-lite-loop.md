# ScientistTwo-Lite Discovery Loop Reference

Budgeted adaptation of the 6-stage discovery pipeline in *ScientistTwo*
(`arXiv:2609.19644`, §3 & Appendix A.2), tuned for interactive or bounded
Antigravity runs rather than uncapped \$3,800 multi-day automation.

---

## Recommended Default Budgets (Override Per Project)

| Parameter | ScientistTwo Full | ScientistTwo-Lite Default | Notes |
| :--- | :---: | :---: | :--- |
| Limitation extraction rounds | `≤ 16` | `≤ 3` | Stop once concrete code/data bottlenecks are grounded |
| Candidates per refinement round | `2` (1 seed + 1 evolved) | `2` (1 seed + 1 evolved) | Preserves explore/exploit balance |
| Idea refinement rounds (`K`) | `≤ 4` (stop at 4 Good) | `≤ 3` (stop at 2–3 Good) | Trigger `move-37` escape hatch if 2 rounds yield 0 Good |
| Engineering fix rounds (`N_eng`) | `≤ 2` | `≤ 2` | Prune to `Bad` if still failing after 2 fixes |
| Ablation refinement rounds (`N_abl`) | `≤ 1` | `≤ 1` | Only keep refinement if strictly better on full grid |
| Peer-review / rebuttal rounds (`N_peer`) | `≤ 2` (stop if ≥ 8/10) | `≤ 2` | Use cross-family `astra-review` / `fable-review` |
| Meta-review method revision (`N_meta`) | `≤ 1` | `≤ 1` | Must re-run ablations + I1–I4 if method changes |

---

## Stage-by-Stage Artifacts & Critic Rubrics

Keep a lightweight experiment ledger on disk (`EXPERIMENTS.md` or `traces/`) so
fresh workers never read raw monolithic transcripts:

### Stage 1: Immutable Baseline & Subset Definition
Record in `PROTOCOL.md` (locked before ideation):
* Exact baseline command, git commit/hash, datasets, splits, seeds, primary and
  secondary metrics (e.g., accuracy + latency + memory + constraint violation).
* **Representative subset slice** (fast enough for minutes-scale iteration,
  correlated with full benchmark—not a cherry-picked easy split).
* Hard compute/cost ceiling and execution target (local vs. `colab-mcp`).

### Stage 2: Limitation Extraction & Seed Pool (`H_0`)
* Ground every limitation in **observed evidence** (profiling trace, failure
  examples, gradient/error breakdown, or theoretical bottleneck in baseline code).
* Check novelty via web/arXiv search (at least 2 closest recent works).
* **Seed admission filter:** Reject seed ideas that are pure compute scaling
  (more iterations/emitters/samples), generic architecture widening, or
  evaluation-harness tweaks. Sort surviving seeds by mechanistic clarity and
  novelty.

### Stage 3: Subset-First Screening (`A_Coder`)
For each candidate `h`:
1. Implement `h` cleanly on top of `C_base` without modifying locked eval code.
2. Run on the representative subset (`E_sub`).
3. Fresh-context **Subset Critic** emits:
   * `Good`: outperforms `E_base` across primary metrics without breaking
     secondary constraints → promote to full benchmark (`E_full`).
   * `Engineer(diagnosis)`: mechanism behaves plausibly but has a localized
     bug, numerical instability, or mis-scaled constant → allow up to `N_eng=2`
     targeted fixes.
   * `Bad(root_cause)`: degrades performance or fails hypothesis → discard and
     append exact diagnosis to `DEAD_ENDS.md`.

### Stage 4: Trace-Driven Evolution + Explore/Exploit
In round `k ≥ 1`:
* Feed a **compact trace table** of all prior `Good` and `Bad` runs (idea,
  subset/full metrics, failure root cause) to the Idea Evolver to propose 1
  evolved candidate addressing observed failure modes.
* Pair it with the next highest-ranked **unevaluated seed** from `H_0`.
* After full-set runs finish, a **Selector** picks `h_best` based on full-grid
  multi-metric performance and simplicity (not one lucky split).

### Stage 5: Mechanism-Attribution Ablation Critic
Design `3–6` targeted ablations of `h_best`:
1. **Leave-one-component-out** for every novel module/term in `h_best`.
2. **Matched-control baseline** applying any generic training improvements
   (optimizer, LR schedule, EMA, regularization, capacity) to the *unmodified
   baseline* so generic gains cannot hide inside the proposed method.
3. **Sensitivity / boundary check** on key hyperparameters or regime shifts
   (near-OOD, scale, noise, or adversarial edge cases).

**Ablation Critic decision rules:**
* Emit **`REJECT`** if the matched-control baseline captures the gain and the
  proposed mechanism contributes negligible/negative lift.
* Emit **`REFINE(strip_list)`** if one or more components add complexity with
  `~0` or negative lift → strip them, re-run full benchmark, and keep the
  simpler version if it matches or beats `E_best`.
* Emit **`ACCEPT`** only when each surviving component has clean, positive
  causal attribution.

### Stage 6: Cross-Family Peer Review, Rebuttal Experiments & Meta-Review
1. Send the manuscript/report (without scratchpad persuasion) to a blind
   cross-family reviewer (`astra-review` and/or `fable-review`) with a top-tier
   venue rubric (novelty, soundness, baseline fairness, ablation completeness,
   limitations, clarity).
2. Extract concrete experimental questions/weaknesses into a **Rebuttal Plan**
   (`t_1, ..., t_m`), execute the supplementary experiments on `C_best`, and
   update tables/claims honestly (including negative or boundary findings).
3. Run a **Meta-Review** on the revised draft + review history:
   * `Accept` → proceed to **Mode A (CoE I1–I4 Integrity Audit)**.
   * `Refine(core_weakness)` → execute at most 1 bounded method revision; adopt
     it **only** if strictly superior on the full benchmark, then re-run Stage 5
     ablations and Mode A audit.
