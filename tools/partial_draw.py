#!/usr/bin/env python3
"""부분 시안 그리기 — partial.py가 찾은 배치를 SVG로."""
import json, math, html
import numpy as np
from partial import *

par = json.load(open(OUT + '/partial_par.json'))
c, notes, G, allb = cost(par, True)
print('배치 비용', round(c, 1), notes)
R = np.array([b[:4] for b in allb])
BOX = {(b[4], b[5]): b for b in allb}
svg = []; smalls = []            # 작은 글자 상자
def esc(t): return html.escape(str(t))
def tangent(a, dr):
    t = math.radians(a); return (math.cos(t) * dr, math.sin(t) * dr)
def arrow(tip, d, s=17, ang=29):
    """열린 화살촉 — 선 두 개"""
    pts = []
    for sg in (1, -1):
        t = math.radians(ang * sg); bx = -(d[0] * math.cos(t) - d[1] * math.sin(t)); by = -(d[0] * math.sin(t) + d[1] * math.cos(t))
        pts.append((tip[0] + bx * s, tip[1] + by * s))
    return (f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f}L{tip[0]:.1f} {tip[1]:.1f}L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" stroke="{INK}" '
            f'stroke-width="{LW}" stroke-linecap="round" stroke-linejoin="round"/>')
def inbox(p, b, pad=0): return b[0] - pad < p[0] < b[2] + pad and b[1] - pad < p[1] < b[3] + pad
ALLPTS = []                      # 모든 선 위의 점 (작은 글자가 피해야 함)

def run(Cc, r, a_from, a_to, dr, src, dst, lid):
    """출발 글자와 도착 글자(또는 허브 원) 바깥의 구간만 남긴다 → (시작각, 끝각)"""
    sw = ((a_to - a_from) * dr) % 360 or 360
    ts = np.arange(0, sw + 1e-6, 0.15); ok = []
    for t in ts:
        p = P(a_from + dr * t, r, Cc); good = True
        for nm in (src, dst):
            if nm in HUB:
                if math.dist(p, HUB[nm]) < HR + 5: good = False
            elif inbox(p, BOX[(lid, nm)], 3): good = False
        ok.append(good)
    ok = np.array(ok); idx = np.where(ok)[0]
    return a_from + dr * ts[idx[0]], a_from + dr * ts[idx[-1]]
def arc_d(Cc, r, a1, a2, dr):
    p1, p2 = P(a1, r, Cc), P(a2, r, Cc); sw = ((a2 - a1) * dr) % 360
    return f'M{p1[0]:.1f} {p1[1]:.1f}A{r:.1f} {r:.1f} 0 {1 if sw > 180 else 0} {1 if dr > 0 else 0} {p2[0]:.1f} {p2[1]:.1f}', sw

LINKS = []
for lid in ORDER:
    g = G[lid]; seq = LOOPS[lid]['seq']; n = len(seq)
    for i in range(n):
        nm, num, vd, fig = seq[i]; nxt = seq[(i + 1) % n][0]
        a1, a2 = run(g['C'], g['r'], g['a'][i], g['a'][(i + 1) % n], g['dir'], nm, nxt, lid)
        if vd == '자료 없음':
            a2 = a1 + g['dir'] * 13; d, sw = arc_d(g['C'], g['r'], a1, a2, g['dir'])
            svg.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
        else:
            d, sw = arc_d(g['C'], g['r'], a1, a2, g['dir'])
            dash = '' if vd == '지지' else ' stroke-dasharray="4.3 3"'
            svg.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{LW}"{dash}/>')
            svg.append(arrow(P(a2, g['r'], g['C']), tangent(a2, g['dir'])))
        sw = ((a2 - a1) * g['dir']) % 360
        for t in np.arange(0, sw, 0.5): ALLPTS.append(P(a1 + g['dir'] * t, g['r'], g['C']))
        LINKS.append((lid, num, fig, vd, a1, sw))
