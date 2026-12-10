# Working From Project Gutenberg Texts

Plain-text classics are the cheapest reliable source of quotable English, but they break batch pipelines in predictable ways. This is the audit to run before writing a single word.

## 1. Get the right file

- Project Gutenberg ebook number → `https://www.gutenberg.org/ebooks/<id>` → `Plain Text UTF-8`.
- On this machine the collection lives in `D:\利奇和小石头文学创作\文学素材库\读书笔记英文版\世界名著英文版` (~1,500 files, named `title(中文名).txt`). If a title is missing, fetch it to a temp folder and move it in — do not litter the collection with duplicates.
- Network disk holds a mirror; `bdpan` needs **relative filenames from the target directory** (`bdpan download "书名.txt" "./" --json`); absolute cloud paths fail.

## 2. Audit before writing (the three traps)

**Trap A — half a book.** A file can stop mid-novel; page/paragraph count looks plausible until you check chapters. Count chapter headings and compare with the known structure:

```python
import re, io
t = io.open(f, encoding="utf-8", errors="replace").read()
heads = re.findall(r"(?im)^[ \t]*(?:CHAPTER|Chapter|BOOK|PART)\s+[IVXL\d]+", t)
print(len(heads), t[-300:])
```

*A real case*: the first copy of *Around the World in Eighty Days* contained 19 chapters and ended mid-journey; the full novel has 37 and a proper ending. The tail of the file is the fastest tell — a truncated text ends mid-sentence, not with "THE END".

**Trap B — the wrong work in the right file.** The collected Sherlock Holmes volume (#1661) does not include *The Adventures of Sherlock Holmes* (#483) — the stories people actually mean. Check the table of contents against the title you promised.

**Trap C — omnibus vs single novel.** Files bundling three novels give one "book" per file; pick the one work, and note in `text_used` which part you used. Do not run one guide over a trilogy.

## 3. Trimming boilerplate

`build_notes.py` trims between `*** START OF` and `*** END OF`. Keep that in mind when counting: a raw `wc -l` overstates the text by the licence block.

## 4. Locators

Gutenberg plain text has no page numbers. Quote locators are `*(Ch. 4)*`. For books with parts or books, `*(Bk. II, Ch. 3)*` is fine. Only a paginated edition justifies `(p. 123)`.

## 5. Chapter-heading regex (for quote scoping and chapter maps)

```python
CHAPTER_RE = r"(?im)^[ \t]*(?:CHAPTER|Chapter|BOOK|Book|PART|Part)\s+[IVXL]+\.?\s*$"
```

Variants to expect: `CHAPTER I.`, `Chapter 1`, `CHAPTER FIRST`, roman numerals in lowercase, headings set in all caps on their own line, and books with no headings at all (then map by scene or by the publisher's chapter divisions).

## 5b. Heading vocabulary found in the wild

Chapter headings are the single most variable thing in these files. Real examples from the current collection:

| Book | Heading style | Regex that catches it |
|---|---|---|
| Treasure Island | `     I.  THE OLD SEA-DOG AT THE ADMIRAL BENBOW . . . 11` | `^\s*[IVXL]+\.\s+[A-Z]` (page dots in the TOC — strip them) |
| The War of the Worlds | `BOOK ONE.—THE COMING OF THE MARTIANS` + `I. THE EVE OF THE WAR.` | `^\s*(BOOK|PART)\s+\w+` and `^\s*[IVXL]+\.\s+[A-Z]` |
| The Time Machine | bare `I.` … `XVI.` on their own lines | `^\s*[IVXL]{1,5}\.?\s*$` |
| Twenty Years After | bare `1`, `2`, … `90`, title on the next line | `^\d{1,2}\s*$` |
| Little Women | `CHAPTER ONE` … `CHAPTER FORTY-SEVEN` (words, not numerals) | `^CHAPTER\s+[A-Z\-]+` |
| Dr Jekyll and Mr Hyde | titled sections, no chapter word: `STORY OF THE DOOR` | `^[A-Z][A-Z’ ,—-]{5,}$` |
| The Jungle Book | story titles + interleaved verse (`Mowgli’s Brothers`, `Road-Song of the Bandar-Log`) | match the Contents list, not a regex |
| The Mysterious Island | `PART 1 - DROPPED FROM THE CLOUDS` + `Chapter 1` | `^PART\s+\d` and `^Chapter\s+\d+` |
| Gulliver's Travels | `PART I` + `CHAPTER I` | `^PART\s+[IVX]+`, `^CHAPTER\s+[IVX]+` |

Practical consequence: **never trust a single heading regex to tell you a book is complete.** Count against the known structure of the work, and always read the tail.

## 5c. Completeness checklist (five minutes per book)

1. **Word count plausibility.** A Victorian triple-decker sits at 150k–250k; a novella at 20k–35k. A 60k file claiming to be *Little Women* is half a book.
2. **TOC vs body.** Headings appear twice (Contents + chapter opening). Seeing 94 `CHAPTER` hits for a 47-chapter novel is correct, not a duplicate file.
3. **Tail test.** The last 200 characters should be a real ending. Truncation shows up as a mid-sentence stop; archive residue shows up as binary junk (`XFIR…`, `PK…`, `Rar!`).
4. **Duplicate editions.** The collection can hold two copies of one title (e.g. a broken-apostrophe `GULLIVER' S TRAVELS` alongside `Gulliver's Travels`, 102k vs 105k words). Keep the cleaner, longer one; note the other rather than silently using it.
5. **Footnote pollution.** Some editions carry scholarly notes inline (`[546]` at the end of a sentence). Fine for reading, but never pick a quote that contains a bracketed note number.

## 6. Filenames and output stems

- Source filenames contain Chinese parentheses and apostrophes (`alice's adventures in wonderland(爱丽丝漫游奇遇记).txt`). Read with `encoding="utf-8", errors="replace"`; never glob with a hand-typed pattern.
- Output stem: `English Title-reading-notes-plain`. Curly apostrophes are kept as in the title (`Alice’s`), so shell commands must quote the filename.
- Windows paths contain a Chinese folder name (`文学素材库`); pass them as arguments, not by `cd`.

## 7. Batch rhythm

1. Audit 10 texts → 2. write 10 JSON records (split as `books_a.json`, `books_b.json`, …) → 3. `build_notes.py ... --dry-run` → 4. fix quote failures → 5. full build → 6. `verify_batch.py --pdf` → 7. tick the reading-list file.

A batch of 10 standard-tier books takes about one working session including the audit; the build itself is under a minute.
