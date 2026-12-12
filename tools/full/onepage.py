#!/usr/bin/env python3
"""A-01 한 장 — 2 : 1 쪽(가로 2000 × 세로 1000 단위)의 그리드 안에 그림과 주석을 모두.
제목(왼쪽 위) · 저작권 세로글 · 쪽 번호 자리는 비워 둔다. 글 단 넷(왼쪽 둘, 오른쪽 둘), 가운데 그림."""
import json, math, sys, os
import numpy as np
import model as M
from model import A, B, LW, INK, tw
from draw import Drawing, CSS, DASH, arrow, esc
from pages import enclosing
import notes_en as N

NAME = 'A01_apartment_map_v6_onepage_en'
OUT = M.HERE + '/out'
PW, PH = 2000, 1000
XL, XR = 56, 1932            # 글과 그림이 들어가는 폭 (오른쪽 끝 띠는 저작권 · 쪽 번호)
YT, YB = 20, 980
YTL = 110                    # 왼쪽 단은 제목 아래에서 시작
YTR = float(os.environ.get('YTR', 110))   # 오른쪽 단의 윗선
G, GD = 30, 44               # 단 사이, 단과 그림 사이
GUTC = 5.5                   # 번호 자리(글자 수)

def layout(S, f, d=None, emit=False):
    cw = (XR - XL - 2 * G - 2 * GD - S) / 4
    cx = [XL, XL + cw + G, XL + 2 * cw + G + GD + S + GD, XL + 3 * cw + 2 * G + 2 * GD + S]
    tops = [YTL, YTL, YTR, YTR]; LH = f * 1.5; chw = tw('M', f); gut = GUTC * chw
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
    blocks = []     # (높이, [(dx, dy, 글) | ('icon', 종류, dy)], 링크, 앞에 띄울 높이)
    rows = []; y = 0
    for l in wrap('THE APARTMENT, FIVE POINTS OF CONTACT AND TEN LOOPS. THE DRAWING CARRIES NUMBERS ONLY; EACH NUMBER HAS A NOTE.', cw): rows.append((0, y, l)); y += LH
    blocks.append((y, rows, None, 0))
    rows = [(0, 0, 'LOOPS')]; y = LH * 1.3
    for g, nm, _ in N.NOTES:
        st = closes.get(g, 'NOT A LOOP'); nm2 = 'LEASE · JEONSE' if g == 'J' else nm
        rows += [(0, y, g), (gut, y, nm2), (cw - len(st) * chw, y, st)]; y += LH
    blocks.append((y, rows, None, LH * 1.2))
    leg = [('line', 'SUPPORTED BY THE RECORDS'), ('dash', 'PARTLY SUPPORTED'), ('stop', 'NO DATA'), ('circ', 'A POINT OF CONTACT, OR A TERM SHARED BY LOOPS'),
           ('ABC', 'A STEP OF ONE LOOP'), ('05–1', 'LOOP AND LINE; THE NOTE WITH THAT NUMBER'), ('*', 'TWO RECORDS SIDE BY SIDE, NO VERDICT'),
           ('RING', 'THE FIVE WAYS THE APARTMENT IS HELD; NOT A RELATION')]
    rows = [(0, 0, 'LEGEND')]; y = LH * 1.3
    for kk, t in leg:
        rows.append(('icon', kk, y))
        for l in wrap(t, cw - gut * 1.6): rows.append((gut * 1.6, y, l)); y += LH
    blocks.append((y, rows, None, LH * 1.2))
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
    if not emit: return dict(cw=cw, f=f, end=(col, y))
    # ── 그리기
    (ecx, ecy), ER = enclosing(d); ER += 10; SC = S / (2 * ER)
    dx0 = cx[1] + cw + GD; dy0 = (YT + YB) / 2 - S / 2
    css = CSS + f".n{{font-family:'Space Mono',monospace;font-weight:400;font-size:{f}px;fill:{INK}}}"
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="508mm" height="254mm"><style>{css}</style>',
         f'<g transform="translate({dx0 + S / 2 - ecx * SC:.3f} {dy0 + S / 2 - ecy * SC:.3f}) scale({SC:.5f})">' + ''.join(d.svg) + '</g>']
    isc = f / 15.5 * 0.8
    for col, yy, rows, u in placed:
        x0 = cx[col]; body = []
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
    o.append('</svg>')
    open(f'{OUT}/{NAME}.svg', 'w', encoding='utf8').write(''.join(o))
    return dict(cw=cw, f=f, SC=SC, cx=cx, draw=(dx0, dy0, S), name=A * SC, num=B * SC, end=(col, y))

def fit(S):
    f = 9.0
    while f > 4 and layout(S, f) is None: f -= 0.05
    return round(f, 2)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        for S in (720, 760, 800, 840, 880, 920):
            f = fit(S); sc = S / 2428
            print(f'그림 {S} → 주석 글자 {f} · 그림 이름 {26 * sc:.2f} · 번호 {17 * sc:.2f} · 단 폭 {(XR - XL - 2 * G - 2 * GD - S) / 4:.0f}')
    else:
        S = float(sys.argv[1]); f = float(sys.argv[2]) if len(sys.argv) > 2 else fit(S)
        best = json.load(open(f'{M.HERE}/best_wb.json'))[0]
        d = Drawing(best['variant'], best['x'], N.URL).build()
        r = layout(S, f, d, True); print(r)
