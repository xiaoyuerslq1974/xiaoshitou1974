# -*- coding: utf-8 -*-
"""Build a self-contained, searchable HTML master index over one or more note folders.

Scans folders of Plain Edition notes, extracts title / author / Chinese name from
file names and the `> Author:` / `> By X |` header, and emits a single offline HTML
page (search + group filter) plus a Markdown index. Optional --copy assembles the
notes into a shareable library folder with the index at its root.

This is the deliverable stage of a 100-book run: after all three-file sets exist,
this turns them into one navigation entry a reader can actually use.

Usage:
    python build_master_index.py \
        --group "中文精读=DIR1:*-读书笔记_OCR增强版.md" \
        --group "中文通俗=DIR2:*-读书笔记（通俗版）.md" \
        --group "英文通俗=DIR3:*-reading-notes-plain.md" \
        --booklist "DIR3/精选书单-100本.md" \
        --out "D:/.../读书笔记共享库" [--title "读书笔记总索引库"] [--copy]

Groups:
  Each --group is  LABEL=DIR:GLOB  (LABEL shown as the filter tab; DIR is the
  folder holding the notes; GLOB matches the .md file names). The part before
  the final extension in the matched name is the book stem. Sibling .html/.pdf
  with the same stem are detected automatically and offered as format links.

Booklist (optional):
  A markdown reading-list whose table rows look like `| 1 | 中文名 English Name | B | ... |`.
  Used to attach a Chinese name to each English title. Falls back to difflib
  fuzzy match, then to the English title alone.

--copy:
  Copy every note (all detected formats) into <out>/01_LABEL ... preserving names,
  so the folder + the index is a ready-to-zip / ready-to-share library. Relative
  links in the HTML point inside this layout. Without --copy, links point at the
  original note folders (fine for a local-only index).

Only Python 3 stdlib is used.
"""
import argparse
import difflib
import html as htmllib
import json
import os
import re
import shutil
import sys
import urllib.parse
from pathlib import Path

GROUP_COLORS = ["#dc2626", "#059669", "#7c3aed", "#d97706", "#0891b2", "#be185d"]


def read_head(path, n=8):
    with open(path, "r", encoding="utf-8-sig", errors="ignore") as f:
        return "".join([next(f, "") for _ in range(n)])


def parse_author(head):
    m = re.search(r"^>\s*Author:\s*(.+?)\s*$", head, re.M)
    if m:
        return m.group(1).strip()
    m = re.search(r"By\s+(.+?)\s*\|", head)
    if m:
        return m.group(1).strip()
    m = re.search(r"^>\s*(.+?)\s*著\s*[/｜]", head, re.M)
    if m:
        return m.group(1).strip()
    return ""


def load_zh_names(booklist):
    """Return {english_title: chinese_name} parsed from a reading-list markdown."""
    names = {}
    if not booklist or not os.path.isfile(booklist):
        return names
    with open(booklist, "r", encoding="utf-8-sig", errors="ignore") as f:
        for line in f:
            m = re.match(r"^\|\s*\d+\s*\|\s*(.+?)\s*\|\s*[ABC]\s*\|", line)
            if not m:
                continue
            cell = m.group(1).strip()
            # Chinese name first, English name (starting with a capital) last.
            em = re.search(r"\s+([A-Z][A-Za-z0-9'’\-\.\:\,\s\(\)]*)$", cell)
            if em:
                names[em.group(1).strip()] = cell[: em.start()].strip()
    return names


def zh_for(title, zh_names, keys):
    if title in zh_names:
        return zh_names[title]
    close = difflib.get_close_matches(title, keys, n=1, cutoff=0.55)
    return zh_names.get(close[0], "") if close else ""


def scan_group(label, directory, pattern, zh_names, zh_keys):
    """Return (rows, items) for one group. rows are (stem, zh, author, formats)."""
    import glob
    full_pattern = os.path.join(directory, pattern)
    md_files = sorted(glob.glob(full_pattern))
    # Derive the stem by removing the suffix captured in the pattern (everything
    # from the first '*' onwards is the variable part).
    suffix = pattern.split("*", 1)[1] if "*" in pattern else pattern
    rows, items = [], []
    for path in md_files:
        name = os.path.basename(path)
        stem = name[: -len(suffix)] if suffix and name.endswith(suffix) else os.path.splitext(name)[0]
        author = parse_author(read_head(path))
        zh = zh_for(stem, zh_names, zh_keys) if zh_names else ""
        formats = {}
        # Siblings share the full name minus the final ".md" extension.
        name_no_ext = name[:-3] if name.lower().endswith(".md") else os.path.splitext(name)[0]
        for ext in ("md", "html", "pdf"):
            cand = os.path.join(directory, name_no_ext + "." + ext)
            if os.path.isfile(cand):
                formats[ext] = os.path.basename(cand)
        # The matched .md is always present.
        formats.setdefault("md", name)
        rows.append((stem, zh, author, formats))
    return rows, items


