# -*- coding: utf-8 -*-
"""Build a self-contained, searchable HTML master index over one or more note folders.

Features beyond a plain list:
  - **Tags**: each book carries tags drawn from an optional reading-list (English
    difficulty A/B/C + batch category) and an optional Chinese-theme table
    (史学 / 文学 / 小说 ...). Tags render as clickable filter chips.
  - **Reading progress**: each card has a read/unread toggle, persisted in the
    browser's localStorage, with a live progress bar (read / total / percent) and
    an "unread only" switch. Per-device, no server needed.
  - **Search + group filter** as before.

Scans note folders, extracts title / Chinese name / author from file names and the
`> Author:` / `> By X |` header, and emits one offline HTML page plus a Markdown
index. `--copy` assembles the three-file sets into numbered folders so
`index + notes` is a ready-to-share library.

Usage:
    python build_master_index.py \
        --group "中文精读=DIR1:*-读书笔记_OCR增强版.md:cn" \
        --group "中文通俗=DIR2:*-读书笔记（通俗版）.md:cn" \
        --group "英文通俗=DIR3:*-reading-notes-plain.md:en" \
        --booklist "DIR3/精选书单-100本.md" \
        --cn-index "DIR1/大家小书-读书笔记总索引.md" \
        --out "D:/.../读书笔记共享库" [--title "读书笔记总索引库"] [--copy]

Group spec:  LABEL=DIR:GLOB[:kind]   kind is 'en' or 'cn'; optional (a glob
containing 'reading-notes' defaults to 'en', otherwise 'cn').

Booklist:  markdown reading list with sections `## 第 N 批 · <category>（N 本）` and
rows `| N | 中文名 English Name | A/B/C | ... |`. Supplies zh name, difficulty, category.

cn-index:  Chinese master index whose theme table rows are
`| [书名](..._OCR增强版.md) | 主题 | [书名](...) | 主题 |`. Supplies the theme tag.

Only Python 3 stdlib is used.
"""
import argparse
import difflib
import glob
import html as htmllib
import json
import os
import re
import shutil
import sys
import unicodedata
import urllib.parse
from pathlib import Path

GROUP_COLORS = ["#2563eb", "#7c3aed", "#0891b2", "#be185d", "#4d7c0f", "#b45309"]

# Chinese theme normalisation → one of the six reading-theme buckets.
CN_THEME_MAP = {
    "史学": "史学与史论", "文学": "文学与鉴赏", "小说": "小说与人物",
    "小说人物": "小说与人物", "语言文字": "语言与文字", "宗教民俗": "宗教与民俗",
    "文化生活": "文化生活与艺术",
}
CN_THEME_VALUES = set(CN_THEME_MAP.keys())

# Number words ↔ digits, so "Eighty Days" (file name) matches "80 Days" (booklist).
NUM_WORDS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
    "seven": "7", "eight": "8", "nine": "9", "ten": "10", "eleven": "11",
    "twelve": "12", "twenty": "20", "eighty": "80", "hundred": "100",
}


def norm_title(s):
    """Normalize a title for matching: quotes, accents, digits, spacing, case."""
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[（(][^）)]*[）)]", " ", s)  # drop trailing (annotations)
    words = re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()
    words = [NUM_WORDS.get(w, w) for w in words]
    return " ".join(words)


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
    # Chinese notes: "> 费孝通 著 / ...", "> 顾颉刚 讲述 / 何启君 整理 / ..."
    m = re.search(r"^>\s*([^\s/｜、]+)\s*(?:著|讲述|撰|编|编著|主编|著译|口述|整理)", head, re.M)
    if m:
        return m.group(1).strip()
    m = re.search(r"^>\s*([^\s/｜、]+)\s+[/｜]", head, re.M)
    if m:
        return m.group(1).strip()
    return ""


def load_en_meta(booklist):
    """Return {norm_title: {"zh","difficulty","category"}} from a reading list.
    Keys are normalized (norm_title) so file names and list names can differ in
    quotes, accents, number words, or annotation suffixes."""
    meta = {}
    if not booklist or not os.path.isfile(booklist):
        return meta
    cur_cat = ""
    with open(booklist, "r", encoding="utf-8-sig", errors="ignore") as f:
        for line in f:
            h = re.match(r"^##\s*第\s*\d+\s*批\s*·\s*(.+?)（", line)
            if h:
                cur_cat = h.group(1).strip()
                continue
            m = re.match(r"^\|\s*\d+\s*\|\s*(.+?)\s*\|\s*([ABC])\s*\|", line)
            if not m:
                continue
            cell, diff = m.group(1).strip(), m.group(2)
            # Drop a trailing annotation like "（马可·奥勒留）" before finding the English name.
            cell_clean = re.sub(r"\s*[（(][^）)]*[）)]\s*$", "", cell).strip()
            em = re.search(r"\s+([A-Z][A-Za-z0-9'’\-\.\:\,\s\(\)]*)$", cell_clean)
            if em:
                en = em.group(1).strip()
                meta[norm_title(en)] = {"zh": cell_clean[: em.start()].strip(), "difficulty": diff, "category": cur_cat}
    return meta


