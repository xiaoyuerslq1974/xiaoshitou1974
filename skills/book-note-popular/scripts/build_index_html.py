# -*- coding: utf-8 -*-
"""生成可视化索引首页（自包含 HTML，纯前端搜索/筛选/排序）。

输入 index_records.json（工作目录），扫描输出目录下已生成的笔记建立链接。
用法:
    python build_index_html.py --lib <笔记输出目录> [--work <index_records.json 所在目录>]
也可用环境变量 BOOKNOTE_OUT / BOOKNOTE_WORK。
"""
import json, os, glob, re, sys, argparse

ap = argparse.ArgumentParser(description="生成可视化索引首页")
ap.add_argument('--lib', default=os.environ.get('BOOKNOTE_OUT', ''), help='笔记输出目录（必填）')
ap.add_argument('--work', default=os.environ.get('BOOKNOTE_WORK', ''), help='index_records.json 所在目录，缺省当前目录')
ap.add_argument('--name', default='00_世界名著分类索引库.html', help='输出文件名')
A = ap.parse_args()
LIB = A.lib
if not LIB:
    sys.exit('缺少 --lib 或环境变量 BOOKNOTE_OUT')
WORKDIR = A.work or os.getcwd()
recs = json.load(open(os.path.join(WORKDIR, 'index_records.json'), encoding='utf-8'))

def norm(s):
    return re.sub(r'[^一-鿿0-9A-Za-z]', '', s)

# 扫描已生成的通俗版笔记，建立 书名->链接
href = {}
for p in glob.glob(os.path.join(LIB,'*读书笔记（通俗版）.html')):
    base = os.path.basename(p)
    name = base.split('-读书笔记')[0]
    href[norm(name)] = base
for r in recs:
    r['href'] = href.get(norm(r['name']), '')

data = json.dumps(recs, ensure_ascii=False)

