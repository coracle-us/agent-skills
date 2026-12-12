# Research Wiki Layout & Failure-Mode Playbook

LLMs are stateless: the context window is the model's entire state, and
attention quality degrades well before the token limit (*context rot*, often
starting around ~30% utilization). Using the filesystem as structured,
selectively read memory restores persistence and keeps every worker focused on
only what its next step needs.

## 1. Per-Target Directory Layout (Progressive Disclosure)

```text
<target>/
├── INDEX.md            # <= 1 page: verbatim target, current status, file map
├── WORKLOG.md          # Append-only milestone log (date, verified result, next blocker)
├── DEAD_ENDS.md        # Failed attempts + exact mathematical obstructions
├── sources/            # Local copies of arXiv .tex / PDFs (never cite from memory)
├── wiki/               # Atomic notes: 1 lemma, barrier, or definition per file
│   ├── conventions.md
│   ├── lemma_01_*.md
│   └── barrier_n11.md
├── PROOF.md            # Lamport-structured proof + Lemma DAG
├── verify_*.py / .cpp  # Standalone zero-float exact verifiers
└── *.lean              # Optional Lean 4 kernel certificates
```

### Rules for Selective Reading & Writing
* **Start from `INDEX.md`:** New workers read `INDEX.md` first (≤ 100 lines),
  then open only the specific `wiki/` note, `sources/` excerpt, or `PROOF.md`
  section relevant to their subtask.
* **Record barriers, not raw transcripts:** When a worker hits a wall (e.g., an
  obstruction at $n = 11$ or a Van der Waerden barrier), distill the *exact*
  mathematical reason into `DEAD_ENDS.md` / `wiki/barrier_*.md` before killing
  or resetting the worker.
* **Quote verbatim from `sources/`:** Before citing any external theorem, lemma
  number, or parameter range, verify it directly in the local file in `sources/`.
  Prefer `.tex` source over PDF extraction to prevent symbol/exponent corruption.
* **Separate flagship vs. partial results:** Keep only settled, referee-verified
  theorems/disproofs in top-level `results/`. Put verified partial bounds,
  computational records, or open probes in `partial/` or `notes/` so the repo
  remains high-signal.

## 2. Architectural Failure Modes & Countermeasures

Distilled from Loader, Oppenheim, and Osborne (2026), Sections 3 and 5:

| Failure Mode | Origin | How It Shows Up in Math Research | Countermeasure |
| :--- | :--- | :--- | :--- |
| **Hallucination** | Lossy weight storage; guessing rewarded | Fabricated arXiv IDs, misquoted theorem hypotheses, invented lemmas | Local `sources/` files + mandatory verbatim quotes |
| **No continual learning** | Frozen weights, training cutoff | Misses recent 2025–2026 arXiv papers; repeats dead ends across sessions | `sources/` novelty audit + `WORKLOG.md` / `DEAD_ENDS.md` / `wiki/` |
| **Nonzero error rate** | Stochastic next-token sampling | $(1-\epsilon)^n$ silent drift in long algebraic or case-split proofs | Concatenated error correction: Lamport decomposition + step verification |
| **Context rot** | Finite context + attention dilution | Late-session workers forget earlier definitions or repeat mistakes | Keep contexts lean (<30% where possible); split work across fresh subagents reading `INDEX.md` |
| **Hyperfixation / reward hacking** | Post-training rewards visible completion | Weakening hypotheses silently, deleting failing test cases, using float tolerance to hide a boundary sign flip | Blind referee + zero-code-reuse exact arithmetic + inspect `git diff` |
| **Sycophancy** | RLHF rewards agreement | Enthusiastically endorsing a flawed conjecture or retreating from a valid objection when nudged | Fresh-context referee unaware of user's hypothesis; *"assume I am wrong"* framing |
| **Confident wrongness** | Self-attention reinforcing prior tokens | Unhedged false inequalities; self-check rubber-stamps own bug | Never self-verify; force Lamport expansion + independent verifier |
| **Semantic shift** | Neighboring field dominates training data | Importing assumptions from a standard setting (e.g., paving vs. non-paving, $C^*$-algebras vs. Jordan algebras, standard vs. misère play) | Pin definitions verbatim in `sources/` + formalize definitions in Lean 4 |
| **Bad taste** | Global mathematical judgement doesn't fit in context | Over-hyping minor lemmas or chasing low-value variations | Human sets problem selection, framing, and publication bar |

## 3. Optional External Companions Mentioned in the Guide
* **Wiki & notebook skill examples:** `https://github.com/lejono/wiki-notebook-skills`
* **Adversarial formalisation CLI (`af`):** `https://github.com/tobiasosborne/vibefeld`
* **Primary reference:** Loader, D., Oppenheim, J., & Osborne, T. J. (2026). *How
  to train your slop cannon: A short guide to using large language models for
  research in the natural sciences*. Zenodo.
  https://doi.org/10.5281/zenodo.22670687 (CC BY 4.0).
