# -*- coding: utf-8 -*-
"""分别生成两款小石头播放器的中英文操作说明（各一份独立文档）。

输入：music-zh.md / music-en.md、video-zh.md / video-en.md
输出：
  Xiaoshitou-Music-Player-Manual-zh-en.md / .html
  Xiaoshitou-Video-Player-Manual-zh-en.md / .html
"""
import base64
import html
import re
from pathlib import Path

BASE = Path(r"C:\Users\xiaoy\WorkBuddy\Claw\output\manual")
LOGO = Path(r"C:\Users\xiaoy\WorkBuddy\Claw\brand\logo-avatar-128.png")

PRODUCTS = [
    {
        "key": "music",
        "zh_title": "小石头AI音乐播放器",
        "en_title": "Xiaoshitou AI Music Player",
        "zh_sub": "操作说明",
        "en_sub": "User Manual",
        "doc_title": "小石头AI音乐播放器 操作说明（中英文）· Xiaoshitou AI Music Player User Manual",
        "chips": ["小石头AI音乐播放器 v1.0", "本地音乐播放 · 队列 · 音效", "本地运行 · 离线可用 · 不上传"],
        "footer_ver": "音乐播放器 Music Player v1.0",
        "hero_grad": "linear-gradient(135deg,#0b2c3a 0%,#0d9488 62%,#e8850a 140%)",
        "out_md": "Xiaoshitou-Music-Player-Manual-zh-en.md",
        "out_html": "Xiaoshitou-Music-Player-Manual-zh-en.html",
        "combined_h1": "# 小石头AI音乐播放器 操作说明（中英文） / Xiaoshitou AI Music Player User Manual (Chinese & English)",
    },
    {
        "key": "video",
        "zh_title": "小石头视频播放器",
        "en_title": "Xiaoshitou Video Player",
        "zh_sub": "操作说明",
        "en_sub": "User Manual",
        "doc_title": "小石头视频播放器 操作说明（中英文）· Xiaoshitou Video Player User Manual",
        "chips": ["小石头视频播放器 v0.18.1", "本地播放 · 剪辑 · 导出 MP4", "本地运行 · 离线可用 · 不上传"],
        "footer_ver": "视频播放器 Video Player v0.18.1",
        "hero_grad": "linear-gradient(135deg,#2a1608 0%,#c2410c 55%,#0d9488 140%)",
        "out_md": "Xiaoshitou-Video-Player-Manual-zh-en.md",
        "out_html": "Xiaoshitou-Video-Player-Manual-zh-en.html",
        "combined_h1": "# 小石头视频播放器 操作说明（中英文） / Xiaoshitou Video Player User Manual (Chinese & English)",
    },
]


def inline(text: str) -> str:
    s = html.escape(text)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    return s


def render(md: str, lang: str) -> tuple[str, str]:
    """Return (body_html, toc_html)."""
    lines = md.splitlines()
    out: list[str] = []
    toc: list[tuple[int, str, str]] = []
    hid = 0
    i = 0

    def heading(level: int, text: str) -> None:
        nonlocal hid
        hid += 1
        aid = f"{lang}-{hid}"
        if level == 2:
            toc.append((2, text, aid))
        elif level == 3:
            toc.append((3, text, aid))
        out.append(f'<h{level} id="{aid}" class="h{level}">{inline(text)}</h{level}>')

    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line == "---":
            out.append("<hr>")
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            # 一级标题已由页面 hero 区展示，正文里不再重复输出
            if len(m.group(1)) > 1:
                heading(len(m.group(1)), m.group(2))
            i += 1
            continue
        if line.startswith(">"):
            out.append(f"<blockquote>{inline(line.lstrip('> ').strip())}</blockquote>")
            i += 1
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            header = [c.strip() for c in line.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            th = "".join(f"<th>{inline(c)}</th>" for c in header)
            trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+\.\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ol>")
            continue
        if line.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(lines[i].strip()[2:])
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(t)}</li>" for t in items) + "</ul>")
            continue
        buf = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(("#", "|", "- ", ">")) \
                and lines[i].strip() != "---" and not re.match(r"^\d+\.\s+", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(buf))}</p>")

    toc_html = "<nav class='toc'><div class='toc__title'>" + ("目录" if lang == "zh" else "Contents") + "</div><ul>" + "".join(
        f"<li class='lvl{l}'><a href='#{a}'>{inline(t)}</a></li>" for l, t, a in toc
    ) + "</ul></nav>"
    return "\n".join(out), toc_html


