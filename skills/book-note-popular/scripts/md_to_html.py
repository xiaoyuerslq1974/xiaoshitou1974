# -*- coding: utf-8 -*-
"""把通俗版读书笔记 md 转成排版精美的 HTML（纯标准库，无第三方依赖）。

用法:
    python md_to_html.py <输入.md> <输出.html> [--title "标题"]

设计要点：
- 支持 h1/h2、段落、引用、分隔线、有序/无序列表、表格、粗体/斜体
- 含【原文】的列表项自动渲染为金句卡片（class=quote-item）
- 暖色调、适合打印的 CSS（@media print 避免表格/金句跨页断裂）
"""
import re, html, argparse

def inline(s):
    s = html.escape(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s)
    return s

def md_to_html(md):
    lines = md.split('\n')
    out, list_stack = [], []   # list_stack: 'ul' / 'ol'

    def close_lists():
        while list_stack:
            out.append(f'</{list_stack.pop()}>')

    i = 0
    while i < len(lines):
        ln = lines[i].rstrip()
        # 表格
        if ln.startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i + 1].strip()):
            close_lists()
            header = [c.strip() for c in ln.strip('|').split('|')]
            out.append('<table><thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in header) + '</tr></thead><tbody>')
            i += 2
            while i < len(lines) and lines[i].strip().startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                out.append('<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in cells) + '</tr>')
                i += 1
            out.append('</tbody></table>')
            continue
        m_ol = re.match(r'^(\d+)\. (.*)$', ln)
        m_cont = re.match(r'^——\s*(.*)$', ln.strip())
        if m_cont and out and out[-1].endswith('</li>') and 'quote-item' in out[-1]:
            # 金句卡内的续行（—— 注解）：并入上一张卡片，避免编号被重置
            out[-1] = out[-1][:-5] + f'<span class="qnote">—— {inline(m_cont.group(1))}</span></li>'
        elif ln.startswith('# '):
            close_lists(); out.append(f'<h1>{inline(ln[2:])}</h1>')
        elif ln.startswith('## '):
            close_lists(); out.append(f'<h2>{inline(ln[3:])}</h2>')
        elif ln.startswith('> '):
            close_lists(); out.append(f'<blockquote>{inline(ln[2:])}</blockquote>')
        elif ln.strip() == '---':
            close_lists(); out.append('<hr>')
        elif m_ol:
            if not list_stack or list_stack[-1] != 'ol':
                close_lists(); out.append('<ol>'); list_stack.append('ol')
            txt = m_ol.group(2)
            cls = ' class="quote-item"' if '【原文】' in txt else ''
            out.append(f'<li{cls}>{inline(txt)}</li>')
        elif ln.startswith('- '):
            if not list_stack or list_stack[-1] != 'ul':
                close_lists(); out.append('<ul>'); list_stack.append('ul')
            out.append(f'<li>{inline(ln[2:])}</li>')
        elif ln.strip() == '':
            close_lists()
        else:
            close_lists(); out.append(f'<p>{inline(ln)}</p>')
        i += 1
    close_lists()
    return '\n'.join(out)

CSS = """
:root{--ink:#2b2b2b;--sub:#5a5a5a;--accent:#8c4a2f;--accent2:#b5651d;--bg:#fbf8f2;--card:#fff;--line:#e6ddd0;--quote:#f4ecdf;--gold:#9a6b2f}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC","Songti SC",serif;line-height:1.9;font-size:17px}
.wrap{max-width:860px;margin:0 auto;padding:48px 40px 80px;background:var(--card);box-shadow:0 2px 24px rgba(0,0,0,.06);min-height:100vh}
h1{font-size:32px;color:var(--accent);text-align:center;margin:0 0 8px;letter-spacing:1px;font-weight:700}
h2{font-size:21px;color:var(--accent2);margin:44px 0 16px;padding-left:14px;border-left:5px solid var(--accent2);font-weight:700}
p{margin:12px 0;text-align:justify}
hr{border:0;border-top:1px dashed var(--line);margin:32px 0}
strong{color:var(--accent);font-weight:700}
blockquote{background:var(--quote);border-left:4px solid var(--gold);margin:14px 0;padding:12px 20px;color:#6b5638;font-size:15.5px;border-radius:0 6px 6px 0}
ul,ol{margin:10px 0;padding-left:28px}
li{margin:7px 0}
li.quote-item{background:#fffdf8;border:1px solid var(--line);border-radius:6px;padding:8px 14px;margin:12px 0;list-style-position:outside}
.qnote{display:block;margin-top:6px;padding-top:6px;border-top:1px dashed var(--line);color:#6b5638;font-size:15px}
table{width:100%;border-collapse:collapse;margin:18px 0;font-size:15.5px}
th{background:var(--accent);color:#fff;padding:10px 12px;text-align:left;font-weight:600}
td{border:1px solid var(--line);padding:9px 12px;vertical-align:top}
tr:nth-child(even) td{background:#fdfaf5}
em{color:var(--gold)}
@media print{body{background:#fff;font-size:12pt}.wrap{box-shadow:none;padding:20px}h2{page-break-after:avoid}table,li.quote-item{page-break-inside:avoid}}
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src', help='输入 md 路径')
    ap.add_argument('out', help='输出 html 路径')
    ap.add_argument('--title', default=None, help='浏览器标签标题，默认取 h1')
    args = ap.parse_args()

    md = open(args.src, encoding='utf-8').read()
    title = args.title or (re.search(r'^# (.+)$', md, re.M).group(1) if re.search(r'^# (.+)$', md, re.M) else '读书笔记')
    body = md_to_html(md)
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{html.escape(title)}</title>
<style>{CSS}</style></head><body><div class="wrap">{body}</div></body></html>"""
    open(args.out, 'w', encoding='utf-8').write(doc)
    print('HTML已生成:', args.out)
    print('字节数:', len(doc.encode('utf-8')))
    print('表格数:', body.count('<table>'), '| 金句卡:', body.count('quote-item'), '| h2:', body.count('<h2>'))

if __name__ == '__main__':
    main()
