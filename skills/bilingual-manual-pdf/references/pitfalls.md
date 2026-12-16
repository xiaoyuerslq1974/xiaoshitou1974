# 踩坑记录（双语手册 → HTML → PDF）

| # | 现象 | 根因 | 解法 |
|---|---|---|---|
| 1 | PDF 每页页眉有日期/标题、页脚有 file:// URL 和页码 | `--print-to-pdf-no-header` 在 `--headless=new` 下不生效 | 改用 `--no-pdf-header-footer` |
| 2 | Edge 打印命令卡住 / 和已开窗口打架 | 复用默认用户目录被运行中的 Edge 占用 | 每次用独立 `--user-data-dir=%TEMP%\edge-pdf-manual`，打印前清空 |
| 3 | 网页/PDF 顶部出现两遍相同大标题 | hero 已展示产品标题，Markdown 的 `# ` 又渲染一次 | render() 跳过 level=1 的 heading（h2/h3 正常） |
| 4 | PDF 中文变成方块/乱码 | 打印 CSS 字体缺失或文本抽取为 0 个中文 | 用系统微软雅黑等 CJK 字体；pymupdf 抽文本断言 zh>0；必要时打印字体名 |
| 5 | 英文部分和中文挤在一起、跨页断裂 | 没有强制分页 | `@media print { #lang-en{break-before:page} }` |
| 6 | 表格/代码块被分页腰斩、表头不换色 | 打印默认不分页保护、不打印背景色 | `tr,li,blockquote,.table-wrap{break-inside:avoid}`；`th,code{print-color-adjust:exact}` |
| 7 | 两个产品共用一份手册，用户觉得乱 | 不同产品受众不同 | 按产品拆成独立源文 + 独立 HTML/PDF，章节重新编号，删跨产品对比章节 |
| 8 | 只换标题就以为拆干净了 | 正文还残留另一产品内容 | 脚本断言：A 产品 HTML 不含 B 产品关键词，反之亦然；HTMLParser 查闭合、查 `{placeholder}` |
| 9 | 网页好好的、打印出来 hero 变白底 | 打印默认不输出背景 | `.hero` 打印用 `background:#0D9488!important` + `-webkit-print-color-adjust:exact` |
| 10 | 目录里出现 hero 标题或重复项 | 目录收 h2/h3，但 h1 也进了 | 只把 level==2/3 加入 toc |

## 复用清单

- 新手册：复制 `scripts/build_manual_html.py` → 改 `BASE` 和 `PRODUCTS` → 写 `<key>-zh.md` / `<key>-en.md` → 跑脚本 → `make_pdf.py`。
- 打印完 `pip install pymupdf` 做文本校验并导出首页 PNG 目检，再删临时 PNG。
