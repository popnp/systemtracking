#!/usr/bin/env python3
"""한 장 — 2 : 1 쪽(가로 2000 × 세로 1000 단위). 아파트를 쪽의 정중앙에, 범례 묶음은 그림의 왼쪽 아래 빈 곳에.
제목(왼쪽 위) · 저작권 세로글 · 쪽 번호 자리는 비워 둔다. 글 단 넷(왼쪽 둘, 오른쪽 둘), 가운데 그림."""
import json, math, sys, os
import numpy as np
import model as M
from model import A, B, LW, INK, tw
from draw import Drawing, CSS, DASH, arrow, esc
from pages import enclosing
import notes_en as N

NAME = 'A01_apartment_map_v9_onepage_en'
OUT = M.HERE + '/out'
PW, PH = 2000, 1000
XL, XR = 56, 1932            # 글과 그림이 들어가는 폭 (오른쪽 끝 띠는 저작권 · 쪽 번호)
YT, YB = 20, 980
YTL = 110                    # 왼쪽 단은 제목 아래에서 시작
YT2 = float(os.environ.get('YT2', 41))    # 둘째 · 셋째 · 넷째 단의 첫 줄 (글자 윗선은 쪽 높이의 3.6%)
G, GD = 30, 44               # 단 사이, 단과 그림 사이
GUTC = 5.5                   # 번호 자리(글자 수)

def bbox(d):
    xs = [d.pts[:, 0].min(), d.pts[:, 0].max()]; ys = [d.pts[:, 1].min(), d.pts[:, 1].max()]
    for k in d.ids:
        q = d.pos[k]; l = d.lab[k]; e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
        xs += [q[0] - e[0], q[0] + e[0]]; ys += [q[1] - e[1], q[1] + e[1]]
    for r in d.smalls: xs += [r[0], r[2]]; ys += [r[1], r[3]]
    return min(xs), min(ys), max(xs), max(ys)

