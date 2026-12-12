#!/usr/bin/env python3
"""V14 — V13에 검토용 파란 층을 더한다: 보유세 · 세제 감면(07), 가족(F), 노후(L), 정비의 손익(X).
파란 것은 아직 확인 전. 모든 선은 곡선(검은 직선 꼬리도 곡선으로)."""
import math, json
import numpy as np
import model as M
from model import A, B, LW, INK, P, tw, NAMES
from draw import esc, DASH
import notes_en as N
import life
from life2 import Drawing4

BLUE = '#2F6DB5'
NAMES.update({
 'HOLDTAX': (['HOLDING', 'TAX'], '보유세'), 'TAXRELIEF': (['TAX RELIEF ·', 'FIRST HOME ·', 'CHILDBIRTH'], '세제 감면'),
 'NEWLY': (['NEWLYWED', 'COUPLES'], '신혼부부'), 'KIDS': (['CHILDREN'], '자녀'), 'BIRTH': (['FIRST BIRTH'], '첫째 출산'),
 'OLDRE': (['OLD AGE ·', 'ASSETS IN', 'HOUSING'], '고령 가구 부동산 자산'), 'OLDPOV': (['OLD-AGE', 'POVERTY'], '노인 빈곤'), 'HPEN': (['HOUSING', 'PENSION'], '주택연금'),
 'SHAREFEE': (["MEMBERS'", 'CONTRIBUTION'], '조합원 분담금'), 'CASHOUT': (['CASH', 'SETTLEMENT'], '현금청산'),
 'TENANTCOMP': (['TENANT', 'COMPENSATION'], '재건축 세입자 보상'), 'MOVELOAN': (['RELOCATION', 'LOANS'], '이주비 대출'),
})
# (번호, 출발, 도착(새 항), 판정) — 도착이 새 항이면 그 자리를 찾는다
BLUE_EDGES = [
 ('07–5', 'O', 'HOLDTAX', '지지'),
 ('L–1', 'O', 'OLDRE', '지지'), ('L–2', 'OLDRE', 'OLDPOV', '부분'), ('L–3', 'OLDRE', 'HPEN', '자료 없음'),
 ('F–3', 'O', 'BIRTH', '지지'),
 ('F–1', 'D', 'NEWLY', '지지'), ('F–2', 'NEWLY', 'KIDS', '부분'), ('07–6', 'TAXRELIEF', 'NEWLY', '부분'),
 ('X–1', 'R', 'SHAREFEE', '지지'), ('X–2', 'R', 'CASHOUT', '자료 없음'), ('X–3', 'R', 'TENANTCOMP', '부분'), ('X–4', 'R', 'MOVELOAN', '지지'),
]
BLUE_NOTES = {
 '07': [('07–5', 'Holding taxes on housing: property tax KRW 6.0tn (2024), projected 7.28tn (2026); comprehensive real-estate tax 1.09tn to 1.50tn. Holding taxes are 29.4% of property-related tax revenue (OECD average about 56%). Paid by owners; part of TAX REVENUE (07).',
         'NABO 2026 · Korea Economic Daily 2026 · +1', None),
        ('07–6', 'Local tax law relieves acquisition tax for first-time buyers and for households having or raising children (also unsold homes, depopulating areas). Its effect on newlywed ownership is not measured.',
         'Restriction of Special Local Taxation Act', None)],
 'F': [('F–1', 'Newlywed couples (2024): 77.0% live in apartments; 86.9% hold a loan (median KRW 179m; owner couples 228m); 42.7% own a home, from 35.8% in year 1 to 50.9% in year 5.',
        'Statistics Korea, Newlywed Statistics 2024 (2025)', None),
       ('F–2', 'Owner couples: 56.6% have a child, against 47.2% of couples without a home (0.67 vs 0.56 children). A cross-tabulation, not a cause.',
        'Statistics Korea, Newlywed Statistics 2024 (2025)', None),
       ('F–3', 'Labour-panel study: where the young couple owns its home, the hazard of a first birth is 1.72 times that of non-owners. Parental ownership raises the chance of the child owning 4.25 times.',
        'Kim & Lee, Real Estate Analysis 2025 (KLIPS)', None)],
 'L': [('L–1', 'Real estate is 80.1% of the assets of older households (67.3% for households in their forties).',
        'Statistics Korea, Elderly Statistics 2025 · Newsis', None),
       ('L–2', 'Relative poverty at 66 and over: 39.8% (2023), the highest in the OECD. Poverty is measured on income, not assets; that the home holds the money is a hypothesis, not shown here.',
        'Statistics Korea, Elderly Statistics 2025 · Newsis', None),
       ('L–3', 'Housing pension (reverse mortgage): enrolment not collected.', 'No data', None)],
 'X': [('X–1', "Dunchon: members' contribution estimated at KRW 128m, then 180m (2022). Spending above general-sale revenue (est. KRW 4.67tn if all units sell) is charged to members.",
        'Union general-meeting reports · 2022 · +2', None),
       ('X–2', 'Owners who do not consent are bought out by cash settlement or a demand to sell. Numbers not collected.', 'No data', None),
       ('X–3', 'Tenants of reconstruction sites had no statutory relocation allowance (reported 2019; later amendment to be checked).', 'Press report 2019', None),
       ('X–4', 'Relocation loans: base cap KRW 600m after the June 2025 rules, about 4.5% (2026); extra loans +1.5 to 2%p, one KRW 1.5bn six-year case pays about 450m in interest. Seoul expects 194,906 households to relocate in 2026–2031.',
        'Housing Herald 2025 · Financial News 2026 · +1', 'https://www.housingherald.co.kr/news/articleView.html?idxno=50529')],
}
BLUE_GROUPS = {'F': 'FAMILY — NOT A LOOP', 'L': 'LATER LIFE — NOT A LOOP', 'X': 'RENEWAL: WHO PAYS, WHO LEAVES — NOT A LOOP'}
BLUE_NUMS = {n for v in BLUE_NOTES.values() for n, *_ in v}

