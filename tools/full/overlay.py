#!/usr/bin/env python3
"""A-01 수정 — 기존 배치 위에 더하기.
새 항: JEONSE DEPOSIT ASSUMPTION(J–1 선의 중간), LOAN REPAYMENT · FUTURE INCOME(HOUSING LOANS 아래).
새 선: HOUSING LOANS → PURCHASE FUNDS(05–5), HOUSING LOANS → LOAN REPAYMENT · FUTURE INCOME → LOAN REPAYMENT(05–6).
붉은 주석(#B44338, 이름 글자의 80%, 가는 지시선, 화살표 없음)."""
import math, json
import numpy as np
import model as M
from model import A, B, LW, INK, P, tw, CIRCLES, EXTRAS, NAMES, CIRCLED
from draw import Drawing, arrow, esc, DASH
import notes_en as N

RED = '#B44338'; AR = A * 0.8; RLW = 1.3
NAMES['JDA'] = (['JEONSE DEPOSIT', 'ASSUMPTION'], '전세보증금 승계')
NAMES['REPAY'] = (['LOAN', 'REPAYMENT'], '대출 상환')
NAMES['FUTINC'] = (['FUTURE', 'INCOME'], '미래 소득')

# 새 주석 두 개 (05 묶음에 더함)
for g, nm, ns in N.NOTES:
    if g == '05' and not any(n[0] == '05–5' for n in ns):
        ns += [
         ('05–5', 'Of buyers filing funding-source statements (homes over KRW 600m or in regulated areas, Jan–Aug 2024), 68.7% listed a loan from a financial institution; 44.1% in 2023. The share of the price borrowed is not given.',
          'MOLIT funding-source statements · Blockmedia 2024', 'https://www.blockmedia.co.kr/archives/728631'),
         ('05–6', 'Since Jul 2022, a borrower whose total loans exceed KRW 100m may spend at most 40% of annual income on yearly principal and interest at banks (DSR). The loan is sized to the income that will repay it.',
          'Financial Services Commission · Korea.kr 2021', 'https://m.korea.kr/news/policyNewsView.do?newsId=148894892')]
for g, nm, ns in N.NOTES:
    if g == '01':
        for i, n in enumerate(ns):
            if n[0] == '01–1': ns[i] = (n[0], n[1], 'Seoul admissions 2026 · Naeil Education 2025', n[3])
            if n[0] == '01–2': ns[i] = (n[0], "Gangnam's three districts: 4% of high-school graduates, 12% of Seoul National University entrants (2018). 92% of the gap in SNU admission between Seoul and elsewhere is attributed to where students live, not to their measured potential. Students from the top income fifth reach top universities at 5.4 times the rate of the bottom fifth (5.9% vs 1.1%).", 'Bank of Korea 2024 · Newsis · +1', n[3])
        if not any(n[0] == '01–5' for n in ns):
            ns.append(('01–5', 'Two hedonic studies find apartment prices higher where school outcomes are better. Busan: school inflow rates and admission to special-purpose high schools and four-year universities (18,159 sales, 2018). Ulsan: high-school test scores and entry to top universities. A statistical association, not a measured cause.',
                       'Lee 2020 · Ahn & Choo 2017 · +1', 'https://scholar.kyobobook.co.kr/article/detail/4010027908379'))
N.URL.update({num: u for _, _, ns in N.NOTES for num, _, _, u in ns})

def wrapn(t, n):
    out = []; cur = ''
    for wd in t.split(' '):
        nx = (cur + ' ' + wd).strip()
        if len(nx) <= n or not cur: cur = nx
        else: out.append(cur); cur = wd
    if cur: out.append(cur)
    return out

