# Version 1.1 Note — from an editorial spec to a production line

> Supersedes 1.0 (2026-12-08). Revised 2026-12-09 after ten English titles were produced in one sitting.

## Why 1.1 exists

Version 1.0 described **how to write one guide well**: nonfiction, hand-drafted, quotes located by page number, quality judged by a human checklist. That was enough for a single sample. Then the job changed shape: a 100-title reading list of mostly **novels**, driven by plain-text sources with no page numbers, produced in batches of ten.

Ten books of evidence exposed four problems:

1. **Genre mismatch.** 1.0's description said "nonfiction" — but nine of the first ten titles were novels. Fiction needs different section-4 content (people, places, motifs rather than concepts), a plot-beat chapter map, and explicit handling of dated attitudes.
2. **No page numbers to cite.** Gutenberg texts give chapters, not pages. Every quote had to be re-located by chapter, and 1.0's advice ("with a book page number") was unimplementable.
3. **Verification was manual and unreliable.** Quotes broke on curly vs straight quotes, em dashes, `_italic_` markup, and line-wrapped hyphenation — failures that a human eye misses at book ten of a batch. The fix was a normalizer plus a hard build gate.
4. **No batch machinery.** 1.0 had a template and a converter but no way to express "here are ten books' worth of content" or to tell, at a glance, whether a finished batch was structurally sound.

## What changed

| Area | 1.0 | 1.1 |
|---|---|---|
| Scope | Nonfiction | Fiction and nonfiction, with fiction-specific guidance |
| Output tiers | One size | Standard (1,750–2,250 w, 10 quotes, 7–10 pp) and Deep (2,800–3,600 w, 12–15 quotes, 12–16 pp) |
| Quote locator | Book page number | `*(Ch. N)*` from plain text; page numbers only for paginated editions |
| Quote verification | Human check | `norm()` normalization + build gate that skips any book with an unmatched quote |
| Production | One book at a time | JSON records → `build_notes.py` (md → html → pdf) → `verify_batch.py` |
| Quality checklist | Qualitative | Quantitative bands for words, quotes, pages, tables, plus banned-phrase regexes |
| Text sourcing | "verified authoritative text" | Concrete Gutenberg audit: half-texts, wrong-work files, omnibus volumes |
| Progress | none | Reading-list file marks each finished batch |

## What did not change

- The ten-section architecture, in the same order, with the same purposes.
- The verbatim iron rule, the ban on test-prep framing, the ban on workflow traces.
- The tone target: plain enough for a bright fifteen-year-old, honest enough for an adult.
- "Textual appreciation" (read it aloud) and "when a classic meets today" (contemporary hook + literary cross-check + further reading).

## Evidence behind the numbers

- Standard tier calibrated on nine novels built in one batch: word counts clustered 1,800–2,200, PDFs 7–10 pages at 12pt with the skill's print CSS, ten quotes each.
- Deep tier calibrated on *Pride and Prejudice*: ~3,000 words, 14 quotes, 15 pages.
- Normalization rules were derived by fixing real failures: seven quotes broke on dash/quote differences, four on case and punctuation, one on `_emphasis_` markup.

## Known limits

- The gate proves a quote exists in the text; it cannot prove the **gloss** is right, or that two sentences were not stitched together. Read each quote once by eye.
- Chapter maps for books without headings (some epistolary and modernist novels) need hand-built divisions.
- Poetry, drama, and heavily annotated editions are out of scope; they need their own locator scheme.

## Archive

`book-note-popular-en-v1.1.zip` in `D:\WorkBuddy技能库\` — SKILL.md, README, scripts (`build_notes.py`, `verify_batch.py`, `md_to_html.py`), assets (template, sample JSON), references (schema, Gutenberg workflow, this note, 1.0 note).
