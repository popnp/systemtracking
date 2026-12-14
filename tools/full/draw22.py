#!/usr/bin/env python3
"""V22 — 21판 배치 그대로, 검토 의견 적용:
 1·2 CODE 층: 시스템을 작동시키는 문서 · 물건과 그것이 바꾸는 수치를 관련 항 옆에 파란 글(#0050FF)로. 아직 넣을 시각 자료가 없으므로 글로만.
 3 붉은 글: 도시의 발견 셋 더함, 청약 문장 고침, DWELLING 옆 문장 더함, 노후 문장을 HOUSING PENSION 쪽으로, VISUAL ARTICULATION 옆 MY INTERVENTION.
 4 논리 정리: WHO CAN BUY THERE, NEARBY APARTMENT PRICES, 11–1 · 13–2 · 16–1 문장, 16–1은 부분(파선)."""
import os, sys, json, math
os.environ.setdefault('NAME', 'A01_apartment_map_v22_en')
import draw21 as D21
import numpy as np
import model as M
from model import A, B, INK, NAMES, tw
from draw import esc
import notes_en as N
import life
import onepage11 as O
import twopage as T

CODEBLUE = '#0050FF'
NAME = os.environ['NAME']

# ── 4 논리 정리
NAMES['SORTED'] = (['WHO CAN', 'BUY THERE'], '살 수 있는 계층')
NAMES['LANDVAL'] = (['NEARBY APARTMENT', 'PRICES'], '주변 아파트 가격')
for C in M.CIRCLES:
    if C['id'] == '16': C['seg'][1] = ('16–1', '부분', True)
FIX = {
 '11–1': ("Each step is recorded separately, in different cases: parcels assembled into one site (U–1), land given for roads, parks, schools and passages (I–1), floor area granted in return (G–1, I–2), floor area making the next project feasible (U–3). Whether a single site passes through all four steps is not shown.",
          'Drawn from U–1, I–1, I–2, G–1, G–2, U–3'),
 '12–2': ("Apartments within 500 m rose about 6.5% when a rail extension passed its feasibility review (Suwon, Q1 2020); the rise came at the announcement, before the line opened. These are nearby apartment prices, not land prices. The same record as 07–3.",
          'Oh, Sogang University thesis'),
 '13–2': ("Buying depends on funds beyond income: of Seoul buyers using gifted or inherited funds, 50.0% were in their 30s (Q1 2026, 02–3), and loans are capped at 40% of income (DSR, 05–6). Renting is a separate route (LEASE · JEONSE) and is not drawn into this loop. Between regions, Seoul prices rose 3.93% in the first half of 2026 against 0.16% outside the capital region.",
          'MOLIT funding-source statements · Financial Services Commission · Newsis 2026'),
 '16–1': ("Two facts, recorded separately: apartments rose from 47.7% (2000) to 65.8% (2025) of all homes; of apartments sold since 2000 only 18.1% were larger than 85 sq m. That the repeated 84 sq m plan caused the change in the stock is not shown, so the line is partial.",
          'Statistics Korea census · Herald 2025 · R114'),
}
for g, nm, ns in N.NOTES:
    for i, n in enumerate(ns):
        if n[0] in FIX: ns[i] = (n[0], FIX[n[0]][0], FIX[n[0]][1]) + tuple(n[3:])

# ── 3 붉은 글
for i, row in enumerate(life.LIFE):
    if row[1] == 'QUALIFICATION':
        life.LIFE[i] = (row[0], row[1], row[2].replace('savings history', 'years of housing-subscription account membership'), row[3])
    if row[1] == 'OLD AGE':                         # 취득 둘레가 아니라 HOUSING PENSION 쪽으로
        life.LIFE[i] = (row[0], row[1], row[2], [('L–3', 'OLDRE', 'HPEN'), ('L–1', 'O', 'OLDRE'), ('L–2', 'OLDRE', 'OLDPOV')])
n0 = len(life.LIFE)
life.LIFE += [
 ('', 'STANDARD PLAN', 'Once inside, adapt your everyday life to a standard plan.', [('15–1', 'D', 'FEES'), ('01–1', 'D', 'SCHOOLING'), ('F–1', 'D', 'NEWLY')]),
 ('', 'PUBLIC SPACE', 'Public space enters the calculation of buildable area.', [('G–1', 'CONTRIB', 'FAR'), ('I–2', 'CONTRIB', 'FAR')]),
 ('', 'PASSAGE', 'An open passage in a plan can become a closed gate in use.', [('G–2', 'CONTRIB', 'RULES')]),
 ('', 'TENURE', 'Access to shared space can depend on tenure.', [('G–4', 'MIX', 'RULES'), ('15–3', 'COUNCIL', 'RULES')]),
]
ORDER = json.load(open(f'{M.HERE}/out/life_order_v16.json')) + list(range(n0, len(life.LIFE)))

