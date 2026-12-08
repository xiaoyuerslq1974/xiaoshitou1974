---
name: book-note-popular-en
description: Rewrite nonfiction reading notes into a plain-English reader's guide for students and general readers, following the 1.0 ten-section structure and producing md/html/pdf three-file deliverables. Use when the user says "make a plain-English version of this book", "turn these notes into a guide a student can read", "rewrite reading notes for a general audience", "plain-English reading notes", "reader-friendly book guide", or "导读笔记 in English". Trigger words: plain English, student edition, reader's guide, rewrite reading notes, readable notes.
agent_created: true
---

# Plain-English Reading Notes (1.0 Architecture)

## Purpose

Turn research-style reading notes (whole-book recap / concept map / argument check / verified-text notes) into a **reader-friendly study guide** for students and general readers. The goal is a balance of "understand the book, can use it, and enjoy reading it" — neither a test-prep cram sheet nor a graduate-seminar commentary.

This architecture was refined over four rounds using an English nonfiction sample and locked as **version 1.0** on 2026-12-08. It is the standard template for batch-converting a reading list into plain-English guides.

## Preconditions

- Work from a **verified authoritative text** where possible (scholarly edition, publisher text, or Project Gutenberg). Quotes must be word-for-word reliable. If the only source is a paraphrase, treat it as paraphrase — never pass it off as the author's original words.
- Confirm the output directory (default: `reading-notes-plain/` under the project root).
- One book per file, named `BookTitle-reading-notes-plain.md`.

## The 1.0 Architecture: Ten-Section Template

| No. | Section | Role | Key points |
|---|---|---|---|
| 1 | The Book in One Paragraph (Read This First) | Give the skeleton up front | One paragraph states the book's answer and its logic, so the reader knows whether it is worth reading |
| 2 | Author and Context: What Kind of Book Is This, and Who Wrote It | Set the scene | Author, writing background, field/era backdrop; flag that core concepts are *ideal types*, not stereotypes |
| 3 | Five-Minute Read: The One Causal Chain Behind the Whole Book | The logic chain | One causal chain strings the whole book together; mark the backbone chapters |
| 4 | Core Concepts Dictionary (Plain English + Everyday Examples) | Make concepts concrete | Each term gets a plain-English gloss and a life example or analogy |
| 5 | Chapter Map: Follow the Book's Own Order, Not Just the "Highlights" | Reading route | One line per chapter in original order; **no star ratings** — use "Core chapter / Close read / Background" |
| 6 | The N Lines Worth Remembering (Verbatim, Safe to Quote) | Golden lines | Verbatim quote + book page number + one plain-English gloss; list items containing [Original] auto-render as quote cards |
| 7 | What the Book Gets Right — and Where to Push Back | Strengths + limits | State the value, then flag the boundaries, to build a sense of critical distance |
| 8 | When a Classic Meets Today: Making It Live | Dialogue with today | Land the ideas in contemporary phenomena + literary cross-checks + further reading |
| 9 | After Reading: A Few Questions to Sit With | Spark reflection | About 3 open questions; no field research or assignments required |
| 10 | How to Read This Book (A Suggested Path) | Tiered routes | Skim path / deep path for readers with different backgrounds |

The blank skeleton is in `assets/note-template.md`.

## Key Design Decisions (must follow when rewriting)

1. **Verbatim iron rule**: every "Original" line must be taken word-for-word from the verified text, with a book page number. Never invent a quote or dress up a paraphrase as one.
2. **Check scholarly summaries**: when a scholar's label (e.g. "cultural lag") is not the author's own wording, do not pass the label off as a quote — use the author's own sentence instead.
3. **No test-prep framing**: no "book report", "essay prompt", "will be on the exam", "high-frequency topic", or "guaranteed full marks" language.
4. **No workflow traces**: no OCR, collation notes, PDF page order, archive links, or self-check lines in the output.
5. **Plain English, not jargon**: remove academic jargon; if a technical term is unavoidable, explain it immediately with an everyday example. Keep sentences readable.
6. **Textual appreciation**: add a "read it aloud" style cue so readers feel the rhythm and craft of the prose.
7. **Dialogue with today**: use contemporary phenomena to make the classic land, and give 1–2 further-reading titles.
8. **Lead with the summary**: drop any "this edition was prepared for..." editor's note; open directly with "The Book in One Paragraph" + a reading prompt.
9. **Three-file format**: md (source) + html (browser reading) + pdf (print and share).

## Workflow

### 1. Read the source notes
Read the verified-text notes in full. Extract: positioning, logic chain, core concepts, verified quotes, chapter structure, and evaluation. Copy every golden line verbatim from the verified text and check the page number.

### 2. Write against the ten-section template
- Copy `assets/note-template.md` as the skeleton and fill section by section.
- Rewrite in plain English; pair each term with a life example.
- Use `references/version-1.0.md` to calibrate the tone (richer than a summary, never academic).
- After drafting, regex-check: no leftover workflow words ("OCR", "collation", "archive", "self-check"); no test-prep framing ("exam", "essay prompt", "book report").

### 3. Generate the HTML
```
python scripts/md_to_html.py "BookTitle-reading-notes-plain.md" "BookTitle-reading-notes-plain.html" --title "BookTitle · Plain Edition"
```
(The script sits in the skill's `scripts/` folder; pure standard library, no packages needed.)

### 4. Generate the PDF (headless browser)
Any headless Chrome/Edge build can print HTML to PDF. Example:
```
CHROME="/path/to/chrome"            # or msedge.exe on Windows
OUT="./reading-notes-plain/BookTitle-reading-notes-plain.pdf"
"$CHROME" --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$OUT" "file://./reading-notes-plain/BookTitle-reading-notes-plain.html"
```
Verify page count and text layer with pypdfium2: `len(PdfDocument(f))` and a non-empty `get_textpage().get_text_range()` on page 1.

### 5. Present and archive
Use present_files to show the HTML (interactive preview) + PDF (print-ready) together. For a fixed version, keep a three-file snapshot plus a version note under `reading-notes-plain/versions/vX.X/`.

## Quality Checklist

- [ ] Ten sections present (section count may flex by book, but summary / author-context / fast read / dictionary / golden lines / evaluation / dialogue-with-today are required)
- [ ] Every "Original" line is verbatim from the verified text, with a book page number
- [ ] No test-prep framing (book report / essay prompt / exam language)
- [ ] No workflow traces (OCR / collation / archive / self-check)
- [ ] Plain English throughout, jargon explained on first use
- [ ] Chapter map has no star ratings, uses "Core chapter / Close read / Background"
- [ ] HTML tables and quote cards render correctly; PDF text layer is present
- [ ] md/html/pdf three-file set is complete

## Resources

- `scripts/md_to_html.py`: md → styled HTML (generic script, custom title supported)
- `assets/note-template.md`: ten-section plain-English skeleton
- `references/version-1.0.md`: version 1.0 note (positioning, structure, design decisions, lineage)

## Linkages

- Upstream: a verified authoritative text (scholarly edition / publisher text / Project Gutenberg) plus any prior research-style notes — this skill consumes them. If the source is a scan, verify quotes with OCR first; otherwise no OCR step is needed for standard English texts.
- Output: the md/html/pdf three-file set under `reading-notes-plain/`
- Versioning: after a draft is approved, archive a snapshot under `versions/vX.X/` as the baseline for batch work
