---
name: book-note-popular-en
description: Produce plain-English reader's guides ("Plain Edition" reading notes) for English classics — fiction and nonfiction — following the 1.0 ten-section architecture, with verbatim quote verification against Project Gutenberg texts, and md/html/pdf three-file output. Supports single-book drafting, JSON-driven batch production (100-book reading lists), non-novel genres (plays, poetry, philosophy), a full-library verification pass, and a searchable master-index deliverable. Use when the user says "make a plain-English version of this book", "English plain reading notes", "turn these notes into a guide a student can read", "batched English classics notes", "build a master index / reading index for my notes", or in Chinese "英文通俗版读书笔记", "英文版导读笔记", "世界名著英文笔记", "把这本书做成英文通俗版", "按标准版做下一批", "读书笔记总索引", "做一个索引库". Trigger words: plain English, student edition, reader's guide, plain edition, English reading notes, master index, 英文通俗版, 英文导读, 总索引.
agent_created: true
---

# Plain-English Reading Notes (v1.4.0)

## Purpose

Turn an English classic — novel, memoir, essay collection, or work of popular nonfiction — into a **reader-friendly study guide** for students and general readers. The target balance: "understand the book, can use it, and enjoy reading it" — neither a test-prep cram sheet nor a graduate-seminar commentary.

Three operating modes:

- **Single-book mode**: draft one guide by hand against the template (best for the first book of a new genre, or a book with unusual structure).
- **Batch mode**: drive a reading list through per-book JSON + `scripts/build_notes.py`, which renders md → html → pdf and refuses to emit a book whose quotes do not match the source text. This is how the 100-book list is produced.
- **Index/delivery mode**: once a library of notes exists, `scripts/build_master_index.py` turns the three-file sets into one self-contained, searchable HTML master index (plus a Markdown index), with **tag filtering** (difficulty / batch category / Chinese theme) and **reading progress** (per-book read toggle persisted in the browser, live progress bar), optionally assembling a shareable folder. See `references/genre-playbooks.md` §5.

## Preconditions

- Work from a **verified text**: Project Gutenberg plain text, a publisher text, or a scholarly edition. Quotes must be word-for-word.
- For batch work, the source `.txt` files live in one folder and each book's JSON records the exact filename.
- Output: one three-file set per book, named `BookTitle-reading-notes-plain.{md,html,pdf}`.
- **Sanity-check the text before writing** — see `references/gutenberg-workflow.md`. Half-texts, omnibus volumes, and chapter-count mismatches are the most common cause of a wasted draft.

## Two Output Tiers

| Tier | Words | Golden lines | PDF pages | Use |
|---|---|---|---|---|
| **Standard** (`标准版`) | 1,750–2,250 | 10 | 7–10 | Default for a 100-book batch; one book per sitting |
| **Deep** (`深度版`) | 2,800–3,600 | 12–15 | 12–16 | Flagship titles, first book of a series, or on request |

Both tiers use the same ten sections. Only density changes: the deep tier gets longer context paragraphs, more concept entries, and richer "when a classic meets today" material.

## The 1.0 Architecture: Ten-Section Template

| No. | Section | Role | Key points |
|---|---|---|---|
| 1 | The Book in One Paragraph | Skeleton up front | State what the book is, the problem it poses, the answer it gives, and what the reader gains. 150–250 words |
| 2 | Author and Context | Set the scene | Author, writing background, era; flag that the book's generalizations are *of their moment*, not eternal truth |
| 3 | Five-Minute Read | The causal chain | One chain (A → B → C → D) that carries the whole book; mark the backbone chapters |
| 4 | Core Concepts Dictionary | Make it concrete | Plain-English gloss + life example. For fiction, treat names, places, and recurring motifs as the "concepts" |
| 5 | Chapter Map | Reading route | One line per chapter in original order; **no star ratings** — use Core chapter / Close read / Background. Over 30 chapters: group by part or five per row, order unchanged |
| 6 | The N Lines Worth Remembering | Golden lines | Verbatim quote + locator + one plain-English gloss; `[Original]` list items auto-render as quote cards |
| 7 | What the Book Gets Right / Where to Push Back | Value + critical distance | Say what it does well, then flag the blind spots (empire, gender, class, science) without moralising |
| 8 | When a Classic Meets Today | Dialogue with today | Land it in a contemporary phenomenon + a literary cross-check + 1–2 further-reading titles |
| 9 | After Reading | Spark reflection | 3 open questions; no assignments, no exam prompts |
| 10 | How to Read This Book | Tiered routes | Skim path / deep path |

Blank skeleton: `assets/note-template.md`.

## Key Design Decisions (must follow)

