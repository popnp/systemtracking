#!/usr/bin/env python3
"""A-01 전체 지도 — 두 쪽(가로 420 × 297 비례). 1쪽 그림 + 고리 이름 + 범례, 2쪽 주석."""
import json, math, sys, os
import numpy as np
import model as M
from model import A, B, LW, INK, tw
from draw import Drawing, CSS, DASH, arrow, esc
import notes_en as N

NAME = 'A01_apartment_map_v5_en'
OUT = M.HERE + '/out'; os.makedirs(OUT, exist_ok=True)
PW, PH, MG = 3060, 2164, 90
NB = 15.5                      # 쪽 글자(범례 · 주석)
def twn(t): return tw(t, NB)
def wrap(t, wmax):
    out = []; cur = ''
    for wd in t.split(' '):
        nx = (cur + ' ' + wd).strip()
        if twn(nx) <= wmax or not cur: cur = nx
        else: out.append(cur); cur = wd
    if cur: out.append(cur)
    return out
def enclosing(d):
    """그림 내용 전체를 감싸는 원 (중심, 반지름)"""
    pts = [tuple(p) for p in d.pts]
    for k in d.ids:
        q = d.pos[k]; l = d.lab[k]
        if l['shape'] == 1: pts += [(q[0] + l['rad'] * math.cos(t), q[1] + l['rad'] * math.sin(t)) for t in np.linspace(0, 6.28, 16)]
        else: pts += [(q[0] + sx * l['hw'], q[1] + sy * l['hh']) for sx in (-1, 1) for sy in (-1, 1)]
    for r in d.smalls: pts += [(r[0], r[1]), (r[2], r[3])]
    P = np.array(pts); c = P.mean(0)
    for it in range(400):                       # 가장 먼 점 쪽으로 조금씩
        dd = np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]); i = dd.argmax(); c = c + (P[i] - c) * (1.0 / (it + 2))
    return c, float(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]).max())

