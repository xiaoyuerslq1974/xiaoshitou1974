<p align="right"><a href="README.md">中文</a> ｜ <b>English</b></p>

<p align="center">
  <img src="docs/logo.png" alt="Xiaoshitou AI Studio" width="560">
</p>

<p align="center"><b>Three open-source skills that turn any book into a guide a student can actually read.</b><br>
Plus the output: 180 reading guides (80 Chinese, 100 English classics), ten sections each, every quotation checked word for word against the source.</p>

> By **Xiaoshitou AI Studio** — little by little, done properly.

---

# Xiaoshitou Notes Library

Forty Chinese classics, forty plain-Chinese companions to them, and one hundred English classics in plain English. Each one is written as a "know what this book is about before you open it" guide. Every quotation was checked against the actual text, not recalled from memory.

- 📚 **The guides** (180 PDFs): Baidu Netdisk, link below
- 🧰 **The tools** (three skills): in this repository, clone and run
- 🌐 **Site** (Chinese, with an [English page](https://xiaoyuerslq1974.github.io/xiaoshitou1974/en.html)): [xiaoyuerslq1974.github.io/xiaoshitou1974](https://xiaoyuerslq1974.github.io/xiaoshitou1974/)
- ✍️ **Process notes** (Chinese): [how the guides were made](https://xiaoyuerslq1974.github.io/xiaoshitou1974/article.html), and [how 4,800 quotations were verified](https://xiaoyuerslq1974.github.io/xiaoshitou1974/article-verify.html)

![Index page](docs/index.png)

---

## What the library contains

| Collection | Count | What it is |
|---|---|---|
| Dajia Xiaoshu · close reading | 40 | The Beijing Publishing House "small books by great scholars" series — Fei Xiaotong on rural China, Zhu Ziqing on the classics, Gu Jiegang on how to study history, Wang Li on poetic form. One slim volume, one doorway into a discipline. Chapter by chapter, with quotations and page numbers. |
| Plain-Chinese edition | 40 | The same forty books, retold: jargon unpacked, background filled in, every section landing on "what does this actually mean", ending with "why read it today, and who is it for". |
| Plain-English edition | 100 | Chinese-English facing guides to world classics, built in ten themed batches, each tagged A / B / C for difficulty. Novels, plays, poetry and philosophy, each handled in its own idiom. |

**Ten sections, every book:** what the book is about · who is speaking · how the story or argument moves · key characters or concepts · language and style · three passages read closely · what it was answering at the time · how to read it today · common misreadings · where to go next.

**Difficulty:** `A` readable in high school · `B` around CET-4 · `C` takes some patience.

### Index page

Each package includes `00_总索引.html`, a single file that works offline:

- search by title, original title or author
- filter by collection, theme, difficulty or batch, stacking filters
- click the circle next to a title to mark it read; the progress bar updates and is stored in your browser

![Intro page](docs/intro.png)

---

## Getting the guides

**Baidu Netdisk** (180 PDFs, about 36 MB, index included)

> Link: https://pan.baidu.com/netdisk/share?surl=32Spj0htU8Caaoc_hv6Kyg
> Code: `sd77` · valid permanently

Unzip, open `00_总索引.html`, and the whole library is navigable by category. Pick a single PDF if that is all you need — phone, laptop, or printed for margin notes.

---

## The three skills

Everything under `skills/` is the toolchain that produced these guides. Pure Python standard library, no third-party packages.

| Skill | What it does |
|---|---|
| [`book-note-popular-en`](skills/book-note-popular-en/) | Plain-English guides to English classics. JSON-driven batch production, verbatim quotation checks, PDF output; comes with a 10–100 book pipeline. |
| [`book-note-popular`](skills/book-note-popular/) | Plain-Chinese guides to Chinese books. Same ten-section architecture, for a single book or a whole library: a ledger for progress, two independent quotation checks, a six-dimension searchable index. All 160 world classics were produced this way. |
| [`github-access-assistant`](skills/github-access-assistant/) | Publishing to GitHub from a network where `github.com` is unreliable and no PAT exists: device-code login, per-domain proxy, Git Data API commits, read-back verification. |

### Install

```bash
git clone https://github.com/xiaoyuerslq1974/xiaoshitou1974.git
cp -r xiaoshitou1974/skills/book-note-popular-en ~/.workbuddy/skills/
```

Once installed, asking WorkBuddy to "do the next batch of plain-English notes" runs the pipeline.

### The hard rule: a quotation must match the source word for word

The most common failure in batch work is writing down a "famous line" from memory — a line that comes from another book, another translation, or nowhere at all. The English pipeline handles it in five steps:

1. `audit_texts.py` checks the source first — word count, chapter count, whether the ending is intact — and specifically hunts for **abridged editions** (this step saved *Jane Eyre*, *Wuthering Heights*, *Emma* and *Anna Karenina*)
2. `locate_quotes.py` turns a remembered line into an exact string in the source
3. `clean_quote_pool.py` removes duplicates, dialogue fragments, running heads
4. `check_quotes.py` runs a preflight pass
5. `build_notes.py` compares at generation time: after normalization (markup, dashes, curly quotes, punctuation, case all flattened) the text must match exactly — otherwise the book is refused

A batch of 30 books and 300 quotations passed in one go.

The Chinese edition (2.0) applies the same test: `build_batch.py` compares while generating, `verify_batch.py` re-checks the finished files independently, and both use one criterion — strip the punctuation, and the characters must appear in the source exactly as written. 160 titles, roughly 4,800 quotations, all passed.

---

## Repository layout

```
skills/
  book-note-popular-en/     plain-English guides
    SKILL.md                architecture, workflow, checklist
    scripts/                6 pipeline scripts + index generator
    references/             genre guides, quotation pipeline, data traps
    assets/                 note template, sample data
  book-note-popular/        plain-Chinese guides (single book + full library)
  github-access-assistant/  publishing to GitHub
docs/                       screenshots and articles
```

---

## A few honest notes

- Guides are written for people, not for grading. There is one test: after reading, can you say what the book is about in your own words?
- For obscure translations, plays, poetry and philosophy, hunting for "famous lines" works badly. Better to build a pool of genuinely good sentences from the text and pick the ones worth pausing on.
- Controversial, dated or uncomfortable views are not deleted. They go into "common misreadings", with a note on what the book was answering at the time. Painting over something is not the same as understanding it.

## License

Skill code is MIT. Guide content is based on public-domain texts such as Project Gutenberg and may be read and shared freely; please keep the attribution when quoting.
