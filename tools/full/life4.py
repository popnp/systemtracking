#!/usr/bin/env python3
"""V15 — 근거 보강판 (2026.12.13 검색분).
· 판정 고침: 05–2 부분→지지, 06–4 부분→지지, 03–4 자료 없음→부분, J–3 자료 없음→지지, L–3 자료 없음→부분
· 새 연결 Q–1: 생산 · 공급 → 취득 (분양 · 청약). 고리 10의 빈 구간 자리.
· 끊긴 선(자료 없음)은 끝을 짧은 막대로 닫는다.
바뀐 것은 검토용 파란색. 노드 자리는 V14 그대로."""
import math, json, re
import numpy as np
import model as M
from model import A, B, LW, INK, P, tw, NAMES
from draw import esc
import notes_en as N
import life, life3
from life3 import Drawing5, BLUE, BLUE_EDGES, BLUE_NUMS, BLUE_GROUPS, quad

CHANGED = {'05–2': '지지', '03–4': '부분', '06–4': '지지', 'J–3': '지지'}

# ── 판정 고침 (모형의 목록을 그 자리에서 바꾼다)
for C in M.CIRCLES:
    for k, s in enumerate(C['seg']):
        if s and s[0] in CHANGED: C['seg'][k] = (s[0], CHANGED[s[0]], True if s[0] == '03–4' else s[2])
for i, e in enumerate(M.EXTRAS):
    if e[2] in CHANGED: M.EXTRAS[i] = (e[0], e[1], e[2], CHANGED[e[2]], e[4])
for i, e in enumerate(BLUE_EDGES):
    if e[0] == 'L–3': BLUE_EDGES[i] = (e[0], e[1], e[2], '부분')

# ── 주석 고침
NEW_NOTES = {
 '05–2': ("The five largest banks earned KRW 21.47tn in interest on mortgages in 2025, up 89% from 11.36tn in 2021: 69.2% of their household-loan interest (31.01tn), which nearly equals their corporate-loan interest (32.54tn). All domestic banks: interest income KRW 60.4tn (2025).",
          'Financial Supervisory Service · Kookmin Ilbo 2026 · +1', 'https://www.kmib.co.kr/article/view.asp?arcid=9000020739&code=11121100&stg=wm_rank'),
 '03–4': ("No complex has yet been rebuilt a second time. Where density blocked rebuilding, the rules raised the ceiling: Seoul accepts the existing floor area ratio of over-dense complexes (Sep 2024; 300% may rise to 375%), and the 2024 act on ageing planned cities allows 150% of the legal limit in 108 areas (2.15m homes). No complex above 300% has had a plan decided under the Seoul rule (Jun 2026).",
          'Asia Economy 2026 · Newsis 2024 · Financial News 2024 · +3', 'https://view.asiae.co.kr/article/2026061117544295875'),
 '06–4': ("Of 32,370 apartments completed in Seoul in 2025 (rentals excluded), 29,413 came from renewal projects: 91% (78% in 2022, 87% in 2023, 81% in 2024). From zone designation to completion takes 8.76 years on average (226 projects).",
          'Real Estate R114 · Financial News 2026 · +4', 'https://www.fnnews.com/news/202604100923512529'),
 'J–3': ("In Seoul 371,972 households live in apartments on jeonse (61.9% of apartment tenants; 406,855 in 2017) and 229,029 on monthly rent (2024). Owners hold an estimated KRW 1,058tn in jeonse deposits nationwide (end-2022; 771tn in 2017).",
         'MOLIT Housing Survey 2024 · SBS Biz 2026 · KERI · Yonhap 2023', 'https://biz.sbs.co.kr/amp/article/20000329045'),
 'L–3': ("Housing pension (reverse mortgage): about 150,000 households have joined since 2007, about 2% of those eligible (end-2025); about 14,000 join each year.",
         'Financial Services Commission 2026 · +2', 'https://www.fsc.go.kr/edu/news/86247'),
 'X–3': ("Redevelopment tenants are owed a relocation allowance by law; reconstruction tenants are not, and the Constitutional Court upheld this (23 Apr 2020, 2018Hun-Ga17). Seoul added its own measure for detached-house reconstruction in 2019: 49 zones, 4,902 tenant households.",
         'Constitutional Court 2020 (via Lawtalk 2026) · Newspim 2019', 'https://newspim.com/news/view/20190423000668'),
}
Q_NOTE = ('Q–1', "New apartments are allocated by subscription. Seoul, first-priority applications: 303,218 for 1,944 homes in 2025 (155.98 to 1); 155,890 for 2,365 homes in 2026 (65.92 to 1). Where points apply, applicants are ranked on up to 84: years without a home 32, dependants 35, years of subscription savings 17.",
          'Korea Real Estate Board · Etoday 2026 · Rules on Housing Supply', 'https://etoday.co.kr/news/view/2649260')

