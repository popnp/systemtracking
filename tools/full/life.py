#!/usr/bin/env python3
"""A-01 시험판 — 붉은 글을 '한 사람의 생애' 열두 문장으로 바꾸고, 관계선의 곡률을 따라 쓴다.
배치(노드 자리)와 검은 선은 V11 그대로. 붉은 지시선은 없다.
GUIDE = True 이면 문장 끝에서 다음 문장 첫머리로 붉은 가선을 잇는다."""
import math, json, sys, os
import numpy as np
import model as M
from model import A, B, LW, INK, P, tw
from draw import esc, CSS
from overlay import Drawing2, RED, AR, RLW
import notes_en as N

CW = tw('M', AR)                 # 붉은 글자 한 자의 너비
LHR = AR * 1.22                  # 줄 사이
GAP = 7                          # 선과 가장 가까운 줄 사이

# (번호, 단계, 문장, 탈 선의 후보 — (번호, 출발, 도착), 앞에 있을수록 먼저)
RING = lambda a, b: ('', a, b)
LIFE = [
 ('01', 'BEFORE BIRTH', 'Begin with the assets accumulated by previous generations.', [('02–3', 'GIFT', 'P'), ('02–2', 'V', 'GIFT')]),
 ('02', 'CHILDHOOD', 'Live at an address that offers educational opportunities.', [('01–1', 'D', 'SCHOOLING')]),
 ('03', 'EDUCATION', 'Study towards a future income.', [('01–3', 'UNIV', 'JOB'), ('01–2', 'SCHOOLING', 'UNIV')]),
 ('04', 'EMPLOYMENT', 'Make that income legible to a lender.', [('05–6', 'FUTINC', 'REPAY'), ('05–6', 'LOANS', 'REPAY')]),
 ('05', 'TENANCY', "Your deposit may finance someone else's ownership.", [('J–1', 'JDA', 'P')]),
 ('06', 'QUALIFICATION', 'Turn your years without a home, dependants and savings history into points.', [('', 'APT', 'APT'), RING('A', 'S')]),
 ('07', 'FAMILY', 'A home before a family, or a family before a home?', [RING('K', 'D'), RING('D', 'O')]),
 ('08', 'ACQUISITION', 'Buy a home with capital accumulated before you, around you, and in your future.', [('05–5', 'LOANS', 'P'), ('J–1', 'JDA', 'P'), ('02–3', 'GIFT', 'P'), ('05–4', 'INCENT', 'P')]),
 ('09', 'REPAYMENT', "Commit years of future labour to today's purchase.", [('05–6', 'LOANS', 'REPAY'), ('05–6', 'FUTINC', 'REPAY')]),
 ('10', 'OWNERSHIP', 'Live in a home valued for what might replace it.', [('04–4', 'EXPECT', 'R'), ('04–3', 'S', 'EXPECT')]),
 ('11', 'OLD AGE', 'Can the property you own support your life after work?', [('', 'APT', 'APT'), RING('O', 'A')]),
 ('12', 'INHERITANCE', 'What you pass on may become the starting point of another life.', [('02–2', 'V', 'GIFT'), ('02–1', 'O', 'V'), ('02–4', 'A', 'O')]),
 ('', 'NEXT', 'The next life begins.', [('02–4', 'A', 'O')]),
]

def wrap_n(t, n):
    """낱말 단위로 n줄 이하, 가장 긴 줄이 가장 짧게"""
    ws = t.split(' ')
    for W in range(max(len(w) for w in ws), len(t) + 1):
        out = []; cur = ''
        for w in ws:
            nx = (cur + ' ' + w).strip()
            if len(nx) <= W or not cur: cur = nx
            else: out.append(cur); cur = w
        out.append(cur)
        if len(out) <= n: return out
    return [t]

