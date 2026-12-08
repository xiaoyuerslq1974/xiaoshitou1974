# book-note-popular-en

A WorkBuddy skill that rewrites research-style reading notes into a **plain-English reader's guide** for students and general readers. It is the English counterpart of `book-note-popular`, carrying the same 1.0 ten-section architecture with China-specific examples swapped for general-reader ones.

## What it produces

For each nonfiction book, a three-file set under `reading-notes-plain/`:

- `.md` — the editable source
- `.html` — styled, browser-readable page
- `.pdf` — print-ready and shareable

## The ten sections

1. The Book in One Paragraph (Read This First)
2. Author and Context: What Kind of Book Is This, and Who Wrote It
3. Five-Minute Read: The One Causal Chain Behind the Whole Book
4. Core Concepts Dictionary (Plain English + Everyday Examples)
5. Chapter Map: Follow the Book's Own Order, Not Just the "Highlights"
6. The N Lines Worth Remembering (Verbatim, Safe to Quote)
7. What the Book Gets Right — and Where to Push Back
8. When a Classic Meets Today: Making It Live
9. After Reading: A Few Questions to Sit With
10. How to Read This Book (A Suggested Path)

## Files

- `SKILL.md` — the skill definition (frontmatter, purpose, architecture, decisions, workflow, checklist)
- `assets/note-template.md` — blank ten-section skeleton
- `references/version-1.0.md` — version 1.0 note and lineage
- `scripts/md_to_html.py` — stdlib-only md → HTML converter; list items containing `[Original]` render as golden-line cards

## Design principles

- Verbatim quotes only, always with a page number; paraphrases never posed as originals
- Plain English over jargon; no test-prep framing; no workflow traces in the output
- Reader-friendly, print-ready, and consistent across a batch of books

## Trigger phrases

"make a plain-English version of this book", "turn these notes into a guide a student can read", "plain-English reading notes", "reader-friendly book guide".
