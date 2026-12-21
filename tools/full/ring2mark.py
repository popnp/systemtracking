#!/usr/bin/env python3
"""33판 위에 둘째 원 후보를 거칠게 표시(다듬지 않은 검토용).
첫째 원 = 다섯 접점을 잇는 원(이미 그려져 있음). 둘째 원 = 접점에서 선 하나로 닿는 항(29개)을 걸치는 원.
입력: 33판 지도 PDF, /tmp/hops.json(항 위치 · 접점에서의 거리). 출력: 새 이름의 PDF."""
import sys, json, math, pymupdf
src, dst, hops = sys.argv[1], sys.argv[2], sys.argv[3]
R2 = float(sys.argv[4]) if len(sys.argv) > 4 else 880
J = json.load(open(hops)); pos, lab, dist = J['pos'], J['lab'], J['dist']
d = pymupdf.open(src); p = d[0]; k = p.rect.width / 1550; s = 0.3905 * k
T = lambda x, y: pymupdf.Point((674.724 + 0.3905 * x) * k, (544.708 + 0.3905 * y) * k)
G = (0.48, 0.79, 0.26)   # 연두
c0 = T(0, 0)
p.draw_circle(c0, 450 * s, color=G, width=1.4, stroke_opacity=0.6)
p.draw_circle(c0, R2 * s, color=G, width=3.0, stroke_opacity=0.45)
for key, h in dist.items():
    if h != 1 or key not in pos: continue
    x, y = pos[key]; L = lab[key]; c = T(x, y)
    if L['shape'] == 1: p.draw_circle(c, L['rad'] * s, color=G, width=1.6, stroke_opacity=0.9)
    else: p.draw_rect(pymupdf.Rect(T(x - L['hw'], y - L['hh']), T(x + L['hw'], y + L['hh'])), color=G, width=1.4, stroke_opacity=0.9, radius=0.15)
    r = math.hypot(x, y); q = T(x * R2 / r, y * R2 / r)
    p.draw_line(c, q, color=G, width=0.9, stroke_opacity=0.8, dashes='[2 1.5] 0')
    p.draw_circle(q, 2.2, color=G, fill=G, width=0, fill_opacity=0.9)
d.save(dst, garbage=3, deflate=True); print(dst)
