---
name: bilingual-manual-pdf
description: 把产品/工具的中英文操作说明做成「按产品拆分、独立成册」的可交付文档：Markdown 源 → 带品牌 hero + 中/英切换的 HTML → 无页眉页脚的 A4 PDF，并校验内容不串、中文可读。触发词：操作说明、使用手册、中英文手册、用户手册、manual、user guide、生成 PDF 手册、把说明做成 PDF、拆分手册。
agent_created: true
---

# 中英双语操作说明 → HTML/PDF 交付技能

来源：2026-12-16 小石头AI音乐播放器（v1.0）+ 小石头视频播放器（v0.18.1）用户手册实战。

## 0. 什么时候用

- 要给「其他用户看」的产品操作文档（中英双语、带品牌、能直接发网页或 PDF）。
- 手上已有一份 Markdown 说明，要变成好看的 HTML/PDF。
- 多个产品合写了一份说明，但**受众不同，要按产品拆开各做一份**（先问清/默认拆开：不同用户只关心自己的那一款）。

## 1. 交付物结构（一个产品一套）

```
output/manual/
  <product>-zh.md        中文源文（# 标题 + ## 一级章节 + ### 小节）
  <product>-en.md        英文源文（结构与中文一一对应，术语保留界面中文原文+英译）
  build_manual_html.py   构建脚本：PRODUCTS 列表里配置每个产品
  Xiaoshitou-<Product>-Manual-zh-en.md     合并版（中文在前，English 在后）
  Xiaoshitou-<Product>-Manual-zh-en.html   品牌化 HTML（hero + 目录 + 中/英切换按钮）
  Xiaoshitou-<Product>-Manual-zh-en.pdf    Edge headless 打印的 A4 PDF
  <product>-zh.md / -en.md 是唯一手写源；改内容只改源文再重跑脚本
```
并同步一份到各自项目 `docs/USER-MANUAL-zh-en.md / .pdf`。

## 2. 步骤

1. **核对事实**：所有按钮/文案/快捷键/格式/版本号都要从真实代码或 UI 取，不凭印象。`grep -n "[一-龥]" src/...` 抽界面文案、看 `i18n/zh-CN.ts`、hotkeys、package.json 版本。
2. **写源文**：一个产品一份 zh、一份 en。中文用「一、二、三」章节，英文用 1/2/3，一一对应；保留界面中文原文并加英文注释（如「选择音乐文件夹」(Choose music folder)）——英文用户照着中文界面也能点。
3. **配置 `scripts/build_manual_html.py` 的 `PRODUCTS`**：`key/zh_title/en_title/chips/footer_ver/hero_grad/out_md/out_html/combined_h1`。每款产品给不同 hero 渐变与主题色（音乐=青绿、视频=琥珀），视觉上分得开。
4. **生成 HTML**：脚本从 zh/en 源渲染页面：sticky 顶栏（logo + 中文/English 按钮）、彩色 hero（标题+版本 chips）、左侧粘性目录、右侧正文；语言切换写 localStorage；只渲染 h2/h3 进目录；**跳过正文 `# ` 一级标题**（hero 已展示，避免标题重复）；表格/有序/无序列表/引用块/行内 code/**加粗** 都转 HTML。
5. **生成 PDF**：`python scripts/make_pdf.py <html>...`（等价于 Edge `--headless=new --no-pdf-header-footer --print-to-pdf=...`，独立临时 `--user-data-dir`）。
6. **校验**：
   - HTML 标签闭合用 `HTMLParser` 查栈；两产品文件互不串词（音乐 HTML 不应含「视频播放器」，反之亦然）；无 `{placeholder}` 残留。
   - PDF 用 pymupdf（`pip install pymupdf`）抽文本：页数、中文字符数 > 0（为 0 说明中文没渲染）、英文是否从新页开始；渲染首页 PNG 目检一眼。
7. **备份/沉淀**：zip 到 `D:\WorkBuddy技能库\`；项目 docs 副本同步；可选 GitHub 发布。

## 3. 打印 CSS 配方（关键）

```css
@page{size:A4;margin:14mm 12mm}
@media print{
  .topbar,.side,.langbtn{display:none!important}   /* 隐藏顶栏/目录/语言按钮 */
  .lang{display:block!important}                   /* 中文 + English 都打印 */
  .wrap{display:block;max-width:none;padding:0}
  .panel{border:0;box-shadow:none;padding:0!important}
  .hero{background:#0D9488!important;-webkit-print-color-adjust:exact;padding:24px 20px}
  .hero h1{font-size:24px} h1{margin-top:0} h2,h3{break-after:avoid}
  .table-wrap,tr,blockquote,li{break-inside:avoid}
  #lang-en{break-before:page}                      /* 英文从新页开始 */
  code,th{print-color-adjust:exact;-webkit-print-color-adjust:exact}
  body{font-size:13.5px;line-height:1.65} table{font-size:12.5px}
}
```

## 4. 踩过的坑（详见 references/pitfalls.md）

- 用 `--print-to-pdf-no-header` 在 `--headless=new` 下**去不掉**页眉页脚（日期/标题/URL/页码），必须 `--no-pdf-header-footer`。
- 不设独立 `--user-data-dir` 可能和用户正在用的 Edge/Chrome 会话冲突、命令不返回。
- hero 有标题时正文再输出 `# ` 会重复大标题（网页和 PDF 都是），渲染时跳过 h1。
- 只查 PDF 文件大小不够，要抽文本看中文数；某些情况下中文没嵌入字体。
- 合并手册拆分成多个产品时，**别只换标题**：章节编号要从「1.1/二、」改成各产品独立的「一、二、」/「1./2.」，去掉「两款软件一览」这类跨产品章节。

## 5. 脚本

- `scripts/build_manual_html.py`：双子文档构建脚本（实战版，改 `BASE`/`PRODUCTS` 即可复用）。
- `scripts/make_pdf.py`：HTML → PDF（Edge/Chrome 无头）+ pymupdf 校验，可单独用在任何 HTML 上。
