# What changed in v1.3 (from v1.2)

v1.2 made a 30-book batch survive the quote gate. v1.3 is about the two ends that
v1.2 left out: **non-novel genres on the way in**, and **a usable deliverable on
the way out**. The ten-section architecture and both tiers are unchanged; this is
scope, method and one new tool.

## Why

Finishing the 100-book list (batches 8–10: European classics, drama, thought) plus
a master index for the whole library exposed three gaps:

1. **A third of the list is not a novel.** Shakespeare, Ibsen, *Meditations*,
   *Wealth of Nations*, Aesop's verse — a "chapter map / cast dictionary" template
   produced thin guides for these until the sections were re-mapped per genre.
2. **The output ended at a folder of 300 files.** Readers could not find anything.
   The natural deliverable — one searchable index over the whole library — existed
   only as ad-hoc session code, so it could not be reproduced next time.
3. **Metadata, not prose, was the last source of wrong books.** Chinese leaking
   into an English `title`, `a argument` typos, a filename that did not match the
   source, missing keys in one record — none are visible in a rendered PDF, all
   ship a wrong book.

## What was added

- **`scripts/build_master_index.py`** — the answer to gap 2. Scan one or more note
  folders, extract title / Chinese name (from the reading-list) / author (from the
  `> Author:` or `> By X |` header), and emit a single self-contained HTML page
  with search and a group filter, plus a Markdown index. `--copy` assembles the
  three-file sets into numbered folders so `index + notes` is a ready-to-share
  library. Pure stdlib. Verified on the real 180-item library (40 CN + 40 POP +
  100 EN), 140 three-format links, all resolving.
- **`references/genre-playbooks.md`** — the answer to gaps 1 and 3:
  - how to fill sections 3/4/5 for **plays** (Act/Scene, cast-as-concepts),
    **poetry** (per-poem rows, images as concepts), and **philosophy/political
    economy** (argument chain, term glossary, dated-attitude critique);
  - the **golden-line pool v2 filter** (drop headings, dialogue fragments, front/
    back matter, stage directions; 40–300 char window) for translated/dramatic/
    philosophical works where memory-sourced lines almost never pass the gate;
  - a **data-quality trap table** (Chinese-in-English-field, `a/an` typos, filename
    mismatch, missing keys, key-case mismatch, light word count, silent skips);
  - the **full-library verification** procedure (`--tier any --pdf`, require all);
  - the master-index deliverable and its command.

## What changed in existing docs

- `SKILL.md`: new **Index/delivery mode**; new workflow **C. Closing out a whole
  library** (verify all → build master index → genre/data checks); resources list
  extended; quality checklist gains non-novel, data-trap and library-close-out items.
- `references/batch-quote-pipeline.md`: the harvest stage now points at the pool-v2
  filter and explains the play/poetry/philosophy case (start from a pool, hand-pick
  for plays, re-check with `check_quotes.py`).
- `README.md`: documents the third mode, the index script and the new reference.

## Evidence (2026-12-10)

- Batches 8–10 shipped 30 books (three-file sets); the full library of **100**
  passed `verify_batch.py --tier any --pdf` as **100/100**.
- Master index built over the real library: **180 items** (40 CN classic + 40 CN
  popular + 100 EN), each with search, group filter, and in-page links to md/html/
  pdf; 502 files assembled into a 35 MB shareable folder.
- 300 quotes across batches 8–10 checked verbatim, zero failures, after switching
  translated/dramatic/thought titles to a harvested pool instead of remembered lines.
