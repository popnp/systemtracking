#!/usr/bin/env python3
"""A Life for the Apartment(예전 제목 A LIFE) — 아파트 지도의 붉은 생애 문장 열다섯을 원 위에. 지도와 같은 쪽 크기·글꼴(Courier)."""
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
# 자리: 큰 원 위 14곳을 같은 간격으로. 팔기(xiii)는 갈림 구간의 큰 원 호를 현에 대해 뒤집은 호 위
N = 14; STEP = 360 / N
SLOT = {k: float(k) for k in range(11)}; SLOT.update({11: 11.0, 13: 12.0, 14: 13.0, 12: 11.0})
def slot_ang(k): return math.radians(-90 + SLOT[k]*STEP)
A10, A13 = math.radians(-90 + 10*STEP), math.radians(-90 + 12*STEP)
PA = (CX + R*math.cos(A10), CY + R*math.sin(A10)); PD = (CX + R*math.cos(A13), CY + R*math.sin(A13))
mx, my = (PA[0]+PD[0])/2, (PA[1]+PD[1])/2
BC = (2*mx - CX, 2*my - CY); BR = R              # 뒤집힌 원: 반지름 같음 → 두 갈래 길이 같음
def pos(k):
    a = slot_ang(k)
    if k == 12: return (BC[0] + BR*math.cos(a + math.pi), BC[1] + BR*math.sin(a + math.pi)) if False else (2*mx - (CX + R*math.cos(a)), 2*my - (CY + R*math.sin(a)))
    return (CX + R*math.cos(a), CY + R*math.sin(a))
P = [pos(k) for k in range(15)]; SELL = P[12]
def through(a, b, off):
    (x1,y1),(x2,y2) = P[a], P[b]; mx,my = (x1+x2)/2,(y1+y2)/2; dx,dy = x2-x1,y2-y1; L = math.hypot(dx,dy)
    px,py = -dy/L, dx/L
    if px*(mx-CX)+py*(my-CY) < 0: px,py = -px,-py
    cx,cy = mx+px*off, my+py*off; return cx, cy, math.dist((cx,cy),(x1,y1))
LOOPS = ()   # 고리 둘은 뺌: 갈림길이 선택을, 문장(the next one)이 반복을 이미 말함
def head(ex, ey, ang, col, h=3.3):
    for sg in (1, -1):
        a2 = ang + math.pi - sg*0.5
        o.append(f'<path d="M{ex+h*math.cos(a2):.2f} {ey+h*math.sin(a2):.2f} L{ex:.2f} {ey:.2f}" fill="none" stroke="{col}" stroke-width="0.45" stroke-linecap="round"/>')