class Drawing2(Drawing):
    def add_node(self, k, p):
        ls = NAMES[k][0]; w = max(tw(l, A) for l in ls); h = len(ls) * A * 1.2
        self.ids.append(k); self.pos[k] = p; self.lab[k] = dict(shape=0, hw=w / 2 + 11, hh=h / 2 + 6, rad=0)
    # ── 충돌 검사 도구
    def label_rects(self, skip=()):
        out = []
        for k in self.ids:
            if k in skip: continue
            q = self.pos[k]; l = self.lab[k]
            e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
            out.append((q[0] - e[0], q[1] - e[1], q[0] + e[0], q[1] + e[1]))
        return np.array(out)
    def pts_arr(self):
        n = len(self.pts)
        if getattr(self, '_pa_n', -1) != n: self._pa = np.array(self.pts) if n else np.zeros((0, 2)); self._pa_n = n
        return self._pa
    def count_in(self, P_, r, pad=0):
        return int(((P_[:, 0] > r[0] - pad) & (P_[:, 0] < r[2] + pad) & (P_[:, 1] > r[1] - pad) & (P_[:, 1] < r[3] + pad)).sum())
    def curve(self, f, n1, n2, style, ah, num, put, color=INK, lw=LW):
        """일반 곡선 f(t) — 양 끝 글자 밖만, 꺾은선으로 그림"""
        tt = self.clip(f, n1, n2)
        if tt is None: print('  ! 보이는 구간 없음', n1, n2); return
        t0, t1 = tt
        L = sum(math.dist(f(a), f(b)) for a, b in zip(np.linspace(0, 1, 200)[:-1], np.linspace(0, 1, 200)[1:]))
        if style == 3: t1 = min(t1, t0 + 72 / L)
        ts = np.linspace(t0, t1, max(8, int(L * (t1 - t0) / 4))); ps = [f(t) for t in ts]
        d_ = 'M' + 'L'.join(f'{p[0]:.1f} {p[1]:.1f}' for p in ps)
        dash = f' stroke-dasharray="{DASH}"' if style == 2 else ''
        self.svg.append(f'<path d="{d_}" fill="none" stroke="{color}" stroke-width="{lw}"{dash}/>')
        if ah and style != 3:
            pa, pb = f(t1 - 1e-4), f(t1); dd = (pb[0] - pa[0], pb[1] - pa[1]); n = math.hypot(*dd); self.svg.append(arrow(pb, (dd[0] / n, dd[1] / n)))
        self.pts += ps
        if put: self.numbers.append((num, f, t0, t1, L * (t1 - t0), False))
        return (f, t0, t1)
    def path_cost(self, f, skip, n=120):
        """곡선이 남의 글자를 지나는가(크게) + 다른 선과 얼마나 붙는가(작게)"""
        R = self.label_rects(skip); P_ = self.pts_arr(); c = 0
        for t in np.linspace(0, 1, n):
            x, y = f(t)
            if ((R[:, 0] - 8 < x) & (R[:, 2] + 8 > x) & (R[:, 1] - 8 < y) & (R[:, 3] + 8 > y)).any(): c += 40
            if len(P_): c += 0.3 * int((np.abs(P_[:, 0] - x) < 6).__and__(np.abs(P_[:, 1] - y) < 6).sum() > 0)
        return c
    def box_cost(self, r, skip=()):
        R = self.label_rects(skip); c = 0
        ov = (np.minimum(R[:, 2], r[2]) > np.maximum(R[:, 0], r[0])) & (np.minimum(R[:, 3], r[3]) > np.maximum(R[:, 1], r[1]))
        c += 1000 * int(ov.sum())
        for s in self.smalls:
            if min(s[2], r[2]) > max(s[0], r[0]) and min(s[3], r[3]) > max(s[1], r[1]): c += 1000
        c += 6 * self.count_in(self.pts_arr(), r)
        return c

    def build(self):
        g = self.g; m = self.meta
        self.bbox0 = None; self.ringrel = set()
        for c, C in enumerate(CIRCLES):
            cx, cy, r = g['cc'][c]; dr = m['dir'][c]; nn = C['nodes']; k_n = len(nn)
            for k, s in enumerate(C['seg']):
                if not s: continue
                num, vd, ah = s; a1 = g['ang'][c][k]; a2 = g['ang'][c][(k + 1) % k_n]
                sw = ((a2 - a1) * dr) % 360 or 360.0
                nxt = C['seg'][(k + 1) % k_n]; prv = C['seg'][k - 1]; put = True
                if not ah and vd != '자료 없음' and nxt and nxt[0] == num:
                    a3 = g['ang'][c][(k + 2) % k_n]; sw2 = ((a3 - a2) * dr) % 360; put = sw >= sw2
                if prv and prv[0] == num and not prv[2] and prv[1] != '자료 없음':
                    a0 = g['ang'][c][k - 1]; sw0 = ((a1 - a0) * dr) % 360; put = sw > sw0
                a_, b_ = nn[k], nn[(k + 1) % k_n]
                if getattr(M, 'RINGREL', False) and a_ in M.HUBANG and b_ in M.HUBANG and (M.HUBANG[b_] - M.HUBANG[a_]) % 360 in (72, 288):
                    # 33판: 이웃한 두 접점을 바로 잇는 관계는 고리 원이 아니라 첫째 원의 호 위에 그린다
                    d_ = (M.HUBANG[b_] - M.HUBANG[a_]) % 360; d_ = d_ if d_ <= 180 else d_ - 360
                    self.piece('arc', (0, 0, RR_, M.HUBANG[a_], d_), a_, b_, M.STYLE[vd], ah, num, True); self.ringrel.add(frozenset((a_, b_))); continue
                self.piece('arc', (cx, cy, r, a1, dr * sw), nn[k], nn[(k + 1) % k_n], M.STYLE[vd], ah, num, put)
        J = None
        for e, (a, b, num, vd, bend) in enumerate(EXTRAS):
            q = g['xg'][e]
            if num == 'J–1': J = q; continue
            if q[2] == 0: self.piece('line', (q[0], q[1], q[3], q[4]), a, b, M.STYLE[vd], True, num, bool(num))
            else: self.piece('arc', tuple(q), a, b, M.STYLE[vd], True, num, bool(num))
        hubs = sorted(M.HUBANG.items(), key=lambda kv: kv[1])
        for (k1, a1), (k2, a2) in zip(hubs, hubs[1:] + hubs[:1]):
            sw = (a2 - a1) % 360; n0 = len(self.svg); self.piece('arc', (0, 0, RR_, a1, sw), k1, k2, 1, False, '', False)
            if getattr(M, 'RINGREL', False):     # 관계 없는 첫째 원 호: 붉은 글의 자리로는 남기고 선은 그리지 않는다(은선 원이 대신)
                for i in range(n0, len(self.svg)): self.svg[i] = ''
        # ── 전세보증금 승계: J–1 선의 가운데 근처에서 가장 비어 있는 자리
        cx, cy, r, a0, sw = J
        fJ = lambda t: P(a0 + sw * t, r, (cx, cy))
        self.add_node('JDA', fJ(0.5)); best = None
        for t in np.linspace(0.32, 0.68, 37):
            self.pos['JDA'] = fJ(t); l = self.lab['JDA']; q = self.pos['JDA']
            rr = (q[0] - l['hw'], q[1] - l['hh'], q[0] + l['hw'], q[1] + l['hh'])
            c_ = self.box_cost(rr, skip=('JDA',)) + abs(t - 0.5) * 40
            if best is None or c_ < best[0]: best = (c_, t)
        tJ = best[1]; self.pos['JDA'] = fJ(tJ); print('  JDA t', round(tJ, 3), '비용', round(best[0], 1))
        L1 = r * abs(sw) * tJ; L2 = r * abs(sw) * (1 - tJ)
        self.piece('arc', (cx, cy, r, a0, sw * tJ), 'LJ', 'JDA', 1, True, 'J–1', L1 >= L2)
        self.piece('arc', (cx, cy, r, a0 + sw * tJ, sw * (1 - tJ)), 'JDA', 'P', 1, True, 'J–1', L2 > L1)
        self.fJDA = (lambda t, a=a0 + sw * tJ, s=sw * (1 - tJ): P(a + s * t, r, (cx, cy)))
        # ── LOAN REPAYMENT, FUTURE INCOME: HOUSING LOANS 아래
        Lq = self.pos['LOANS']
        self.add_node('REPAY', (Lq[0], Lq[1] + 250)); self.add_node('FUTINC', (Lq[0], Lq[1] + 500))
        def seg(a, b): return lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        best = None
        for dx in range(-220, 261, 20):
            for dy in range(150, 521, 20):
                q = (Lq[0] + dx, Lq[1] + dy); self.pos['REPAY'] = q; l = self.lab['REPAY']
                rr = (q[0] - l['hw'], q[1] - l['hh'], q[0] + l['hw'], q[1] + l['hh'])
                c_ = self.box_cost(rr, skip=('REPAY', 'FUTINC'))
                if c_ >= 1000: continue
                c_ += self.path_cost(seg(Lq, q), ('LOANS', 'REPAY', 'FUTINC'), 40) + abs(dx) * 0.08 + abs(dy - 260) * 0.05
                if best is None or c_ < best[0]: best = (c_, q)
        self.pos['REPAY'] = best[1]; Rq = best[1]; print('  REPAY', [round(v) for v in Rq], round(best[0], 1))
        best = None
        for ang in range(0, 360, 10):
            for dist in range(220, 461, 20):
                q = (Rq[0] + dist * math.cos(math.radians(ang)), Rq[1] + dist * math.sin(math.radians(ang))); self.pos['FUTINC'] = q; l = self.lab['FUTINC']
                rr = (q[0] - l['hw'], q[1] - l['hh'], q[0] + l['hw'], q[1] + l['hh'])
                c_ = self.box_cost(rr, skip=('FUTINC',))
                if c_ >= 1000: continue
                if q[1] < Lq[1] + 60: continue                               # HOUSING LOANS 아래에
                c_ += self.path_cost(seg(q, Rq), ('FUTINC', 'REPAY'), 40) + abs(dist - 260) * 0.05
                if best is None or c_ < best[0]: best = (c_, q)
        self.pos['FUTINC'] = best[1]; Fq = best[1]; print('  FUTINC', [round(v) for v in Fq], round(best[0], 1))
        self.curve(seg(Lq, Rq), 'LOANS', 'REPAY', 1, True, '05–6', True)
        self.fFI = seg(Fq, Rq); self.curve(self.fFI, 'FUTINC', 'REPAY', 1, True, '05–6', True)
        # ── HOUSING LOANS → PURCHASE FUNDS: 휘는 정도를 골라 글자를 피함
        Pq = self.pos['P']; mx, my = (Lq[0] + Pq[0]) / 2, (Lq[1] + Pq[1]) / 2; dx_, dy_ = Pq[0] - Lq[0], Pq[1] - Lq[1]; Ln = math.hypot(dx_, dy_)
        nx, ny = -dy_ / Ln, dx_ / Ln; best = None
        for s in range(-700, 701, 20):
            C_ = (mx + nx * s, my + ny * s)
            f = (lambda t, C_=C_: ((1 - t) ** 2 * Lq[0] + 2 * (1 - t) * t * C_[0] + t * t * Pq[0], (1 - t) ** 2 * Lq[1] + 2 * (1 - t) * t * C_[1] + t * t * Pq[1]))
            c_ = self.path_cost(f, ('LOANS', 'P'), 120) + abs(s) * 0.02
            if best is None or c_ < best[0]: best = (c_, f, s)
        print('  LOANS→P 휨', best[2], round(best[0], 1))
        self.curve(best[1], 'LOANS', 'P', 1, True, '05–5', True)
        # ── ACCESS TO SCHOOLING → HOUSE PRICE · ASSET VALUE (01–5, 파선)
        Sq = self.pos['SCHOOLING']; Vq = self.pos['V']; mx, my = (Sq[0] + Vq[0]) / 2, (Sq[1] + Vq[1]) / 2; dx_, dy_ = Vq[0] - Sq[0], Vq[1] - Sq[1]; Ln = math.hypot(dx_, dy_)
        nx, ny = -dy_ / Ln, dx_ / Ln; best = None
        for s_ in range(-900, 901, 20):
            C_ = (mx + nx * s_, my + ny * s_)
            f = (lambda t, C_=C_: ((1 - t) ** 2 * Sq[0] + 2 * (1 - t) * t * C_[0] + t * t * Vq[0], (1 - t) ** 2 * Sq[1] + 2 * (1 - t) * t * C_[1] + t * t * Vq[1]))
            c_ = self.path_cost(f, ('SCHOOLING', 'V'), 160) + abs(s_) * 0.01
            if best is None or c_ < best[0]: best = (c_, f, s_)
        print('  01–5 휨', best[2], round(best[0], 1))
        self.f015 = best[1]; self.curve(best[1], 'SCHOOLING', 'V', 2, True, '01–5', True)
        # 글자
        for k in self.ids:
            p = self.pos[k]; ls = NAMES[k][0]; h = len(ls) * A * 1.2
            if k in CIRCLED:
                self.svg.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{self.lab[k]["rad"]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
            for i, l in enumerate(ls):
                self.svg.append(f'<text class="a" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (i + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')
        p = self.pos['HPD']; rr_ = self.lab['HPD']['rad'] + 11; bst = None; PA = self.pts_arr()
        for aa in range(0, 360, 15):
            q = P(aa, rr_, p); n = int(((PA[:, 0] - q[0]) ** 2 + (PA[:, 1] - q[1]) ** 2 < 38 ** 2).sum())
            if bst is None or n < bst[0]: bst = (n, q)
        sx, sy = bst[1][0] - 5, bst[1][1] + 8
        self.svg.append(self.link('*', f'<text class="b" x="{sx:.1f}" y="{sy:.1f}">*</text>')); self.smalls.append((sx - 4, sy - B, sx + 14, sy + 4))
        self.pts = np.array(self.pts)
        self.place_numbers()
        self.pts = list(map(tuple, self.pts))
        self.red_notes()
        self.pts = np.array(self.pts)
        return self

    # ── 붉은 주석
    def red_notes(self):
        g = self.g; m = self.meta
        def circ_mid(cid, k):
            c = [C['id'] for C in CIRCLES].index(cid); cx, cy, r = g['cc'][c]; dr = m['dir'][c]; n = len(CIRCLES[c]['nodes'])
            a1 = g['ang'][c][k]; a2 = g['ang'][c][(k + 1) % n]; sw = ((a2 - a1) * dr) % 360
            return P(a1 + dr * sw / 2, r, (cx, cy))
        W = 27
        specs = [  # (글 줄들, 닻, 바라는 방향(도, 0 = 오른쪽, 90 = 아래))
            (['MY INTERVENTION'] + wrapn('Facade articulation of a built apartment project.', 20), ('node', 'ARTIC'), -100),
            (wrapn('A home is also valued for what might replace it.', W), ('node', 'EXPECT'), 0),
            (wrapn('A home not yet owned can already organise a life.', W), ('pt', circ_mid('01', 0)), 0),
            (wrapn('What kind of education and work make a life creditworthy?', W), ('node', 'JOB'), 180),
            (wrapn("The conditions for homeownership can precede one's own achievements.", W), ('node', 'GIFT'), 180),
            (wrapn('A home bought today can commit future earnings to repayment.', W), ('node', 'REPAY'), 20),
            (wrapn("A tenant's deposit can finance another household's purchase.", W), ('node', 'LJ'), 180),
            (wrapn('Does owning a home become a condition for starting a family?', W), ('pt', P(250, RR_)), 165),
            (wrapn('What else could the capital concentrated in property finance?', W), ('node', 'V'), 180),
            (wrapn('The accumulated time of previous generations', 16), ('pt', circ_mid('02', 2)), -90),
            (wrapn("Another household's capital", 16), ('pt', self.fJDA(0.5)), 180),
            (wrapn('Educational advantage can become a property premium.', W), ('pt', self.f015(0.45)), 20),
            (wrapn("One's own future labour", 12), ('pt', self.fFI(0.5)), 180),
        ]
        # 원래 그림의 범위 (붉은 주석이 그림을 키우지 않게)
        PA = self.pts_arr(); R0 = self.label_rects()
        bx = (min(PA[:, 0].min(), R0[:, 0].min()), min(PA[:, 1].min(), R0[:, 1].min()), max(PA[:, 0].max(), R0[:, 2].max()), max(PA[:, 1].max(), R0[:, 3].max()))
        # 선이 지나는 칸 (4 단위 격자)과 누적 합
        CS = 4.0; gx0, gy0 = bx[0] - 900, bx[1] - 900; GW, GH = int((bx[2] - gx0 + 900) / CS) + 2, int((bx[3] - gy0 + 900) / CS) + 2
        grid = np.zeros((GH, GW), np.int32)
        def mark(ps):
            for x, y in ps:
                i, j = int((y - gy0) / CS), int((x - gx0) / CS)
                if 0 <= i < GH and 0 <= j < GW: grid[i, j] += 1
        mark(PA)
        def integ(): return np.pad(grid.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        S_ = integ()
        def boxcount(r):
            j0, i0 = max(int((r[0] - gx0) / CS), 0), max(int((r[1] - gy0) / CS), 0); j1, i1 = min(int((r[2] - gx0) / CS) + 1, GW), min(int((r[3] - gy0) / CS) + 1, GH)
            if j1 <= j0 or i1 <= i0: return 0
            return int(S_[i1, j1] - S_[i0, j1] - S_[i1, j0] + S_[i0, j0])
        self.red_boxes = []
        for lines, anc, pref in specs:
            w = max(tw(l, AR) for l in lines); h = len(lines) * AR * 1.25; pad = 8
            if anc[0] == 'node': ap = self.pos[anc[1]]; skip = (anc[1],)
            else: ap = anc[1]; skip = ()
            best = None; R = self.label_rects(skip); SM = np.array(self.smalls)
            for dlt in range(-70, 71, 10):
                th = math.radians(pref + dlt); u = (math.cos(th), math.sin(th))
                if anc[0] == 'node':
                    l = self.lab[anc[1]]
                    base = (l['rad'] + 10) if l['shape'] == 1 else min((l['hw'] + 6) / max(abs(u[0]), 1e-6), (l['hh'] + 6) / max(abs(u[1]), 1e-6))
                else: base = 10
                for dist in range(6, 380, 8):
                    o = base + dist + abs(u[0]) * w / 2 + abs(u[1]) * h / 2
                    c0 = (ap[0] + u[0] * o, ap[1] + u[1] * o)
                    r = (c0[0] - w / 2 - pad, c0[1] - h / 2 - pad, c0[0] + w / 2 + pad, c0[1] + h / 2 + pad)
                    ov = (np.minimum(R[:, 2], r[2]) > np.maximum(R[:, 0], r[0])) & (np.minimum(R[:, 3], r[3]) > np.maximum(R[:, 1], r[1]))
                    if ov.any(): continue
                    if r[2] > bx[2] + 5 or r[1] < bx[1] - 5 or r[3] > bx[3] + 5: continue
                    if len(SM) and ((np.minimum(SM[:, 2], r[2]) > np.maximum(SM[:, 0], r[0])) & (np.minimum(SM[:, 3], r[3]) > np.maximum(SM[:, 1], r[1]))).any(): continue
                    c_ = 60 * boxcount(r) + abs(dlt) * 0.6 + dist * 0.6
                    c_ += max(bx[0] - 120 - r[0], 0) * 0.5 + max(r[2] - bx[2], 0) * 6 + max(bx[1] - r[1], 0) * 3 + max(r[3] - bx[3], 0) * 3
                    if best is not None and c_ >= best[0]: continue
                    s0 = (ap[0] + u[0] * base, ap[1] + u[1] * base)
                    e0 = (min(max(s0[0], r[0] + pad), r[2] - pad), min(max(s0[1], r[1] + pad), r[3] - pad))
                    Ll = math.dist(s0, e0); n = max(4, int(Ll / 5))
                    for t in np.linspace(0.0, 1.0, n)[1:-1]:
                        x, y = s0[0] + (e0[0] - s0[0]) * t, s0[1] + (e0[1] - s0[1]) * t
                        if ((R[:, 0] - 4 < x) & (R[:, 2] + 4 > x) & (R[:, 1] - 4 < y) & (R[:, 3] + 4 > y)).any(): c_ += 80
                        if len(SM) and ((SM[:, 0] - 3 < x) & (SM[:, 2] + 3 > x) & (SM[:, 1] - 3 < y) & (SM[:, 3] + 3 > y)).any(): c_ += 80
                        i, j = int((y - gy0) / CS), int((x - gx0) / CS)
                        if 1 <= i < GH - 1 and 1 <= j < GW - 1 and grid[i - 1:i + 2, j - 1:j + 2].any(): c_ += 60
                    if best is None or c_ < best[0]: best = (c_, c0, r, s0, e0)
            c_, c0, r, s0, e0 = best
            if c_ > 300: print('  ! 붉은 주석 자리가 마땅치 않음', lines[0], round(c_))
            right = c0[0] >= ap[0] - 4
            tx = r[0] + pad if right else r[2] - pad; anchor = 'start' if right else 'end'
            body = ''.join(f'<text x="{tx:.1f}" y="{c0[1] - h / 2 + AR * 1.25 * (i + 0.8):.1f}" text-anchor="{anchor}" '
                           f'style="font-family:\'Space Mono\',monospace;font-size:{AR:.2f}px;fill:{RED}">{esc(l)}</text>' for i, l in enumerate(lines))
            self.svg.append(f'<path d="M{s0[0]:.1f} {s0[1]:.1f}L{e0[0]:.1f} {e0[1]:.1f}" fill="none" stroke="{RED}" stroke-width="{RLW}"/>' + body)
            self.smalls.append((r[0] + pad - 2, r[1] + pad - 2, r[2] - pad + 2, r[3] - pad + 2)); self.red_boxes.append(r)
            newp = [(s0[0] + (e0[0] - s0[0]) * t, s0[1] + (e0[1] - s0[1]) * t) for t in np.linspace(0, 1, 30)]
            self.pts += newp; mark(newp)
            for yy in np.arange(r[1] + pad, r[3] - pad, CS): mark([(xx, yy) for xx in np.arange(r[0] + pad, r[2] - pad, CS)])
            S_ = integ()
            print('  붉은 주석', lines[0][:28], '비용', round(c_, 1))
RR_ = M.RR
