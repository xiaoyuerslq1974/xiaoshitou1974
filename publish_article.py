# -*- coding: utf-8 -*-
import os, shutil, re

SRC_HTML = r"D:/利奇和小石头文学创作/文学素材库/分享材料/文章-180份经典导读是怎么做出来的.html"
PAGES = r"C:/Users/xiaoy/WorkBuddy/Claw/output/gh_readme/docs/article.html"
INTRO = r"D:/利奇和小石头文学创作/文学素材库/分享材料/读书笔记库-介绍页.html"
GHREAD = r"C:/Users/xiaoy/WorkBuddy/Claw/output/gh_readme/README.md"

# 1) article -> docs/article.html (add meta + back link)
s = open(SRC_HTML, encoding="utf-8").read()
s = s.replace('<div class="meta">读书笔记库 · 180 份经典导读 ｜ 制作手记</div>',
              '<div class="meta">读书笔记库 · 180 份经典导读 ｜ 制作手记 ｜ '
              '<a href="./" style="color:#2563eb;text-decoration:none;">← 回到书目</a></div>', 1)
s = s.replace('</title>',
              '</title>\n<meta name="description" content="180 份经典导读的制作手记：引文逐字核验、缩写本识别、冷门书的选句难题、数据陷阱、为什么只交付 PDF。">', 1)
open(PAGES, "w", encoding="utf-8").write(s)
print("article.html:", os.path.getsize(PAGES))

# 2) intro page footer -> link to article
t = open(INTRO, encoding="utf-8").read()
anchor = '    <p class="repo-line">生产这些笔记的工具链'
add = ('    <p class="repo-line">怎么做的、踩过哪些坑：'
       '<a href="https://xiaoyuerslq1974.github.io/xiaoshitou1974/article.html" target="_blank" rel="noopener">制作手记</a></p>\n')
if "article.html" not in t:
    t = t.replace(anchor, add + anchor, 1)
    open(INTRO, "w", encoding="utf-8").write(t)
print("intro 加文章链接:", "article.html" in t)

# 3) README -> link to article
r = open(GHREAD, encoding="utf-8").read()
if "article.html" not in r:
    r = r.replace("- 🧰 生产工具（3 个技能）：就放在这个仓库里，clone 下来即可用",
                  "- 🧰 生产工具（3 个技能）：就放在这个仓库里，clone 下来即可用\n"
                  "- ✍️ [制作手记](https://xiaoyuerslq1974.github.io/xiaoshitou1974/article.html)："
                  "引文怎么逐字核、缩写本怎么揪出来、为什么最后只交 PDF", 1)
    open(GHREAD, "w", encoding="utf-8").write(r)
print("README 加文章链接:", "article.html" in r)