def patch_notes15():
    if any(n[0] == 'Q–1' for _, _, ns in N.NOTES for n in ns): return
    for g, nm, ns in N.NOTES:
        for i, n in enumerate(ns):
            if n[0] in NEW_NOTES: ns[i] = (n[0],) + NEW_NOTES[n[0]]
    j = [i for i, (g, _, _) in enumerate(N.NOTES) if g == 'J'][0]
    N.NOTES.insert(j, ('Q', 'ALLOCATION BY SUBSCRIPTION — NOT A LOOP', [Q_NOTE]))
    N.URL.update({k: v[2] for k, v in NEW_NOTES.items()}); N.URL['Q–1'] = Q_NOTE[3]
    BLUE_NUMS.update(set(NEW_NOTES) | {'Q–1'}); BLUE_GROUPS['Q'] = 'ALLOCATION BY SUBSCRIPTION — NOT A LOOP'
patch_notes15()

# 붉은 06(청약 가점)은 새 선 Q–1을 탄다
for i, row in enumerate(life.LIFE):
    if row[1] == 'QUALIFICATION' and ('Q–1', 'S', 'A') not in row[3]: life.LIFE[i] = (row[0], row[1], row[2], [('Q–1', 'S', 'A')] + row[3])
    # 09(상환)는 05–6 둘레가 차면 05–2(대출 → 금융기관 수익: 갚는 이자)를 탄다
    if row[1] == 'REPAYMENT' and ('05–2', 'LOANS', 'PROFIT') not in row[3]: life.LIFE[i] = (row[0], row[1], row[2], row[3] + [('05–2', 'LOANS', 'PROFIT')])

