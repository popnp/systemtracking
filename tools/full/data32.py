#!/usr/bin/env python3
"""32판 데이터 쪽 — 27판 주석 그대로, 글꼴 Courier.
소제목(분류 이름)은 지도 항 이름과 같은 6.578pt(= 9.14 단위, 1 단위 = 0.72pt), 본문 행간 1.5 → 1.3배,
본문 글자는 여섯 단에 다 들어가는 가장 큰 크기."""
import os, sys, subprocess
os.environ['NAME'] = 'A01_apartment_map_v32_en'
import draw27  # 27판 주석(N.NOTES) 갱신을 불러옴
import notes_en as N
from draw import esc
INK = '#151515'; PW, PH = 2000, 1000
XL, XR, YT, YB = 56, 1932, 60, 960; G = 26; NC = 6
HF = 6.578 / 0.72; LHK = 1.3
cw = (XR - XL - G * (NC - 1)) / NC
def flow(f):
    chw = 0.6 * f; gut = 5.5 * chw; LH = f * LHK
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
            if first: rows.append((0, y, nm, 'h')); y += HF * 1.45
            rows.append((0, y, num, 'n'))
            for l in wrap(txt, cw - gut) + wrap(src, cw - gut): rows.append((gut, y, l, 'n')); y += LH
            blocks.append((y, rows, u, LH * (1.6 if first else 0.45))); first = False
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
while flow(f) is None: f -= 0.05
placed = flow(f); print('본문 글자', round(f, 2), '단위 =', round(f * 0.72, 2), 'pt / 소제목', round(HF * 0.72, 3), 'pt')
fam = "'Nimbus Mono PS',Courier,monospace"
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="508mm" height="254mm"><style>'
     f".n{{font-family:{fam};font-size:{f:.2f}px;fill:{INK}}}.h{{font-family:{fam};font-size:{HF:.2f}px;fill:{INK}}}a{{text-decoration:none}}</style>"]
for col, yy, rows, u in placed:
    x0 = XL + col * (cw + G)
    body = ''.join(f'<text class="{c}" x="{x0 + dx:.2f}" y="{yy + dy:.2f}">{esc(t)}</text>' for dx, dy, t, c in rows)
    o.append(f'<a href="{esc(u)}" target="_blank">{body}</a>' if u else body)
o.append('</svg>')
out = sys.argv[1]
open(out + '.svg', 'w', encoding='utf8').write(''.join(o))
subprocess.check_call(['rsvg-convert', '-f', 'pdf', out + '.svg', '-o', out + '.pdf'])
