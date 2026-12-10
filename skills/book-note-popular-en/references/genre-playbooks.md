# Genre Playbooks & Data-Quality Traps (参考手册)

The ten-section template was designed for novels. Roughly a third of a 100-book
list is not a novel: plays, poetry, philosophical and political nonfiction, and
essays. Forcing those into a novel-shaped "chapter map / cast dictionary" produces
a thin, wrong guide. This note records how batches 8–10 (European classics,
drama, thought) were handled, plus the data traps that cost the most time.

## 1. Non-novel genres

Keep all ten sections. Change what fills sections 3, 4 and 5.

### Plays (Six Shakespeare plays, *A Doll's House*, *Pygmalion*)
- **Section 3 (Five-Minute Read)**: the causal chain is the dramatic arc — the
  inciting situation, the turning point, the reversal, the resolution — stated as
  A → B → C → D, same as a novel.
- **Section 4 (Concepts Dictionary)**: treat the **cast as "concepts"** (who each
  person is + the one human tendency they embody) and note 2–4 recurring motifs.
- **Section 5 (Chapter Map)**: use **Act / Scene**, in the playwright's own order.
  Label each with Core chapter / Close read / Background the same way. Do NOT do a
  line-by-line gloss — that turns the guide into a study edition.
- **Section 6 (Golden Lines)**: dialogue is the natural quote source. Because the
  quote pool filter (below) drops lines starting with a quote mark, hand-select a
  few short, attributed lines from the text for plays and re-check them with
  `check_quotes.py`.

### Poetry (*Aesop's Fables*, verse narratives)
- **Section 5**: one row per poem / fable / canto, in order, with a one-line "what
  it says". For a long poem, group by book or movement (same >30 rule as novels).
- **Section 4**: the "concepts" are recurring images, meters, and symbols.
- Read one key passage closely in section 3 or 6 — a paragraph on how a line
  works (rhythm, enjambment, irony) — instead of attempting a full paraphrase.

### Philosophy / political / economic nonfiction (*Wealth of Nations*, *Meditations*, *On Liberty*, *The Social Contract*, *Bacon's Essays*)
- **Section 3**: the chain is the **argument**, not a plot: premise → reasoning →
  conclusion → what the author wants changed.
- **Section 4**: this is the most important section — define 5–8 terms in plain
  English, each with a modern example (e.g. "invisible hand", "general will",
  "separation of powers").
- **Section 5**: map by **book / chapter / part / essay**, using the work's own
  structure and labels.
- **Section 7 (Push Back)**: name what the argument gets right and where its
  historical limits are (e.g. Adam Smith's era, Rousseau's assumptions) — the
  "dated attitudes" rule applies to thought as much as to fiction.

## 2. Golden-line pool v2: filtering harvested candidates

When famous lines are unavailable (obscure translation, drama, poetry, thought),
harvest candidate sentences straight from the text (Stage 2 of
`batch-quote-pipeline.md`). Raw harvest over-collects junk. A v2 filter removed
the following before the pool reached the books — reuse these rules:

- Drop **headings and chapter markers** (short all-caps or "CHAPTER ..." lines).
- Drop **dialogue fragments** (line begins with a quote mark). For plays, exempt
  and hand-pick instead (see above).
- Drop **front/back matter**: Gutenberg headers, table-of-contents lines, footnotes,
  publisher ads, "End of the Project Gutenberg ..." boilerplate.
- Drop **stage directions** and italic scene instructions (`[*...*]`, or lines in
  brackets).
- Length window: keep ~40–300 characters. Shorter is a fragment; longer is a
  paragraph, not a golden line.
- Final human test: can you write one line on *why it matters*? If not, it is just
  a sentence, not a golden line.

The filtered pool then goes through `clean_quote_pool.py` (dedupe + cap N) and
`check_quotes.py` (verbatim gate) exactly as in the standard pipeline.

## 3. Data-quality traps (costly, easy to prevent)

These are provenance/packaging errors — the prose can be perfect and the book
still ships wrong. Check them before the final build.

| Trap | Symptom | Fix |
|---|---|---|
| Chinese text in an English field | a `title` or `quote` value contains Chinese characters | Move Chinese to a separate `zh` field; keep `title` ASCII |
| Article typos | `a argument`, `a archive`, `a honest man` | `an` before vowel sounds; spell-check the JSON values |
| Wrong book title / filename | *Sister Carrie* saved under a wrong stem | The JSON `file` must match an actual source filename; assert existence |
| Missing required fields | a book record (e.g. a Manifesto) missing 5 fields | Validate every required key before build; `book-json-schema.md` is the contract |
| Key case mismatch | `Author` vs `author`, `Quotes` vs `quotes` | Use one canonical schema; the builder reads exact keys |
| Word count light | whole batch lands at 1,300–1,600 words | Add a substantive "why read it / who it's for" paragraph to section 8 (~100 words each) rather than padding |
| A book silently skipped | fewer books built than in the JSON | `build_notes.py` prints `[QUOTE FAIL]` — read its output, never assume all built |

Rule of thumb: the source audit (`audit_texts.py`) protects the input, the quote
gate protects the quotes, and this table protects the **metadata around** them.
All three are needed for a clean run.

## 4. Final full-library verification

After all batches are built, verify the entire output folder in one pass, not just
the latest batch:

```
python scripts/verify_batch.py --dir "D:/.../读书笔记英文版" --tier any --pdf
```

- `--tier any` accepts both tiers in one mixed folder.
- `--pdf` checks the text layer and page band of every PDF.
- Require **all** books to pass (e.g. 100/100). A single failing book means a
  missing file or a bad build — fix and re-verify before declaring done.
- Then update the reading-list file (`精选书单-100本.md`) with the final status and
  a running count, so the next session knows the library is complete.

## 5. Deliverable: the master index

When the library is complete, run `scripts/build_master_index.py` to turn the
three-file sets into one self-contained, searchable HTML index (with a Markdown
version and optional `--copy` library assembly). Beyond search and group tabs, the
index carries:

- **Tag filtering** — difficulty (A/B/C, colour-coded), batch category (from the
  reading-list `## 第 N 批 · <category>` headers), and Chinese theme (from the
  master index theme table, normalised to the six buckets). Tags come from
  `--booklist` and `--cn-index`; a book with no match simply shows no tags.
- **Reading progress** — each card has a read/unread toggle; state is stored in the
  browser's `localStorage` (`reading-progress-v1`), so it persists per device with
  no server. A live bar shows read / total / percent, and "unread only" filters the
  grid. There is a "clear progress" reset.

The Markdown index lists every book with its tags for plain-text browsing.

Verification for the index itself: render it headless and check (1) progress bar and
stat cards appear, (2) tag chips render per dimension, (3) toggling a few books
updates the bar and strikes the cards. Data-level check: every book should carry its
tags and author — zero untagged / zero authorless is the target.
