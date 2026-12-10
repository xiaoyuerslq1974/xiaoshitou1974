# Changelog

All notable changes to this skill. Dates are local (Asia/Shanghai).

## v1.4.0 — 2026-12-10

Makes the master index a study tool, not just a lookup table: tag filtering and
reading progress. Architecture, tiers and quote gate unchanged.

### Added
- `scripts/build_master_index.py` tag system: `--booklist` feeds English
  difficulty (A/B/C) + batch-category tags, `--cn-index` feeds Chinese theme tags
  (six buckets, whitelisted against the author tables). `norm_title` unifies
  quotes / accents / number words / `（…）` annotations; difflib fallback.
- Reading progress in the generated HTML: per-card read toggle, `localStorage`
  persistence, live progress bar + percent + read/unread stats, "unread only"
  filter, "clear progress" reset.
- Markdown index now lists tags per book.
- `references/version-1.4.md` — rationale and evidence.

### Changed
- `SKILL.md`: index mode, workflow C command (`--booklist` + `--cn-index`),
  resources, quality checklist.
- `references/genre-playbooks.md` §5 documents tags, progress, and index verification.

### Evidence
- 180-item library rebuilt: zero untagged / zero authorless; themes in six buckets
  (史学 18 / 文学 20 / 小说 14 / 文化 12 / 宗教 8 / 语言 8); EN difficulty 9A/48B/43C,
  every batch category exactly 10.
- Headless render + 12-book read simulation verified (bar 7%, cards struck, counts
  updated).

## v1.3.0 — 2026-12-10

A scope-and-delivery release driven by finishing the 100-book list (batches 8–10:
European classics, drama, thought) and building a master index for the whole
library. The ten-section architecture and both tiers are unchanged.

### Added
- `scripts/build_master_index.py` — turn one or more note folders into a single
  self-contained, searchable HTML master index (+ Markdown index); `--copy`
  assembles a shareable library folder. Pure stdlib. Verified on the real
  180-item library (40 CN + 40 POP + 100 EN).
- `references/genre-playbooks.md` — sections 3/4/5 for plays (Act/Scene,
  cast-as-concepts), poetry (per-poem rows), philosophy/political economy
  (argument chain + term glossary); the golden-line **pool-v2 filter**; a
  data-quality trap table; full-library verification; the master-index deliverable.
- `references/version-1.3.md` — rationale and evidence.

### Changed
- `SKILL.md`: new **Index/delivery mode**; new workflow **C. Closing out a whole
  library**; resources and quality checklist extended (non-novel, data traps,
  library close-out).
- `references/batch-quote-pipeline.md`: harvest stage now points at the pool-v2
  filter and the play/poetry/philosophy case.
- `README.md`: third mode, index script, new reference.

### Evidence
- Full library of 100 English books passed `verify_batch.py --tier any --pdf`
  as 100/100 after batches 8–10.
- Master index: 180 items, 140 three-format links all resolving; 502 files,
  35 MB assembled.

## v1.2.0 — 2026-12-10

A tooling release driven by the 30-book run (batches 5–7: Hardy/Eliot, American
literature, Russian/French). The prose architecture did not change; what changed is
how quotes are sourced and how texts are vetted, so a large batch survives in one pass.

### Added
- `scripts/audit_texts.py` — batch text integrity audit: word count, chapter count,
  tail sample and abridgement detection (flag a "retold" edition hiding under a full
  title before it poisons a whole batch).
- `scripts/locate_quotes.py` — famous-line → verbatim source sentence via difflib.
  Write the remembered line, get the real `REAL:` sentence back, copy that.
- `scripts/check_quotes.py` — normalized verbatim pre-flight gate over a book JSON,
  so quote failures are caught before the (slow) PDF build.
- `scripts/clean_quote_pool.py` — dedupe a candidate pool and cap to N per book.
- `references/batch-quote-pipeline.md` — the full 10–30-book quote procedure:
  audit → locate → harvest → pool → clean → gate → build, with the abridged-edition
  trap and the "never write a quote from memory" rule.
- `references/version-1.2.md` — rationale and evidence.

### Changed
- `SKILL.md` batch workflow now points at the four new scripts and the pipeline
  reference; verify step uses `--tier any --pdf` and explains that a low word count
  is a warning, to be fixed with a substantive "why read it" note rather than padding.
