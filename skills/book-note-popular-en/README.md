# book-note-popular-en

A WorkBuddy skill that turns English classics — novels and nonfiction — into **plain-English reader's guides** ("Plain Edition" reading notes). English counterpart of `book-note-popular`, carrying the same ten-section architecture, with a batch production line added in v1.1, a repeatable 10–30-book quote pipeline in v1.2, and non-novel genres + a searchable master index in v1.3.

## What it produces

For each book, a three-file set:

- `.md` — editable source
- `.html` — styled, browser-readable page
- `.pdf` — print-ready, shareable

Two tiers: **standard** (1,800–2,200 words, 10 golden lines, 7–10 pages) and **deep** (2,800–3,600 words, 12–15 lines, 12–16 pages).

## The ten sections

1. The Book in One Paragraph
2. Author and Context
3. Five-Minute Read — the causal chain
4. Core Concepts Dictionary (for fiction: cast and motifs)
5. Chapter Map — no star ratings
6. The N Lines Worth Remembering — verbatim + locator
7. What It Gets Right / Where to Push Back
8. When a Classic Meets Today
9. After Reading — open questions
10. How to Read This Book — skim / deep paths

## Batch pipeline

```
python scripts/build_notes.py books_a.json --src "<texts>" --out "<notes>" --dry-run
python scripts/build_notes.py books_a.json --src "<texts>" --out "<notes>"
python scripts/verify_batch.py --dir "<notes>" --tier standard --pdf
```

`build_notes.py` compares every `[Original]` line against the source text after normalization (markup, dashes, curly quotes, punctuation, case) and skips any book that fails — a batch cannot silently ship an invented quote. `verify_batch.py` then checks the ten sections, density bands, banned phrasing, tables, and the PDF text layer.

## Master index (delivery)

When a library of notes exists, build one searchable entry point over it:

```
python scripts/build_master_index.py \
  --group "中文精读=<dir>:*-读书笔记_OCR增强版.md:cn" \
  --group "英文通俗=<dir>:*-reading-notes-plain.md:en" \
  --booklist "<dir>/精选书单-100本.md" \
  --cn-index "<dir>/大家小书-读书笔记总索引.md" \
  --out "<share-folder>" --copy
```

Emits `00_总索引.html` (single file, offline) with **search**, **group tabs**, **tag chips** (difficulty A/B/C, batch category, Chinese theme) and a **reading-progress bar** (per-book read toggle, saved in the browser), plus `00_总索引.md`; `--copy` assembles the md/html/pdf sets into numbered folders so the result is a ready-to-share library.

## Files

- `SKILL.md` — skill definition (modes, tiers, decisions, workflow, checklist)
- `assets/note-template.md` — ten-section skeleton, including fiction adaptations
- `assets/books-sample.json` — a trimmed working book record
- `references/book-json-schema.md` — every field, with writing guidance
- `references/gutenberg-workflow.md` — text sourcing, integrity audit, heading vocabulary
- `references/batch-quote-pipeline.md` — the 10–30-book quote pipeline (audit → locate → pool → clean → gate)
- `references/genre-playbooks.md` — plays/poetry/philosophy writing, pool-v2 filters, data-quality traps, full-library verification, master index (tags + progress)
- `references/publishing.md` — how to update the GitHub copy without pasting a token
- `CHANGELOG.md` — version history (v1.0 → v1.4)
- `references/version-1.4.md` — what changed from 1.3 and why
- `references/version-1.3.md` — what changed from 1.2 and why
- `references/version-1.2.md` — what changed from 1.1 and why
- `references/version-1.1.md` — what changed from 1.0 and why
- `references/version-1.0.md` — original baseline note
- `scripts/build_notes.py`, `scripts/verify_batch.py`, `scripts/md_to_html.py`
- `scripts/audit_texts.py`, `scripts/locate_quotes.py`, `scripts/check_quotes.py`, `scripts/clean_quote_pool.py` — the quote pipeline stages
- `scripts/build_master_index.py` — self-contained searchable HTML (tag filter + reading progress) + Markdown index over a note library

## Version history

See `CHANGELOG.md`. Current: **v1.4.0** (2026-12-10) — the master index gains tag filtering (difficulty / category / theme) and saved reading progress; on top of v1.3's genre playbooks and v1.2's quote pipeline.

## Trigger phrases

English: "plain-English reading notes", "make a student edition of this book", "batch English classics notes".
中文: 英文通俗版读书笔记、英文版导读笔记、世界名著英文笔记、按标准版做下一批。

## 中文说明

这是一个 WorkBuddy 技能包：把英文名著（小说与非虚构）做成面向学生和普通读者的「通俗版导读笔记」，每本产出 md / html / pdf 三件套。

- **两种规格**：标准版 1750–2250 词、10 条金句、7–10 页；深度版 2800–3600 词、12–15 条、12–16 页。
- **十节结构**：一段话总览 → 作者与背景 → 五分钟因果链 → 核心词/人物词典 → 章节地图 → 值得记住的句子 → 站得住与可商榷 → 经典与当下 → 读后问题 → 怎么读这本书。
- **引文铁律**：每条 `[Original]` 都与 Gutenberg 原文做归一化逐字比对，对不上就整本不生成，避免编造引文。
- **批量流水线**：`books_a.json` 写内容 → `build_notes.py` 出三件套 → `verify_batch.py` 查结构、密度与 PDF 文字层。
- **大批次金句（v1.2）**：`audit_texts.py` 先验全本/防缩写本 → `locate_quotes.py` 把记忆名句还原成原文逐字句 → `clean_quote_pool.py` 去重 → `check_quotes.py` 预检 → 再 build。30 本一次过的经验见 `references/batch-quote-pipeline.md`。
- **非小说类型（v1.3）**：戏剧按幕/场（人物当"概念"讲）、诗歌按篇/卷、哲学与政经按论点链 + 术语表；冷门译本/戏剧/思想类改用原文佳句池。见 `references/genre-playbooks.md`。
- **收官与总索引（v1.3）**：整库跑一遍 `verify_batch.py --tier any --pdf` 全通过后，用 `build_master_index.py` 生成可搜索的单文件 HTML 总索引（`00_总索引.html`）+ Markdown 索引，`--copy` 还可把三件套整理成可直接分享的文件夹。数据质量陷阱（中文混入英文字段、a/an 笔误、文件名不符等）见同一文档的陷阱表。
- **标签与阅读进度（v1.4）**：总索引加了标签筛选（英文难度 A/B/C、批次分类；中文六大主题）和阅读进度——每张卡片可标记「已读」，进度存在本机浏览器，顶部有进度条与百分比，还能「仅看未读」。标签来源用 `--booklist`（英文难度+分类）和 `--cn-index`（中文主题），书名做了引号/重音/数字词的归一化匹配。

安装：把本目录放到 `~/.workbuddy/skills/book-note-popular-en/`（或克隆到本地后用技能市场导入）。依赖只有 Python 3 标准库；PDF 由本机 Chrome/Edge 无头模式打印。

## License

MIT — see `LICENSE`.