def build_items(groups_data):
    """groups_data: list of (index, label, rows). Returns flat item list."""
    items = []
    for gi, label, rows in groups_data:
        for stem, zh, author, formats in rows:
            links = []
            for ext, label_txt in (("md", "MD"), ("html", "HTML"), ("pdf", "PDF")):
                if ext in formats:
                    folder = "%02d_%s" % (gi + 1, label)
                    links.append([label_txt, folder + "/" + urllib.parse.quote(formats[ext])])
            items.append({
                "g": "g%d" % gi, "gname": label, "t": zh or stem, "sub": stem if zh else "",
                "a": author or "—", "links": links,
            })
    return items


def esc(s):
    return (s + "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


HTML_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#1f2430;--sub:#6b7280;--line:#e5e7eb;--accent:#2563eb;}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;line-height:1.6}
.wrap{max-width:1080px;margin:0 auto;padding:32px 20px 80px}
header h1{font-size:30px;margin:0 0 6px}header p{margin:0;color:var(--sub);font-size:14px}
.stats{display:flex;gap:14px;flex-wrap:wrap;margin:24px 0}
.stat{flex:1;min-width:130px;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px 20px;box-shadow:0 1px 3px rgba(0,0,0,.03)}
.stat b{font-size:30px;display:block;line-height:1.2}.stat span{font-size:13px;color:var(--sub)}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin:18px 0 14px;position:sticky;top:0;background:var(--bg);padding:10px 0;z-index:2}
input[type=text]{flex:1;min-width:220px;padding:12px 14px;border:1px solid var(--line);border-radius:10px;font-size:15px;outline:none;background:#fff}
input[type=text]:focus{border-color:var(--accent)}
.tabs{display:flex;gap:8px;flex-wrap:wrap}
button.tab{padding:10px 16px;border:1px solid var(--line);background:#fff;border-radius:10px;cursor:pointer;font-size:14px;color:var(--ink)}
button.tab.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.count{color:var(--sub);font-size:13px;margin:6px 0 14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;box-shadow:0 1px 2px rgba(0,0,0,.03)}
.card .tag{display:inline-block;font-size:11px;padding:2px 8px;border-radius:20px;color:#fff;margin-bottom:8px}
.card h3{margin:0 0 2px;font-size:16px}.card .sub{color:var(--sub);font-size:12px;margin:0 0 8px}
.card .author{color:var(--sub);font-size:13px;margin:0 0 12px}
.links{display:flex;gap:8px;flex-wrap:wrap}
.links a{text-decoration:none;font-size:12px;padding:5px 10px;border:1px solid var(--line);border-radius:8px;color:var(--accent);background:#f9fafb}
.links a:hover{background:var(--accent);color:#fff;border-color:var(--accent)}
.nores{color:var(--sub);padding:40px;text-align:center}
footer{margin-top:50px;color:var(--sub);font-size:12px;text-align:center;line-height:1.8}
</style></head><body><div class="wrap">
<header><h1>__TITLE__</h1><p>__DESC__</p></header>
<div class="stats" id="stats"></div>
<div class="toolbar">
<input type="text" id="q" placeholder="搜索书名 / 英文名 / 作者…">
<div class="tabs" id="tabs"></div></div>
<div class="count" id="count"></div>
<div class="grid" id="grid"></div>
<footer>由 build_master_index.py 生成 · 单文件、可离线使用。</footer>
</div>
<script>
const DATA=__PAYLOAD__;
const COLORS=__COLORS__;
const grid=document.getElementById('grid'),q=document.getElementById('q'),count=document.getElementById('count');
const groups=[...new Set(DATA.map(x=>x.g))];
let cur='all';
const stats=document.getElementById('stats');
stats.innerHTML='<div class="stat"><b>'+DATA.length+'</b><span>笔记总数</span></div>'+
  groups.map(g=>'<div class="stat"><b>'+DATA.filter(x=>x.g===g).length+'</b><span>'+esc(DATA.find(x=>x.g===g).gname)+'</span></div>').join('');
const tabs=document.getElementById('tabs');
tabs.innerHTML='<button class="tab on" data-g="all">全部 '+DATA.length+'</button>'+
  groups.map(g=>'<button class="tab" data-g="'+g+'">'+esc(DATA.find(x=>x.g===g).gname)+' '+DATA.filter(x=>x.g===g).length+'</button>').join('');
const gcolor={};groups.forEach((g,i)=>gcolor[g]=COLORS[i%COLORS.length]);
function esc(s){return (s+'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function render(){
  const kw=q.value.trim().toLowerCase();
  const list=DATA.filter(it=>{
    if(cur!=='all'&&it.g!==cur)return false;
    if(!kw)return true;
    return (it.t+' '+it.sub+' '+it.a).toLowerCase().includes(kw);
  });
  count.textContent='共 '+list.length+' 条';
  if(!list.length){grid.innerHTML='<div class="nores">没有匹配的笔记，换个关键词试试。</div>';return;}
  grid.innerHTML=list.map(it=>{
    const links=it.links.map(l=>'<a href="'+l[1]+'" target="_blank">'+l[0]+'</a>').join('');
    return '<div class="card"><span class="tag" style="background:'+gcolor[it.g]+'">'+esc(it.gname)+'</span>'+
      '<h3>'+esc(it.t)+'</h3>'+(it.sub?'<p class="sub">'+esc(it.sub)+'</p>':'')+
      '<p class="author">✍ '+esc(it.a)+'</p><div class="links">'+links+'</div></div>';
  }).join('');
}
q.addEventListener('input',render);
tabs.querySelectorAll('.tab').forEach(b=>b.addEventListener('click',()=>{
  tabs.querySelectorAll('.tab').forEach(x=>x.classList.remove('on'));b.classList.add('on');cur=b.dataset.g;render();
}));
render();
</script></body></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--group", action="append", required=True, metavar="LABEL=DIR:GLOB",
                    help="A note group. Repeat for each folder. LABEL=DIR:GLOB")
    ap.add_argument("--booklist", help="Reading-list markdown for Chinese-name lookup")
    ap.add_argument("--out", required=True, help="Output folder for the index (and copies if --copy)")
    ap.add_argument("--title", default="读书笔记总索引库")
    ap.add_argument("--desc", default="一个索引，检索全部笔记")
    ap.add_argument("--copy", action="store_true", help="Copy notes into <out>/NN_LABEL folders")
    args = ap.parse_args(argv)

    zh_names = load_zh_names(args.booklist)
    zh_keys = list(zh_names.keys())
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    groups_data = []
    for gi, spec in enumerate(args.group):
        if "=" not in spec or ":" not in spec:
            ap.error("bad --group %r (want LABEL=DIR:GLOB)" % spec)
        label, rest = spec.split("=", 1)
        directory, pattern = rest.rsplit(":", 1)
        rows, _ = scan_group(label, directory, pattern, zh_names, zh_keys)
        print("[group] %-14s %3d books" % (label, len(rows)))
        groups_data.append((gi, label, rows))
        if args.copy:
            dest = out / ("%02d_%s" % (gi + 1, label))
            dest.mkdir(parents=True, exist_ok=True)
            for stem, zh, author, formats in rows:
                for ext, fn in formats.items():
                    src = Path(directory) / fn
                    if src.is_file() and not (dest / fn).exists():
                        shutil.copy2(str(src), str(dest / fn))

    items = build_items(groups_data)
    payload = json.dumps(items, ensure_ascii=False)
    doc = (HTML_TPL.replace("__TITLE__", htmllib.escape(args.title))
                   .replace("__DESC__", htmllib.escape(args.desc))
                   .replace("__PAYLOAD__", payload)
                   .replace("__COLORS__", json.dumps(GROUP_COLORS)))
    html_path = out / "00_总索引.html"
    html_path.write_text(doc, encoding="utf-8")

    # Markdown index
    md = ["# " + args.title, "", "> " + args.desc, "", "共 %d 份笔记。" % len(items), ""]
    for gi, label, rows in groups_data:
        md += ["## %s（%d）" % (label, len(rows)), ""]
        for stem, zh, author, formats in rows:
            links = " · ".join("[%s](%s/%s)" % (ext.upper(), "%02d_%s" % (gi + 1, label), urllib.parse.quote(fn))
                               for ext, fn in formats.items())
            name = (zh + " " + stem) if zh else stem
            md.append("- %s — %s ｜ %s" % (name, author or "—", links))
        md.append("")
    md_path = out / "00_总索引.md"
    md_path.write_text("\n".join(md), encoding="utf-8")

    print("[ok] %d items -> %s" % (len(items), out))
    print("[ok] HTML, Markdown index written.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
