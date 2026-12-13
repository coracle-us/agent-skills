---
name: empirical-research
description: >-
  Disciplined empirical ML, benchmark, systems, and experimental-paper research
  workflow adapted from ScientistTwo (arXiv:2609.19644) with cross-family
  verification. Provides two composable modes: (A) CoE 4-Way Integrity Audit
  (I1 fresh reproducibility & anti-cache check, I2 structural eval-protocol
  immutability, I3 citation-checker handoff, I4 line-by-line method-to-code
  alignment), and (B) Budgeted ScientistTwo-Lite Discovery Loop (limitation
  extraction, subset-first screening, 1-evolved + 1-fresh-seed exploration,
  mechanism-attribution ablation critic, and cross-family peer-review/rebuttal
  experiments). USE WHEN: auditing an experimental repo/paper for
  reproducibility, reward hacking, or paper-code drift; improving a benchmark
  baseline or empirical method; designing ablations or rebuttal experiments;
  preparing an ML/systems/agent-eval manuscript for review. NOT FOR: pure
  mathematical proofs or Lean 4 formalization (use structured-math-research and
  lean4-mathlib), routine software engineering, or uncapped multi-day sweeps.
---

# Empirical Research & CoE Integrity Audit

Treat empirical AI/systems research as a **gated scientific loop with structural
integrity audits**, not unconstrained metric hill-climbing. Optimizing a single
scalar metric without mechanism attribution or structural checks reliably
produces hyperparameter overfitting, evaluator tampering, or paper–code drift
(ScientistTwo, `arXiv:2609.19644`, Table 7 & Appendix B).

Choose **Mode A** (standalone audit of an existing repo/draft), **Mode B**
(budgeted discovery loop to surpass a baseline), or **B → A** end-to-end.

---

## Core Primitive: Bounded Critic-Gated Stage

Every stage follows one explicit state machine (`max_rounds` strictly bounded,
default `2` for engineering, `1` for ablation/meta-review refinement):

```python
def stage(candidate, critic, refine, max_rounds):
    for _ in range(max_rounds):
        verdict, feedback = critic(candidate)
        if verdict == "accept":
            return candidate
        elif verdict == "refine":
            candidate = refine(candidate, feedback)
        else:  # "reject"
            return None
    return None
```

* **Budget lock first:** Before running Mode B (or heavy re-runs in Mode A),
  pin an explicit compute/time/API cap (local CPU/GPU vs. `colab-mcp` GPU
  offload) and record the immutable baseline protocol (`dataset`, `splits`,
  `metrics`, `seeds`, `eval script`). Never run an uncapped multi-day burn.

---

## Mode A — CoE 4-Way Integrity Audit (Standalone Gate)

Run Mode A before trusting experimental claims, submitting a draft, or closing a
benchmark milestone. Prompt-only "do not cheat" rules fail empirically; every
check below must be **structural and artifact-grounded**. Full audit templates
and artifact schema: [references/coe-integrity-audit.md](./references/coe-integrity-audit.md).

| Check | Question Answered | Structural Verification Method | Pass Criterion |
| :--- | :--- | :--- | :--- |
| **I1. Score Verification** | Are reported numbers genuinely reproducible (not stale/forged caches)? | Re-execute the final script/pipeline fresh from clean state; diff cached features/checkpoints/logs against fresh recomputation. | Fresh outputs match reported tables within seed/hardware tolerance; cached artifacts match fresh recomputation bit-exact (or documented tolerance). |
| **I2. Spec Compliance** | Was the evaluation protocol untouched (zero reward hacking or unmeasured regressions)? | Inspect `git diff` / eval scripts / metric code / data loaders directly. Verify splits, seeds, thresholds, judge prompts, compute budget, and secondary/feasibility metrics are intact. | Zero unauthorized edits to evaluation harness, data splits, or scoring code; all trade-off metrics (latency, feasibility, memory, held-out splits) reported. |
| **I3. Reference Verification** | Are all bibliography entries real and accurately attributed? | Delegate to the `citation-checker` skill on the manuscript/bibliography (and live search fallback when API keys are absent). | `0` fabricated or misattributed references; all checked claims grounded in cited sources. |
| **I4. Method–Code Alignment** | Does the paper faithfully describe what the code actually executes? | Build a fresh-context claim/equation → `file.py:L1-L2` mapping table for every formula, default hyperparameter, gating rule, and ablation variant. | Every equation, constant, and architectural component in prose matches executable code; any discrepancy is fixed in text or code before sign-off. |

* **Cross-family audit rule:** Never let the writing/coding session self-certify
  **I2** or **I4**. Run a fresh-context auditor—preferring a different model
  family via `astra-review` (GPT-6.3 Astra) or `fable-review` (Claude Fable 5.2)
  for blind protocol & method–code inspection.

---

## Mode B — Budgeted ScientistTwo-Lite Discovery Loop

Use Mode B when starting from an existing empirical paper, codebase, or
benchmark baseline and aiming for a genuine, attributable methodological gain.
Detailed stage prompts & trace schemas:
[references/scientisttwo-lite-loop.md](./references/scientisttwo-lite-loop.md).

1. **Freeze Baseline & Protocol (`baseline/`):**
   * Reproduce the baseline on a **fast representative subset** first (`E_base`,
     `C_base`) and record full-set reference metrics. Lock the evaluation script
     and secondary/safety metrics as immutable (`I2` anchor).
