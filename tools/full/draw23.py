#!/usr/bin/env python3
"""V23 — 가로로 펼친 배치(model20 + 타원 경계 · 글자 사이 여유, best_v23) + 22판의 내용.
 · 붉은 생애 문장에 작은 서수(i–xiii). 도시 문장 셋과 'The next life begins.'에는 서수 없음.
 · 이어지는 선(한 항으로 들어와 같은 항에서 나가는 두 선)은 같은 원호로: NEWLY → KIDS → SPECIAL.
   그 다음 선(SPECIAL → ACQUISITION)은 접선을 이어 받는다.
 · FAINT=1 이면 고리마다 연한 전체 원을 밑에 깐다(시험)."""
import os, sys, json, math
os.environ.setdefault('NAME', 'A01_apartment_map_v23_en')
import draw22 as D22
import draw21 as D21
import numpy as np
import model as M
from model import A, B, LW, INK, NAMES, P, tw
from draw import esc
import notes_en as N
import life
from life3 import BLUE_EDGES, quad, Drawing5
import twopage as T

NAME = os.environ['NAME']; FAINT = int(os.environ.get('FAINT', 0))

ORD = ['BEFORE BIRTH', 'CHILDHOOD', 'EDUCATION', 'EMPLOYMENT', 'TENANCY', 'QUALIFICATION', 'FAMILY', 'ACQUISITION',
       'STANDARD PLAN', 'REPAYMENT', 'OWNERSHIP', 'OLD AGE', 'INHERITANCE']
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii']
for i, row in enumerate(life.LIFE):
    if row[1] in ORD: life.LIFE[i] = (ROMAN[ORD.index(row[1])],) + tuple(row[1:])

def circ3(a, b, c):
    """a, b, c를 지나는 원. 곧은 줄에 가까우면 None"""
    ax, ay = a; bx, by = b; cx, cy = c
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-6: return None
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    r = math.hypot(ax - ux, ay - uy)
    if r > 4 * max(math.dist(a, b), math.dist(b, c)): return None
    ang = lambda p: math.atan2(p[1] - uy, p[0] - ux)
    ta, tb, tc = ang(a), ang(b), ang(c)
    TP = 2 * math.pi
    if (tb - ta) % TP < (tc - ta) % TP: sab, sbc = (tb - ta) % TP, (tc - tb) % TP
    else: sab, sbc = -((ta - tb) % TP), -((tb - tc) % TP)
    f1 = lambda t, t0=ta, w=sab: (ux + r * math.cos(t0 + w * t), uy + r * math.sin(t0 + w * t))
    f2 = lambda t, t0=tb, w=sbc: (ux + r * math.cos(t0 + w * t), uy + r * math.sin(t0 + w * t))
    return f1, f2

class Drawing(D22.Drawing):
    def red_notes(self):
        ST = M.STYLE
        self.pts = list(map(tuple, self.pts)) if not isinstance(self.pts, list) else self.pts
        old_nums = []; self.blue_numbers = old_nums
        deferred = {}
        for num in ['07–5', 'L–1', 'L–2', 'L–3', 'F–3', 'F–1', 'F–2', '07–6', 'X–1', 'X–3', 'X–4']:
            num_, a, b, vd = [e for e in BLUE_EDGES if e[0] == num][0]
            if num == '07–6':
                r = self.place_blue('NEWLY', 'TAXRELIEF'); s, q = self.pos['TAXRELIEF'], self.pos['NEWLY']
                f = quad(s, q, -r[2] if r else 60)
            else:
                r = self.place_blue(a, b); f = quad(self.pos[a], self.pos[b], r[2] if r else 60)
            if num == 'F–2': deferred[num] = (f, a, b, ST[vd]); continue          # 다음 선과 한 호로 그린다
            self.blue_curve(f, a, b, ST[vd], num)
        pS, pA = self.pos['S'], self.pos['A']; cands = []
        for s in range(-320, 321, 20):
            if abs(s) < 60: continue
            f = quad(pS, pA, s); cands.append((self.path_cost(f, ('S', 'A'), 200) + abs(s) * 0.02, s, f))
        cands.sort(key=lambda c: c[0])
        self.blue_curve(cands[0][2], 'S', 'A', 1, 'Q–1')
        r = self.place_blue('KIDS', 'SPECIAL')
        fF2, a2, b2, st2 = deferred['F–2']
        if r is not None:
            arcs = circ3(self.pos['NEWLY'], self.pos['KIDS'], self.pos['SPECIAL'])
            if arcs:
                self.blue_curve(arcs[0], 'NEWLY', 'KIDS', st2, 'F–2'); self.blue_curve(arcs[1], 'KIDS', 'SPECIAL', 1, 'F–4'); fin = arcs[1]
            else:
                self.blue_curve(fF2, a2, b2, st2, 'F–2'); fin = quad(self.pos['KIDS'], self.pos['SPECIAL'], r[2]); self.blue_curve(fin, 'KIDS', 'SPECIAL', 1, 'F–4')
            c, sb = self.best_bend(self.pos['SPECIAL'], self.pos['A'], ('SPECIAL', 'A'), fr=(0.14, 0.22, 0.32, 0.45))
            best = (c, quad(self.pos['SPECIAL'], self.pos['A'], sb))
            self.blue_curve(best[1], 'SPECIAL', 'A', 1, 'F–5')
        else:
            self.blue_curve(fF2, a2, b2, st2, 'F–2')
        self.stub('RELOC', 'E–3')
        self.labels_of(Drawing5.NEW + ['SPECIAL'], INK); self.numbers_of(old_nums, INK)
        life.Drawing3.red_notes(self)
    def build(self):
        r = super().build()
        if FAINT:
            g = self.g; under = []
            for c, C in enumerate(M.CIRCLES):
                cx, cy, rr = g['cc'][c]
                under.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="none" stroke="{INK}" stroke-opacity="0.22" stroke-width="{LW * 0.5:.2f}"/>')
            self.svg = under + self.svg
        return r

if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else f'{M.HERE}/best_v23.json'
    best = json.load(open(src))[0]
    Drawing.GUIDE = 0; Drawing.ORDER = D22.ORDER
    x = list(best['x']); nb = sum(1 for e in M.EXTRAS if e[4]); ij = len(x) - nb
    if abs(x[ij]) < 0.05: x[ij] = 0.16
    d = Drawing(best['variant'], x, N.URL).build()
    rel = {}
    for pc in d.pieces:
        if pc['num']: k = (pc['num'], pc['n1'], pc['n2']); rel[k] = max(rel.get(k, 0), pc['style'])
    defs = [(sg[0], C['nodes'][k], C['nodes'][(k + 1) % len(C['nodes'])], M.STYLE[sg[1]]) for C in M.CIRCLES for k, sg in enumerate(C['seg']) if sg]
    defs += [(num, a, b, M.STYLE[v]) for a, b, num, v, _ in M.EXTRAS] + [(num, a, b, M.STYLE[v]) for num, a, b, v in BLUE_EDGES if num != 'X–2']
    for num, a, b, st in defs:
        if not any(k[0] == num and {k[1], k[2]} == {a, b} for k in rel): rel[(num, a, b)] = st
    cnt = {}
    for v in rel.values(): cnt[v] = cnt.get(v, 0) + 1
    print('관계 수', cnt, sum(cnt.values()))
    D21.LEGEND_COUNTS = cnt; D21.NAME = NAME; D21.CODE_LEGEND = True; D21.page1(d); T.NAME = NAME; T.page2()