def patch_notes():
    if any(n[0] == '07–5' for _, _, ns in N.NOTES for n in ns): return
    for g, nm, ns in N.NOTES:
        if g == '07': ns += BLUE_NOTES['07']
    j = [i for i, (g, _, _) in enumerate(N.NOTES) if g == 'J'][0]
    for g in ('F', 'L', 'X'): N.NOTES.insert(j, (g, BLUE_GROUPS[g], list(BLUE_NOTES[g]))); j += 1
    N.URL.update({n: u for v in BLUE_NOTES.values() for n, _, _, u in v if u})
patch_notes()

# 붉은 생애: 가족과 노후는 새 파란 선을 탄다
for i, row in enumerate(life.LIFE):
    if row[1] == 'FAMILY': life.LIFE[i] = (row[0], row[1], row[2], [('F–3', 'O', 'BIRTH'), ('F–1', 'D', 'NEWLY')] + row[3])
    if row[1] == 'OLD AGE': life.LIFE[i] = (row[0], row[1], row[2], [('L–2', 'OLDRE', 'OLDPOV'), ('L–1', 'O', 'OLDRE')] + row[3])

def carrow(tip, d, color, s=17, a=29):
    pts = []
    for sg in (1, -1):
        t = math.radians(a * sg); bx = -(d[0] * math.cos(t) - d[1] * math.sin(t)); by = -(d[0] * math.sin(t) + d[1] * math.cos(t))
        pts.append((tip[0] + bx * s, tip[1] + by * s))
    return (f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f}L{tip[0]:.1f} {tip[1]:.1f}L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" stroke="{color}" '
            f'stroke-width="{LW}" stroke-linecap="round" stroke-linejoin="round"/>')

def quad(a, b, s):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    C = (mx - dy / L * s, my + dx / L * s)
    return lambda t: ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * C[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * C[1] + t * t * b[1])

