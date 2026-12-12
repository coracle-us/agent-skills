# Binding Keep Lists (What Not to Flag)

These rules are as binding as the pattern catalogs. If a harness component or
prompt line matches an anti-pattern row and is protected below, do **not**
propose removing it.

---

## Part A — Harness Keep List (7 Rules)

1. **Class 4 facts and capabilities the model cannot supply itself stay.**
   What the user can see, how output renders, that compaction is active,
   dates/elapsed time the task needs, permission boundaries, completion paths
   for long-running work, and staleness checks (rejecting edits when a file
   changed since last read).
2. **Deterministic checks and security/safety layers stay.**
   Tests, linters, type checks, proof kernels (`lean` / `lake build`), exact
   arithmetic verifiers, schema validators in code, permission gates,
   prompt-injection delimiters, and safety/security monitors. Leave safety
   checks where they run—never move them to end-of-run.
   * If a reviewer's stated job is safety but its prompt names **no written
     policy** (only a bare word like `"unsafe"`), `flag` it and ask the owner
     to write the policy down or confirm removal.
   * If a general quality reviewer also rejects `"unsafe"` steps, keep only the
     written safety-policy part and audit the quality-review part under `H1`.
3. **Per-model settings are re-set, not removed wholesale (`H2`).**
   Delegation, verification, progress updates, autonomy, and tool-use triggers
   shift across model generations; recalibrate them rather than deleting the
   mechanism blindly.
4. **Measured values stay when backed by a target-model measurement (Class 3).**
   Effort, `max_tokens`, caps, timeouts, budgets, compaction thresholds,
   concurrency, and rate limits with a recorded target-model measurement are
   not findings.
5. **Written completion-criteria checks, hidden graders, and blind cross-family
   referees stay.**
   An end-of-stage check verifying finished work against written completion
   criteria, a hidden rubric grader, or a fresh-context blind referee (e.g.,
   proof/CoE integrity audit) is **not** a redundant per-step review ritual.
6. **Exact scripts for fragile operations stay.**
   Prescriptive sequences remain right where only one order is safe
   (destructive commands, auth flows, migrations, DOI/publication releases,
   regulated/compliance steps).
7. **Any component with a current measured win on the target model stays**,
   even if it matches a pattern row.

---

## Part B — Prompt & Instruction Keep List (12 Rules)

1. **Context is never cruft.** Audience, product, environment facts, quality
   bar, constraints, and the *reasons* behind them (what only the author knows).
2. **Cruft != length.** Never justify a deletion by character count alone.
3. **Fragile operations keep exact scripts.** Low-freedom sequences where
   exactly one order is safe stay intact.
4. **Tool contract detail stays — and often grows.** Parameter semantics,
   limits, failure modes, caveats, and what a tool does *not* return.
5. **Prohibitions against current, demonstrated failures stay.** Discriminate
   by whether the failure still reproduces on the target model, not by the word
   `"never"`.
6. **Trigger/routing text may carry calibrated urgency.** Flag shouting in
   behavioral bodies, not load-bearing trigger text in skill frontmatter
   descriptions or routing blocks.
7. **Format-pinning examples on genuinely format-sensitive outputs stay**
   (labeled illustrative).
8. **Working redundancy is not cruft.** Duplicated text that agrees and causes
   no errors is a style preference; propose consolidation only when duplicates
   contradict each other (`Group 2`).
9. **A one-line role statement is fine.** Flag identity text only when it
   substitutes for real task/domain context.
10. **Deliberate end-of-prompt recap is not padding.** One concise closing
    restatement of key constraints is valid; scattered repetition is the bug.
11. **Re-baselining adds text too.** Keep concrete next-step lines for known
    model failure modes (e.g., `"run it and read the error first"`, explicit
    anti-early-stop criteria); only generic boosters (`"do not give up"`) are
    cruft.
12. **Safety checks stay.** Never remove or weaken a security audit or written
    safety/permission policy check (if unwritten, `flag` per Harness Rule #2).