# 꼬리
for lid in ORDER:
    for i, (nm, tgt, num, vd) in enumerate(LOOPS[lid].get('tails', [])):
        q, p = tail_pos(G, lid, tgt, i, par); bq, bp = BOX[(lid, nm)], BOX[(lid, tgt)]
        pts = [(q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t) for t in np.linspace(0, 1, 400)]
        pts = [x for x in pts if not inbox(x, bq, 4) and not inbox(x, bp, 4)]
        a, b = pts[0], pts[-1]; d = ((b[0] - a[0]), (b[1] - a[1])); L = math.hypot(*d); d = (d[0] / L, d[1] / L)
        svg.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="4.3 3"/>')
        svg.append(arrow(b, d)); ALLPTS += pts
        if num: LINKS.append((lid, num, '', vd, None, (a, b)))
# 아파트를 둘러싼 고리
gdeg = math.degrees(2 * math.asin((HR + 5) / (2 * RR)))
for a1, a2 in ((315 + gdeg, 405 - gdeg), (45 + gdeg, 315 - gdeg)):
    p1, p2 = P(a1, RR, APT), P(a2, RR, APT); sw = (a2 - a1) % 360
    svg.append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f}A{RR} {RR} 0 {1 if sw > 180 else 0} 1 {p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
    for t in np.arange(0, sw, 0.5): ALLPTS.append(P(a1 + t, RR, APT))
ALLPTS = np.array(ALLPTS)
# 원 안의 글자
for nm, pc, r in [('소유', HUB['소유'], HR), ('구매', HUB['구매'], HR), ('아파트', APT, RAPT)]:
    svg.append(f'<circle cx="{pc[0]:.1f}" cy="{pc[1]:.1f}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="{LW}"/>')
    svg.append(f'<text class="a" x="{pc[0]:.1f}" y="{pc[1] + A * 0.36:.1f}" text-anchor="middle">{nm}</text>')
# 글자만
for b in allb:
    p, ls = b[6], b[7]; h = len(ls) * A * 1.2
    for k, l in enumerate(ls):
        svg.append(f'<text class="a" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (k + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')

# 작은 글자: 번호 + 수치 하나
FIX = [(HUB['소유'], HR + 8), (HUB['구매'], HR + 8), (APT, RAPT + 8)]
def free(r):
    if r[0] < 20 or r[1] < 100 or r[2] > W - 20 or r[3] > H - 20: return 1e6
    s = 0
    for b in allb:
        if min(r[2], b[2]) > max(r[0], b[0]) and min(r[3], b[3]) > max(r[1], b[1]): s += 50
    for b in smalls:
        if min(r[2], b[2]) > max(r[0], b[0]) - 6 and min(r[3], b[3]) > max(r[1], b[1]) - 4: s += 50
    for pc, rr in FIX:
        dx = max(r[0] - pc[0], 0, pc[0] - r[2]); dy = max(r[1] - pc[1], 0, pc[1] - r[3])
        if math.hypot(dx, dy) < rr: s += 50
    m = (ALLPTS[:, 0] > r[0] - 5) & (ALLPTS[:, 0] < r[2] + 5) & (ALLPTS[:, 1] > r[1] - 4) & (ALLPTS[:, 1] < r[3] + 4)
    return s + int(m.sum())
for lid, num, fig, vd, a1, sw in LINKS:
    txt = num + ('   ' + fig if fig else ''); w = twB(txt); h = B * 1.25; best = None
    g = G[lid]
    if a1 is None:
        a, b = sw; cands = []
        d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); nx, ny = -d[1] / L, d[0] / L
        for t in (0.5, 0.4, 0.6):
            for sg in (1, -1):
                m = (a[0] + d[0] * t, a[1] + d[1] * t); off = 14 + abs(nx) * w / 2 + abs(ny) * h / 2
                cands.append((m[0] + sg * nx * off, m[1] + sg * ny * off))
    else:
        cands = []
        span = sw if vd != '자료 없음' else 13
        for t in (0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74):
            for sg in (1, -1):
                aa = a1 + g['dir'] * span * t; m = P(aa, g['r'], g['C']); n = ((m[0] - g['C'][0]) / g['r'], (m[1] - g['C'][1]) / g['r'])
                off = 13 + abs(n[0]) * w / 2 + abs(n[1]) * h / 2
                cands.append((m[0] + sg * n[0] * off, m[1] + sg * n[1] * off))
    for k, cpt in enumerate(cands):
        r = (cpt[0] - w / 2, cpt[1] - h / 2, cpt[0] + w / 2, cpt[1] + h / 2); f = free(r) + k * 0.01
        if best is None or f < best[0]: best = (f, cpt, r)
    if best[0] >= 1: print('  작은 글자 겹침', num, round(best[0], 1))
    smalls.append(best[2])
    svg.append(f'<text class="b" x="{best[1][0]:.1f}" y="{best[1][1] + B * 0.36:.1f}" text-anchor="middle">{esc(txt)}</text>')
