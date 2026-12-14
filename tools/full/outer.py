#!/usr/bin/env python3
"""V20 — 도시 스케일의 바깥 고리. 19판의 그림(안쪽)을 그대로 두고, 그 바깥에 타원 하나를 두르고
도시 스케일의 관계 여섯(11–16)을 그 위에 놓는다. 각 관계에서 가는 선이 그 관계를 이루는 안쪽 항으로 간다.
가는 선은 인과가 아니라 '이 도시 관계가 어떤 기록으로 이루어지는가'를 가리킨다.
1쪽: 그림 + 바깥 고리 + 범례(왼쪽 아래) + 붉은 두 줄(오른쪽 아래). 2쪽: 주석 (11–16 더함)."""
import os, sys, json, math
os.environ.setdefault('NAME', 'A01_apartment_map_v20_en')
import numpy as np
import model as M
from model import A, B, LW, INK, tw
from draw import CSS, DASH, arrow, esc
import notes_en as N
import onepage11 as O
import onepage13 as O13
import twopage as T
from life import RED

NAME = os.environ['NAME']; OUT = O.OUT; PW, PH = 2000, 1000
RED17 = O.RED17
CX, CY, RX, RY = 1000, 478, 905, 452

OUTER = [
 ('11', 'TERRITORIAL ENCLOSURE', ['ASSEMBLY', 'PASSAGE', 'GATES', 'LOWRISE']),
 ('12', 'INFRASTRUCTURE', ['CONTRIB', 'NEWTOWN', 'PUBINV']),
 ('13', 'SPATIAL SORTING', ['SCHOOLING', 'V', 'UNIV']),
 ('14', 'DISPLACEMENT', ['RELOC', 'TENANTCOMP']),
 ('15', 'PRIVATE GOVERNANCE', ['MIX', 'GATES', 'D']),
 ('16', 'URBAN STANDARDISATION', ['PLAN84', 'LAYOUT', 'K']),
]
NOTES20 = [
 ('11', "Parcels become one estate (U–1); the estate earns density by promising a passage open to all (G–1); fences close it after completion (G–2). Walls and gates of 1–1.5 m fall outside the rules.",
  'Drawn from U–1, G–1, G–2 · Seoul Shinmun 2023', 'https://m.seoul.co.kr/news/2023/11/21/20231121006006'),
 ('12', "Renewal hands land to the city for roads, parks and schools in return for density (I–1, I–2); the new towns of 1989 came with their own roads and rail, and their renewal now comes with a staged transport plan (I–3, I–4). Whether infrastructure then raises the next estate's value is recorded only for a rail extension (07–3).",
  'Drawn from I–1–4, 07–2, 07–3 · MOLIT 2024 · New Daily 2024', 'https://biz.newdaily.co.kr/site/data/html/2024/12/19/2024121900322.html'),
 ('13', "Address decides schooling (01–1) and schooling is priced (01–5). Between regions: in the first half of 2026 Seoul apartment prices rose 3.93%, those outside the capital region 0.16%. Income by place of residence is not collected here.",
  'Drawn from 01–1, 01–5 · Korea Real Estate Board via Newsis 2026', 'https://www.newsis.com/view/NISX20260610_0003663519'),
 ('14', "Renewal moves people out (E–1); 27.7% return (E–2); where the rest go is not recorded (E–3). The renewal of the first new towns starts moving residents from late 2026 (I–4).",
  'Drawn from E–1–3, X–3, I–4', 'https://www.khan.co.kr/article/202402221051001'),
 ('15', "An estate runs its own economy: management fees reported to K-apt rose from KRW 24.9tn (2022) to 27.6tn (2023) and 30.6tn (2024), partly because disclosure widened to estates of 100+ homes in Oct 2024. Residents' councils decide on fences (G–2) and on who may use shared facilities (G–4).",
  'K-apt (Korea Real Estate Board) via Segye 2026 · drawn from G–2, G–4', 'https://www.segye.com/newsView/20260820503895'),
 ('16', "Apartments were 47.7% of all homes in 2000 and 65.8% in 2025. One size (N–1) and one block type (10–2) repeat across them.",
  'Statistics Korea census · Herald 2025 · drawn from N–1, 10–2', 'https://v.daum.net/v/20250209120012152'),
]

def patch_notes20():
    if any(g == 'URBAN' for g, _, _ in N.NOTES): return
    N.NOTES.append(('URBAN', 'URBAN SCALE (THE OUTER RING)', [(n, f'{dict((o[0], o[1]) for o in OUTER)[n]}. {t}', s, u) for n, t, s, u in NOTES20]))
    N.URL.update({n: u for n, _, _, u in NOTES20})
patch_notes20()

def node_box(d, k, SC, tx, ty):
    q = d.pos[k]; l = d.lab[k]
    e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
    return (q[0] * SC + tx, q[1] * SC + ty), (e[0] * SC, e[1] * SC), l['shape'] == 1