GAP = 2.2 / R   # 점 앞뒤로 비우는 각
def seg(a0, a1, rfun, col=RED):
    pts = [(CX + rfun(a0 + (a1-a0)*i/30)*math.cos(a0 + (a1-a0)*i/30), CY + rfun(a0 + (a1-a0)*i/30)*math.sin(a0 + (a1-a0)*i/30)) for i in range(31)]
    o.append('<path d="M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + f'" fill="none" stroke="{col}" stroke-width="0.45"/>'); DRAWN.extend(pts)
    (x1, y1), (ex, ey) = pts[-2], pts[-1]; head(ex, ey, math.atan2(ey-y1, ex-x1), col)
GAP = 2.2 / R
for j in range(N):                       # 큰 원: 14칸 모두 같은 길이의 화살표 (10→11→12 가 바깥 갈래)
    seg(math.radians(-90 + j*STEP) + GAP, math.radians(-90 + (j+1)*STEP) - GAP, lambda a: R)
o.append(f'<circle cx="{BC[0]:.2f}" cy="{BC[1]:.2f}" r="{BR:.2f}" fill="none" stroke="{INK}" stroke-opacity="0.22" stroke-width="0.15"/>')
def barc(p, q):                                             # 안쪽 갈래 = 그 원의 짧은 호
    ta = math.atan2(p[1]-BC[1], p[0]-BC[0]); tb = math.atan2(q[1]-BC[1], q[0]-BC[0])
    d = (tb - ta + math.pi) % (2*math.pi) - math.pi; g = 2.2/BR*math.copysign(1, d)
    pts = [(BC[0] + BR*math.cos(ta + g + (d-2*g)*i/30), BC[1] + BR*math.sin(ta + g + (d-2*g)*i/30)) for i in range(31)]
    o.append('<path d="M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + f'" fill="none" stroke="{RED}" stroke-width="0.45"/>'); DRAWN.extend(pts)
    (x1, y1), (ex, ey) = pts[-2], pts[-1]; head(ex, ey, math.atan2(ey-y1, ex-x1), RED)
barc(PA, SELL); barc(SELL, PD)
for a, b, off, col, dash in LOOPS:
    cx, cy, r = through(a, b, off)
    o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{INK}" stroke-opacity="0.22" stroke-width="0.15"/>')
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
    if k == 0:   # 시작선: 점 대신 원을 가로지르는 굵은 빨간 선
        a = slot_ang(0); h = 4.0
        o.append(f'<path d="M{CX+(R-h)*math.cos(a):.2f} {CY+(R-h)*math.sin(a):.2f} L{CX+(R+h)*math.cos(a):.2f} {CY+(R+h)*math.sin(a):.2f}" stroke="{RED}" stroke-width="1.2" fill="none"/>')
        continue
    o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.1" fill="{BLUE if k in ARCH else RED}"/>')
placed = []
def bbox(lines, x, y0, anc):
    w = max(len(l) for l in lines) * CW
    x0 = x - w/2 if anc == 'middle' else (x if anc == 'start' else x - w)
    return (x0 - 1.5, y0 - FS*0.8 - 1.5, x0 + w + 1.5, y0 + (len(lines)-1)*LH + FS*0.25 + 1.5)
GAPT = 4.0   # 점에서 글 상자까지 거리
def clear(bb, dot=3.0, line=1.5):   # 글 상자가 점에서 3pt, 선에서 1.5pt 떨어지게
    if any(bb[0]-dot < x < bb[2]+dot and bb[1]-dot < y < bb[3]+dot for x, y in P): return False
    return not any(bb[0]-line < x < bb[2]+line and bb[1]-line < y < bb[3]+line for x, y in DRAWN)
def hit(b1, b2, m=3.0): return not (b1[2]+m < b2[0] or b2[2]+m < b1[0] or b1[3]+m < b2[1] or b2[3]+m < b1[1])
for k in [0, 1, 14, 2, 13, 3, 12, 4, 11, 5, 10, 6, 9, 7, 8]:
    num, sen = S[k]
    a = slot_ang(k); c, s = math.cos(a), math.sin(a)
    lines = min((textwrap.wrap(sen, w) for w in range(20, 27)), key=lambda L: (len(L), len(L) > 1 and len(L[-1]) < 8, -len(L[-1]) if len(L) > 1 else 0))   # 서수 없음, 끝줄이 너무 짧지 않게
    anc = 'middle' if abs(c) < 0.1 else ('start' if c > 0 else 'end')
    if k == 7: anc = 'middle'
    h = (len(lines)-1)*LH
    cands = sorted([(e/2, tt) for e in range(-20, 240) for tt in range(-16, 17, 2)], key=lambda c: abs(c[0]) + 0.7*abs(c[1]))
    if k in (1, 14):   # ii · xv: 원에서 멀어지지 말고 옆으로 비켜 앉음
        pass
    if k == 12:
        cands = sorted([(None, (dx, dy)) for dx in range(-60, 40, 1) for dy in range(-30, 40, 1)], key=lambda c: math.hypot(*c[1]))
    for extra, side in cands:
        if extra is None:
            gx, gy = SELL[0] + 3 + side[0], SELL[1] + side[1]; anc = 'start'
            y0 = gy - h/2 + FS*0.35; bb = bbox(lines, gx, y0, anc)
            if not any(hit(bb, p) for p in placed) and clear(bb): break
            continue
        rr = R + 5 + extra
        if k in (1, 14) and False: pass
        gx, gy = CX + rr*c - s*side, CY + rr*s + c*side
        pass
        y0 = gy - h - 2 if s < -0.85 else (gy + FS + 2 if s > 0.85 else gy - h/2 + FS*0.35)
        bb = bbox(lines, gx, y0, anc)
        dx_ = max(bb[0]-P[k][0], 0, P[k][0]-bb[2]); dy_ = max(bb[1]-P[k][1], 0, P[k][1]-bb[3])
        if math.hypot(dx_, dy_) >= GAPT and not any(hit(bb, p) for p in placed) and clear(bb): break
    placed.append(bb)
    col = BLUE if k in ARCH else RED
    for i,l in enumerate(lines): t(gx, y0 + i*LH, l, col, anc)
# START: 시작 틱 바로 안쪽, 틱과 같은 축 위에 90도 돌려 세움(위에서 아래로 읽음)
sy0 = CY - R + 4.0 + 2.2; sx0 = CX - 0.3*FS
o.append(f'<text x="{sx0:.2f}" y="{sy0:.2f}" transform="rotate(90 {sx0:.2f} {sy0:.2f})" style="font-family:{FAM};font-size:{FS}px;fill:{RED}">START</text>')
placed.append((CX - 2, sy0, CX + 2, sy0 + 5*0.6*FS))
TITLE = 'A Life for the Apartment'
tw_, th_ = len(TITLE)*0.6*TS, TS*0.75; best = None
for dx in range(-45, 46):
    for dy in range(-45, 46):
        x, y = CX + dx, CY + dy; bb = (x - tw_/2 - 2, y - th_ - 2, x + tw_/2 + 2, y + 2)
        if any(hit(bb, p) for p in placed): continue
        m = min(max(bb[0]-px, 0, px-bb[2]) + max(bb[1]-py, 0, py-bb[3]) for px, py in DRAWN)
        if m < 2: continue
        sc = math.hypot(dx, dy)
        if best is None or sc < best[0]: best = (sc, x, y)
t(best[1], best[2], TITLE, INK, 'middle', TS)
o.append('</svg>')
open('A01_apartment_map_v32_en_life.svg','w',encoding='utf8').write(''.join(o))
subprocess.check_call(['rsvg-convert','-f','pdf','A01_apartment_map_v32_en_life.svg','-o','A01_apartment_map_v32_en_life.pdf'])
