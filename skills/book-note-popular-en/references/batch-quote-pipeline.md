# Batch Quote Pipeline (参考手册)

For a 100-book list, the slowest and most failure-prone step is not writing the prose —
it is getting ten quotes per book that are **verbatim in the source**. This is the
procedure that got 30 books through in one pass with zero quote failures. Follow it and
you will not spend an afternoon hand-fixing quotes one locator at a time.

The core principle: **never write a quote from memory.** A remembered "famous line" is
the single biggest source of failed quotes, because translations and editions reword it.
You have two legitimate sources of a quote, and only two:

1. A sentence you copied out of the actual text file.
2. The `REAL:` line that `scripts/locate_quotes.py` prints for you.

Everything else fails the verbatim gate. Treat a memory-sourced quote as a bug.

## The pipeline

```
audit_texts.py  →  locate_quotes.py  →  (harvest, optional)  →  clean_quote_pool.py  →  check_quotes.py  →  build_notes.py
   completeness      real sentence         candidate lines        dedupe + cap N        pre-flight gate      final build
```

Each stage is a script in `scripts/`. You can enter the pipeline at whichever stage the
material allows, but always run `check_quotes.py` before `build_notes.py`.

### Stage 0 — audit the texts (`audit_texts.py`)

Before writing anything, confirm the files are the **full** work. The batch-killer is an
abridged "retold for young readers" edition sitting in the folder under the full title.
It passes a word-count glance and then produces a note that describes a different book.

```
python scripts/audit_texts.py --src "D:/.../世界名著英文版" --list files.tsv
```

Read the **tail** column. A tail that is a table of contents, an advertisement, or a
sentence cut mid-word means the file is truncated or mis-assembled. Then compare each
word count against what the title should be:

- A 19th-century triple-decker runs 150k–350k words. A 30k–40k-word file called
  *Anna Karenina* is an abridgement, full stop.
- `chapters = 0` is **not** automatically a problem — some editions use "BOOK THE FIRST"
  or bare roman numerals. Confirm by spot-reading the body, not by trusting the regex.
- A tail that reads "the manuscript comes abruptly to an end" can be authentic
  (*Dead Souls* is genuinely unfinished). Check the title's publication history.

When you find an abridged file: move it to a `_缩写本备份/` (abridged-backup) subfolder,
download the full text from Project Gutenberg, and re-audit. Do not "work with what's
there" — a note on an abridgement is wrong even if it passes every mechanical check.

### Stage 1 — locate the real sentence (`locate_quotes.py`)

Write the lines you *think* are the book's great quotes into a JSON, then let the tool
find the true wording:

```json
{ "Middlemarch(米德尔马契).txt": [
    "The growing good of the world is partly dependent on unhistoric acts.",
    "a line you half-remember but are not sure of"
] }
```

```
python scripts/locate_quotes.py candidates.json --src "D:/.../世界名著英文版"
```

Output per line is either `EXACT :` (use it as-is) or `TRY(0.87) :` followed by
`REAL: <sentence>` — **copy the REAL sentence**, never the remembered one. A `TRY` score
below \~0.55 usually means the line is not in this edition at all; drop it and pick a
different quote rather than forcing a near-match.

This stage is why the batch works. It converts "I remember this quote" into "here is the
exact sentence, and here is the score telling me how close my memory was."

### Stage 2 — harvest candidate sentences (optional)

When you do not have famous lines to start from (obscure titles, or editions whose
wording you do not know), pull candidate sentences straight from the text by keyword.
Any simple harvester works — the rule is the output feeds Stage 3, not Stage 4, because
harvested sentences are unvetted fragments that need dedupe and a human read.

Harvest tips learned the hard way:
- Skip sentences whose first character is a quote mark — they are dialogue fragments.
- Prefer 40–300 characters; shorter is a fragment, longer is a paragraph.
- A candidate is only usable if you can say, in one line, *why it matters* — if you
  cannot, it is not a golden line, it is just a sentence.

For plays, poetry, and philosophical/translated works — where remembered famous
lines rarely survive the verbatim gate — start from a harvested pool rather than
memory, and apply the fuller **pool-v2 filter** (drop headings, dialogue, front/back
matter, stage directions; keep the 40–300 char window) in `genre-playbooks.md` §2.
For plays you will usually hand-pick a few short attributed lines instead, then
re-check them with `check_quotes.py`.

### Stage 3 — dedupe and cap (`clean_quote_pool.py`)

Pools over-collect: the same sentence twice, or a short line that is a prefix of a longer
one. Clean and cap:

```
python scripts/clean_quote_pool.py quotes_pool_i.json --keep 10
```

It writes `quotes_final_i.json`, removing exact duplicates and near-duplicate prefixes,
capping at `--keep` per book, and printing any book that came up **short** of the cap —
those are the books you still need more candidates for. Do not proceed to build with a
short book; either add candidates or lower that book's tier.

### Stage 4 — pre-flight gate (`check_quotes.py`)

Before the (slow) build, check every quote against its source and print the closest real
sentence for each miss:

```
python scripts/check_quotes.py books_i.json books_j.json books_k.json --src "D:/.../世界名著英文版"
```

Exit code is 0 only when everything matches. Fix each `MISS` by replacing the quote with
the printed `closest` line, then re-run. This is the same normalization `build_notes.py`
uses, so a clean pre-flight guarantees the build gate will pass. Running the pre-flight
across many JSON files at once is far cheaper than letting the build fail book by book.

### Stage 5 — build (`build_notes.py`)

Only now build. `build_notes.py` re-checks quotes as a final gate and refuses to emit a
book with a failing quote — that second check is deliberate redundancy, not a reason to
skip the pre-flight.

## Normalization contract (shared by every stage)

All four quote tools use the identical `norm()` so their verdicts agree:

- strip `_` and `*` markup
- unify en/em dash (`–`, `—`) to `--`, then collapse `--` to `-`
- drop straight and curly quotes/apostrophes
- drop `, . ! ? ; :`
- collapse whitespace, strip, lowercase

This exists because Gutenberg wraps lines and mixes typographic conventions. It does
**not** license paraphrase: word order and wording must still match. If a quote fails
after normalization, the quote is wrong — fix the quote, never weaken `norm()`.

## Word-count floor

The standard tier is 1,750–2,250 words. A batch written fast often lands at 1,300–1,500
and every book is flagged `outside 1500-4000` as a **warning** (still `PASS`). Warnings do
not block a build, but thirty thin books is a quality problem, not a pass.

Fix it with substance, not filler. The reliable move is one extra paragraph in section 8
("When a Classic Meets Today") answering: *why read this now, and who is it for?* About
100 words, concrete, naming a real reader and a real contemporary situation. That single
paragraph brings most books into band without padding and is the most useful part of the
guide for a general reader.