- `README.md` documents the pipeline scripts and the v1.2 stage order.

### Evidence
- 30 books (batches 5–7) shipped: 300 golden lines all passing the verbatim gate,
  abridged *Anna Karenina* (31k words) detected and replaced with the full text
  (350k words, 8 parts / 239 chapters), 70/70 passing final structural + PDF check.

## v1.1.1 — 2026-12-09

Documentation and template pass, driven by the batch-2 text audit and by publishing the
skill to GitHub.

### Added
- `references/publishing.md` — the publishing SOP: repo layout, an auth matrix (the
  WorkBuddy GitHub connector is read-only for this repo), device-flow procedure,
  `gh_publish.py` usage, verification steps, and a trap table.
- `CHANGELOG.md` (this file).

### Changed
- `assets/note-template.md`: header now states the tier; the chapter-map instruction
  covers long books (over 30 chapters → group by part or five per row, order unchanged)
  and warns that heading styles differ in every edition; a five-minute "before you write"
  audit was appended.
- `SKILL.md`: chapter-map row and design decision #11 cover long-book grouping; new
  Publishing section; resources list extended.

### Evidence
- Batch-2 audit of ten texts: nine different chapter-heading styles, one duplicate
  edition (Gulliver, 102k vs 105k words), one corrupt tail (Twenty Years After), two
  files without Gutenberg markers. Word counts and structure all verified before writing.

## v1.1 — 2026-12-09

**Scope widened from nonfiction to fiction + nonfiction.** Nine of the first ten
titles produced were novels, and v1.0's "nonfiction" framing did not fit them.

### Added
- `scripts/build_notes.py` — JSON → md → html → pdf batch builder with a hard quote
  gate: a book whose `[Original]` lines do not match the source text is skipped, the
  rest still build.
- `scripts/verify_batch.py` — structural checks over a finished batch: ten sections,
  golden-line count, word band, banned phrasing, table presence, PDF text layer and
  page band.
- `references/book-json-schema.md` — every field of a book record, with writing guidance.
- `references/gutenberg-workflow.md` — text sourcing, the five-minute completeness
  audit, and a real heading-vocabulary table (nine books, nine different heading styles).
- `assets/books-sample.json` — a trimmed working record.
- `LICENSE` (MIT), `.gitignore`.
- `references/version-1.1.md` — why v1.1 exists, with the evidence behind each number.

### Changed
- Two output tiers: standard 1,750–2,250 words / 10 golden lines / 7–10 pages;
  deep 2,800–3,600 words / 12–15 lines / 12–16 pages.
- Quote locators are chapter-based (`*(Ch. 4)*`) because Gutenberg plain text has no
  page numbers; page numbers only for paginated editions.
- Quote checking is normalized (markup, dashes, curly quotes, punctuation, case)
  before comparison, so wrapped lines and typographic variants no longer produce
  false failures.
- Chapter map: for books over 30 chapters, group rows by part or five chapters at a
  time while keeping the book's own order.
- `assets/note-template.md` gained a fiction-adaptation section (cast and motifs,
  causal-chain beats, dated attitudes).
- README now carries a Chinese quick-start and install note.

### Fixed
- Quote verification regex accepts both `*(Ch. 1)*` and `(Ch. 1)` — the deep edition
  of *Pride and Prejudice* used the bare form and failed a strict pattern.
- Word bands reconciled with what ten books actually weighed (two landed at 1,768 and
  1,778 words; the band starts at 1,750 with a tolerance in the verifier).

### Evidence
- 10 English titles shipped: 9 standard + 1 deep, all passing `verify_batch.py`
  (1,768–2,215 words standard, 3,831 words deep; 7–10 pages; 10 quotes standard,
  14 deep).
- 9 books dry-run through the builder with 100 % quote matches.

## v1.0 — 2026-12-08

- Initial ten-section architecture for plain-English reading notes, refined over four
  rounds from a research-style notes format.
- `assets/note-template.md` skeleton, `scripts/md_to_html.py` (stdlib-only converter;
  `[Original]` items render as quote cards).
- `references/version-1.0.md` — positioning, structure, design decisions, lineage.