class Drawing3(Drawing2):
    GUIDE = False; ORDER = None; QUIET = False; GMAX = {'08': 116, '04': 90, '11': 145}
    def build(self):
        self.pieces = []
        return super().build()
    def piece(self, kind, geo, n1, n2, style, arrowhead, num, put_number):
        super().piece(kind, geo, n1, n2, style, arrowhead, num, put_number)
        if kind == 'arc':
            cx, cy, r, a0, sw = geo; f = (lambda t, cx=cx, cy=cy, r=r, a0=a0, sw=sw: P(a0 + sw * t, r, (cx, cy))); L = r * abs(sw) * math.pi / 180
        else:
            x0, y0, x1, y1 = geo; f = (lambda t, x0=x0, y0=y0, x1=x1, y1=y1: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)); L = math.hypot(x1 - x0, y1 - y0)
        tt = self.clip(f, n1, n2)
        if tt: self.pieces.append(dict(num=num, n1=n1, n2=n2, f=f, t0=tt[0], t1=tt[1], L=L, ext=0.5, style=style, ah=arrowhead and style != 3, r=(geo[2] if kind == 'arc' else None), c=((geo[0], geo[1]) if kind == 'arc' else None)))
    def curve(self, f, n1, n2, style, ah, num, put, color=INK, lw=LW):
        r = super().curve(f, n1, n2, style, ah, num, put, color, lw)
        if r:
            ts = np.linspace(0, 1, 200); L = sum(math.dist(f(a), f(b)) for a, b in zip(ts[:-1], ts[1:]))
            self.pieces.append(dict(num=num, n1=n1, n2=n2, f=r[0], t0=r[1], t1=r[2], L=L, ext=0.12, style=style, ah=ah and style != 3))
        return r

    # ── 붉은 글: 생애 문장을 선을 따라
    def red_notes(self):
        PA = self.pts_arr(); R0 = self.label_rects(); SM0 = np.array(self.smalls)
        bx = (min(PA[:, 0].min(), R0[:, 0].min()), min(PA[:, 1].min(), R0[:, 1].min()), max(PA[:, 0].max(), R0[:, 2].max()), max(PA[:, 1].max(), R0[:, 3].max()))
        CS = 4.0; gx0, gy0 = bx[0] - 200, bx[1] - 200; GW, GH = int((bx[2] - gx0 + 200) / CS) + 2, int((bx[3] - gy0 + 200) / CS) + 2
        grid = np.zeros((GH, GW), np.int32)
        def mark(ps):
            ps = np.asarray(ps); i = ((ps[:, 1] - gy0) / CS).astype(int); j = ((ps[:, 0] - gx0) / CS).astype(int)
            ok = (i >= 0) & (i < GH) & (j >= 0) & (j < GW); np.add.at(grid, (i[ok], j[ok]), 1)
        mark(PA)
        for pc in self.pieces:                      # 화살촉 둘레
            if pc['ah']:
                tip = pc['f'](pc['t1']); mark([(tip[0] + 9 * math.cos(a), tip[1] + 9 * math.sin(a)) for a in np.linspace(0, 6.28, 14)] + [tip])
        state = dict(S=np.pad(grid.cumsum(0).cumsum(1), ((1, 0), (1, 0))))
        def boxcount(x, y, hs):
            S_ = state['S']
            j0 = np.clip(((x - hs - gx0) / CS).astype(int), 0, GW); i0 = np.clip(((y - hs - gy0) / CS).astype(int), 0, GH)
            j1 = np.clip(((x + hs - gx0) / CS).astype(int) + 1, 0, GW); i1 = np.clip(((y + hs - gy0) / CS).astype(int) + 1, 0, GH)
            return S_[i1, j1] - S_[i0, j1] - S_[i1, j0] + S_[i0, j0]
        rects = dict(R=R0, SM=SM0)
        def hits(x, y, R, pad):
            if len(R) == 0: return np.zeros(len(x), bool)
            return ((R[:, 0][None] - pad < x[:, None]) & (R[:, 2][None] + pad > x[:, None]) & (R[:, 1][None] - pad < y[:, None]) & (R[:, 3][None] + pad > y[:, None])).any(1)
        HS = AR * 0.42
        self.life = []; out = []
        by_key = {}
        for pc in self.pieces: by_key.setdefault((pc['num'], pc['n1'], pc['n2']), pc)
        by_key[('', 'APT', 'APT')] = dict(num='', n1='APT', n2='APT', f=(lambda t: P(8 + 344 * t, M.RAPT, (0, 0))), t0=0.0, t1=1.0, L=M.RAPT * math.radians(344), ext=0, style=1, ah=False, r=M.RAPT, c=(0, 0))
        order = self.ORDER or sorted(range(len(LIFE)), key=lambda i: (len(LIFE[i][3]), -len(LIFE[i][2])))
        GAPS = [7, 24, 44, 66, 90, 116, 145]; NLP = [0, 60, 210, 430, 700]
        for idx in order:
            num, stage, text, hosts = LIFE[idx]
            full = (num + ' ' + text).strip(); best = None
            for rank, key in enumerate(hosts):
                pc = by_key.get(key)
                if pc is None: print('  ! 선 없음', key); continue
                f = pc['f']; t0, t1 = pc['t0'], pc['t1']; Lv = pc['L'] * (t1 - t0)
                is_arc = pc.get('r') is not None
                for nl in (1, 2, 3, 4, 5):
                    lines = wrap_n(full, nl)
                    if len(lines) != nl: continue
                    need = max(len(l) for l in lines) * CW
                    if is_arc: e = min(max(need, 220.0) / pc['L'], max((2 * math.pi * pc['r'] * 0.96 - Lv) / (2 * pc['L']), 0))
                    else: e = pc['ext'] * (t1 - t0) if pc['ext'] < 0.3 else min(need, 420.0) / pc['L']
                    n = max(40, int(pc['L'] * (t1 - t0 + 2 * e) / 3.0))
                    ts0 = np.linspace(t0 - e, t1 + e, n); pts0 = np.array([f(t) for t in ts0])
                    tg0 = np.gradient(pts0, axis=0); tg0 /= np.maximum(np.hypot(tg0[:, 0], tg0[:, 1]), 1e-9)[:, None]
                    ins0 = ((ts0 >= t0) & (ts0 <= t1)).astype(float)
                    mid = pts0[ins0 > 0.5].mean(0)
                    for drc in (1, -1):
                        pts = pts0[::drc]; tg = tg0[::drc] * drc; ins = ins0[::drc]
                        up = np.stack([tg[:, 1], -tg[:, 0]], 1)
                        I0 = np.arange(0, n - 4, 2)
                        for side in (1, -1):
                            # 선에서 멀리 띄우는 것은 그 선이 속한 원의 안쪽으로만 (제 고리 안에 머물게)
                            inward = False
                            if is_arc:
                                im = int(np.argmin(np.hypot(pts[:, 0] - mid[0], pts[:, 1] - mid[1]))); v = up[im] * side
                                inward = (v[0] * (pc['c'][0] - pts[im, 0]) + v[1] * (pc['c'][1] - pts[im, 1])) > 0
                            gmax = (145 if key[0] == '' else 116) if inward else self.GMAX.get(num, 44)
                            for gap in [g_ for g_ in GAPS if g_ <= gmax]:
                                offs = [(gap + AR * 0.5 + (nl - 1 - j) * LHR) if side > 0 else -(gap + AR * 0.5 + j * LHR) for j in range(nl)]
                                XS = []; YS = []; TXS = []; TYS = []; ok = np.ones(len(I0), bool); over = np.zeros(len(I0))
                                for o, l in zip(offs, lines):
                                    q = pts + up * o; sq = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
                                    if (np.diff(sq) <= 1e-6).any(): ok[:] = False; break     # 안쪽으로 너무 들어가 접힘
                                    s = sq[I0][:, None] + (np.arange(len(l)) + 0.5)[None] * CW
                                    ok &= s[:, -1] <= sq[-1]
                                    XS.append(np.interp(s, sq, q[:, 0])); YS.append(np.interp(s, sq, q[:, 1]))
                                    TXS.append(np.interp(s, sq, tg[:, 0])); TYS.append(np.interp(s, sq, tg[:, 1]))
                                    over += (np.interp(s, sq, ins) < 0.5).sum(1)
                                if not ok.any(): continue
                                X = np.concatenate(XS, 1); Y = np.concatenate(YS, 1); TX = np.concatenate(TXS, 1)
                                ok &= (X.max(1) <= bx[2] + 4) & (X.min(1) >= bx[0] - 4) & (Y.min(1) >= bx[1] - 4) & (Y.max(1) <= bx[3] + 4)
                                if not ok.any(): continue
                                sh = X.shape; xf = X.ravel(); yf = Y.ravel()
                                hl = hits(xf, yf, rects['R'], 7).reshape(sh).sum(1); hsmall = hits(xf, yf, rects['SM'], 5).reshape(sh).sum(1)
                                cr = (boxcount(xf, yf, HS) > 0).reshape(sh).sum(1)
                                down = (TX < -0.25).sum(1)
                                c = (1000.0 * (hl + hsmall) + 110.0 * cr + 45.0 * down + 12.0 * (TX < 0).sum(1) + NLP[nl - 1] + 80 * rank + 0.9 * (gap - GAPS[0]) + 0.6 * over
                                     + 0.2 * np.hypot(X.mean(1) - mid[0], Y.mean(1) - mid[1])
                                     + (200.0 * (np.hypot(X, Y) < M.RR - 10).sum(1) if getattr(M, 'RINGREL', False) else 0))   # 33판: 첫째 원 안을 피한다
                                c[~ok] = 1e12; k = int(np.argmin(c))
                                if best is None or c[k] < best[0]:
                                    G = [(xs[k], ys[k], txs[k], tys[k]) for xs, ys, txs, tys in zip(XS, YS, TXS, TYS)]
                                    best = (float(c[k]), key, side, lines, G, int(over[k]), gap, int(cr[k]), int(hl[k] + hsmall[k]), int(down[k]))
            if best is None: print('  ! 자리 없음', full); self.life.append(dict(idx=idx, num=num, ok=False)); continue
            c, key, side, lines, G, over, gap, ncr, nhit, ndown = best
            body = []
            gl = []
            for (X, Y, TX, TY), l in zip(G, lines):
                for ch, x, y, tx_, ty_ in zip(l, X, Y, TX, TY):
                    gl.append((x, y))
                    if ch == ' ': continue
                    body.append(f'<text transform="translate({x:.1f} {y:.1f}) rotate({math.degrees(math.atan2(ty_, tx_)):.1f})" y="{AR * 0.34:.1f}">{esc(ch)}</text>')
            out.append(f'<g text-anchor="middle" style="font-family:\'Space Mono\',monospace;font-size:{AR:.2f}px;fill:{RED}">' + ''.join(body) + '</g>')
            gl = np.array(gl)
            mark(np.concatenate([gl + (dx, dy) for dx in (-HS, 0, HS) for dy in (-HS, 0, HS)])); state['S'] = np.pad(grid.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
            boxes = []
            for (X, Y, _, _), l in zip(G, lines):
                for a in range(0, len(l), 4):
                    xs = X[a:a + 4]; ys = Y[a:a + 4]; boxes.append((xs.min() - HS, ys.min() - HS, xs.max() + HS, ys.max() + HS))
            self.smalls += boxes; rects['SM'] = np.array(self.smalls)
            first = (float(G[0][0][0]), float(G[0][1][0])); last = (float(G[-1][0][-1]), float(G[-1][1][-1])); cen = gl.mean(0)
            self.life.append(dict(idx=idx, num=num, stage=stage, ok=True, host=key, lines=len(lines), cost=round(c, 1), over=over, gap=gap, crossing=ncr, hits=nhit, down=ndown,
                                  nchar=len(full), first=first, last=last, cen=(float(cen[0]), float(cen[1]))))
            if not self.QUIET: print(f'  {num or "··"} {stage:14s} 선 {key[0] or "고리"} {key[1]}→{key[2]} 줄 {len(lines)} 띄움 {gap} 비용 {c:.0f} | 선과 겹친 글자 {ncr} 글자·번호와 겹침 {nhit} 뒤집힌 글자 {ndown} 선 밖 {over}')
        self.life.sort(key=lambda r: r['idx']); self.life_total = sum(r.get('cost', 5000) for r in self.life)
        if self.GUIDE:
            seq = [r for r in self.life if r['ok']]
            for a, b in zip(seq[:-1], seq[1:]):
                pa, pb = a['last'], b['first']
                ra, rb = math.hypot(*pa), math.hypot(*pb); ta, tb = math.atan2(pa[1], pa[0]), math.atan2(pb[1], pb[0])
                dth = (tb - ta + math.pi) % (2 * math.pi) - math.pi
                ps = []
                for t in np.linspace(0, 1, 80):
                    if self.GUIDE == 2: ps.append((pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t)); continue
                    s = t * t * (3 - 2 * t); r_ = ra + (rb - ra) * s; th = ta + dth * t
                    ps.append((r_ * math.cos(th), r_ * math.sin(th)))
                # 글머리 · 글끝에서 조금 띄운다
                ps = ps[3:-3]
                out.insert(0, f'<path d="M' + 'L'.join(f'{p[0]:.1f} {p[1]:.1f}' for p in ps) + f'" fill="none" stroke="{RED}" stroke-width="{RLW}" stroke-dasharray="7 6"/>')
        self.svg += out

def polar_report(d):
    """01→12 순서로 따라갈 때 아파트 둘레를 어느 쪽으로 도는가"""
    seq = [r for r in d.life if r['ok'] and r['num']]
    angs = [M.ang(r['cen']) for r in seq]; rows = []; turns = 0; prev = 0; total = 0
    for a, b, r1, r2 in zip(angs[:-1], angs[1:], seq[:-1], seq[1:]):
        dlt = (b - a + 180) % 360 - 180; sg = 1 if dlt > 0 else -1
        if prev and sg != prev: turns += 1
        prev = sg; total += dlt; rows.append((r1['num'], r2['num'], round(a), round(b), round(dlt)))
    return angs, rows, turns, total

if __name__ == '__main__':
    import random, io, contextlib
    Drawing3.GUIDE = int(os.environ.get('GUIDE', 0))
    best = json.load(open(f'{M.HERE}/best_wb.json'))[0]
    opath = f'{M.HERE}/out/life_order.json'
    if os.environ.get('SEARCH') or not os.path.exists(opath):
        n = len(LIFE); L = lambda i: len(LIFE[i][2])
        orders = [[12, 5, 10, 6, 7, 0, 4, 8, 9, 3, 2, 11, 1], [5, 10, 6, 12, 4, 7, 0, 8, 9, 3, 2, 11, 1], sorted(range(n), key=lambda i: -L(i)), sorted(range(n), key=lambda i: (len(LIFE[i][3]), -L(i))), list(range(n)), [7, 0, 4, 5, 11, 10, 6, 1, 8, 3, 9, 2, 12]]
        rnd = random.Random(7)
        for _ in range(int(os.environ.get('NRAND', 6))): o = list(range(n)); rnd.shuffle(o); orders.append(o)
        res = []
        for o in orders:
            Drawing3.ORDER = o; Drawing3.QUIET = True
            with contextlib.redirect_stdout(io.StringIO()): d = Drawing3(best['variant'], best['x'], N.URL).build()
            bad = sum(r.get('hits', 9) for r in d.life); cr = sum(r.get('crossing', 0) for r in d.life); ln = [r.get('lines', 9) for r in d.life]
            res.append((d.life_total, o)); print('순서', o, '합', round(d.life_total), '겹침', bad, '선 지남', cr, '줄 수', ln, flush=True)
        res.sort(); json.dump(res[0][1], open(opath, 'w'))
    Drawing3.ORDER = json.load(open(opath)); Drawing3.QUIET = False
    d = Drawing3(best['variant'], best['x'], N.URL).build()
    angs, rows, turns, total = polar_report(d)
    print('각도(위에서 시계 방향)', [round(a) for a in angs])
    for r in rows: print('  ', r[0], '→', r[1], r[2], '→', r[3], '도는 양', r[4], '(+ 시계)')
    print('방향이 바뀐 횟수', turns, '· 합', round(total))
    pts = np.array(d.pts); xs = [pts[:, 0].min(), pts[:, 0].max()]; ys = [pts[:, 1].min(), pts[:, 1].max()]
    for k in d.ids:
        q = d.pos[k]; l = d.lab[k]; e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
        xs += [q[0] - e[0], q[0] + e[0]]; ys += [q[1] - e[1], q[1] + e[1]]
    x0, y0, x1, y1 = min(xs) - 30, min(ys) - 30, max(xs) + 30, max(ys) + 30
    tag = 'b' if Drawing3.GUIDE else 'a'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.0f} {y0:.0f} {x1 - x0:.0f} {y1 - y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}"><style>{CSS}</style>'
           f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" fill="#fff"/>' + ''.join(d.svg) + '</svg>')
    open(f'{M.HERE}/out/life_preview_{tag}.svg', 'w', encoding='utf8').write(svg)
    json.dump(dict(life=[{k: (list(v) if isinstance(v, tuple) else v) for k, v in r.items()} for r in d.life], rows=rows, turns=turns, total=total), open(f'{M.HERE}/out/life_report_{tag}.json', 'w'), ensure_ascii=False, indent=1)