CSS = """
:root{--teal:#0D9488;--amber:#E8850A;--coral:#EF5B3E;--ink:#1a1d21;--muted:#5b6470;--line:#e3e7ec;--bg:#f6f7f9;--card:#ffffff;--soft:#eef7f6;--soft-amber:#fdf5e8;}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:"Noto Sans SC","Microsoft YaHei","PingFang SC","Segoe UI",system-ui,sans-serif;color:var(--ink);background:var(--bg);line-height:1.75;font-size:15.5px}
.topbar{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.94);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.topbar__in{max-width:1120px;margin:0 auto;padding:10px 24px;display:flex;align-items:center;gap:12px}
.topbar__logo{width:30px;height:30px;border-radius:8px}
.topbar__brand{font-weight:800;letter-spacing:.02em}
.topbar__brand small{display:block;font-weight:500;color:var(--muted);font-size:11px;letter-spacing:.08em}
.topbar__spacer{flex:1}
.langbtn{border:1px solid var(--line);background:#fff;color:var(--ink);border-radius:999px;padding:6px 16px;font-size:13px;font-weight:600;cursor:pointer;font-family:inherit}
.langbtn[aria-pressed="true"]{background:var(--teal);border-color:var(--teal);color:#fff}
.hero{background:__GRAD__;color:#fff;padding:44px 24px 38px}
.hero__in{max-width:1120px;margin:0 auto;display:flex;align-items:center;gap:22px;flex-wrap:wrap}
.hero__logo{width:74px;height:74px;border-radius:18px;background:#fff;padding:5px;box-shadow:0 8px 28px rgba(0,0,0,.22)}
.hero h1{margin:0 0 4px;font-size:30px;line-height:1.25;letter-spacing:.01em}
.hero .sub{font-size:17px;font-weight:600;opacity:.96}
.hero .en{font-size:15px;font-weight:500;opacity:.9;letter-spacing:.02em;margin-top:2px}
.hero .meta{margin-top:12px;display:flex;gap:8px;flex-wrap:wrap}
.chip{display:inline-block;background:rgba(255,255,255,.16);border:1px solid rgba(255,255,255,.28);border-radius:999px;padding:3px 12px;font-size:12.5px}
.chip.amber{background:rgba(232,133,10,.32);border-color:rgba(255,220,160,.55)}
.wrap{max-width:1120px;margin:26px auto 60px;padding:0 24px;display:grid;grid-template-columns:240px minmax(0,1fr);gap:26px;align-items:start}
.side{position:sticky;top:64px;max-height:calc(100vh - 80px);overflow:auto}
.panel{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 22px 26px;min-width:0;box-shadow:0 1px 2px rgba(16,24,40,.04)}
.lang{display:none}
.lang.active{display:block}
.toc{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;font-size:13px}
.toc__title{font-weight:800;font-size:12px;letter-spacing:.08em;color:var(--teal);margin-bottom:6px}
.toc ul{list-style:none;margin:0;padding:0}
.toc li{margin:3px 0;line-height:1.5}
.toc li.lvl3{padding-left:12px;font-size:12px}
.toc a{color:var(--ink);text-decoration:none}
.toc a:hover{color:var(--teal);text-decoration:underline}
h1,h2,h3,h4{line-height:1.35;letter-spacing:.005em}
h1{font-size:25px;margin:2px 0 10px;padding-bottom:10px;border-bottom:3px solid var(--teal)}
h2{font-size:21px;margin:34px 0 12px;color:#0b6b63;padding-left:12px;border-left:4px solid var(--teal)}
h3{font-size:17px;margin:24px 0 8px;color:#1b2430}
h3::before{content:"▸ ";color:var(--amber)}
p{margin:8px 0 12px}
ul,ol{margin:8px 0 14px;padding-left:1.4em}
li{margin:5px 0}
strong{color:#0b3d3a}
code{font-family:"Cascadia Mono",Consolas,monospace;background:var(--soft);color:#0b5f57;border:1px solid #d3e9e6;border-radius:5px;padding:1px 6px;font-size:.9em}
hr{border:0;border-top:1px dashed #cfd6de;margin:28px 0}
blockquote{margin:14px 0;padding:10px 16px;background:var(--soft-amber);border-left:4px solid var(--amber);border-radius:0 8px 8px 0;color:#5a3d12;font-size:14px}
.table-wrap{overflow-x:auto;margin:10px 0 18px}
table{border-collapse:collapse;width:100%;font-size:14px;background:#fff}
th,td{border:1px solid var(--line);padding:8px 11px;text-align:left;vertical-align:top}
th{background:var(--soft);color:#0a5f57;font-weight:700;white-space:nowrap}
tbody tr:nth-child(even){background:#fafbfc}
.footer{max-width:1120px;margin:0 auto 50px;padding:0 24px;color:var(--muted);font-size:12.5px;text-align:center}
@media (max-width:960px){.wrap{grid-template-columns:1fr;padding:0 14px}.side{position:static;max-height:none}.panel{padding:16px 16px 24px}body{font-size:15px}}
@page{size:A4;margin:14mm 12mm}
@media print{.topbar,.side,.langbtn{display:none!important}.lang{display:block!important}.wrap{display:block;max-width:none;padding:0}.panel{border:0;box-shadow:none;padding:0!important}.hero{background:#0D9488!important;-webkit-print-color-adjust:exact;padding:24px 20px}.hero h1{font-size:24px}h1{margin-top:0}h2,h3{break-after:avoid}.table-wrap,tr,blockquote,li{break-inside:avoid}#lang-en{break-before:page}code,th{print-color-adjust:exact;-webkit-print-color-adjust:exact}body{font-size:13.5px;line-height:1.65}table{font-size:12.5px}}
"""