def ell(a): return (CX + RX * math.sin(a), CY - RY * math.cos(a))

def page1(d):
    bx = O.bbox(d)
    SC = min((RX * 0.86) / max(-bx[0], bx[2]), (RY * 0.95) / max(-bx[1], bx[3]))
    # 안쪽 그림이 타원 안에 들도록 줄인다
    while True:
        ok = all(((x * SC) / RX) ** 2 + ((y * SC) / RY) ** 2 < 0.97 for x in (bx[0], bx[2]) for y in (bx[1], bx[3]))
        if ok: break
        SC *= 0.99
    tx, ty = CX, CY
    o = []
    css = CSS + f".l{{font-family:'Space Mono',monospace;font-weight:400;font-size:{A * SC:.3f}px;fill:{INK}}}"
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="508mm" height="254mm"><style>{css}</style>')
    o.append(f'<ellipse cx="{CX}" cy="{CY}" rx="{RX}" ry="{RY}" fill="none" stroke="{INK}" stroke-width="{LW * SC:.3f}" stroke-dasharray="{3.2} {3.2}"/>')
    o.append(f'<g transform="translate({tx:.3f} {ty:.3f}) scale({SC:.5f})">' + ''.join(d.svg) + '</g>')
    # 바깥 고리의 자리: 그 관계를 이루는 안쪽 항들의 방향
    angs = []
    for num, nm, keys in OUTER:
        ps = [node_box(d, k, SC, tx, ty)[0] for k in keys if k in d.pos]
        mx = np.mean([p[0] for p in ps]); my = np.mean([p[1] for p in ps])
        angs.append(math.atan2((mx - CX) / RX, -(my - CY) / RY))
    order = np.argsort(angs); a = np.array(angs, float)
    for _ in range(200):                               # 서로 너무 가까우면 벌린다
        moved = False
        idx = sorted(range(len(a)), key=lambda i: a[i])
        for i, j in zip(idx, idx[1:] + idx[:1]):
            dth = (a[j] - a[i]) % (2 * math.pi)
            if dth < 0.62: a[i] -= 0.01; a[j] += 0.01; moved = True
        if not moved: break
    FS = A * SC * 1.05; lw = LW * SC
    for (num, nm, keys), th in zip(OUTER, a):
        P0 = ell(th)
        # 가는 선: 표지에서 안쪽 항으로
        for k in keys:
            if k not in d.pos: continue
            (qx, qy), (ex, ey), circ = node_box(d, k, SC, tx, ty)
            # 고리와 그림 사이의 띠를 따라 돌다가 항의 바깥쪽에서 들어간다
            ta = math.atan2((qx - CX) / RX, -(qy - CY) / RY)
            r_in = 0.9
            C1 = (CX + (P0[0] - CX) * r_in, CY + (P0[1] - CY) * r_in)
            E2 = ell(ta); C2 = (CX + (E2[0] - CX) * r_in, CY + (E2[1] - CY) * r_in)
            ts = np.linspace(0, 1, 500)
            pts = [tuple((1 - t) ** 3 * np.array(P0) + 3 * (1 - t) ** 2 * t * np.array(C1) + 3 * (1 - t) * t * t * np.array(C2) + t ** 3 * np.array((qx, qy))) for t in ts]
            def inside(p):
                if circ: return math.hypot(p[0] - qx, p[1] - qy) < ex + 4
                return abs(p[0] - qx) < ex + 3 and abs(p[1] - qy) < ey + 3
            cut = next((i for i, p in enumerate(pts) if inside(p)), len(pts) - 1)
            seg = pts[:max(cut, 2)]
            dpath = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in seg[::4] + [seg[-1]])
            o.append(f'<path d="{dpath}" fill="none" stroke="{INK}" stroke-width="{lw * 0.45:.3f}"/>')
        o.append(f'<circle cx="{P0[0]:.1f}" cy="{P0[1]:.1f}" r="{FS * 0.32:.2f}" fill="#fff" stroke="{INK}" stroke-width="{lw:.3f}"/>')
        # 이름: 타원 바깥쪽에
        out = (math.sin(th), -math.cos(th) * RX / RY); L = math.hypot(*out); out = (out[0] / L, out[1] / L)
        lx, ly = P0[0] + out[0] * FS * 1.3, P0[1] + out[1] * FS * 1.3
        anc = 'middle' if abs(out[0]) < 0.35 else ('start' if out[0] > 0 else 'end')
        dy = FS * 0.35 if abs(out[1]) < 0.6 else (FS * 0.9 if out[1] > 0 else -FS * 0.1)
        url = N.URL.get(num, '')
        txt = f'<text x="{lx:.1f}" y="{ly + dy:.1f}" text-anchor="{anc}" style="font-family:\'Space Mono\',monospace;font-size:{FS:.2f}px;fill:{INK}">{num} {esc(nm)}</text>'
        o.append(f'<a href="{esc(url)}" target="_blank">{txt}</a>' if url else txt)
    # 범례 (왼쪽 아래 구석) · 붉은 두 줄 (오른쪽 아래 구석)
    FL = A * SC * 0.95; LH = FL * 1.55; x0 = 40; y = PH - 40 - LH * 11
    leg = [('line', 'SUPPORTED BY THE RECORDS'), ('dash', 'PARTLY SUPPORTED'), ('stop', 'NO DATA'), ('circ', 'A POINT OF CONTACT, OR A TERM SHARED BY LOOPS'),
           ('ABC', 'A STEP OF ONE LOOP'), ('05–1', 'LOOP AND LINE; THE NOTE WITH THAT NUMBER (PAGE 2)'), ('*', 'TWO RECORDS SIDE BY SIDE, NO VERDICT'),
           ('RING', 'THE FIVE WAYS THE APARTMENT IS HELD'), ('OUT', 'URBAN SCALE: THE OUTER RING (11–16)'), ('THIN', 'THE RECORDS AN URBAN RELATION IS DRAWN FROM'),
           ('RED', "THE AUTHOR'S READING")]
    o.append(f'<text x="{x0}" y="{y - LH:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL * 0.8:.2f}px;fill:{INK}">LEGEND</text>')
    IW = FL * 4.2
    for k, t in leg:
        yb = y; iy = yb - FL * 0.33; g = ''
        if k == 'line': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.8:.1f}" stroke="{INK}" stroke-width="{lw:.3f}"/>' + f'<g transform="translate({x0 + IW * 0.8:.1f} {iy:.1f}) scale({SC:.4f})">{arrow((0, 0), (1, 0))}</g>'
        elif k == 'dash': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.8:.1f}" stroke="{INK}" stroke-width="{lw:.3f}" stroke-dasharray="{4.3 * SC:.2f} {3 * SC:.2f}"/>' + f'<g transform="translate({x0 + IW * 0.8:.1f} {iy:.1f}) scale({SC:.4f})">{arrow((0, 0), (1, 0))}</g>'
        elif k == 'stop': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.6:.1f}M{x0 + IW * 0.6:.1f} {iy - FL * 0.35:.1f}V{iy + FL * 0.35:.1f}" stroke="{INK}" stroke-width="{lw:.3f}"/>'
        elif k == 'circ': g = f'<circle cx="{x0 + FL * 0.6:.1f}" cy="{iy:.1f}" r="{FL * 0.55:.1f}" fill="none" stroke="{INK}" stroke-width="{lw:.3f}"/>'
        elif k == 'OUT': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.8:.1f}" stroke="{INK}" stroke-width="{lw:.3f}" stroke-dasharray="3.2 3.2"/><circle cx="{x0 + IW * 0.4:.1f}" cy="{iy:.1f}" r="{FS * 0.32:.2f}" fill="#fff" stroke="{INK}" stroke-width="{lw:.3f}"/>'
        elif k == 'THIN': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.8:.1f}" stroke="{INK}" stroke-width="{lw * 0.45:.3f}"/>'
        elif k == 'RED': g = f'<text x="{x0}" y="{yb:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL:.2f}px;fill:{RED17}">RED</text>'
        else: g = f'<text x="{x0}" y="{yb:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL * (0.66 if k == "05–1" else 1):.2f}px;fill:{INK}">{esc(k)}</text>'
        o.append(g + f'<text x="{x0 + IW + 6:.1f}" y="{yb:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL * 0.8:.2f}px;fill:{INK}">{esc(t)}</text>')
        y += LH
    RS = FL * 1.35
    for i, t in enumerate(['A life that fits the apartment.', 'A city that fits the apartment.']):
        o.append(f'<text x="{PW - 40}" y="{PH - 40 - (1 - i) * RS * 1.5:.1f}" text-anchor="end" style="font-family:\'Space Mono\',monospace;font-size:{RS:.2f}px;fill:{RED17}">{t}</text>')
    o.append('</svg>')
    from life3 import BLUE
    svg = ''.join(o).replace(BLUE, INK).replace(RED, RED17)
    open(f'{OUT}/{NAME}_p1.svg', 'w', encoding='utf8').write(svg)
    print('1쪽 축척', round(SC, 4), '바깥 고리 각', [round(math.degrees(v)) for v in a])

if __name__ == '__main__':
    best = json.load(open(f'{M.HERE}/best_wb.json'))[0]
    D = O13.Drawing; D.GUIDE = 0; D.ORDER = json.load(open(f'{M.HERE}/out/life_order_v16.json'))
    d = D(best['variant'], best['x'], N.URL).build()
    page1(d); T.NAME = NAME; T.page2()
