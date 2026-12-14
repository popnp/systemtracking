#!/usr/bin/env python3
"""V24 — 23판(연한 전체 원 포함)에서:
 · 허브 넷(선이 가장 많이 걸린 항)에 선 수를 다섯씩 묶은 획으로 적는다.
 · 붉은 질문문 둘을 명령문으로: vii Plan the family around the home. / xii Convert your home into a monthly payment."""
import os, sys, json, math
os.environ.setdefault('NAME', 'A01_apartment_map_v24_en')
os.environ['FAINT'] = '1'
import draw23 as D23
import draw22 as D22
import draw21 as D21
import numpy as np
import model as M
from model import B, LW, INK
import notes_en as N
import life
import twopage as T

NAME = os.environ['NAME']
for i, row in enumerate(life.LIFE):
    if row[1] == 'FAMILY': life.LIFE[i] = (row[0], row[1], 'Plan the family around the home.', row[3])
    if row[1] == 'OLD AGE': life.LIFE[i] = (row[0], row[1], 'Convert your home into a monthly payment.', row[3])

TH = B * 1.25; TS = B * 0.42; TG = B * 0.95          # 획 높이 · 획 간격 · 묶음 간격
def tally_svg(n, x0, y0, lw):
    o = []; x = x0
    for g in range(0, n, 5):
        k = min(5, n - g); xs = [x + i * TS for i in range(min(k, 4))]
        for xx in xs: o.append(f'M{xx:.1f} {y0:.1f}V{y0 + TH:.1f}')
        if k == 5: o.append(f'M{xs[0] - TS * 0.6:.1f} {y0 + TH * 0.8:.1f}L{xs[-1] + TS * 0.6:.1f} {y0 + TH * 0.2:.1f}')
        x = xs[-1] + TG
    return f'<path d="{" ".join(o)}" fill="none" stroke="{INK}" stroke-width="{lw:.2f}" stroke-linecap="round"/>', x - TG - x0

def tally_width(n):
    w = 0
    for g in range(0, n, 5): w += (min(5, n - g, 4) - 1) * TS + TG
    return w - TG

class Drawing(D23.Drawing):
    def build(self):
        r = super().build()
        rel = {}
        for pc in self.pieces:
            if pc['num']: k = (pc['num'], pc['n1'], pc['n2']); rel[k] = max(rel.get(k, 0), pc['style'])
        deg = {}
        for (_, a, b) in rel:
            for k in (a, b): deg[k] = deg.get(k, 0) + 1
        self.hubs = sorted(deg.items(), key=lambda kv: -kv[1])[:4]
        taken = []
        for k, n in self.hubs:
            w = tally_width(n); nch = max(1, int(round(w / (B * 1.15 * 0.6))))
            c, rr, cx, cy = self.free_spot(k, ['M' * nch], B * 1.15, taken); taken.append(rr)
            svg, _ = tally_svg(n, cx - w / 2, cy - TH / 2, LW * 0.8)
            self.svg.append(svg); self.smalls.append(rr)
            print(f'  획 {k:6s} {n}')
        return r

if __name__ == '__main__':
    best = json.load(open(f'{M.HERE}/best_v23.json'))[0]
    Drawing.GUIDE = 0; Drawing.ORDER = D22.ORDER
    x = list(best['x']); nb = sum(1 for e in M.EXTRAS if e[4]); ij = len(x) - nb
    if abs(x[ij]) < 0.05: x[ij] = 0.16
    d = Drawing(best['variant'], x, N.URL).build()
    rel = {}
    for pc in d.pieces:
        if pc['num']: k = (pc['num'], pc['n1'], pc['n2']); rel[k] = max(rel.get(k, 0), pc['style'])
    from life3 import BLUE_EDGES
    defs = [(sg[0], C['nodes'][k], C['nodes'][(k + 1) % len(C['nodes'])], M.STYLE[sg[1]]) for C in M.CIRCLES for k, sg in enumerate(C['seg']) if sg]
    defs += [(num, a, b, M.STYLE[v]) for a, b, num, v, _ in M.EXTRAS] + [(num, a, b, M.STYLE[v]) for num, a, b, v in BLUE_EDGES if num != 'X–2']
    for num, a, b, st in defs:
        if not any(k[0] == num and {k[1], k[2]} == {a, b} for k in rel): rel[(num, a, b)] = st
    cnt = {}
    for v in rel.values(): cnt[v] = cnt.get(v, 0) + 1
    D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.NAME = NAME; D21.CODE_LEGEND = True; D21.page1(d); T.NAME = NAME; T.page2()