def load_cn_theme(index_md):
    """Return {chinese_title: theme_bucket} from the Chinese master index tables.
    Only accepted when the second cell is one of the six known theme words, so the
    author tables elsewhere in the same file do not masquerade as themes."""
    themes = {}
    if not index_md or not os.path.isfile(index_md):
        return themes
    with open(index_md, "r", encoding="utf-8-sig", errors="ignore") as f:
        text = f.read()
    for name, theme in re.findall(r"\[([^\]]+)\]\([^)]*_OCR增强版\.md\)\s*\|\s*([^|\n]+?)\s*\|", text):
        t = theme.strip()
        if t in CN_THEME_VALUES:
            themes[name.strip()] = CN_THEME_MAP[t]
    return themes


def en_lookup(stem, en_meta, norm_keys):
    """Find the reading-list entry for a file-name stem. Exact normalized match
    first, then difflib over normalized keys (cutoff 0.62)."""
    k = norm_title(stem)
    if k in en_meta:
        return en_meta[k]
    close = difflib.get_close_matches(k, norm_keys, n=1, cutoff=0.62)
    return en_meta[close[0]] if close else None


def scan_group(directory, pattern):
    """Return rows as (stem, formats, author) for one group."""
    full = os.path.join(directory, pattern)
    md_files = sorted(glob.glob(full))
    suffix = pattern.split("*", 1)[1] if "*" in pattern else pattern
    rows = []
    for path in md_files:
        name = os.path.basename(path)
        stem = name[: -len(suffix)] if suffix and name.endswith(suffix) else os.path.splitext(name)[0]
        formats = {}
        name_no_ext = name[:-3] if name.lower().endswith(".md") else os.path.splitext(name)[0]
        for ext in ("md", "html", "pdf"):
            cand = os.path.join(directory, name_no_ext + "." + ext)
            if os.path.isfile(cand):
                formats[ext] = os.path.basename(cand)
        formats.setdefault("md", name)
        author = parse_author(read_head(path))
        rows.append((stem, formats, author))
    return rows


def kind_of(spec_kind, pattern):
    if spec_kind:
        return spec_kind
    return "en" if "reading-notes" in pattern else "cn"