class Drawing5(Drawing4):
    BOX = (-1250, -1120, 1205, 905)
    NEW = ['HOLDTAX', 'TAXRELIEF', 'NEWLY', 'KIDS', 'BIRTH', 'OLDRE', 'OLDPOV', 'HPEN', 'SHAREFEE', 'CASHOUT', 'TENANTCOMP', 'MOVELOAN']
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        for n in self.NEW:
            while n in self.ids: self.ids.remove(n)     # 배치 계산의 이름 목록에 끼어든 새 항은 빼고, 자리를 찾을 때 넣는다
    def piece(self, kind, geo, n1, n2, style, arrowhead, num, put_number):
        if kind != 'line': return super().piece(kind, geo, n1, n2, style, arrowhead, num, put_number)
        a, b = (geo[0], geo[1]), (geo[2], geo[3]); L = math.hypot(b[0] - a[0], b[1] - a[1]); best = None
        for k in (0.14, -0.14, 0.22, -0.22):                     # 직선 → 조금 휘는 곡선
            f = quad(a, b, k * L); c = self.path_cost(f, (n1, n2), 80) + abs(k) * 10
            if best is None or c < best[0]: best = (c, f)
        self.curve(best[1], n1, n2, style, arrowhead, num, put_number)

    def blue_curve(self, f, n1, n2, style, num):
        tt = self.clip(f, n1, n2)
        if tt is None: print('  ! 보이는 구간 없음', num); return
        t0, t1 = tt; ts = np.linspace(0, 1, 200); L = sum(math.dist(f(x), f(y)) for x, y in zip(ts[:-1], ts[1:]))
        if style == 3: t1 = min(t1, t0 + 72 / L)
        ps = [f(t) for t in np.linspace(t0, t1, max(8, int(L * (t1 - t0) / 4)))]
        dash = f' stroke-dasharray="{DASH}"' if style == 2 else ''
        self.svg.append(f'<path d="M' + 'L'.join(f'{p[0]:.1f} {p[1]:.1f}' for p in ps) + f'" fill="none" stroke="{BLUE}" stroke-width="{LW}"{dash}/>')
        if style != 3:
            pa, pb = f(t1 - 1e-4), f(t1); d = (pb[0] - pa[0], pb[1] - pa[1]); n = math.hypot(*d); self.svg.append(carrow(pb, (d[0] / n, d[1] / n), BLUE))
        self.pts += ps
        self.blue_numbers.append((num, f, t0, t1, L * (t1 - t0), False))
        self.pieces.append(dict(num=num, n1=n1, n2=n2, f=f, t0=t0, t1=t1, L=L, ext=0.12, style=style, ah=style != 3, r=None, c=None))

    def place_blue(self, src, k):
        """새 항 k를 src 둘레의 빈 곳에 — 글자 · 번호와 겹치지 않고, 선이 남의 글자를 지나지 않게"""
        ls = NAMES[k][0]; w = max(tw(l, A) for l in ls); h = len(ls) * A * 1.2; hw, hh = w / 2 + 11, h / 2 + 6
        s0 = self.pos[src]; R = self.label_rects(); SM = np.array(self.smalls); PA = np.array(self.pts); best = None
        out = math.atan2(s0[1], s0[0])
        for ang in range(0, 360, 8):
            th = math.radians(ang)
            for dist in range(200, 640, 20):
                q = (s0[0] + dist * math.cos(th), s0[1] + dist * math.sin(th))
                r = (q[0] - hw, q[1] - hh, q[0] + hw, q[1] + hh)
                if r[0] < self.BOX[0] or r[2] > self.BOX[2] or r[1] < self.BOX[1] or r[3] > self.BOX[3]: continue
                if math.hypot(*q) < M.RR + 90: continue                          # 아파트 고리 안쪽에는 두지 않는다
                if ((np.minimum(R[:, 2], r[2] + 14) > np.maximum(R[:, 0], r[0] - 14)) & (np.minimum(R[:, 3], r[3] + 10) > np.maximum(R[:, 1], r[1] - 10))).any(): continue
                if len(SM) and ((np.minimum(SM[:, 2], r[2] + 6) > np.maximum(SM[:, 0], r[0] - 6)) & (np.minimum(SM[:, 3], r[3] + 6) > np.maximum(SM[:, 1], r[1] - 6))).any(): continue
                inbox = int(((PA[:, 0] > r[0] - 6) & (PA[:, 0] < r[2] + 6) & (PA[:, 1] > r[1] - 6) & (PA[:, 1] < r[3] + 6)).sum())
                if inbox > 2: continue
                c = inbox * 50 + dist * 0.25 + 60 * (1 - math.cos(th - out))           # 바깥쪽 · 가까이
                if best is not None and c >= best[0]: continue
                self.add_node(k, q); bc = None
                for sb in (0.18, -0.18, 0.3, -0.3):
                    f = quad(s0, q, sb * dist); pc = self.path_cost(f, (src, k), 80)
                    if bc is None or pc < bc[0]: bc = (pc, sb)
                self.ids.remove(k)
                c += bc[0] * 3
                if best is None or c < best[0]: best = (c, q, bc[1] * dist)
        if best is None: print('  ! 자리 없음', k); return None
        self.add_node(k, best[1]); print(f'  파란 항 {k:10s} 자리 {[round(v) for v in best[1]]} 비용 {best[0]:.0f}')
        return best

    def red_notes(self):
        self.blue_numbers = []; ST = {'지지': 1, '부분': 2, '자료 없음': 3}
        self.pts = list(map(tuple, self.pts)) if not isinstance(self.pts, list) else self.pts
        # 세제 감면은 신혼부부 쪽에 붙으므로 신혼부부를 먼저 놓는다
        order = ['07–5', 'L–1', 'L–2', 'L–3', 'F–3', 'F–1', 'F–2', '07–6', 'X–1', 'X–2', 'X–3', 'X–4']
        for num in order:
            num_, a, b, vd = [e for e in BLUE_EDGES if e[0] == num][0]
            if num == '07–6':                                 # 출발(세제 감면)이 새 항
                r = self.place_blue('NEWLY', 'TAXRELIEF'); s, q = self.pos['TAXRELIEF'], self.pos['NEWLY']
                f = quad(s, q, -r[2] if r else 60)
            else:
                r = self.place_blue(a, b); f = quad(self.pos[a], self.pos[b], r[2] if r else 60)
            n = len(self.svg); self.blue_curve(f, a, b, ST[vd], num)
        # 파란 글자
        for k in ['HOLDTAX', 'TAXRELIEF', 'NEWLY', 'KIDS', 'BIRTH', 'OLDRE', 'OLDPOV', 'HPEN', 'SHAREFEE', 'CASHOUT', 'TENANTCOMP', 'MOVELOAN']:
            if k not in self.pos: continue
            p = self.pos[k]; ls = NAMES[k][0]; h = len(ls) * A * 1.2
            for i, l in enumerate(ls):
                self.svg.append(f'<text class="a" style="fill:{BLUE}" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (i + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')
        # 파란 번호
        keep = self.numbers; self.numbers = self.blue_numbers; n0 = len(self.svg)
        self.pts = np.array(self.pts); self.place_numbers(); self.pts = list(map(tuple, self.pts)); self.numbers = keep
        for i in range(n0, len(self.svg)): self.svg[i] = self.svg[i].replace('class="b"', f'class="b" style="fill:{BLUE}"')
        super().red_notes()
