---
name: oeis-submission
description: >-
  Draft, audit, submit, and manage Online Encyclopedia of Integer Sequences
  (OEIS) entry updates and editor review threads in strict OEIS house style.
  Use whenever the user asks to draft an OEIS comment/formula/link, check or
  clean up `oeis_drafts.md`, submit or inspect drafts on oeis.org, or respond
  to OEIS editor feedback (e.g., Andrew Howroyd, Michel Marcus).
---

# OEIS Submission & Editor Review Workflow

Use this workflow whenever preparing, auditing, submitting, or responding to
reviews on OEIS sequence updates.

## 1. Pre-Submission Checks

1. **Respect the 3-draft quota (`My Drafts (X/3)`):** Regular contributors are
   strictly capped at **3 active drafts** at once (volunteer editors rarely
   raise this cap without an established zero-edit track record). Reserve slots
   for **master arrays and high-impact primary entries**—hold off on optional
   child column pointers unless all primary entries are cleared and slots are
   free.
2. **Inspect the live sequence before drafting:** Always inspect the published
   entry (`https://oeis.org/Axxxxxx`) and any existing draft
   (`https://oeis.org/draft/Axxxxxx`) to match its exact indexing (`n`, `k`,
   `OFFSET`), notation (`a(n)` vs `T(n,k)`), and existing `Conjecture:` /
   `Empirical:` lines.
3. **Master-vs-child architecture (array families, e.g., Hardin arrays):**
   - **Master array (`Axxxxxx`):** Place the complete theorem summary
     (`COMMENTS`), Zenodo/code links (`LINKS`), proved formulas (`FORMULA`),
     and `CROSSREFS` to the main diagonal and columns here.
   - **Child entries (columns / diagonals):** Do **not** duplicate the full
     proof summary, links, or mechanical generating functions.
     - If the child entry has **no** open `Conjecture:` / `Empirical:` claim,
       do not edit it at all.
     - If it **does** have an existing `Conjecture:` or `Empirical:` claim,
       submit only a minimal pointer confirming it and referencing the master
       array (see Templates below).

## 2. OEIS House Style Rules (Strict)

1. **Never write `(proved)` after formulas:** Formulas in `FORMULA` are assumed
   proved by default. Only unproven statements carry `Conjecture:` or
   `Empirical:`.
2. **Author signatures & dates:**
   - Use underscores around the author's name and `Mmm DD YYYY` format (3-letter
     month, 2-digit day, 4-digit year): `- _Jon McBee_, Dec 10 2026` (on OEIS
     forms, `~~~~` also auto-expands to this signature). Never write
     `(Jon McBee, Dec 2026)`.
   - **Single line:** Append `- _Jon McBee_, Mmm DD YYYY` at the end.
   - **Multiple consecutive lines in `FORMULA` (or `COMMENTS`):** Group them
     under one block:
     ```text
     From _Jon McBee_, Mmm DD YYYY: (Start)
     <line 1>.
     <line 2>.
     (End)
     ```
     Never repeat `- _Jon McBee_, ...` on every line.
   - **`PROG` blocks:** Sign with the language's native comment prefix
     (`# - _Jon McBee_, Mmm DD YYYY` for Python, `\\` for PARI, `(* ... *)` for
     Mathematica/Maple).
3. **Confirming existing conjectures without duplication:** Do not copy an
   existing `Conjecture:` or `Empirical:` formula a second time underneath.
   Leave the original line/block intact and add a concise confirmation line
   below it.
4. **Skip mechanical generating functions:** Do not add high-degree rational
   generating functions that merely encode `k` initial terms over `(1 - c*x^p)`
   when `a(n) = c*a(n-p) for n > n_0` is already established.
5. **Section ordering & hygiene (clean up touched entries cleanly):**
   - `COMMENTS`: Keep entries in **chronological order** (append new comments
     at the bottom).
   - `EXAMPLE`: Move any `Table starts` array block out of `COMMENTS` into
     `EXAMPLE` with `Table starts:`, space-aligned columns (not dot-padding),
     and a trailing `...` line.
   - `CROSSREFS`: Move `Diagonal of Axxxxxx.` or `Column k of Axxxxxx.` out of
     `COMMENTS` into `CROSSREFS` (with a trailing period). Use comma-separated
     A-numbers with a space after each comma and no duplicates; start generic
     lines (without a structural descriptor) with `Cf. `. On master arrays,
     list `Main diagonal is Axxxxxx.` and `Columns 1..m are Axxxxxx, ...`.
   - `LINKS` & `REFERENCES`: Put HTML `<a href="...">Title</a>` links in
     `LINKS` only (escape `&` as `&amp;`), never raw URLs in `COMMENTS`. Cite
     `(see link)` or the master `Axxxxxx` in `COMMENTS`. Strictly order
     `LINKS` as: (1) **b-files first**, (2) **alphabetical by first author's
     last name** (insert `Jon McBee` under `M`, not blindly at the bottom),
     (3) **`Index` entries last**. Alphabetize `REFERENCES` by first author's
     last name as well.