JS = """
(function(){
  var btns = document.querySelectorAll('.langbtn');
  var panes = document.querySelectorAll('.lang');
  function setLang(lang){
    panes.forEach(function(p){p.classList.toggle('active', p.id === 'lang-' + lang);});
    btns.forEach(function(b){b.setAttribute('aria-pressed', b.dataset.lang === lang ? 'true' : 'false');});
    try{ localStorage.setItem('manual-lang', lang); }catch(e){}
  }
  btns.forEach(function(b){b.addEventListener('click', function(){ setLang(b.dataset.lang); });});
  var saved = 'zh';
  try{ saved = localStorage.getItem('manual-lang') || 'zh'; }catch(e){}
  setLang(saved);
})();
"""


def build(p: dict, logo_b64: str) -> None:
    zh_md = (BASE / f"{p['key']}-zh.md").read_text(encoding="utf-8")
    en_md = (BASE / f"{p['key']}-en.md").read_text(encoding="utf-8")

    # 合并中英文 markdown（中文在前，English 在后）
    combined = (
        p["combined_h1"] + "\n\n"
        "> 中文版见第一部分；English version starts at Part 2. 两份内容一致，可按需查阅。\n\n---\n\n"
        + zh_md.strip() + "\n\n---\n\n" + en_md.strip() + "\n"
    )
    (BASE / p["out_md"]).write_text(combined, encoding="utf-8")

    zh_body, zh_toc = render(zh_md, "zh")
    en_body, en_toc = render(en_md, "en")

    chips = "".join(
        f'<span class="chip{" amber" if k == len(p["chips"]) - 1 else ""}">{html.escape(c)}</span>'
        for k, c in enumerate(p["chips"])
    )

    doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p['doc_title'])}</title>
<style>{CSS.replace('__GRAD__', p['hero_grad'])}</style>
</head>
<body>
<header class="topbar"><div class="topbar__in">
  <img class="topbar__logo" src="data:image/png;base64,{logo_b64}" alt="小石头 AI 工作室">
  <div class="topbar__brand">小石头 AI 工作室<small>XIAOSHITOU AI STUDIO</small></div>
  <div class="topbar__spacer"></div>
  <button class="langbtn" data-lang="zh" type="button">中文</button>
  <button class="langbtn" data-lang="en" type="button">English</button>
</div></header>

<section class="hero"><div class="hero__in">
  <img class="hero__logo" src="data:image/png;base64,{logo_b64}" alt="小石头 AI 工作室 logo">
  <div>
    <h1>{html.escape(p['zh_title'])} · {html.escape(p['zh_sub'])}</h1>
    <div class="sub">{html.escape(p['en_title'])} — {html.escape(p['en_sub'])}</div>
    <div class="meta">{chips}<span class="chip">2026-12-16</span></div>
  </div>
</div></section>

<div class="wrap">
  <aside class="side">
    <div id="toc-zh" class="lang">{zh_toc}</div>
    <div id="toc-en" class="lang">{en_toc}</div>
  </aside>
  <main>
    <div class="lang" id="lang-zh"><div class="panel">{zh_body}</div></div>
    <div class="lang" id="lang-en"><div class="panel">{en_body}</div></div>
  </main>
</div>

<footer class="footer">
  小石头 AI 工作室 · 一点一点，把事情做扎实 &nbsp;|&nbsp; Xiaoshitou AI Studio — local-first tools, nothing uploaded.<br>
  版本 / Version：{html.escape(p['footer_ver'])} · 文档 / Manual 2026-12-16
</footer>
<script>{JS}</script>
</body>
</html>
"""
    (BASE / p["out_html"]).write_text(doc, encoding="utf-8")
    print("written", p["out_html"], len(doc), "chars;", p["out_md"], len(combined), "chars")


def main() -> None:
    logo_b64 = base64.b64encode(LOGO.read_bytes()).decode("ascii")
    for p in PRODUCTS:
        build(p, logo_b64)


if __name__ == "__main__":
    main()
