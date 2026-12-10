# What changed in v1.2 (from v1.1)

v1.1 gave us the architecture and a batch builder. v1.2 is about **surviving a large
batch without hand-fixing quotes**. Nothing in the ten-section template or the two
tiers changed; this release is tooling and method.

## Why

Running batches 5–7 (30 books: Hardy/Eliot, American literature, Russian/French)
exposed two failure modes that v1.1 did not address:

1. **"Famous lines" remembered from memory fail the verbatim gate.** Especially for
   Russian and French classics, the in-library translation rewords every well-known
   line. Of the famous lines I wrote from memory for batch 7, only 1 of ~10 matched
   the actual text. Worse, hand-fixing each failed locator is an afternoon of work.
2. **An abridged edition hides under a full title.** *Anna Karenina* in the folder was
   31k words / 20 chapters — actually just PART ONE. It looks fine at a glance and
   would have produced a note describing a different book.

## What was added

- **`scripts/locate_quotes.py`** — the answer to failure mode 1. Write the remembered
  line; the script difflib-matches it to the real sentence in the source and prints a
  `REAL:` line. Copy the `REAL:` text, never the remembered one. This turned quote
  sourcing from "write → fail → hand-fix" into "write → locate → copy → pass".
- **`scripts/audit_texts.py`** — the answer to failure mode 2. Word count, chapter
  count and a tail sample per file. A tail that is a table of contents or cuts off
  mid-word flags a truncated or mis-assembled file; a word count far below the
  title's norm flags an abridgement. Run this before writing a single line of prose.
- **`scripts/check_quotes.py`** — moves the verbatim gate ahead of the slow PDF build.
  A pre-flight pass catches bad quotes in seconds instead of after rendering 30 PDFs.
- **`scripts/clean_quote_pool.py`** — dedupes a candidate pool and caps it to N lines
  per book, so a book neither repeats itself nor runs over the tier's golden-line band.
- **`references/batch-quote-pipeline.md`** — the assembled procedure in one place,
  with the two failure modes and the "never write a quote from memory" rule stated
  up front.

## What changed in existing docs

- `SKILL.md` batch workflow now references the new scripts and the pipeline doc,
  and clarifies the verify command (`--tier any --pdf`) and the low-word-count warning.
- `README.md` lists the four new scripts and the v1.2 stage order.

## Evidence (batches 5–7, 2026-12-10)

- 30 books shipped as md/html/pdf; 300 golden lines all passing the verbatim gate.
- Abridged *Anna Karenina* detected by the audit, replaced with the full Gutenberg
  text (350k words, 8 parts / 239 chapters); the abridged file archived.
- A late quality pass lifted the batch's word counts (a substantive "why read it /
  who it's for" note per book rather than padding).
- Final: 70/70 books passing structural + PDF text-layer verification.