class Drawing6(Drawing5):
    def bar(self, p, d, color):
        """끊긴 선의 끝을 닫는 짧은 막대"""
        n = math.hypot(*d) or 1; nx, ny = -d[1] / n, d[0] / n; h = 9.0
        a = (p[0] - nx * h, p[1] - ny * h); b = (p[0] + nx * h, p[1] + ny * h)
        self.svg.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{color}" stroke-width="{LW * 1.9:.2f}"/>')
        if isinstance(self.pts, list): self.pts += [a, tuple(p), b]
    def piece(self, kind, geo, n1, n2, style, arrowhead, num, put_number):
        n0 = len(self.svg); k0 = len(self.pieces)
        super().piece(kind, geo, n1, n2, style, arrowhead, num, put_number)
        color = BLUE if num in CHANGED else INK
        if num in CHANGED:
            for i in range(n0, len(self.svg)): self.svg[i] = self.svg[i].replace(f'stroke="{INK}"', f'stroke="{BLUE}"')
        if style == 3 and len(self.pieces) > k0:
            pc = self.pieces[-1]; te = min(pc['t1'], pc['t0'] + 72 / pc['L']) if pc.get('r') is not None else pc['t1']
            pa, pb = pc['f'](te - 1e-3), pc['f'](te); self.bar(pb, (pb[0] - pa[0], pb[1] - pa[1]), color)
    def blue_curve(self, f, n1, n2, style, num):
        k0 = len(self.pieces)
        super().blue_curve(f, n1, n2, style, num)
        if style == 3 and len(self.pieces) > k0:
            pc = self.pieces[-1]; pa, pb = pc['f'](pc['t1'] - 1e-3), pc['f'](pc['t1']); self.bar(pb, (pb[0] - pa[0], pb[1] - pa[1]), BLUE)

    def red_notes(self):
        self.blue_numbers = []; ST = M.STYLE
        self.pts = list(map(tuple, self.pts)) if not isinstance(self.pts, list) else self.pts
        order = ['07–5', 'L–1', 'L–2', 'L–3', 'F–3', 'F–1', 'F–2', '07–6', 'X–1', 'X–2', 'X–3', 'X–4']
        for num in order:
            num_, a, b, vd = [e for e in BLUE_EDGES if e[0] == num][0]
            if num == '07–6':
                r = self.place_blue('NEWLY', 'TAXRELIEF'); s, q = self.pos['TAXRELIEF'], self.pos['NEWLY']
                f = quad(s, q, -r[2] if r else 60)
            else:
                r = self.place_blue(a, b); f = quad(self.pos[a], self.pos[b], r[2] if r else 60)
            self.blue_curve(f, a, b, ST[vd], num)
        # Q–1: 고리 10의 빈 구간(S → A) 자리에. 글자를 지나면 휘는 곡선으로 바꾼다.
        ci = [i for i, C in enumerate(M.CIRCLES) if C['id'] == '10'][0]; C = M.CIRCLES[ci]
        cx, cy, r = self.g['cc'][ci]; dr = self.meta['dir'][ci]; an = self.g['ang'][ci]; k = C['nodes'].index('S')
        a1 = an[k]; a2 = an[(k + 1) % len(an)]; sw = ((a2 - a1) * dr) % 360 or 360.0
        f_arc = (lambda t: P(a1 + dr * sw * t, r, (cx, cy)))
        pS, pA = self.pos['S'], self.pos['A']; D = math.dist(pS, pA)
        cands = [(self.path_cost(f_arc, ('S', 'A'), 200), 'arc', f_arc)]
        for s in range(-320, 321, 20):
            if abs(s) < 60: continue
            f = quad(pS, pA, s); cands.append((self.path_cost(f, ('S', 'A'), 200) + 12 + abs(s) * 0.02, s, f))
        cands.sort(key=lambda c: c[0]); print('  Q–1 길', cands[0][1], round(cands[0][0], 1), '| 고리 10의 호', round([c for c in cands if c[1] == 'arc'][0][0], 1))
        self.blue_curve(cands[0][2], 'S', 'A', 1, 'Q–1')
        # 파란 글자
        for k in self.NEW:
            if k not in self.pos: continue
            p = self.pos[k]; ls = NAMES[k][0]; h = len(ls) * A * 1.2
            for i, l in enumerate(ls):
                self.svg.append(f'<text class="a" style="fill:{BLUE}" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (i + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')
        # 파란 번호
        keep = self.numbers; self.numbers = self.blue_numbers; n0 = len(self.svg)
        self.pts = np.array(self.pts); self.place_numbers(); self.pts = list(map(tuple, self.pts)); self.numbers = keep
        for i in range(n0, len(self.svg)): self.svg[i] = self.svg[i].replace('class="b"', f'class="b" style="fill:{BLUE}"')
        # 판정이 바뀐 검은 번호도 파랗게
        for i, s in enumerate(self.svg):
            if 'class="b"' in s and 'style=' not in s and any(f'>{n}</text>' in s for n in CHANGED):
                self.svg[i] = s.replace('class="b"', f'class="b" style="fill:{BLUE}"')
        life.Drawing3.red_notes(self)
