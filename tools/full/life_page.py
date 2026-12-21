#!/usr/bin/env python3
"""A LIFE — 아파트 지도의 붉은 생애 문장 열다섯을 원 위에. 지도와 같은 쪽 크기·글꼴(Courier)."""
import math, subprocess, sys, textwrap, html
W, H = 1103.53, 717.45
CX, CY, R = W/2, H/2 + 6, 205
RED, BLUE, INK, FAINT = '#C0304C', '#0050FF', '#151515', '#BBBBBB'
FS, TS = 6.578, 12.42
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
 ('xii', 'Live in a home valued for what might replace it.'),
 ('xiii', 'Sell this home to buy the next, better-placed one.'),
 ('xiv', 'Convert your home into a monthly payment.'),
 ('xv', 'What you pass on may become the starting point of another life.'),
]
ARCH = {8, 11}
CITY = ['Public space enters the calculation of buildable area.',
        'An open passage in a plan can become a closed gate in use.',
        'Access to shared space can depend on tenure.']
LH = FS * 1.25; CW = 0.6 * FS; WRAP = 30
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}pt" height="{H}pt">',
     f'<rect width="{W}" height="{H}" fill="#fff"/>']
def t(x, y, s, col, anc='start', fs=FS):
    o.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anc}" style="font-family:{FAM};font-size:{fs}px;fill:{col}">{html.escape(s)}</text>')
P = [(CX + R*math.cos(math.radians(-90+k*24)), CY + R*math.sin(math.radians(-90+k*24))) for k in range(15)]
def through(a, b, off):
    (x1,y1),(x2,y2) = P[a], P[b]; mx,my = (x1+x2)/2,(y1+y2)/2; dx,dy = x2-x1,y2-y1; L = math.hypot(dx,dy)
    px,py = -dy/L, dx/L
    if px*(mx-CX)+py*(my-CY) < 0: px,py = -px,-py
    cx,cy = mx+px*off, my+py*off; return cx, cy, math.dist((cx,cy),(x1,y1))
LOOPS = ((12, 7, 12, INK, False), (11, 8, 6, BLUE, False), (4, 7, 6, INK, True))   # 갈아타기 · 재건축 · 보증금
o.append(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="{RED}" stroke-width="0.45"/>')
for a, b, off, col, dash in LOOPS:
    cx, cy, r = through(a, b, off)
    o.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="none" stroke="{FAINT}" stroke-width="0.45"/>')
    # 관계선 = 그 원의 일부(두 점 사이 짧은 호). 끝은 점에서 4pt 앞에서 멈춤
    ta = math.atan2(P[a][1]-cy, P[a][0]-cx); tb = math.atan2(P[b][1]-cy, P[b][0]-cx)
    d = (tb - ta + math.pi) % (2*math.pi) - math.pi
    d -= math.copysign(4.0 / r, d)
    pts = [(cx + r*math.cos(ta + d*i/60), cy + r*math.sin(ta + d*i/60)) for i in range(61)]
    da = ' stroke-dasharray="1.2 0.85"' if dash else ''
    o.append('<path d="M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + f'" fill="none" stroke="{col}" stroke-width="0.45"{da}/>')
    (x1, y1), (ex, ey) = pts[-2], pts[-1]; ang = math.atan2(ey-y1, ex-x1); h = 3.3
    for sg in (1, -1):
        a2 = ang + math.pi - sg*0.5
        o.append(f'<path d="M{ex+h*math.cos(a2):.2f} {ey+h*math.sin(a2):.2f} L{ex:.2f} {ey:.2f}" fill="none" stroke="{col}" stroke-width="0.45" stroke-linecap="round"/>')
for k,(x,y) in enumerate(P):
    o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.8" fill="{BLUE if k in ARCH else RED}"/>')
for k,(num,sen) in enumerate(S):
    a = math.radians(-90+k*24); c, s = math.cos(a), math.sin(a)
    lines = textwrap.wrap(f'{num} {sen}', WRAP)
    gx, gy = CX + (R+12)*c, CY + (R+12)*s
    anc = 'middle' if abs(c) < 0.1 else ('start' if c > 0 else 'end')
    if k in (7, 8): anc = 'start' if k == 7 else 'end'; gx += 6 if k == 7 else -6
    h = (len(lines)-1)*LH
    y0 = gy - h - 2 if s < -0.85 else (gy + FS + 2 if s > 0.85 else gy - h/2 + FS*0.35)
    col = BLUE if k in ARCH else RED
    for i,l in enumerate(lines): t(gx, y0 + i*LH, l, col, anc)
t(CX, CY - R + 22, 'The next life begins.', RED, 'middle')
t(CX, CY - 58, 'A LIFE', INK, 'middle', TS)
t(CX, CY - 58 + TS*0.9, 'FIFTEEN SENTENCES FROM THE APARTMENT MAP', INK, 'middle', 4.78)
cy = H - 70
for i,l in enumerate(CITY): t(W - 56, cy + i*LH*1.4, l, BLUE, 'end')
o.append('</svg>')
open('A01_life_v2_en.svg','w',encoding='utf8').write(''.join(o))
subprocess.check_call(['rsvg-convert','-f','pdf','A01_life_v2_en.svg','-o','A01_life_v2_en.pdf'])
