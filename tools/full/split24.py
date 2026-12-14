#!/usr/bin/env python3
"""24판을 InDesign용 한 장짜리 PDF 셋으로: 지도 · 범례 · 데이터(주석)."""
import os, sys, json, subprocess
os.environ.setdefault('NAME', 'A01_apartment_map_v24_en')
import draw24 as D24
import draw22 as D22
import draw21 as D21
import model as M
import notes_en as N
import twopage as T
from life3 import BLUE_EDGES

NAME = os.environ['NAME']; OUT = D21.OUT
best = json.load(open(f'{M.HERE}/best_v23.json'))[0]
D24.Drawing.GUIDE = 0; D24.Drawing.ORDER = D22.ORDER
x = list(best['x']); nb = sum(1 for e in M.EXTRAS if e[4]); ij = len(x) - nb
if abs(x[ij]) < 0.05: x[ij] = 0.16
d = D24.Drawing(best['variant'], x, N.URL).build()
rel = {}
for pc in d.pieces:
    if pc['num']: k = (pc['num'], pc['n1'], pc['n2']); rel[k] = max(rel.get(k, 0), pc['style'])
defs = [(sg[0], C['nodes'][k], C['nodes'][(k + 1) % len(C['nodes'])], M.STYLE[sg[1]]) for C in M.CIRCLES for k, sg in enumerate(C['seg']) if sg]
defs += [(num, a, b, M.STYLE[v]) for a, b, num, v, _ in M.EXTRAS] + [(num, a, b, M.STYLE[v]) for num, a, b, v in BLUE_EDGES if num != 'X–2']
for num, a, b, st in defs:
    if not any(k[0] == num and {k[1], k[2]} == {a, b} for k in rel): rel[(num, a, b)] = st
cnt = {}
for v in rel.values(): cnt[v] = cnt.get(v, 0) + 1
D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.CODE_LEGEND = True; D21.NAME = NAME
D21.page1(d, mode='map', out=f'{OUT}/{NAME}_map.svg')
D21.page1(d, mode='legend', out=f'{OUT}/{NAME}_legend.svg')
T.NAME = NAME; T.page2(); os.replace(f'{OUT}/{NAME}_p2.svg', f'{OUT}/{NAME}_data.svg')
for part in ('map', 'legend', 'data'):
    subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_{part}.svg', '-o', f'{OUT}/{NAME}_{part}.pdf'])
print('done')
