#!/usr/bin/env python3
"""V19 두 쪽 — 내용이 한 장을 넘어서(주석 글자가 5.6 아래로) 그림과 주석을 나눈다.
1쪽: 그림을 쪽 가득(2 : 1), 범례 띠는 그림 아래. 2쪽: 주석 전부, 단 여섯. 주석을 누르면 출처가 열린다."""
import os, sys, json
os.environ.setdefault('NAME', 'A01_apartment_map_v19_en')
import model as M
from model import INK, tw
from draw import esc
import notes_en as N
import onepage11 as O
import onepage13 as O13

NAME = os.environ['NAME']; OUT = O.OUT; PW, PH = O.PW, O.PH

def page1(d):
    keep = list(N.NOTES); N.NOTES[:] = []; O.NAME = NAME + '_p1'
    try:
        for S in range(1760, 1000, -20):
            r = O.layout(float(S), 7.0, d, False)
            if r is not None:
                r = O.layout(float(S), 7.0, d, True); print('1쪽 그림 폭', S, r); return
        print('! 1쪽 자리 없음')
    finally:
        N.NOTES[:] = keep

def page2():
    XL, XR, YT, YB = 56, 1932, 60, 960; G = 26; NC = 6
    cw = (XR - XL - G * (NC - 1)) / NC
    def flow(f):
        chw = tw('M', f); gut = 5.5 * chw; LH = f * 1.5
        def wrap(t, wmax):
            out = []; cur = ''
            for wd in t.split(' '):
                nx = (cur + ' ' + wd).strip()
                if len(nx) * chw <= wmax or not cur: cur = nx
                else: out.append(cur); cur = wd
            if cur: out.append(cur)
            return out
        blocks = []
        for g, nm, ns in N.NOTES:
            first = True
            for num, txt, src, u in ns:
                rows = []; y = 0
                if first: rows.append((0, y, nm)); y += LH * 1.3
                rows.append((0, y, num))
                for l in wrap(txt, cw - gut) + wrap(src, cw - gut): rows.append((gut, y, l)); y += LH
                blocks.append((y, rows, u, LH * (1.2 if first else 0.45))); first = False
        col = 0; y = YT; placed = []
        for h, rows, u, lead in blocks:
            yy = y + (lead if y > YT else 0)
            if yy + h - LH * 0.3 > YB:
                col += 1
                if col >= NC: return None
                yy = YT
            placed.append((col, yy, rows, u)); y = yy + h
        return placed
    f = 11.0
    while flow(f) is None: f -= 0.1
    placed = flow(f); print('2쪽 주석 글자', round(f, 2), '단', len({p[0] for p in placed}))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="508mm" height="254mm"><style>'
         f".n{{font-family:'Space Mono',monospace;font-weight:400;font-size:{f:.2f}px;fill:{INK}}}a{{text-decoration:none}}</style>"]
    for col, yy, rows, u in placed:
        x0 = XL + col * (cw + G)
        body = ''.join(f'<text class="n" x="{x0 + dx:.2f}" y="{yy + dy:.2f}">{esc(t)}</text>' for dx, dy, t in rows)
        o.append(f'<a href="{esc(u)}" target="_blank">{body}</a>' if u else body)
    o.append('</svg>')
    open(f'{OUT}/{NAME}_p2.svg', 'w', encoding='utf8').write(''.join(o))

if __name__ == '__main__':
    best = json.load(open(f'{M.HERE}/best_wb.json'))[0]
    D = O13.Drawing
    D.GUIDE = 0; D.ORDER = json.load(open(f'{M.HERE}/out/life_order_v16.json'))
    d = D(best['variant'], best['x'], N.URL).build()
    page1(d); page2()