TPL = r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>世界名著中文版 · 分类索引库</title>
<style>
:root{--paper:#f6f1e7;--card:#fffdf8;--ink:#2f2a24;--sub:#7a7062;--line:#e2d9c6;--brand:#2f4f4f;--accent:#a4632e;--done:#3f7d4f;--todo:#b8860b}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC",system-ui,sans-serif;line-height:1.6}
.wrap{max-width:1240px;margin:0 auto;padding:34px 24px 70px}
header h1{font-size:30px;margin:0 0 6px;letter-spacing:1px}
header p{margin:0;color:var(--sub);font-size:14px}
.stats{display:flex;gap:14px;flex-wrap:wrap;margin:26px 0}
.stat{flex:1;min-width:150px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 20px;box-shadow:0 2px 8px rgba(0,0,0,.03)}
.stat b{display:block;font-size:30px;color:var(--brand)}
.stat span{font-size:13px;color:var(--sub)}
.sec{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:22px 24px;margin-bottom:20px}
.sec h2{font-size:17px;margin:0 0 14px;padding-left:10px;border-left:4px solid var(--accent)}
.dims{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}
.dim{background:#fbf8f1;border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.dim h3{margin:0 0 6px;font-size:14px;color:var(--brand)}
.dim p{margin:0;font-size:12.5px;color:var(--sub)}
.circles{display:flex;flex-wrap:wrap;gap:10px}
.cir{background:#fbf8f1;border:1px solid var(--line);border-radius:20px;padding:8px 15px;font-size:13px;cursor:pointer;transition:.15s}
.cir:hover{border-color:var(--brand);background:#eef3f1}
.cir.on{background:var(--brand);color:#fff;border-color:var(--brand)}
.cir em{font-style:normal;color:var(--accent);font-weight:bold;margin-left:5px}
.cir.on em{color:#ffe08a}
.bar{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:14px}
.bar input,.bar select{background:#fff;border:1px solid var(--line);border-radius:6px;padding:8px 10px;font-size:13px;color:var(--ink);font-family:inherit}
.bar input{flex:1;min-width:220px}
.bar button{background:var(--brand);color:#fff;border:0;border-radius:6px;padding:8px 15px;font-size:13px;cursor:pointer}
.bar button.ghost{background:#f0eade;color:var(--ink);border:1px solid var(--line)}
.meta{font-size:13px;color:var(--sub);margin:10px 2px}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{padding:9px 8px;text-align:left;border-bottom:1px solid var(--line);white-space:nowrap}
th{background:#f0eade;cursor:pointer;user-select:none;position:sticky;top:0;font-size:12.5px;color:var(--brand)}
th:hover{background:#e8e0d0}
tbody tr:hover{background:#fbf8f1}
.bk{font-weight:600}
.bk a{color:var(--accent);text-decoration:none;border-bottom:1px dotted var(--accent)}
.badge{display:inline-block;padding:2px 9px;border-radius:10px;font-size:11.5px}
.badge.done{background:#e3f0e6;color:var(--done)}
.badge.todo{background:#f7eed4;color:var(--todo)}
.tag{display:inline-block;background:#f0ece2;color:#6b6152;border-radius:4px;padding:1px 7px;font-size:11.5px}
.note{font-size:12px;color:var(--sub);margin-top:14px}
::-webkit-scrollbar{height:9px;width:9px}::-webkit-scrollbar-thumb{background:#cfc4ae;border-radius:5px}
</style></head><body><div class="wrap">
<header>
  <h1>世界名著中文版 · 分类索引库</h1>
  <p>162 本文学藏书的多面分类总索引 —— 可按文学圈、体裁、时期、流派、主题检索，绿色为已做通俗版笔记</p>
</header>
<div class="stats" id="stats"></div>

<div class="sec">
  <h2>分类架构（多面分类法）</h2>
  <div class="dims" id="dims"></div>
</div>

<div class="sec">
  <h2>按文学圈浏览</h2>
  <div class="circles" id="circles"></div>
  <div class="note">点击标签筛选；「全部」清除筛选。一本书可跨流派与主题，此处以主导特征归类。</div>
</div>

<div class="sec">
  <h2>书目总表</h2>
  <div class="bar">
    <input id="q" placeholder="搜索书名 / 流派 / 主题 / 关键词…">
    <select id="fCircle"></select>
    <select id="fGenre"></select>
    <select id="fEra"></select>
    <select id="fStatus"><option value="">全部状态</option><option value="已做">已做</option><option value="待做">待做</option></select>
    <button id="reset" class="ghost">重置</button>
  </div>
  <div class="meta" id="meta"></div>
  <div style="overflow:auto;max-height:640px">
  <table><thead><tr>
    <th data-k="id">序号</th><th data-k="name">书名</th><th data-k="circle">文学圈</th>
    <th data-k="genre">体裁</th><th data-k="era">时期</th><th data-k="school">流派</th>
    <th data-k="theme">主题</th><th data-k="scale">规模</th><th data-k="status">状态</th>
  </tr></thead><tbody id="tb"></tbody></table></div>
</div>
</div>
<script>
const DATA = __DATA__;
const DIMNOTES = [
 ['文学圈','主导航维度，按文学传统与地域划分为 11 类；K 类为类型小说与通俗读物'],
 ['体裁','按文本形态划分：长篇小说 / 中短篇集 / 戏剧 / 诗歌 / 传记回忆 / 散文 / 社科纪实等'],
 ['时期','文学史大致分期，从古代、中世纪到 21 世纪现当代'],
 ['流派','创作流派与手法，如批判现实主义、现代主义、存在主义、魔幻现实主义等'],
 ['主题','核心题材，用于主题阅读串联，如自我求索、苦难救赎、爱情婚姻等'],
 ['规模','按原著 txt 字符数粗分，仅供参考，非纸质页数'],
 ['笔记状态','已做 = 通俗版三件套（md/html/pdf）已生成，书名可点击打开']
];
const $ = s => document.querySelector(s);
const uniq = k => [...new Set(DATA.map(d=>d[k]))];
const cnt = (k,v) => DATA.filter(d=>d[k]===v).length;

// 统计卡
const done = DATA.filter(d=>d.status==='已做').length;
$('#stats').innerHTML = [
 [DATA.length,'藏书总数'],[uniq('circle').length,'文学圈'],
 [uniq('genre').length,'体裁类别'],[done,'已做笔记'],[DATA.length-done,'待做']
].map(([n,l])=>`<div class="stat"><b>${n}</b><span>${l}</span></div>`).join('');

// 维度说明
$('#dims').innerHTML = DIMNOTES.map(([k,v])=>
 `<div class="dim"><h3>${k}</h3><p>${v}</p></div>`).join('');

// 文学圈导航
const circles = uniq('circle').sort((a,b)=>cnt('circle',b)-cnt('circle',a));
$('#circles').innerHTML = `<span class="cir on" data-c="">全部</span>` +
 circles.map(c=>`<span class="cir" data-c="${c}">${c}<em>${cnt('circle',c)}</em></span>`).join('');

// 下拉选项
function fill(id, k, label){ $(id).innerHTML = `<option value="">${label}</option>` +
 uniq(k).map(v=>`<option value="${v}">${v}</option>`).join(''); }
fill('#fCircle','circle','全部文学圈');
fill('#fGenre','genre','全部体裁');
fill('#fEra','era','全部时期');

let sortK='id', sortDir=1;
function render(){
  const q=$('#q').value.trim().toLowerCase();
  const c=$('#fCircle').value, g=$('#fGenre').value, e=$('#fEra').value, s=$('#fStatus').value;
  let rows = DATA.filter(d=>{
    if(c && d.circle!==c) return false;
    if(g && d.genre!==g) return false;
    if(e && d.era!==e) return false;
    if(s && d.status!==s) return false;
    if(q && !((d.name+d.school+d.theme+d.circle+d.genre).toLowerCase().includes(q))) return false;
    return true;
  });
  rows.sort((a,b)=>{
    let x=a[sortK],y=b[sortK];
    if(typeof x==='number') return (x-y)*sortDir;
    return String(x).localeCompare(String(y),'zh')*sortDir;
  });
  $('#meta').textContent = `共 ${rows.length} 本 / ${DATA.length} 本　·　点表头可排序`;
  $('#tb').innerHTML = rows.map(d=>{
    const bk = d.href ? `<a href="${encodeURI(d.href)}" title="打开通俗版笔记">${d.name}</a>` : d.name;
    return `<tr>
      <td>${d.id}</td><td class="bk">${bk}</td>
      <td><span class="tag">${d.circle}</span></td><td>${d.genre}</td>
      <td>${d.era}</td><td>${d.school}</td><td>${d.theme}</td>
      <td>${d.scale}</td>
      <td><span class="badge ${d.status==='已做'?'done':'todo'}">${d.status}</span></td>
    </tr>`;
  }).join('');
}
['#q','#fCircle','#fGenre','#fEra','#fStatus'].forEach(s=>$(s).addEventListener('input',render));
$('#reset').onclick=()=>{['#q','#fCircle','#fGenre','#fEra','#fStatus'].forEach(s=>$(s).value='');
  document.querySelectorAll('.cir').forEach(x=>x.classList.toggle('on',x.dataset.c===''));render();};
document.querySelectorAll('.cir').forEach(x=>x.onclick=()=>{
  document.querySelectorAll('.cir').forEach(y=>y.classList.remove('on'));
  x.classList.add('on'); $('#fCircle').value=x.dataset.c; render();
});
document.querySelectorAll('th').forEach(th=>th.onclick=()=>{
  const k=th.dataset.k; sortDir = (k===sortK)? -sortDir : 1; sortK=k; render();
});
render();
</script></body></html>'''

html = TPL.replace('__DATA__', data)
out = os.path.join(LIB, A.name)
open(out,'w',encoding='utf-8').write(html)
print('HTML已保存', out, '大小', len(html))
print('带笔记链接', sum(1 for r in recs if r['href']))
