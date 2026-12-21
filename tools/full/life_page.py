#!/usr/bin/env python3
"""A LIFE — 아파트 지도의 붉은 생애 문장 열다섯을 원 위에. 지도와 같은 쪽 크기·글꼴(Courier)."""
import math, subprocess, sys, textwrap, html
W, H = 1103.53, 717.45
CX, CY, R = W/2, H/2, 70
RED, BLUE, INK, FAINT = '#C0304C', '#C0304C', '#151515', '#BBBBBB'
FS, TS = 5.26, 6.578   # 붉은 글 = 지도 붉은 글 크기, 제목 = 지도 원 안 글씨 크기
FAM = "'Nimbus Mono PS',Courier,monospace"
S = [
 ('i', 'Begin with the assets accumulated by previous generations.'),
 ('ii', 'Live at an address that offers educational opportunities.'),
 ('iii', 'Study towards a future income.'),
 ('iv', 'Make that income legible to a lender.'),
 ('v', "Pay a deposit that becomes someone else's home."),
 ('vi', 'Turn your years without a home, dependants and years of housing-subscription account membership into points.'),
 ('vii', 'Plan the family around the home.'),
 ('viii', "Buy a home with your parents' money, a tenant's deposit and your future wages."),
 ('ix', 'Once inside, adapt your everyday life to a standard plan.'),
 ('x', 'Learn to value a home as an investment, a brand, a status.'),
 ('xi', "Commit years of future labour to today's purchase."),
 ('xii', 'Live in a home valued for the one that will be rebuilt on it.'),
 ('xiii', 'Sell this home to buy the next, better-placed one.'),
 ('xiv', 'Convert your home into a monthly payment.'),
 ('xv', 'What you pass on may become the starting point of another life.'),
]
ARCH = {8, 11}
CITY = ['Public space enters the calculation of buildable area.',
        'An open passage in a plan can become a closed gate in use.',
        'Access to shared space can depend on tenure.']
LH = 5.53; CW = 0.6 * FS; WRAP = 24   # LH: 지도 붉은 글 줄 간격(실측 중앙값)
DRAWN = []
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt">',
     f'<rect width="{W}" height="{H}" fill="#fff"/>']
def t(x, y, s, col, anc='start', fs=FS):
    o.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anc}" style="font-family:{FAM};font-size:{fs}px;fill:{col}">{html.escape(s)}</text>')
# 갈림길: 큰 원 위(재건축 기다림, xii) 또는 안쪽 원 위(팔기, xiii)
SLOT = [float(k) for k in range(15)]; SLOT[11] = 11.5
def slot_ang(k): return math.radians(-90 + SLOT[k]*24)
A10, A13 = math.radians(-90+10*24), math.radians(-90+13*24)
PA = (CX + R*math.cos(A10), CY + R*math.sin(A10)); PD = (CX + R*math.cos(A13), CY + R*math.sin(A13))
SAG = 20.0                                   # 안쪽 갈래가 원 중심 쪽으로 들어오는 깊이
mx, my = (PA[0]+PD[0])/2, (PA[1]+PD[1])/2; chord = math.dist(PA, PD)
BR = (chord**2/4 + SAG**2) / (2*SAG)         # 안쪽 갈래를 품은 원의 반지름
ux, uy = (mx-CX), (my-CY); ul = math.hypot(ux, uy); ux, uy = ux/ul, uy/ul
BC = (mx + ux*(BR-SAG), my + uy*(BR-SAG))    # 중심은 바깥쪽
SELL = (mx - ux*SAG, my - uy*SAG)            # 안쪽 호의 가운데
def pos(k):
    if k == 12: return SELL
    a = slot_ang(k); return (CX + R*math.cos(a), CY + R*math.sin(a))
P = [pos(k) for k in range(15)]
def through(a, b, off):
    (x1,y1),(x2,y2) = P[a], P[b]; mx,my = (x1+x2)/2,(y1+y2)/2; dx,dy = x2-x1,y2-y1; L = math.hypot(dx,dy)
    px,py = -dy/L, dx/L
    if px*(mx-CX)+py*(my-CY) < 0: px,py = -px,-py
    cx,cy = mx+px*off, my+py*off; return cx, cy, math.dist((cx,cy),(x1,y1))