def build(tag, k):
    best = json.load(open(f'{M.HERE}/best_{tag}.json'))[k]
    d = Drawing(best['variant'], best['x'], N.URL).build()
    data = json.load(open('/home/claude/systemtracking/data.json', encoding='utf8'))
    closes = {l['id'][1:]: ('OPEN' if l['closes'].startswith('열림') else 'PARTLY CLOSED') for l in data['loops']}
    (ecx, ecy), ER = enclosing(d); ER += 14
    SQ = PH - 2 * MG; SC = SQ / (2 * ER); X0 = PW - MG - SQ
    css = CSS + f".n{{font-family:'Space Mono',monospace;font-weight:400;font-size:{NB}px;fill:{INK}}}"
    head = lambda: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="420mm" height="297mm"><style>{css}</style><rect width="{PW}" height="{PH}" fill="#fff"/>'
    # ── 1쪽
    p1 = [head(), f'<g transform="translate({X0 + SQ / 2 - ecx * SC:.2f} {MG + SQ / 2 - ecy * SC:.2f}) scale({SC:.5f})">' + ''.join(d.svg) + '</g>']
    LH = NB * 1.55; x = MG; y = MG + NB
    def line(t, dy=LH, xx=None):
        nonlocal y
        p1.append(f'<text class="n" x="{x if xx is None else xx}" y="{y:.1f}">{esc(t)}</text>'); y += dy
    line('A-01'); y += LH * 0.5
    for l in wrap('THE APARTMENT, FIVE POINTS OF CONTACT AND TEN LOOPS. THE DRAWING CARRIES NUMBERS ONLY; EACH NUMBER HAS A NOTE ON THE NEXT PAGE.', X0 - MG - 120): line(l)
    y += LH * 1.6; line('LOOPS'); y += LH * 0.3
    for g, nm, _ in N.NOTES:
        if g == 'J': continue
        p1.append(f'<text class="n" x="{x}" y="{y:.1f}">{g}</text>'); p1.append(f'<text class="n" x="{x + 62}" y="{y:.1f}">{esc(nm)}</text>')
        p1.append(f'<text class="n" x="{x + 520}" y="{y:.1f}">{closes[g]}</text>'); y += LH
    p1.append(f'<text class="n" x="{x}" y="{y:.1f}">J</text>'); p1.append(f'<text class="n" x="{x + 62}" y="{y:.1f}">LEASE · JEONSE</text>')
    p1.append(f'<text class="n" x="{x + 520}" y="{y:.1f}">NOT A LOOP</text>'); y += LH
    y += LH * 1.6; line('LEGEND'); y += LH * 0.5
    leg = [('line', 'SOLID — SUPPORTED BY THE RECORDS'), ('dash', 'DASHED — PARTLY SUPPORTED'), ('stop', 'LINE THAT STOPS — NO DATA'),
           ('circ', 'CIRCLED — A POINT OF CONTACT, OR A TERM SHARED BY LOOPS'), ('txt', 'TEXT ALONE — A STEP OF ONE LOOP'),
           ('num', 'NUMBER — LOOP AND LINE; THE NOTE WITH THAT NUMBER'), ('ast', '* — TWO RECORDS SIDE BY SIDE, NO VERDICT'),
           ('ring', 'RING — THE FIVE WAYS THE APARTMENT IS HELD; NOT A RELATION')]
    s = SC
    for kk, t in leg:
        yy = y - NB * 0.33
        if kk == 'line': p1.append(f'<g transform="translate({x} {yy:.1f}) scale({s:.4f})"><path d="M0 0H92" stroke="{INK}" stroke-width="{LW}"/>{arrow((92, 0), (1, 0))}</g>')
        if kk == 'dash': p1.append(f'<g transform="translate({x} {yy:.1f}) scale({s:.4f})"><path d="M0 0H92" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="{DASH}"/>{arrow((92, 0), (1, 0))}</g>')
        if kk == 'stop': p1.append(f'<g transform="translate({x} {yy:.1f}) scale({s:.4f})"><path d="M0 0H50" stroke="{INK}" stroke-width="{LW}"/></g>')
        if kk == 'ring': p1.append(f'<text class="n" x="{x}" y="{y:.1f}">RING</text>')
        if kk == 'circ': p1.append(f'<g transform="translate({x} {yy:.1f}) scale({s:.4f})"><circle cx="46" cy="0" r="15" fill="none" stroke="{INK}" stroke-width="{LW}"/></g>')
        if kk == 'txt': p1.append(f'<text class="n" x="{x}" y="{y:.1f}">ABC</text>')
        if kk == 'num': p1.append(f'<text class="n" x="{x}" y="{y:.1f}">05–1</text>')
        if kk == 'ast': p1.append(f'<text class="n" x="{x}" y="{y:.1f}">*</text>')
        for i, l in enumerate(wrap(t[t.index('—') + 2:], X0 - MG - 240)):
            p1.append(f'<text class="n" x="{x + 110}" y="{y:.1f}">{esc(l)}</text>'); y += LH
        y += LH * 0.25
    p1.append('</svg>')
    # ── 2쪽: 주석 네 단
    NCOL = 4; GAP = 56; CW = (PW - 2 * MG - GAP * (NCOL - 1)) / NCOL; GUT = 76; TOP = MG + NB + LH * 2.2; BOT = PH - MG
    p2 = [head(), f'<text class="n" x="{MG}" y="{MG + NB}">A-01 NOTES — ONE RECORD FOR EACH LINE OF THE DRAWING.  +N: FURTHER RECORDS HELD FOR THE SAME LINE.</text>']
    blocks = []                                   # (높이, [(dx, dy, 글)], 링크)
    for g, nm, ns in N.NOTES:
        first = True
        for num, txt, src, u in ns:
            rows = []; yy = 0
            if first: rows.append((0, yy, f'{g} {nm}' if g != 'J' else nm)); yy += LH * 1.35
            rows.append((0, yy, num))
            for l in wrap(txt, CW - GUT) + wrap(src, CW - GUT): rows.append((GUT, yy, l)); yy += LH
            blocks.append((yy + LH * 0.55 + (0), rows, u, first)); first = False
    total = sum(b[0] for b in blocks) + LH * 0.9 * 10; BOT = min(BOT, TOP + total / NCOL * 1.07)
    col = 0; y = TOP; nlines = 0
    for h, rows, u, first in blocks:
        extra = LH * 0.9 if (first and y > TOP) else 0
        if y + extra + h - LH * 0.55 > BOT: col += 1; y = TOP; extra = 0
        y += extra; x0 = MG + col * (CW + GAP)
        body = ''.join(f'<text class="n" x="{x0 + dx:.1f}" y="{y + dy:.1f}">{esc(t)}</text>' for dx, dy, t in rows); nlines += len(rows)
        p2.append(f'<a href="{esc(u)}" target="_blank">{body}</a>' if u else body); y += h
    p2.append('</svg>')
    assert col < NCOL, '주석이 네 단을 넘침'
    open(f'{OUT}/{NAME}_p1.svg', 'w', encoding='utf8').write(''.join(p1)); open(f'{OUT}/{NAME}_p2.svg', 'w', encoding='utf8').write(''.join(p2))
    # 그림만 (정사각)
    R = ER
    sq = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{ecx - R:.1f} {ecy - R:.1f} {2 * R:.1f} {2 * R:.1f}" width="273mm" height="273mm"><style>{CSS}</style>'
          f'<rect x="{ecx - R:.1f}" y="{ecy - R:.1f}" width="{2 * R:.1f}" height="{2 * R:.1f}" fill="#fff"/>' + ''.join(d.svg) + '</svg>')
    open(f'{OUT}/{NAME}_drawing.svg', 'w', encoding='utf8').write(sq)
    mm = 420 / PW
    print(f'그림 반지름 {ER:.0f} · 축척 {SC:.3f} · 이름 {A * SC * mm:.2f}mm · 번호 {B * SC * mm:.2f}mm · 주석 {NB * mm:.2f}mm · 주석 단 {col + 1}/{NCOL} · 줄 {nlines} · 번호 겹침 {d.bad_numbers}')
    return d

if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else 'a', int(sys.argv[2]) if len(sys.argv) > 2 else 0)