1. **Verbatim iron rule, machine-checked.** Every `[Original]` line must appear in the source text after normalization (see below). `build_notes.py` blocks a book if any quote fails — do not hand-wave a failure by editing the quote until it passes; fix it against the actual text.
2. **Quote normalization** (applied to both quote and source): strip `_`/`*` markup; unify en/em dashes to `--` then collapse `--` to `-`; drop straight and curly quotes/apostrophes; drop `, . ! ? ; :`; collapse whitespace; lowercase. This exists because Gutenberg text wraps lines and mixes typographic conventions — it does **not** license paraphrase. Word order and wording must still match.
3. **Locator by chapter, not page.** Plain-text sources have no page numbers: use `*(Ch. 4)*`. Use `(p. 123)` only when working from a paginated edition.
4. **No test-prep framing**: no "book report", "essay prompt", "will be on the exam", "high-frequency topic".
5. **No workflow traces**: no OCR, collation, page-order, archive-link, or self-check lines in the output. The `Text used:` header line is the single allowed provenance note.
6. **Plain English, not jargon**: explain any unavoidable term with an everyday example on first use.
7. **Textual appreciation**: add a "read it aloud" cue so readers feel rhythm and craft, not just plot.
8. **Dialogue with today**: contemporary phenomenon + literary cross-check + further reading.
9. **Historical honesty for older books**: name the dated attitudes (imperialism in Haggard, racial language in Twain, gender norms in Alcott) in section 7 rather than silently editing them out — a guide that hides this teaches the wrong lesson.
10. **Three-file format**: md (source), html (browser), pdf (print/share).
11. **Long books get grouped chapter maps.** Above 30 chapters, group rows by part or five chapters at a time and label the range (`Ch. 12–16`); a 90-row table is unreadable and a 47-row one pushes the whole guide past its page band.

## Workflow

### A. Single-book mode

1. Read the source text (or the verified research notes) in full; extract positioning, chain, concepts, chapter structure, and candidate quotes.
2. Copy `assets/note-template.md`; fill section by section in plain English.
3. Generate HTML and PDF:
```
python scripts/md_to_html.py "Book-reading-notes-plain.md" "Book-reading-notes-plain.html" --title "Book · Plain Edition"
"$CHROME" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="out.pdf" "file:///.../Book-reading-notes-plain.html"
```
4. Verify with `scripts/verify_batch.py`, then present md/html/pdf.

### B. Batch mode

1. **Audit the texts** — chapter count, completeness, single-work vs omnibus, and above all **abridgement** (see `references/gutenberg-workflow.md`; run `scripts/audit_texts.py`). An abridged "retold" edition hiding under the full title is the batch-killer.
2. **Source the quotes from the text, never from memory** — see `references/batch-quote-pipeline.md`. The short version: write candidate lines → `scripts/locate_quotes.py` prints the real sentence → `scripts/clean_quote_pool.py` dedupes and caps → `scripts/check_quotes.py` gates. Only then build.
3. **Write one JSON per batch of books** (5–10 books per file is comfortable) following `references/book-json-schema.md`. Keep quote strings exactly as they appear in the source, minus line breaks.
4. **Build**:
```
python scripts/build_notes.py books_a.json books_b.json --src "D:/.../世界名著英文版" --out "D:/.../读书笔记英文版"
```
   - `--dry-run` checks quotes and word counts only, writes nothing.
   - `--no-pdf` skips PDF for a fast text pass.
   - A failing book prints `[QUOTE FAIL]` with the offending locator and is skipped; every other book still builds.
5. **Verify the batch**: `python scripts/verify_batch.py --dir "D:/.../读书笔记英文版" --tier any --pdf`. Words inside the tier band are a warning, not a failure; if a whole batch lands light, add a substantive "why read it / who it's for" note to section 8 rather than padding.
6. **Update the reading-list file** (`精选书单-100本.md`): mark the batch done, keep a running count so the next session knows where it stopped.

### C. Closing out a whole library

When all batches are done (e.g. the full 100-book list):

1. **Verify the entire folder, not just the last batch**:
   `python scripts/verify_batch.py --dir "<notes>" --tier any --pdf`. Require every
   book to pass (100/100). A failure means a missing file or a bad build.
2. **Build the master index** so readers have a front door:
   ```
   python scripts/build_master_index.py \
     --group "中文精读=<dir>:*-读书笔记_OCR增强版.md:cn" \
     --group "英文通俗=<dir>:*-reading-notes-plain.md:en" \
     --booklist "<dir>/精选书单-100本.md" \
     --cn-index "<dir>/大家小书-读书笔记总索引.md" \
     --out "<share-folder>" --copy
   ```
   Produces `00_总索引.html` (offline; search + group filter + tag chips + read-progress
   bar with localStorage) and `00_总索引.md`. `--booklist` feeds difficulty/category
   tags for English titles; `--cn-index` feeds theme tags for Chinese titles.
   `--copy` assembles the three-file sets into numbered folders for zipping/sharing.