LOOPS = ((12, 8, 4, INK, False), (11, 14, 3, BLUE, False))   # 갈아타기: 팔기 → 들어가면 맞춰라 / 재건축: 기다림 → 물려줌
def head(ex, ey, ang, col, h=3.3):
    for sg in (1, -1):
        a2 = ang + math.pi - sg*0.5
        o.append(f'<path d="M{ex+h*math.cos(a2):.2f} {ey+h*math.sin(a2):.2f} L{ex:.2f} {ey:.2f}" fill="none" stroke="{col}" stroke-width="0.45" stroke-linecap="round"/>')
GAP = 2.2 / R   # 점 앞뒤로 비우는 각
def seg(a0, a1, rfun, col=RED):
    pts = [(CX + rfun(a0 + (a1-a0)*i/30)*math.cos(a0 + (a1-a0)*i/30), CY + rfun(a0 + (a1-a0)*i/30)*math.sin(a0 + (a1-a0)*i/30)) for i in range(31)]
    o.append('<path d="M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + f'" fill="none" stroke="{col}" stroke-width="0.45"/>'); DRAWN.extend(pts)
    (x1, y1), (ex, ey) = pts[-2], pts[-1]; head(ex, ey, math.atan2(ey-y1, ex-x1), col)
for j in range(15):                       # 큰 원: 자리 사이 화살표. 10→13 구간은 두 갈래
    if j in (10, 11, 12): continue
    seg(math.radians(-90 + j*24) + GAP, math.radians(-90 + (j+1)*24) - GAP, lambda a: R)
for a0, a1 in ((A10, slot_ang(11)), (slot_ang(11), A13)):     # 바깥 갈래 = 큰 원 그대로
    seg(a0 + GAP, a1 - GAP, lambda a: R)
o.append(f'<circle cx="{BC[0]:.2f}" cy="{BC[1]:.2f}" r="{BR:.2f}" fill="none" stroke="{INK}" stroke-opacity="0.22" stroke-width="0.226"/>')
def barc(p, q):                                             # 안쪽 갈래 = 그 원의 짧은 호
    ta = math.atan2(p[1]-BC[1], p[0]-BC[0]); tb = math.atan2(q[1]-BC[1], q[0]-BC[0])
    d = (tb - ta + math.pi) % (2*math.pi) - math.pi; g = 2.2/BR*math.copysign(1, d)
    pts = [(BC[0] + BR*math.cos(ta + g + (d-2*g)*i/30), BC[1] + BR*math.sin(ta + g + (d-2*g)*i/30)) for i in range(31)]
    o.append('<path d="M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + f'" fill="none" stroke="{RED}" stroke-width="0.45"/>'); DRAWN.extend(pts)
    (x1, y1), (ex, ey) = pts[-2], pts[-1]; head(ex, ey, math.atan2(ey-y1, ex-x1), RED)
barc(PA, SELL); barc(SELL, PD)
for a, b, off, col, dash in LOOPS:
    cx, cy, r = through(a, b, off)
    o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{INK}" stroke-opacity="0.22" stroke-width="0.226"/>')
    # 관계선 = 그 원의 일부(두 점 사이 짧은 호). 끝은 점에서 4pt 앞에서 멈춤
    ta = math.atan2(P[a][1]-cy, P[a][0]-cx); tb = math.atan2(P[b][1]-cy, P[b][0]-cx)
    d = (tb - ta + math.pi) % (2*math.pi) - math.pi
    d -= math.copysign(2.0 / r, d)
    pts = [(cx + r*math.cos(ta + d*i/60), cy + r*math.sin(ta + d*i/60)) for i in range(61)]
    da = ' stroke-dasharray="1.2 0.85"' if dash else ''
    o.append('<path d="M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + f'" fill="none" stroke="{col}" stroke-width="0.45"{da}/>'); DRAWN.extend(pts)
    (x1, y1), (ex, ey) = pts[-2], pts[-1]; ang = math.atan2(ey-y1, ex-x1); h = 3.3
    for sg in (1, -1):
        a2 = ang + math.pi - sg*0.5
        o.append(f'<path d="M{ex+h*math.cos(a2):.2f} {ey+h*math.sin(a2):.2f} L{ex:.2f} {ey:.2f}" fill="none" stroke="{col}" stroke-width="0.45" stroke-linecap="round"/>')
for k,(x,y) in enumerate(P):
    o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.1" fill="{BLUE if k in ARCH else RED}"/>')
placed = []
def bbox(lines, x, y0, anc):
    w = max(len(l) for l in lines) * CW
    x0 = x - w/2 if anc == 'middle' else (x if anc == 'start' else x - w)
    return (x0 - 1.5, y0 - FS*0.8 - 1.5, x0 + w + 1.5, y0 + (len(lines)-1)*LH + FS*0.25 + 1.5)
def hit(b1, b2): return not (b1[2] < b2[0] or b2[2] < b1[0] or b1[3] < b2[1] or b2[3] < b1[1])
for k in [0, 1, 14, 2, 13, 3, 12, 4, 11, 5, 10, 6, 9, 7, 8]:
    num, sen = S[k]
    a = slot_ang(k); c, s = math.cos(a), math.sin(a)
    lines = min((textwrap.wrap(sen, w) for w in range(20, 27)), key=lambda L: (len(L), len(L) > 1 and len(L[-1]) < 8, -len(L[-1]) if len(L) > 1 else 0))   # 서수 없음, 끝줄이 너무 짧지 않게
    anc = 'middle' if abs(c) < 0.1 else ('start' if c > 0 else 'end')
    if k in (7, 8): anc = 'start' if k == 7 else 'end'
    h = (len(lines)-1)*LH
    cands = [(e, 0) for e in range(0, 120, 2)]
    if k in (1, 14):   # ii · xv: 원에서 멀어지지 말고 옆으로 비켜 앉음
        cands = [(0, d) for d in range(0, 80, 2)] + cands
    if k == 12:
        cands = sorted([(None, (dx, dy)) for dx in range(-60, 40, 1) for dy in range(-30, 40, 1)], key=lambda c: math.hypot(*c[1]))
    for extra, side in cands:
        if extra is None:
            gx, gy = SELL[0] + 3 + side[0], SELL[1] + side[1]; anc = 'start'
            y0 = gy - h/2 + FS*0.35; bb = bbox(lines, gx, y0, anc)
            if not any(hit(bb, p) for p in placed) and not any(bb[0] < x < bb[2] and bb[1] < y < bb[3] for x, y in DRAWN): break
            continue
        rr = R + 5 + extra
        gx, gy = CX + rr*c + (side if c > 0 else -side), CY + rr*s
        if k in (7, 8): gx += 2 if k == 7 else -2
        y0 = gy - h - 2 if s < -0.85 else (gy + FS + 2 if s > 0.85 else gy - h/2 + FS*0.35)
        bb = bbox(lines, gx, y0, anc)
        if not any(hit(bb, p) for p in placed): break
    placed.append(bb)
    col = BLUE if k in ARCH else RED
    for i,l in enumerate(lines): t(gx, y0 + i*LH, l, col, anc)
t(CX, CY - R + 13, 'The next life begins.', RED, 'middle')
tw_, th_ = 6*0.6*TS, TS*0.75; best = None
for dx in range(-45, 46):
    for dy in range(-45, 46):
        x, y = CX + dx, CY + dy; bb = (x - tw_/2 - 2, y - th_ - 2, x + tw_/2 + 2, y + 2)
        if any(hit(bb, p) for p in placed): continue
        m = min(max(bb[0]-px, 0, px-bb[2]) + max(bb[1]-py, 0, py-bb[3]) for px, py in DRAWN)
        if m < 2: continue
        sc = math.hypot(dx, dy)
        if best is None or sc < best[0]: best = (sc, x, y)
t(best[1], best[2], 'A LIFE', INK, 'middle', TS)
o.append('</svg>')
open('A01_apartment_map_v32_en_life.svg','w',encoding='utf8').write(''.join(o))
subprocess.check_call(['rsvg-convert','-f','pdf','A01_apartment_map_v32_en_life.svg','-o','A01_apartment_map_v32_en_life.pdf'])
