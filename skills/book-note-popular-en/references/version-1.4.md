# What changed in v1.4 (from v1.3)

v1.3 gave the library a master index — one searchable HTML page. v1.4 makes that
page a tool a reader actually lives with: **tag filtering** and **reading progress**.
The ten-section architecture, the tiers, and the quote gate are untouched.

## Why

A flat 180-item list with search is a lookup table, not a study aid. Two needs came
up the moment real readers used it:

1. **"Show me only the hard ones / only the drama / only the history books."** A
   group tab splits CN vs EN, but a 100-book English shelf still hides its own
   structure (difficulty, batch genre). The reading-list already encodes that
   structure; the index just was not reading it.
2. **"Where did I stop?"** With 180 books, a reader loses their place across
   sessions. A read/unread toggle with a progress bar turns browsing into progress.

## What was added

- **Tag system in `build_master_index.py`**:
  - `--booklist` now feeds two tags per English title — **difficulty** (A/B/C,
    colour-coded) and **batch category** (parsed from `## 第 N 批 · <category>`
    headers) — plus the Chinese name.
  - `--cn-index` feeds one **theme** tag per Chinese title, from the master index
    theme table, normalised to the six reading buckets (史学与史论 / 文学与鉴赏 /
    小说与人物 / 语言与文字 / 宗教与民俗 / 文化生活与艺术). Only known theme words
    are accepted, so the author tables in the same file cannot masquerade as themes.
  - Robust title matching: a `norm_title` that unifies curly quotes, strips accents,
    maps number words to digits (Eighty→80), and drops trailing `（…）` annotations —
    so file names and reading-list names line up even when they differ. Fuzzy
    fallback (difflib 0.62) catches the rest.
- **Reading progress in the HTML**: per-card read toggle, `localStorage`
  (`reading-progress-v1`) persistence, a live progress bar + percent + read/unread
  stat cards, an "unread only" filter, and a "clear progress" reset. Per-device,
  no server.
- **Markdown index** now carries each book's tags for plain-text browsing.

## What changed in existing docs

- `SKILL.md`: index mode and workflow C describe the tag sources and progress; the
  close-out command shows `--booklist` + `--cn-index`; quality checklist gains a
  master-index tag/progress item.
- `references/genre-playbooks.md` §5 documents tags, progress, and how to verify the
  index (render headless; check bar, chips, toggle).

## Evidence (2026-12-10)

- Rebuilt the real 180-item library (40 CN classic + 40 CN popular + 100 EN):
  **zero untagged, zero authorless** books. Chinese themes land in the six buckets
  (史学 18 / 文学 20 / 小说 14 / 文化 12 / 宗教 8 / 语言 8). English difficulty
  9 A / 48 B / 43 C; every batch category exactly 10.
- Headless render confirmed: progress bar + stat cards + tag chips + book cards lay
  out correctly; marking 12 books read moved the bar to 7% (12/180), struck the
  cards, and updated the read/unread counts.
- Full 100-book library still passes `verify_batch.py --tier any --pdf` (unchanged).