def layout(S, f, d=None, emit=False, shrink=1.0):
    cw = (XR - XL - 2 * G - 2 * GD - S) / 4
    cx = [XL, XL + cw + G, XL + 2 * cw + G + GD + S + GD, XL + 3 * cw + 2 * G + 2 * GD + S]
    tops = [YTL, YT2, YT2, YT2]; LH = f * 1.5; chw = tw('M', f); gut = GUTC * chw
    def wrap(t, wmax):
        out = []; cur = ''
        for wd in t.split(' '):
            nx = (cur + ' ' + wd).strip()
            if len(nx) * chw <= wmax or not cur: cur = nx
            else: out.append(cur); cur = wd
        if cur: out.append(cur)
        return out
    data = json.load(open('/home/claude/systemtracking/data.json', encoding='utf8'))
    closes = {l['id'][1:]: ('OPEN' if l['closes'].startswith('열림') else 'PARTLY CLOSED') for l in data['loops']}
    blocks = []     # (높이, [(dx, dy, 글)], 링크, 앞에 띄울 높이)
    # 범례 묶음 (그림의 왼쪽 아래에 따로 놓는다)
    leg = [('line', 'SUPPORTED BY THE RECORDS'), ('dash', 'PARTLY SUPPORTED'), ('stop', 'NO DATA'), ('circ', 'A POINT OF CONTACT, OR A TERM SHARED BY LOOPS'),
           ('ABC', 'A STEP OF ONE LOOP'), ('05–1', 'LOOP AND LINE; THE NOTE WITH THAT NUMBER'), ('*', 'TWO RECORDS SIDE BY SIDE, NO VERDICT'),
           ('RING', 'THE FIVE WAYS THE APARTMENT IS HELD; NOT A RELATION')]
    bw = max(len(t) for _, t in leg) * chw + gut * 1.6
    lrows = []; y = 0
    for l in wrap('THE APARTMENT, FIVE POINTS OF CONTACT AND TEN LOOPS. THE DRAWING CARRIES NUMBERS ONLY; EACH NUMBER HAS A NOTE.', gut + 44 * chw): lrows.append((0, y, l)); y += LH
    y += LH * 1.0; lrows.append((0, y, 'LOOPS')); y += LH * 1.3
    for g, nm, _ in N.NOTES:
        st = closes.get(g, 'NOT A LOOP'); nm2 = 'LEASE · JEONSE' if g == 'J' else nm
        lrows += [(0, y, g), (gut, y, nm2), (gut + 31 * chw, y, st)]; y += LH
    lh = y - LH
    for g, nm, ns in N.NOTES:
        first = True
        for num, txt, src, u in ns:
            rows = []; y = 0
            if first: rows.append((0, y, f'{g} {nm}' if g != 'J' else nm)); y += LH * 1.3
            rows.append((0, y, num))
            for l in wrap(txt, cw - gut) + wrap(src, cw - gut): rows.append((gut, y, l)); y += LH
            blocks.append((y, rows, u, LH * (1.2 if first else 0.45))); first = False
    # 단에 흘려 넣기
    col = 0; y = tops[0]; placed = []
    for h, rows, u, lead in blocks:
        yy = y + (lead if y > tops[col] else 0)
        if yy + h - LH * 0.3 > YB:
            col += 1
            if col > 3: return None
            yy = tops[col]
        placed.append((col, yy, rows, u)); y = yy + h
    if not emit and d is None: return dict(cw=cw, f=f, end=(col, y))
    # ── 그림: 아파트(그림의 원점)를 쪽의 정중앙에
    bx = bbox(d); lim_l = cx[1] + cw + 22; lim_r = cx[2] - 22
    SC = min((PW / 2 - lim_l) / -bx[0], (lim_r - PW / 2) / bx[2], (PH / 2 - YT) / -bx[1], (YB - PH / 2) / bx[3]) * shrink
    tx, ty = PW / 2, PH / 2
    # 범례 띠: 그림 아래에 가로로 깐다. 글자는 그림의 이름과 같은 크기, 기호는 그림과 같은 축척
    FL = A * SC; chl = tw('M', FL); LHL = FL * 1.45; ICW = 92 * SC + 20
    def wrapc(t, n):
        out = []; cur = ''
        for wd in t.split(' '):
            nx = (cur + ' ' + wd).strip()
            if len(nx) <= n or not cur: cur = nx
            else: out.append(cur); cur = wd
        if cur: out.append(cur)
        return out
    Lg = dict(leg); order = [('line', 'circ'), ('dash', 'ABC'), ('stop', '*'), ('05–1', 'RING')]; wr = [24, 18, 19, 28]
    cells = [[wrapc(Lg[k], wr[i]) for k in pair] for i, pair in enumerate(order)]
    widths = [max(len(l) for c_ in col_ for l in c_) * chl for col_ in cells]
    zl = cx[1] + cw + GD; zr = cx[2] - GD; gapc = (zr - zl - sum(widths) - 4 * ICW) / 3
    if gapc < 12: return None
    yb2 = YB - 2 - LHL; yb1 = yb2 - 2 * LHL - 10; yhead = yb1 - LHL - 3; strip_top = yhead - f
    srows = [('t', 'LEGEND', zl, yhead, f)]; x = zl
    for i, pair in enumerate(order):
        for k, yb, ls in zip(pair, (yb1, yb2), cells[i]):
            srows.append(('icon', k, x, yb, FL))
            for li, l in enumerate(ls): srows.append(('t', l, x + ICW, yb + li * LHL, FL))
        x += ICW + widths[i] + gapc
    srects = []
    for r in srows:
        if r[0] == 'icon': srects.append((r[2] - 4, r[3] - FL - 4, r[2] + ICW - 10, r[3] + (LHL + 4 if r[1] == 'circ' else 8)))
        else: srects.append((r[2] - 8, r[3] - r[4] - 5, r[2] + len(r[1]) * tw('M', r[4]) + 8, r[3] + r[4] * 0.3 + 5))
    def collide(rects, ty_):
        Pp = d.pts * SC + (tx, ty_); boxes = []
        for k in d.ids:
            q = d.pos[k]; l = d.lab[k]; e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
            boxes.append(((q[0] - e[0]) * SC + tx, (q[1] - e[1]) * SC + ty_, (q[0] + e[0]) * SC + tx, (q[1] + e[1]) * SC + ty_))
        for r in d.smalls: boxes.append((r[0] * SC + tx, r[1] * SC + ty_, r[2] * SC + tx, r[3] * SC + ty_))
        for R_ in rects:
            if ((Pp[:, 0] > R_[0]) & (Pp[:, 0] < R_[2]) & (Pp[:, 1] > R_[1]) & (Pp[:, 1] < R_[3])).any(): return True
            for b_ in boxes:
                if min(b_[2], R_[2]) > max(b_[0], R_[0]) and min(b_[3], R_[3]) > max(b_[1], R_[1]): return True
        return False
    while collide(srects, ty):                      # 자리가 안 나오면 그림을 조금 올린다
        ty -= 3
        if bx[1] * SC + ty < YT: return None
    # LOOPS 묶음(소개 문장 + 고리 이름): 띠 바로 위, 그림의 왼쪽 아래
    ly = strip_top - 14 - lh
    def lrects(lx): return [(lx + r[0] - 10, ly + r[1] - f - 7, lx + r[0] + len(r[2]) * chw + 10, ly + r[1] + f * 0.3 + 7) for r in lrows]
    lx = next((cx[1] + cw + g_ for g_ in (44, 38, 32, 26) if not collide(lrects(cx[1] + cw + g_), ty)), None)
    if lx is None: return None
    if not emit: return dict(cw=cw, f=f, SC=SC)
    css = CSS + f".n{{font-family:'Space Mono',monospace;font-weight:400;font-size:{f}px;fill:{INK}}}.l{{font-family:'Space Mono',monospace;font-weight:400;font-size:{FL:.3f}px;fill:{INK}}}"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="508mm" height="254mm"><style>{css}</style>',
         f'<g transform="translate({tx:.3f} {ty:.3f}) scale({SC:.5f})">' + ''.join(d.svg) + '</g>']
    placed = placed + [(-1, ly, lrows, None)]
    isc = f / 15.5 * 0.8
    for col, yy, rows, u in placed:
        x0 = lx if col < 0 else cx[col]; body = []
        for r in rows:
            if r[0] == 'icon':
                kk, dy = r[1], r[2]; by = yy + dy + f * 0.0; iy = by - f * 0.33
                if kk == 'line': body.append(f'<g transform="translate({x0:.2f} {iy:.2f}) scale({isc:.4f})"><path d="M0 0H70" stroke="{INK}" stroke-width="{LW}"/>{arrow((70, 0), (1, 0))}</g>')
                elif kk == 'dash': body.append(f'<g transform="translate({x0:.2f} {iy:.2f}) scale({isc:.4f})"><path d="M0 0H70" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="{DASH}"/>{arrow((70, 0), (1, 0))}</g>')
                elif kk == 'stop': body.append(f'<g transform="translate({x0:.2f} {iy:.2f}) scale({isc:.4f})"><path d="M0 0H40" stroke="{INK}" stroke-width="{LW}"/></g>')
                elif kk == 'circ': body.append(f'<g transform="translate({x0:.2f} {iy:.2f}) scale({isc:.4f})"><circle cx="16" cy="0" r="14" fill="none" stroke="{INK}" stroke-width="{LW}"/></g>')
                else: body.append(f'<text class="n" x="{x0:.2f}" y="{by:.2f}">{esc(kk)}</text>')
            else:
                dx, dy, t = r; body.append(f'<text class="n" x="{x0 + dx:.2f}" y="{yy + dy:.2f}">{esc(t)}</text>')
        body = ''.join(body); o.append(f'<a href="{esc(u)}" target="_blank">{body}</a>' if u else body)
    for r in srows:
        if r[0] == 't': o.append(f'<text class="{"n" if r[4] == f else "l"}" x="{r[2]:.2f}" y="{r[3]:.2f}">{esc(r[1])}</text>'); continue
        k, x_, yb = r[1], r[2], r[3]; inner = ''; by = A * 0.33
        if k == 'line': inner = f'<path d="M0 0H92" stroke="{INK}" stroke-width="{LW}"/>' + arrow((92, 0), (1, 0))
        elif k == 'dash': inner = f'<path d="M0 0H92" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="{DASH}"/>' + arrow((92, 0), (1, 0))
        elif k == 'stop': inner = f'<path d="M0 0H50" stroke="{INK}" stroke-width="{LW}"/>'
        elif k == 'circ': inner = f'<circle cx="32" cy="20" r="31" fill="none" stroke="{INK}" stroke-width="{LW}"/>'
        elif k in ('ABC', 'RING'): inner = f'<text class="a" x="0" y="{by:.1f}">{k}</text>'
        else: inner = f'<text class="b" x="0" y="{by:.1f}">{esc(k)}</text>'
        o.append(f'<g transform="translate({x_:.2f} {yb - FL * 0.33:.2f}) scale({SC:.5f})">{inner}</g>')
    o.append('</svg>')
    open(f'{OUT}/{NAME}.svg', 'w', encoding='utf8').write(''.join(o))
    return dict(cw=cw, f=f, SC=SC, cx=[round(v) for v in cx], name=round(A * SC, 2), num=round(B * SC, 2), loops=(round(lx), round(ly), round(lh)), legend_strip=(round(zl), round(strip_top), round(zr), YB), legend_size=round(FL, 2), apartment=(round(tx), round(ty)), drawing=[round(v) for v in (bx[0] * SC + tx, bx[1] * SC + ty, bx[2] * SC + tx, bx[3] * SC + ty)])

if __name__ == '__main__':
    S = 900.0
    best = json.load(open(f'{M.HERE}/best_wb.json'))[0]
    d = Drawing(best['variant'], best['x'], N.URL).build()
    print('그림의 범위(아파트 기준)', [round(v) for v in bbox(d)])
    tab = []
    for shrink in (1.0, 0.98, 0.96, 0.94, 0.92, 0.90):
        f = 9.0
        while f > 5 and layout(S, f, d, False, shrink) is None: f -= 0.05
        tab.append((shrink, round(f, 2))); print('  축척 비율', shrink, '→ 글자', round(f, 2))
    want = float(os.environ.get('SHRINK', 0)); done = next((t for t in tab if t[0] == want), tab[0])
    r = layout(S, done[1], d, True, done[0]); print(done, r)
