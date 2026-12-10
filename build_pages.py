# -*- coding: utf-8 -*-
import os, re

SRC = r"D:/利奇和小石头文学创作/文学素材库/分享材料/读书笔记库-介绍页.html"
OUT = r"C:/Users/xiaoy/WorkBuddy/Claw/output/gh_readme/docs/index.html"

s = open(SRC, encoding="utf-8").read()

# --- 1. head: meta description / og ---
head_add = '''<meta name="description" content="180 份经典导读：中国文史典籍 40 本、中文通俗导读 40 本、世界名著英文导读 100 本。引文逐字对照原书校过，每本一份 PDF，附可搜索、可筛选、可记进度的总索引。">
<meta property="og:title" content="读书笔记库 · 180 份经典导读">
<meta property="og:description" content="中国文史 40 + 中文通俗 40 + 英文名著 100。引文逐字校过，每本一份 PDF，附可搜索总索引。">
<meta property="og:type" content="website">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📚</text></svg>">
'''
s = s.replace('<title>读书笔记库 · 180 份经典导读</title>\n',
              '<title>读书笔记库 · 180 份经典导读</title>\n' + head_add, 1)

# --- 2. footer: repo link ---
old_footer = '    <p>需要的单本可以单独索取，不必下整包。有讲错的地方欢迎指出——导读是起点，不是结论。</p>'
new_footer = old_footer + '''
    <p class="repo-line">生产这些笔记的工具链（3 个技能，纯 Python 标准库）在
      <a href="https://github.com/xiaoyuerslq1974/xiaoshitou1974" target="_blank" rel="noopener">GitHub · xiaoshitou1974</a>
    </p>'''
assert old_footer in s
s = s.replace(old_footer, new_footer, 1)

# --- 3. style for repo line ---
s = s.replace("  /* ---------- footer ---------- */",
"""  .repo-line{margin-top:10px;}
  .repo-line a{color:var(--blue); text-decoration:none; border-bottom:1px solid #c7d7f8;}
  .repo-line a:hover{border-bottom-color:var(--blue);}
  /* ---------- footer ---------- */""", 1)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w", encoding="utf-8").write(s)
print("写出:", OUT, os.path.getsize(OUT), "bytes")
print("含仓库链接:", "xiaoshitou1974" in s, "| 含网盘链接:", "32Spj0htU8Caaoc_hv6Kyg" in s)
