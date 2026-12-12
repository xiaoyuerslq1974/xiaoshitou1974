# -*- coding: utf-8 -*-
"""生成 Excel 索引库台账（总索引 / 分类架构 / 圈×体裁交叉 三张表）。

输入 index_records.json（工作目录）。用法:
    python build_index_excel.py --lib <笔记输出目录> [--work <index_records.json 所在目录>]
也可用环境变量 BOOKNOTE_OUT / BOOKNOTE_WORK。
"""
import json, os, sys, argparse
from collections import Counter, defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ap = argparse.ArgumentParser(description="生成 Excel 索引库")
ap.add_argument('--lib', default=os.environ.get('BOOKNOTE_OUT', ''), help='笔记输出目录（必填）')
ap.add_argument('--work', default=os.environ.get('BOOKNOTE_WORK', ''), help='index_records.json 所在目录，缺省当前目录')
A = ap.parse_args()
LIB = A.lib
if not LIB:
    sys.exit('缺少 --lib 或环境变量 BOOKNOTE_OUT')
WORKDIR = A.work or os.getcwd()
recs = json.load(open(os.path.join(WORKDIR, 'index_records.json'), encoding='utf-8'))

# ---------- 样式 ----------
HEAD_FILL = PatternFill('solid', fgColor='2F4F4F')
HEAD_FONT = Font(color='FFFFFF', bold=True, size=11)
DONE_FILL = PatternFill('solid', fgColor='D9EAD3')
TODO_FILL = PatternFill('solid', fgColor='FFF2CC')
THIN = Side(style='thin', color='D0D0D0')
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
CENTER = Alignment(horizontal='center', vertical='center')
LEFT = Alignment(horizontal='left', vertical='center')

def style_header(ws, row=1):
    for c in ws[row]:
        if c.value is not None:
            c.fill = HEAD_FILL; c.font = HEAD_FONT; c.alignment = CENTER; c.border = BORDER

def autowidth(ws, widths):
    for i,w in enumerate(widths,1):
        ws.column_dimensions[get_column_letter(i)].width = w

wb = Workbook()

# ===== Sheet1: 总索引 =====
ws = wb.active; ws.title = '总索引'
cols = ['序号','书名','文学圈','体裁','时期','流派','主题','规模','字数(字符)','笔记状态','批次','原著文件']
ws.append(cols)
for r in recs:
    ws.append([r['id'], r['name'], r['circle'], r['genre'], r['era'], r['school'],
               r['theme'], r['scale'], r['chars'], r['status'], r['batch'], r['file']])
style_header(ws)
for row in ws.iter_rows(min_row=2):
    for c in row: c.border = BORDER; c.alignment = LEFT if c.column in (2,12) else CENTER
    fill = DONE_FILL if row[9].value=='已做' else TODO_FILL
    for c in row: c.fill = fill
ws.freeze_panes = 'C2'
ws.auto_filter.ref = f'A1:L{ws.max_row}'
autowidth(ws, [6,34,18,12,16,16,12,18,12,10,6,30])

# ===== Sheet2: 分类架构说明 =====
ws2 = wb.create_sheet('分类架构')
ws2.append(['维度','取值','本数','说明'])
notes = {
 '文学圈':'主导航维度，按文学传统与地域划分；K类为类型小说/通俗读物/暂难归类者',
 '体裁':'按文本形态划分，便于按阅读方式挑选',
 '时期':'文学史大致分期，译本与成书年代可能存在差异',
 '流派':'创作流派/手法，一本书可跨流派，此处取主导特征',
 '主题':'核心题材，用于主题阅读串联',
 '规模':'按原著txt字符数粗分，非纸质书页数',
 '笔记状态':'已做=通俗版三件套已生成；待做=尚未处理',
}
for dim,key in [('文学圈','circle'),('体裁','genre'),('时期','era'),('流派','school'),
                ('主题','theme'),('规模','scale'),('笔记状态','status')]:
    c = Counter(r[key] for r in recs)
    for k,v in sorted(c.items(), key=lambda x:(-x[1],x[0])):
        ws2.append([dim,k,v,notes[dim]])
style_header(ws2)
for row in ws2.iter_rows(min_row=2):
    for c in row: c.border=BORDER; c.alignment=LEFT if c.column==4 else CENTER
ws2.freeze_panes='A2'
autowidth(ws2,[12,22,8,60])

# ===== Sheet3: 文学圈×体裁 交叉表 =====
ws3 = wb.create_sheet('圈×体裁交叉')
circles = [k for k,_ in Counter(r['circle'] for r in recs).most_common()]
genres = [k for k,_ in Counter(r['genre'] for r in recs).most_common()]
ws3.append(['文学圈\\体裁']+genres+['合计'])
for cir in circles:
    line=[cir]
    for g in genres:
        line.append(sum(1 for r in recs if r['circle']==cir and r['genre']==g))
    line.append(sum(1 for r in recs if r['circle']==cir))
    ws3.append(line)
style_header(ws3)
for row in ws3.iter_rows(min_row=2):
    for c in row: c.border=BORDER; c.alignment=CENTER if c.column>1 else LEFT
ws3.freeze_panes='B2'
autowidth(ws3,[20]+[13]*len(genres)+[8])

out_xlsx = os.path.join(LIB, f'世界名著{len(recs)}本_分类索引库.xlsx')
wb.save(out_xlsx)
print('Excel已保存', out_xlsx)