6. **Plain ASCII, unambiguous math & self-contained notation:**
   - Use plain ASCII only (`--`, `<=`, `>=`, `!=` or `<>`, `*`, `^`, `->`);
     avoid Unicode dashes or math symbols.
   - Write `a(n)` (never `a[n]` or `a_n`) and parenthesize divisions/products
     to avoid ambiguity (`a/(b*c)` instead of `a/b*c`; `(1/6)*x` instead of
     `1/6x`).
   - Avoid undefined internal paper jargon (e.g., `AD/MD`, `S_1-quotient`,
     internal lemma labels) in OEIS entries; state results in self-contained
     terms using the entry's own `(n, k)` / `a(n)` indexing.

## 3. Ready-to-Use Templates

### Master Array Entry (`Axxxxxx`)
- **`COMMENTS`:** Concise, self-contained theorem statement in the entry's
  `(n, k)` indexing, ending with `Proved and formalized in Lean 4 (see link). - _Jon McBee_, Mmm DD YYYY`
- **`LINKS`:**
  ```html
  Jon McBee, <a href="https://doi.org/10.5281/zenodo.<ID>"><Title></a>, Zenodo (YYYY), and <a href="<github-url>">Lean formalization &amp; verifier</a>.
  ```
- **`FORMULA`:**
  ```text
  From _Jon McBee_, Mmm DD YYYY: (Start)
  T(n,k) = ... for k >= ... and n > ...
  T(n,k) = ...
  (End)
  ```
- **`CROSSREFS`:**
  ```text
  Main diagonal is Axxxxxx.
  Columns 1..m are Axxxxxx, Ayyyyyy, ...
  ```

### Child Column or Diagonal Entry (Minimal Pointer)
- **`CROSSREFS`** (moved from `COMMENTS` if still there):
  ```text
  Column k of Axxxxxx.
  ```
  *(or `Diagonal of Axxxxxx.`)*
- **`FORMULA`** (added directly below the existing `Empirical:` or `Conjectures from ...` block):
  ```text
  The above empirical formula is correct. See Axxxxxx. - _Jon McBee_, Mmm DD YYYY
  ```
  *(or for a diagonal conjecture block, if a short proved recurrence adds clarity):*
  ```text
  From _Jon McBee_, Mmm DD YYYY: (Start)
  The above conjecture is correct. See Axxxxxx.
  a(n) = ... for n > ... (End)
  ```
- **Leave `COMMENTS` and `LINKS` untouched** (except moving the column/diagonal
  pointer to `CROSSREFS`).

## 4. Browser Submission & Review Etiquette

1. **Always get user confirmation before submitting/posting** edits or public
   discussion comments on `oeis.org`.
2. **Save vs. Propose:** Clicking `Save Changes` leaves a draft in `editing`
   status. Inspect the cumulative diff on `https://oeis.org/draft/Axxxxxx`,
   then click `These changes are ready for review by an OEIS Editor.` to set
   status to `proposed`.
3. **Never interrupt an active editor:** If a draft was just switched to
   `editing` by an Associate Editor, wait—they are actively reviewing/polishing
   it. Do not click propose or save over their edit.
4. **Respect the two-editor approval rule:** Once an Associate Editor edits and
   re-proposes your draft, a *second* editor must click final approval. Do not
   re-edit a `proposed` draft for minor tweaks (which knocks it back to
   `editing` and resets its queue position).
5. **Withdrawing a draft (non-editors):** Regular contributors have no
   Withdraw/Abandon button on OEIS. Do **not** manually blank out fields to
   revert; post a short note in the Discussion box (`Add note to discussion.`)
   asking an editor to undo/discard the draft:
   ```text
   Agreed -- please go ahead and undo/discard this draft so the results and links stay centralized in Axxxxxx.
   ```
6. **Keep Pink Box discussions concise:** Keep notes in the *"Discussion of
   this draft"* box short, factual, and collaborative to avoid long
   back-and-forth threads (which OEIS editors refer to as "War and Peace"
   submissions).

## 5. Official OEIS Wiki References

Consult these authoritative pages for edge cases (`OFFSET`, `KEYWORD`, b-files,
or new sequence allocations):
- Style Sheet: https://oeis.org/wiki/Style_Sheet
- Contribution Process: https://oeis.org/wiki/Overview_of_the_contribution_process
- Keywords Guide: https://oeis.org/wiki/Clear-cut_examples_of_keywords
- Associate Editor Guidelines: https://oeis.org/wiki/Instructions_For_Associate_Editors