# 고리 이름 (작은 글자) — 원 가운데 근처의 빈자리
for lid in ORDER:
    g = G[lid]; txt = LOOPS[lid]['name']; w = twB(txt); h = B * 1.25; best = None
    for dx, dy in sorted(((x, y) for x in range(-200, 201, 20) for y in range(-200, 201, 20)), key=lambda t: t[0] ** 2 + t[1] ** 2):
        cpt = (g['C'][0] + dx, g['C'][1] + dy); r = (cpt[0] - w / 2 - 8, cpt[1] - h / 2 - 6, cpt[0] + w / 2 + 8, cpt[1] + h / 2 + 6); f = free(r)
        if best is None or f < best[0]: best = (f, cpt, r)
        if f == 0: break
    smalls.append(best[2])
    svg.append(f'<text class="b" x="{best[1][0]:.1f}" y="{best[1][1] + B * 0.36:.1f}" text-anchor="middle">{esc(txt)}</text>')

# 범례 · 표제 (작은 글자)
lx, ly = W - 560, H - 250
leg = [('line', '실선 — 지지'), ('dash', '파선 — 부분'), ('stop', '끊긴 선 — 자료 없음'), ('txt', '글자만 — 한 고리의 단계'),
       ('circ', '원 안의 글자 — 여러 고리가 지나는 항'), ('num', '번호 — 장부(근거)의 번호. 옆의 수치는 그 근거 중 하나')]
for i, (k, t) in enumerate(leg):
    y = ly + i * 34
    if k == 'line': svg.append(f'<path d="M{lx} {y}H{lx + 84}" stroke="{INK}" stroke-width="{LW}"/>' + arrow((lx + 92, y), (1, 0)))
    if k == 'dash': svg.append(f'<path d="M{lx} {y}H{lx + 84}" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="4.3 3"/>' + arrow((lx + 92, y), (1, 0)))
    if k == 'stop': svg.append(f'<path d="M{lx} {y}H{lx + 46}" stroke="{INK}" stroke-width="{LW}"/>')
    if k == 'txt': svg.append(f'<text class="b" x="{lx + 46}" y="{y + 5}" text-anchor="middle">가나다</text>')
    if k == 'circ': svg.append(f'<circle cx="{lx + 46}" cy="{y}" r="13" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
    if k == 'num': svg.append(f'<text class="b" x="{lx + 46}" y="{y + 5}" text-anchor="middle">05–1</text>')
    svg.append(f'<text class="b" x="{lx + 120}" y="{y + 5}">{esc(t)}</text>')
svg.append(f'<text class="b" x="200" y="452">A-01 부분 시안 — 구매에 매달린 고리 (02 · 10 · 09 · 05)와 닿지 않는 01</text>')

css = f".a{{font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:500;font-size:{A}px;fill:{INK}}}.b{{font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:400;font-size:{B}px;fill:{INK}}}"
VX, VY, VW, VH = 150, 400, W - 150, H - 400
out = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VX} {VY} {VW} {VH}" width="{VW}" height="{VH}"><style>{css}</style><rect x="{VX}" y="{VY}" width="{VW}" height="{VH}" fill="#fff"/>' + ''.join(svg) + '</svg>'
open(OUT + '/A01_partial_purchase_v3b.svg', 'w', encoding='utf8').write(out)
print('ok', len(out) // 1024, 'KB')