# ── 1 · 2 CODE: (옆에 둘 항, 줄들)
CODES = [
 ('A', ['CODE: SUBSCRIPTION POINTS TABLE', 'YEARS WITHOUT A HOME · DEPENDANTS', '· MEMBERSHIP → POINTS (UP TO 84)']),
 ('LOANS', ['CODE: LOAN SCREENING RULES', 'INCOME · DEBT → LOAN LIMIT (DSR 40%)']),
 ('CONTRIB', ['CODE: DONATION PLAN AND FAR BONUS', 'LAND GIVEN TO THE PUBLIC', '→ EXTRA FLOOR AREA']),
 ('HPEN', ['CODE: HOUSING PENSION PAYMENT TABLE', 'AGE · HOUSE PRICE → MONTHLY PAYMENT']),
 ('PLAN84', ['CODE: 84 SQ M FLOOR PLAN']),
 ('ASSEMBLY', ['CODE: MONUMENT STONE, OLYMPIC PARK']),
 ('RULES', ['CODE: PASSAGE ON THE PLAN,', 'FENCE ON THE SITE']),
 ('MIX', ['CODE: FACADES OF SALE', 'AND RENTAL BLOCKS']),
 ('SCHOOLING', ['CODE: SCHOOL CATCHMENT MAP']),
 ('ARTIC', ['CODE: A FACADE I DESIGNED']),
]
FC = B * 1.15                                        # 파란 글의 크기 (번호보다 조금 크고 이름보다 작게)

class Drawing(D21.Drawing):
    def free_spot(self, k, lines, fs, taken):
        q0 = np.array(self.pos[k]); w = max(tw(l, fs) for l in lines); h = len(lines) * fs * 1.3
        R = []
        for kk in self.ids:
            q = self.pos[kk]; l = self.lab[kk]; e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
            R.append((q[0] - e[0] - 8, q[1] - e[1] - 8, q[0] + e[0] + 8, q[1] + e[1] + 8))
        R = np.array(R); SM = np.array(self.smalls); PA = np.array(self.pts); best = None
        for ang in range(0, 360, 10):
            th = math.radians(ang)
            for dist in range(90, 520, 18):
                cx, cy = q0[0] + dist * math.cos(th), q0[1] + dist * math.sin(th)
                r = (cx - w / 2 - 6, cy - h / 2 - 4, cx + w / 2 + 6, cy + h / 2 + 4)
                if r[0] < self.BOX[0] or r[2] > self.BOX[2] or r[1] < self.BOX[1] or r[3] > self.BOX[3]: continue
                hit = lambda X: ((np.minimum(X[:, 2], r[2]) > np.maximum(X[:, 0], r[0])) & (np.minimum(X[:, 3], r[3]) > np.maximum(X[:, 1], r[1]))).sum() if len(X) else 0
                nl = int(((PA[:, 0] > r[0]) & (PA[:, 0] < r[2]) & (PA[:, 1] > r[1]) & (PA[:, 1] < r[3])).sum())
                c = 5000 * hit(R) + 800 * hit(SM) + 400 * (hit(np.array(taken)) if taken else 0) + 6 * nl + dist * 0.4
                if best is None or c < best[0]: best = (c, r, cx, cy)
        return best
    def build(self):
        r = super().build()
        self.pts = np.array(self.pts) if not isinstance(self.pts, np.ndarray) else self.pts
        taken = []
        for k, lines in CODES + [('ARTIC', ['MY INTERVENTION'])]:
            if k not in self.pos: print('  ! 항 없음', k); continue
            red = lines == ['MY INTERVENTION']
            fs = A * 0.8 if red else FC
            c, rr, cx, cy = self.free_spot(k, lines, fs, taken); taken.append(rr)
            col = O.RED17 if red else CODEBLUE
            y0 = cy - len(lines) * fs * 1.3 / 2 + fs * 0.95
            for i, l in enumerate(lines):
                self.svg.append(f'<text x="{cx:.1f}" y="{y0 + i * fs * 1.3:.1f}" text-anchor="middle" style="font-family:\'Space Mono\',monospace;font-size:{fs:.2f}px;fill:{col}">{esc(l)}</text>')
            self.smalls.append(rr)
            print(f'  {"붉은" if red else "CODE"} {k:9s} 비용 {c:.0f}')
        return r

if __name__ == '__main__':
    best = json.load(open(f'{M.HERE}/best_v21.json'))[0]
    Drawing.GUIDE = 0; Drawing.ORDER = ORDER
    x = list(best['x']); nb = sum(1 for e in M.EXTRAS if e[4]); ij = len(x) - nb
    if abs(x[ij]) < 0.05: x[ij] = 0.16
    d = Drawing(best['variant'], x, N.URL).build()
    rel = {}
    for pc in d.pieces:
        if not pc['num']: continue
        key = (pc['num'], pc['n1'], pc['n2']); rel[key] = max(rel.get(key, 0), pc['style'])
    from life3 import BLUE_EDGES
    defs = [(sg[0], C['nodes'][k], C['nodes'][(k + 1) % len(C['nodes'])], M.STYLE[sg[1]]) for C in M.CIRCLES for k, sg in enumerate(C['seg']) if sg]
    defs += [(num, a, b, M.STYLE[v]) for a, b, num, v, _ in M.EXTRAS]
    defs += [(num, a, b, M.STYLE[v]) for num, a, b, v in BLUE_EDGES if num != 'X–2']
    for num, a, b, st in defs:                       # 그림에 그려졌지만 조각 목록에 남지 않은 선(끊긴 선 등)도 센다
        if not any(k[0] == num and {k[1], k[2]} == {a, b} for k in rel): rel[(num, a, b)] = st
    cnt = {}
    for v in rel.values(): cnt[v] = cnt.get(v, 0) + 1
    print('관계 수', cnt, sum(cnt.values()))
    D21.LEGEND_COUNTS = cnt
    D21.NAME = NAME; D21.CODE_LEGEND = True; D21.page1(d); T.NAME = NAME; T.page2()
