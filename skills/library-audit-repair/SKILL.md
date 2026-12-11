---
name: library-audit-repair
description: 批量核对文本资料库（电子书/文档/语料目录）的完整性并补全残缺文件。当用户提出"这个资料库全不全/共多少本/检查一下完整性/查漏补缺/把缺的补全/断尾的补齐/乱码文件修一下/压缩包解压后出现损坏文件"等需求，或需要对大量 txt 做编码诊断、损坏识别、断尾检测、节选补全、同源版本提取合并时使用。触发词：查漏补缺、完整性核对、补全残缺、修复乱码、断尾补全、资料库体检。
agent_created: true
---

# 资料查漏补缺（Library Audit & Repair）

## 用途

对批量文本资料库做完整性体检，把"损坏/缺失/节选"的文件分类定位，再用同源版本或公开来源补全修复，形成"清点→体检→决策→补全→验证→固化"的闭环。典型场景：下载了一大包电子书后核对有没有缺本、断尾、乱码，并把有问题的补全。

## 快速开始

```bash
# 1. 体检整个目录，生成报告
python scripts/audit_library.py <目录> --json 报告.json --md 报告.md

# 2. 看可疑文件明细（终端）
python scripts/audit_library.py <目录>

# 3. 诊断某个疑似 GBK 错位文件是否可修
python scripts/fix_gbk_shift.py <文件> --dry-run

# 4. 从压缩包/电子书里找补全来源
python scripts/extract_text.py list 世界名著.rar --grep 瓦尔登湖
python scripts/extract_text.py ebook 世界是平的.mobi -o 世界是平的.txt
```

## 六步工作流

严格按顺序执行，详细决策树见 `references/workflow.md`。

1. **清点基线**：统计文件总数/格式/大小，确定"应有数量"的参照（原压缩包条目数、网盘目录、目录清单）。写入核对清单文档。
2. **体检分类**：用 `audit_library.py` 扫描，把文件分成四类——A 完好 / B 编码损坏 / C 内容缺失 / D 节选。**关键：短文件不一定是损坏**，很多经典本就是短篇，要结合结尾标点和完结标记判断。
3. **决策策略**：B 类走算法修复；C/D 类优先找同源版本（同资源的 zip/rar/mobi/epub/已解压目录），再退到网络公开版。查 `references/workflow.md` 的决策表。
4. **补全修复**：
   - 编码错位 → `fix_gbk_shift.py`（先 `--dry-run`，可修复率 >50% 才做）
   - 压缩包/电子书提取 → `extract_text.py`
   - 多来源合并 → `merge_sources.py`
5. **三层验证**：结构层（字数/章节/结尾标记）、内容层（关键人物/情节词命中数）、可读层（中文编码抽查）。对照原书常识判断合理性。
6. **固化收尾**：删临时缓存、残缺原件移入 `_备份_原始残缺/`、保留源包、更新核对清单文档、如实标注残留问题。

## 脚本

- `scripts/audit_library.py`：批量体检，输出可疑清单（只读，绝不改源文件）。支持 `--json`/`--md` 报告、`--min-kb` 阈值、`--ext` 多格式。
- `scripts/fix_gbk_shift.py`：修复 GBK "每行丢首字节"型错位，逐行字节对齐，自动备份，关键词覆盖验证。支持 `--dry-run`/`--inplace`/`--keywords`。
- `scripts/merge_sources.py`：多来源文本清洗 UI 噪音、段落级去重、按来源顺序合并，加书名头/整理说明/全文完。
- `scripts/extract_text.py`：`list`/`archive`/`ebook` 三个子命令，处理 zip（GBK 文件名还原）、rar（系统 bsdtar，免 WinRAR）、mobi/epub（mobi 库 + 剥 HTML 标签）。

## 关键经验（务必先读）

- `references/workflow.md`：六步法详细决策表、来源渠道与可达性、反模式清单。
- `references/cases.md`：完整实战案例（世界名著 162 本，4 类问题书的处理全过程与踩坑）——新任务先对照相似案例。
- `references/safety.md`：安全护栏——先备份、先读后写防自覆盖、删除需确认、结论诚实性（短≠损坏、不夸大补全、标注残留）。

## 安全边界

可全自动：体检、统计、只读诊断、格式转换、去重合并、生成报告、备份。
需停下问人：删除文件、无备份时覆盖原始文件、付费/登录、不可逆系统改动。涉及 token 一律不回显。