3. **Genre & data checks**: for plays / poetry / philosophy, fill sections 3–5 per
   `references/genre-playbooks.md`; before the final build, run its data-quality
   trap table (Chinese in English fields, `a/an` typos, filename mismatch, key case).

## Publishing

The skill is public at `xiaoyuerslq1974/xiaoshitou1974` under `skills/book-note-popular-en/`.
Updating it means updating that subdirectory — not creating a repository. The full
procedure, the auth matrix (the WorkBuddy connector is read-only here) and the traps are
in `references/publishing.md`. Short version: device-flow code → `device_login.py` →
`gh_publish.py --repo xiaoshitou1974 --prefix skills/book-note-popular-en`.

Keep three copies byte-identical: the local skill folder, the zip in `D:/WorkBuddy技能库/`,
and the GitHub subdirectory.

## Quality Checklist

- [ ] Ten sections present (fuzzy-matched headings; all ten required in batch mode)
- [ ] Golden-line count inside the tier band; every line has a locator (`*(Ch. N)*` or `(p. N)`)
- [ ] Every golden line passes normalized verbatim check against the source
- [ ] Word count inside the tier band (1,750–2,250 standard / 2,800–3,600 deep; `verify_batch.py` allows a 100-word tolerance)
- [ ] No test-prep framing; no workflow traces
- [ ] Chapter map has no star ratings, uses Core chapter / Close read / Background
- [ ] At least two tables (concepts, chapter map) render; quote cards render
- [ ] PDF has a text layer and a page count inside the tier band
- [ ] Dated attitudes named in section 7, not scrubbed
- [ ] Non-novel genres: plays map by Act/Scene, poetry by poem/canto, philosophy by argument + term glossary (see `genre-playbooks.md`)
- [ ] No data-quality trap: no Chinese in an English field, no `a/an` typos, `file` matches a real source, all required keys present, key case consistent
- [ ] md/html/pdf three-file set complete; filename stem consistent
- [ ] (library close-out) whole folder passes `verify_batch.py --tier any --pdf`; master index built and every index link resolves
- [ ] (master index) every book carries its tags (difficulty/category for EN, theme for CN); read-progress toggle persists and the bar/percent update

## Resources

- `scripts/build_notes.py` — JSON → md → html → pdf batch builder with quote gating
- `scripts/verify_batch.py` — structural + density + PDF checks over a finished batch
- `scripts/audit_texts.py` — batch text integrity audit: word count, chapter count, tail, abridgement detection
- `scripts/locate_quotes.py` — famous-line → verbatim source sentence (difflib), for batch quote sourcing
- `scripts/check_quotes.py` — normalized verbatim gate over a book JSON against source texts
- `scripts/clean_quote_pool.py` — dedupe and cap a candidate quote pool to N per book
- `scripts/build_master_index.py` — scan note folders → self-contained searchable HTML index (tag filter + reading-progress bar) + Markdown index; `--copy` assembles a shareable library
- `scripts/md_to_html.py` — md → styled HTML (stdlib only; `[Original]` items become quote cards)
- `assets/note-template.md` — ten-section skeleton (fiction notes included)
- `assets/books-sample.json` — a minimal working book record
- `references/book-json-schema.md` — every field, with writing guidance
- `references/gutenberg-workflow.md` — text sourcing, integrity audit, heading vocabulary, common traps
- `references/batch-quote-pipeline.md` — the 10–30-book quote pipeline: audit → famous-line locate → pool → clean → gate, with the abridged-edition trap
- `references/genre-playbooks.md` — plays / poetry / philosophy section guidance, golden-line pool v2 filters, data-quality trap table, full-library verification, master-index deliverable
- `references/publishing.md` — how to push this skill to GitHub without a token paste
- `CHANGELOG.md` — what changed between versions
- `references/version-1.1.md` — what changed from 1.0 and why
- `references/version-1.2.md` — what changed from 1.1 and why
- `references/version-1.3.md` — what changed from 1.2 and why

## Linkages

- Upstream: Project Gutenberg / publisher text; optional research-style notes if they exist. Scanned sources need OCR verification first (`scan-pdf-ocr`).
- Sibling: `book-note-popular` (Chinese edition, same architecture).
- Downstream: reading-list files track progress; the three-file sets go to the reader's library folder.