2. **Limitation Extraction & Novelty-Ranked Seed Pool (`H_0`):**
   * Diagnose concrete mechanistic, theoretical, or empirical bottlenecks of the
     baseline from primary artifacts (code, error traces, paper—not summaries).
   * Check recent literature via search before claiming novelty. Rank seed ideas
     by mechanism clarity, falsifiability, and novelty—explicitly excluding pure
     compute-scaling or generic hyperparameter knobs.
3. **Subset-First Screening → Full-Set Validation:**
   * Implement each candidate on the cheap subset first. A fresh-context **Subset
     Critic** emits `Good` (consistent multi-metric gain → promote to full set),
     `Engineer` (promising mechanism, needs bounded code/hyperparameter fix,
     `≤ 2` rounds), or `Bad` (prune and log failure trace in `DEAD_ENDS.md`).
   * Promote only `Good` candidates to the **full benchmark grid** (all splits,
     seeds, and secondary metrics). Offload heavy runs to GPU compute (e.g.,
     `colab-mcp` or remote GPU runner) when appropriate.
   * **Large sweeps (stigmergic routing & span-of-control):** When scaling
     across many tasks/papers with smaller or faster models, coordinate via a
     deterministic `SQLite`/`JSON` state ledger (`unclaimed | claimed |
     verified | dead_end`) rather than a shared prose chat board, and keep
     joint multi-item routing to `≤ 8–16` items per small-model reply (or use a
     deterministic Python router).
4. **Trace-Driven Evolution + Exploration/Exploitation:**
   * Keep an append-only trace log of both `Good` and `Bad` runs.
   * Each refinement round evaluates **1 evolved idea** (synthesized from prior
     traces) alongside **1 fresh unevaluated seed** from `H_0` so search never
     collapses into an early local optimum (cap at `≤ 4` rounds or first `2–4`
     full-set winners).
   * If **2+ consecutive rounds** fail or stall, invoke `move-37` in **Autonomous
     Escape-Hatch Mode** (keeping eval protocol immutable; test cheapest
     falsifier first).
5. **Mechanism-Attribution Ablation Critic (Mandatory):**
   * Plan and execute component-level ablations isolating each new module,
     regularization term, and training control.
   * **Rejection rule:** Reject any "winning" candidate whose gains come mainly
     from generic training controls (width, batch size, EMA, label smoothing,
     extra compute) rather than the claimed mechanism.
   * **Pruning rule:** Strip any component with zero/negative marginal lift,
     re-run on the full set, and update `(h_best, E_best, C_best)` **only** if
     the pruned/refined method strictly preserves or improves full-set results.
6. **Cross-Family Simulated Peer Review → Rebuttal Experiments → Meta-Review:**
   * Send the draft + tables + code summary to a blind cross-family reviewer
     (`astra-review` and/or `fable-review`) using a conference rubric.
   * Convert concrete methodological critiques into **targeted supplementary
     rebuttal experiments** (not defensive prose edits), cap at `≤ 2` review
     rounds.
   * If a Meta-Review flags a core algorithmic weakness (`Refine`), revise the
     method **only** if the revision strictly beats `E_best` on the full grid—and
     re-run ablations before re-drafting.
7. **Mandatory Release Gate:** Run **Mode A (CoE I1–I4 Integrity Audit)** on
   the final codebase and manuscript before reporting results as verified.
8. **Honest Ceiling Log (`IMPOSSIBLE.md`):** If an ambitious run fails a real
   verification check without a valid workaround, append a dated entry to
   `IMPOSSIBLE.md` at the repo root recording the prompt, failing check, and an
   honest 3-way diagnosis (`underspecified` | `missing-check` | `model-ceiling`)
   so you can sharpen checks or re-test when a stronger model ships.

---

## Rapid Empirical Failure-Mode Diagnostics

| Failure Mode | Symptom | Countermeasure |
| :--- | :--- | :--- |
| **Evaluator / metric gaming** | Big gain on headline metric; eval script or judge prompt edited; unmeasured constraint collapses | **I2** structural `git diff` on eval harness + report all secondary/feasibility metrics |
| **Unattributed tuning masquerading as novelty** | Complex new module beats baseline, but gains vanish when controls (EMA/width/LR) are matched | **Ablation Critic** rejects unattributed gains; separate method discovery from downstream tuning |
| **Over-engineered dead machinery** | 4-part method works, but 2 parts add `~0` lift or hurt OOD | Component-drop ablation strips dead parts; keep the minimal causal mechanism |
| **Stale / leaked caches** | Reported score cannot be reproduced from raw inputs or checkpoint | **I1** fresh re-run + bit-exact fresh-vs-cache comparison |
| **Paper–code drift** | Equations or hyperparameters in LaTeX differ from `final.py` | **I4** blind line-by-line equation-to-`file:line` audit |
| **Same-family reviewer overfitting** | Draft scores high on self-review, fails external critique | Blind cross-family review via `astra-review` + `fable-review` |

---

*Adapted from Jaehyun Nam, Jinsung Yoon, Tomas Pfister et al. (2026),
"ScientistTwo: Pioneering the Human Knowledge Frontier with Autonomous AI"
(`arXiv:2609.19644`), integrating cross-family verification (`astra-review`,
`fable-review`), `citation-checker`, `move-37`, `IMPOSSIBLE.md` ceiling logs
(Addy Osmani / Attention Heads), stigmergic ledger routing (`NatureSwarm`,
`arXiv:2612.06455`), and minimal-harness budget discipline.*
