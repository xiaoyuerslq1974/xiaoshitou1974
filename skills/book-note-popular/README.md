# book-note-popular · 读书笔记通俗版

把一个书库的读书笔记或原著，改写成**学生和普通读者读得懂、用得上的导读**，按十节架构产出 md / html / pdf 三件套。

写作标准是 1.0 立的（单本精修打磨出来的），生产线是 2.0 加的（160 种书跑通之后固化的）。

## 两个模式

| 模式 | 用在 | 怎么走 |
|---|---|---|
| A 单本精修 | 一本书要做透 | 照 `assets/note-template.md` 手写，人工把握分寸 |
| B 批量生产 | 一个书库几十本以上 | 填 `assets/book-record-template.json` 字段，脚本拼装，台账记进度，索引可检索 |

判断标准只有一条：**要不要维护进度和检索**。要，就选 B。

## 2.0 新增

- **台账**：`books_master.json` 记全库进度（done / todo / dup），批次号可回溯。
- **双道校验**：`build_batch.py` 生成时预检，`verify_batch.py` 只看成品独立复核。金句必须逐字命中原著（标点归一后比对）。
- **六维索引**：文学圈 / 体裁 / 时期 / 流派 / 主题 / 规模，输出可视化 HTML 与 Excel 台账，点书名直开笔记。
- **脚本参数化**：`--src` / `--out` / `--work` 三个目录参数，换书库直接可用，不再写死路径。

## 目录

```
SKILL.md                        主文档：双模式、十节架构、铁律、流程、坑
assets/note-template.md         十节手写骨架（模式 A）
assets/book-record-template.json 单本记录字段样例（模式 B）
references/version-1.0.md       1.0 写作标准与《乡土中国》定稿轨迹
references/version-2.0.md       2.0 变更说明与 160 种工程实绩
references/batch-workflow.md    批量生产线手册：字段表、五步流程、收尾清单
references/quote-verification.md 金句逐字校验：五类必 MISS 与对策
scripts/md_to_html.py           md → 精美 HTML（纯标准库）
scripts/build_batch.py          批次 JSON → md/html/pdf，含预检
scripts/verify_batch.py         成品独立校验
scripts/build_index_html.py     六维索引首页（自包含 HTML）
scripts/build_index_excel.py    Excel 索引台账
```

## 快速上手

单本：

```bash
python scripts/md_to_html.py "书名-读书笔记（通俗版）.md" "书名-读书笔记（通俗版）.html" --title "书名·通俗版"
```

一批：

```bash
python scripts/build_batch.py  books_batch31.json --src <原著txt目录> --out <笔记输出目录>
python scripts/verify_batch.py books_batch31.json --src <原著txt目录> --out <笔记输出目录>
python scripts/build_index_html.py  --lib <笔记输出目录> --work <index_records.json 所在目录>
python scripts/build_index_excel.py --lib <笔记输出目录> --work <同上>
```

## 几条不肯让的原则

- 金句逐字取自底本，一个字不动；章节位置必须标对。
- 不许把学界概括当成作者原话。
- 不出现应试话术、不出现整理流程痕迹、不夹英文词。
- 星级一律换成「重点 / 细读 / 背景」。

## 用法

整个 `book-note-popular/` 放进 `~/.workbuddy/skills/` 即可调用；也可以只取 `scripts/md_to_html.py` 当排版工具。

## 版本

- **2.0**（2026-12-13）：批量生产线、双道校验、六维索引、脚本参数化。实绩：160 种、32 批、480 个文件、约 4800 条金句全部逐字校验。
- **1.0**（2026-12-08）：十节架构定稿，基准样章《乡土中国》。

---

## English summary

**book-note-popular** turns a reading note — or an entire source text — into a plain-language guide for students and general readers: ten sections, delivered as md / html / pdf.

Two modes. *Single book*: write against `assets/note-template.md`. *Whole library*: one JSON record per book, then `build_batch.py` to generate, `verify_batch.py` to check the finished files, and the two `build_index_*` scripts to build a searchable index.

The one rule that never bends: **every quotation must match the source word for word.** Punctuation is normalized before comparison; characters are not. A quote split across an inserted speaker tag, a line borrowed from another volume, or a "improved" word all fail. 160 titles and roughly 4,800 quotations were verified this way.

Version 2.0 adds the progress ledger, two independent checks (input and output), a six-dimension index, and parameterized scripts — `--src`, `--out`, `--work` — so the same code runs against any library.