def esc(s):
    return (s + "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


HTML_TPL = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f6f7f9;--card:#fff;--ink:#1f2430;--sub:#6b7280;--line:#e5e7eb;--accent:#2563eb;--done:#059669;}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:-apple-system,"Segoe UI","Microsoft YaHei",sans-serif;line-height:1.6}
.wrap{max-width:1120px;margin:0 auto;padding:32px 20px 80px}
header h1{font-size:30px;margin:0 0 6px}header p{margin:0;color:var(--sub);font-size:14px}
.prog{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 20px;margin:22px 0 8px;box-shadow:0 1px 3px rgba(0,0,0,.03)}
.prog .top{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:8px;margin-bottom:10px}
.prog .lbl{font-size:14px;color:var(--sub)}.prog b{font-size:22px;color:var(--done)}
.bar{height:10px;background:#eef1f5;border-radius:6px;overflow:hidden}
.bar>i{display:block;height:100%;width:0;background:linear-gradient(90deg,#34d399,#059669);transition:width .3s}
.prog .mini{margin-top:8px;font-size:12px;color:var(--sub)}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin:14px 0}
.stat{flex:1;min-width:110px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.stat b{font-size:24px;display:block;line-height:1.2}.stat span{font-size:12px;color:var(--sub)}
.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin:16px 0 10px;position:sticky;top:0;background:var(--bg);padding:10px 0;z-index:3}
input[type=text]{flex:1;min-width:200px;padding:11px 14px;border:1px solid var(--line);border-radius:10px;font-size:15px;outline:none;background:#fff}
input[type=text]:focus{border-color:var(--accent)}
.tabs{display:flex;gap:8px;flex-wrap:wrap}
button.tab{padding:9px 14px;border:1px solid var(--line);background:#fff;border-radius:10px;cursor:pointer;font-size:13px;color:var(--ink)}
button.tab.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.toggle{padding:9px 14px;border:1px solid var(--line);background:#fff;border-radius:10px;cursor:pointer;font-size:13px}
.toggle.on{background:var(--done);color:#fff;border-color:var(--done)}
.tagbox{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:12px 14px;margin:6px 0 12px}
.tagrow{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:5px 0}
.tagrow .dim{font-size:12px;color:var(--sub);min-width:44px}
.chip{font-size:12px;padding:4px 10px;border:1px solid var(--line);border-radius:20px;cursor:pointer;background:#f9fafb;color:var(--ink);user-select:none}
.chip.on{background:var(--accent);color:#fff;border-color:var(--accent)}
.chip.diff{font-weight:600}
.clear{font-size:12px;color:var(--accent);cursor:pointer;margin-left:auto;text-decoration:underline}
.count{color:var(--sub);font-size:13px;margin:6px 0 14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--line);border-radius:12px;padding:15px 17px;box-shadow:0 1px 2px rgba(0,0,0,.03);position:relative;transition:.15s}
.card.done{border-left-color:var(--done);opacity:.72}
.card.done h3{text-decoration:line-through;text-decoration-color:#bbb}
.card .tag{display:inline-block;font-size:11px;padding:2px 8px;border-radius:20px;color:#fff;margin-bottom:8px}
.card h3{margin:0 0 2px;font-size:16px;padding-right:34px}
.card .sub{color:var(--sub);font-size:12px;margin:0 0 6px}
.card .author{color:var(--sub);font-size:13px;margin:0 0 8px}
.card .ctags{display:flex;gap:5px;flex-wrap:wrap;margin-bottom:10px}
.card .ctags i{font-style:normal;font-size:10px;padding:1px 7px;border-radius:10px;background:#eef1f5;color:#555}
.card .ctags i.d{color:#fff}
.links{display:flex;gap:7px;flex-wrap:wrap}
.links a{text-decoration:none;font-size:12px;padding:4px 9px;border:1px solid var(--line);border-radius:8px;color:var(--accent);background:#f9fafb}
.links a:hover{background:var(--accent);color:#fff;border-color:var(--accent)}
.chk{position:absolute;top:13px;right:13px;width:24px;height:24px;border:2px solid #cbd5e1;border-radius:50%;cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:13px;color:#fff;background:#fff}
.chk.on{background:var(--done);border-color:var(--done)}
.nores{color:var(--sub);padding:40px;text-align:center}
footer{margin-top:50px;color:var(--sub);font-size:12px;text-align:center;line-height:1.8}
</style></head><body><div class="wrap">
<header><h1>__TITLE__</h1><p>__DESC__</p></header>
<div class="prog"><div class="top"><span class="lbl">阅读进度</span><span><b id="pct">0%</b> <span class="lbl">已读 <span id="readn">0</span> / <span id="totaln">0</span></span></span></div>
<div class="bar"><i id="barfill"></i></div>
<div class="mini">点每张卡片右上角的圆圈可标记「已读」，进度自动保存在本机浏览器。整体重置：<span class="clear" id="resetAll">清空进度</span></div></div>
<div class="stats" id="stats"></div>
<div class="toolbar">
<input type="text" id="q" placeholder="搜索书名 / 英文名 / 作者…">
<div class="tabs" id="tabs"></div>
<button class="toggle" id="unreadOnly">仅看未读</button></div>
<div class="tagbox" id="tagbox"></div>
<div class="count" id="count"></div>
<div class="grid" id="grid"></div>
<footer>由 build_master_index.py 生成 · 单文件、可离线使用 · 进度存于本机浏览器。</footer>
</div>
<script>
const DATA=__PAYLOAD__;
const GCOL=__GROUP_COLORS__;
const DCOL={"A":"#059669","B":"#d97706","C":"#dc2626"};
const LSK='reading-progress-v1';
let done=new Set(JSON.parse(localStorage.getItem(LSK)||'[]'));
const grid=document.getElementById('grid'),q=document.getElementById('q'),count=document.getElementById('count');
const unreadBtn=document.getElementById('unreadOnly');
const groups=[...new Set(DATA.map(x=>x.g))];
const gcolor={};groups.forEach((g,i)=>gcolor[g]=GCOL[i%GCOL.length]);
const dims={};DATA.forEach(it=>(it.tags||[]).forEach(t=>{dims[t.k]=dims[t.k]||new Set();dims[t.k].add(t.v);}));
let selTags=new Set();
let cur='all', unread=false;
function esc(s){return (s+'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}
function save(){localStorage.setItem(LSK,JSON.stringify([...done]));}
function updateProgress(){
  const total=DATA.length, read=[...done].filter(id=>DATA.some(x=>x.id===id)).length;
  const pct=total?Math.round(read/total*100):0;
  document.getElementById('pct').textContent=pct+'%';
  document.getElementById('readn').textContent=read;
  document.getElementById('totaln').textContent=total;
  document.getElementById('barfill').style.width=pct+'%';
  document.getElementById('stats').innerHTML='<div class="stat"><b>'+total+'</b><span>笔记总数</span></div>'+
    groups.map(g=>'<div class="stat"><b>'+DATA.filter(x=>x.g===g).length+'</b><span>'+esc(DATA.find(x=>x.g===g).gname)+'</span></div>').join('')+
    '<div class="stat"><b>'+read+'</b><span>已读</span></div><div class="stat"><b>'+(total-read)+'</b><span>未读</span></div>';
}
const tabs=document.getElementById('tabs');
tabs.innerHTML='<button class="tab on" data-g="all">全部 '+DATA.length+'</button>'+
  groups.map(g=>'<button class="tab" data-g="'+g+'">'+esc(DATA.find(x=>x.g===g).gname)+'</button>').join('');
const tagbox=document.getElementById('tagbox');
function renderTags(){
  tagbox.innerHTML=Object.keys(dims).map(k=>{
    const vals=[...dims[k]].sort();
    const chips=vals.map(v=>{
      const key=k+'::'+v, on=selTags.has(key);
      const isDiff=k==='难度'?' diff':'';
      let style='';
      if(k==='难度'&&DCOL[v]) style=on?('background:'+DCOL[v]+';border-color:'+DCOL[v]):('color:'+DCOL[v]+';border-color:'+DCOL[v]);
      return '<span class="chip'+isDiff+(on?' on':'')+'" data-key="'+esc(key)+'" style="'+style+'">'+esc(v)+'</span>';
    }).join('');
    return '<div class="tagrow"><span class="dim">'+esc(k)+'</span>'+chips+'</div>';
  }).join('')+'<div class="tagrow"><span class="clear" id="clearTags">清除标签筛选</span></div>';
  tagbox.querySelectorAll('.chip').forEach(c=>c.onclick=()=>{
    const key=c.dataset.key;
    if(selTags.has(key))selTags.delete(key);else selTags.add(key);
    renderTags();render();
  });
  const cl=document.getElementById('clearTags');if(cl)cl.onclick=()=>{selTags.clear();renderTags();render();};
}
function matchTag(it){return !selTags.size || (it.tags||[]).some(t=>selTags.has(t.k+'::'+t.v));}
function render(){
  const kw=q.value.trim().toLowerCase();
  const list=DATA.filter(it=>{
    if(cur!=='all'&&it.g!==cur)return false;
    if(unread&&done.has(it.id))return false;
    if(!matchTag(it))return false;
    if(!kw)return true;
    const hay=(it.t+' '+it.sub+' '+it.a+' '+(it.tags||[]).map(t=>t.v).join(' ')).toLowerCase();
    return hay.includes(kw);
  });
  count.textContent='共 '+list.length+' 条';
  if(!list.length){grid.innerHTML='<div class="nores">没有匹配的笔记，换个条件或清除筛选。</div>';return;}
  grid.innerHTML=list.map(it=>{
    const isDone=done.has(it.id);
    const links=it.links.map(l=>'<a href="'+l[1]+'" target="_blank">'+l[0]+'</a>').join('');
    const ctags=(it.tags||[]).map(t=>{
      const st=(t.k==='难度'&&DCOL[t.v])?' class="d" style="background:'+DCOL[t.v]+'"':'';
      return '<i'+st+'>'+esc(t.v)+'</i>';
    }).join('');
    return '<div class="card'+(isDone?' done':'')+'">'+
      '<div class="chk'+(isDone?' on':'')+'" data-id="'+esc(it.id)+'" title="标记已读">'+(isDone?'✓':'')+'</div>'+
      '<span class="tag" style="background:'+gcolor[it.g]+'">'+esc(it.gname)+'</span>'+
      '<h3>'+esc(it.t)+'</h3>'+(it.sub?'<p class="sub">'+esc(it.sub)+'</p>':'')+
      '<p class="author">✍ '+esc(it.a)+'</p>'+
      (ctags?'<div class="ctags">'+ctags+'</div>':'')+
      '<div class="links">'+links+'</div></div>';
  }).join('');
  grid.querySelectorAll('.chk').forEach(b=>b.onclick=e=>{
    e.preventDefault();const id=b.dataset.id;
    if(done.has(id))done.delete(id);else done.add(id);
    save();updateProgress();render();
  });
}
q.addEventListener('input',render);
tabs.querySelectorAll('.tab').forEach(b=>b.onclick=()=>{
  tabs.querySelectorAll('.tab').forEach(x=>x.classList.remove('on'));b.classList.add('on');cur=b.dataset.g;render();
});
unreadBtn.onclick=()=>{unread=!unread;unreadBtn.classList.toggle('on',unread);render();};
document.getElementById('resetAll').onclick=()=>{if(confirm('清空全部已读标记？')){done.clear();save();updateProgress();render();}};
renderTags();updateProgress();render();
</script></body></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--group", action="append", required=True, metavar="LABEL=DIR:GLOB[:kind]")
    ap.add_argument("--booklist", help="Reading-list markdown (English difficulty + category + zh name)")
    ap.add_argument("--cn-index", dest="cn_index", help="Chinese master index (theme table)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="读书笔记总索引库")
    ap.add_argument("--desc", default="一个索引，检索全部笔记 · 支持标签筛选与阅读进度")
    ap.add_argument("--copy", action="store_true", help="Copy notes into <out>/NN_LABEL folders")
    args = ap.parse_args(argv)

    en_meta = load_en_meta(args.booklist)
    cn_themes = load_cn_theme(args.cn_index)
    norm_keys = list(en_meta.keys())
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # parse groups first
    groups = []  # (gi, label, kind, directory, pattern)
    for gi, spec in enumerate(args.group):
        if "=" not in spec or ":" not in spec:
            ap.error("bad --group %r (want LABEL=DIR:GLOB[:kind])" % spec)
        label, rest = spec.split("=", 1)
        bits = rest.rsplit(":", 1)
        kind = None
        if len(bits) == 2 and bits[1] in ("en", "cn"):
            rest2, kind = bits[0], bits[1]
        else:
            rest2 = rest
        directory, pattern = rest2.rsplit(":", 1)
        kind = kind_of(kind, pattern)
        groups.append((gi, label, kind, directory, pattern))

    items = []
    for gi, label, kind, directory, pattern in groups:
        rows = scan_group(directory, pattern)
        print("[group] %-12s %-3s %3d books" % (label, kind, len(rows)))
        if args.copy:
            dest = out / ("%02d_%s" % (gi + 1, label))
            dest.mkdir(parents=True, exist_ok=True)
        for stem, formats, author in rows:
            if args.copy:
                for ext, fn in formats.items():
                    src = Path(directory) / fn
                    if src.is_file() and not (dest / fn).exists():
                        shutil.copy2(str(src), str(dest / fn))
            folder = "%02d_%s" % (gi + 1, label)
            links = [[ext.upper(), folder + "/" + urllib.parse.quote(formats[ext])] for ext in ("md", "html", "pdf") if ext in formats]
            tags, zh = [], ""
            if kind == "en":
                m = en_lookup(stem, en_meta, norm_keys)
                if m:
                    zh = m["zh"]
                    if m.get("difficulty"):
                        tags.append({"k": "难度", "v": m["difficulty"]})
                    if m.get("category"):
                        tags.append({"k": "分类", "v": m["category"]})
            else:
                th = cn_themes.get(stem, "")
                if th:
                    tags.append({"k": "主题", "v": th})
            items.append({
                "id": "%d::%s" % (gi, stem), "g": "g%d" % gi, "gname": label,
                "t": zh or stem, "sub": stem if zh else "", "a": author or "",
                "tags": tags, "links": links,
            })

    payload = json.dumps(items, ensure_ascii=False)
    doc = (HTML_TPL.replace("__TITLE__", htmllib.escape(args.title))
                   .replace("__DESC__", htmllib.escape(args.desc))
                   .replace("__PAYLOAD__", payload)
                   .replace("__GROUP_COLORS__", json.dumps(GROUP_COLORS)))
    (out / "00_总索引.html").write_text(doc, encoding="utf-8")

    # Markdown index
    md = ["# " + args.title, "", "> " + args.desc, "", "共 %d 份笔记。" % len(items), ""]
    for gi, label, kind, directory, pattern in groups:
        sub = [x for x in items if x["g"] == "g%d" % gi]
        md += ["## %s（%d）" % (label, len(sub)), ""]
        for it in sub:
            tagstr = (" · " + "/".join(t["v"] for t in it["tags"])) if it["tags"] else ""
            links = " · ".join("[%s](%s)" % (l[0], urllib.parse.unquote(l[1])) for l in it["links"])
            md.append("- %s — %s%s ｜ %s" % (it["t"], it["a"] or "—", tagstr, links))
        md.append("")
    (out / "00_总索引.md").write_text("\n".join(md), encoding="utf-8")

    print("[ok] %d items -> %s" % (len(items), out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
