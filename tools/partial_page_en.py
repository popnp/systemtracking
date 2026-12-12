#!/usr/bin/env python3
"""부분 시안 — 포트폴리오 한 장 시험. 그림에는 번호만, 근거는 오른쪽 주석으로."""
import json, math, html
import numpy as np
import partial_en
from partial_en import EN
from partial import *

NAME = 'A01_partial_purchase_v4_notes_en'
PW, PH, MG = 3060, 2164, 90            # 420 × 297 mm 비례 (A3 · A4 가로)
par = json.load(open(OUT + '/partial_par_en.json'))
c, notes_, G, allb = cost(par, True)
print('배치 비용', round(c, 1), notes_)
BOX = {(b[4], b[5]): b for b in allb}
DASH = '4.3 3'

# ── 주석 (번호순). 글: 선마다 근거 하나를 한두 줄로 줄인 것. 출처 줄: 기관 · 보도 매체 연도 · 외 n건
NOTES = [
 ('01', 'EDUCATION', [
  ('01–1', 'In Seoul, 40% of general high-school places are allocated by lottery within the school zone of residence. It follows the registered address, not the housing type.', 'Seoul admissions 2026 · Naeil Education 2025 · +3', 'https://www.localnaeil.com/News/View/653692/1'),
  ('01–2', "Gangnam's three districts: 4% of high-school graduates, 12% of Seoul National University entrants (2018).", 'Bank of Korea 2024 · Newsis · +3', 'https://mobile.newsis.com/view/NISX20240826_0002863161'),
  ('01–3', 'Graduates of the top 16 universities earn 50.5% more than the lowest group at age 40–44.', 'Korean Economic Review 2023 · Asia Economy · +1', 'https://view.asiae.co.kr/en/article/2023071120121638698'),
  ('01–4', 'Gangnam-gu had the largest net inflow of primary pupils in the country, +2,575 (2024). Not split by housing type, or by purchase and jeonse lease.', 'Jongro Academy · Naeil Education 2025 · +3', 'https://www.localnaeil.com/News/View/653129/1')]),
 ('02', 'GENERATIONAL ASSET TRANSFER', [
  ('02–1', 'Seoul apartment price index 48.31 (Oct 2003) → 95.90 (May 2022), with two periods of decline.', 'Korea Real Estate Board · Korea Economic Daily 2026', 'https://www.hankyung.com/article/202607067660i'),
  ('02–2', 'Gifts were 29.9% of Seoul apartment transactions in Dec 2022, the highest on record; 9.2% in H1 2023.', 'Korea Real Estate Board · Etoday 2023 · +3', 'https://www.etoday.co.kr/news/view/2274709'),
  ('02–3', 'Of Seoul home buyers using gifted or inherited funds, 50.0% were in their 30s (Q1 2026).', 'MOLIT funding-source statements · The Fact 2026 · +2', 'https://news.tf.co.kr/read/economy/2317590.htm'),
  ('02–4', "Parents' net worth raised the assets of middle-class and wealthier young households only (labour panel 1999–2023). No data follows a third generation.", 'Korea Institute of Finance 2026 · SBS Biz · +1', 'https://biz.sbs.co.kr/amp/article/20000294435')]),
 ('05', 'FINANCE', [
  ('05–1', 'Housing-related loans are 76.08% of KRW 1,022.9tn in household loans at deposit banks. Apartment collateral is not separated.', 'Bank of Korea Q2 2026 · iNews24 · +1', 'https://inews24.com/view/2014977'),
  ('05–2', "Domestic banks' interest income KRW 60.4tn (2025). No figure found for mortgage interest alone.", 'Financial Supervisory Service · Herald Economy 2026', 'https://www.heraldk.com/article/2026031814222735256'),
  ('05–3', 'Risk weights: mortgages 15 → 20%, corporate loans 43% on average.', 'Financial Services Commission 2025 · Daum News · +2', 'https://v.daum.net/v/20250919102347696'),
  ('05–4', 'The 27 June loan rules cut Seoul apartment price growth in H2 2025 by 1.6–2.1%p (model estimate).', 'Bank of Korea Issue Note 2025 · Newsis · +1', 'https://www.newsis.com/view/NISX20250919_0003336230')]),
 ('09', 'CULTURE · ASPIRATION', [
  ('09–2', 'Apartments were 76.6% of home sales in 2024, the highest on record; 58.7% in 2022.', 'Korea Real Estate Board · SBS Biz 2025 · +1', 'https://biz.sbs.co.kr/amp/article/20000218182'),
  ('09–3', 'Tenants in mixed-tenure estates who met discrimination in shared facilities: long-term jeonse 45.9%, national rental 35.6%.', 'Seoul public rental panel · Economist Korea 2022 · +3', 'https://economist.co.kr/article/view/ecn202212300018'),
  ('09–4', 'Average length of new apartment complex names: 4.2 characters (1990s) → 9.86 (2023).', 'Budongsan Info · Seoul Shinmun 2024 · +3', 'https://seoul.co.kr/news/plan/therefore/2024/08/21/20240821500190'),
  ('09–5', 'No study found that media exposure produces the aspiration. 79.7% of young people prefer an apartment as a first home: an outcome, with causes not separated.', 'No data', None)]),
 ('10', 'ARCHITECTURAL DESIGN', [
  ('10–2', 'Of 919 blocks in 74 Seoul and Gyeonggi complexes, 56.8% are slab type, and 68.1% of those are linear. The law requires distance from the north boundary and between blocks, not south orientation.', 'Choi & Cho 2010 · Building Act art. 61 · +3', 'https://koreascience.kr/article/JAKO201030159717174.pdf'),
  ('10–3', 'Aug 2007: Seoul announces the end of "matchbox apartments", finding most Seoul apartments to be slab type.', 'Asia Economy 2023 · +3', 'https://view.asiae.co.kr/article/2023041700273406524'),
  ('10–4', 'At least two facade types required, for 300 or more units or 5 or more blocks.', 'Seoul apartment design review standards 2008 · Money Today · +3', 'https://www.mt.co.kr/estate/2008/06/14/2008061109314101187'),
  ('10–5', 'Meeting the standards lets design costs up to 5% of construction cost be added to the sale price.', 'Seoul 2008 · Money Today · +2', 'https://www.mt.co.kr/estate/2008/06/14/2008061109314101187'),
  ('10–6', 'Subscription ratio: four-bay slab 144.63 : tower 31.74. One complex (Uijeongbu, Nov 2018).', 'Digital Times 2018 · +3', 'https://www.dt.co.kr/article/11207856'),
  ('*', 'Two records side by side, without a verdict. Subscription ratios, slab against tower: 144.63 : 31.74 (2018), 17.28 : 5.65 (2026). Survey: "if the view is good, it need not face south" 42.6%, "it must face south" 35.8% (2005, 704 respondents).', 'Digital Times 2018 · Cheongyak Home 2026 · Budongsan114 2005', 'https://www.newswire.co.kr/newsRead.php?no=64675')]),
]
URL = {n[0]: n[3] for _, _, ns in NOTES for n in ns}

svg = []; smalls = []
def esc(t): return html.escape(str(t))
def tangent(a, dr):
    t = math.radians(a); return (math.cos(t) * dr, math.sin(t) * dr)
def arrow(tip, d, s=17, ang=29):
    pts = []
    for sg in (1, -1):
        t = math.radians(ang * sg); bx = -(d[0] * math.cos(t) - d[1] * math.sin(t)); by = -(d[0] * math.sin(t) + d[1] * math.cos(t))
        pts.append((tip[0] + bx * s, tip[1] + by * s))
    return (f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f}L{tip[0]:.1f} {tip[1]:.1f}L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" stroke="{INK}" '
            f'stroke-width="{LW}" stroke-linecap="round" stroke-linejoin="round"/>')
def inbox(p, b, pad=0): return b[0] - pad < p[0] < b[2] + pad and b[1] - pad < p[1] < b[3] + pad
def link(u, body): return f'<a href="{esc(u)}" target="_blank">{body}</a>' if u else body
ALLPTS = []

def run(Cc, r, a_from, a_to, dr, src, dst, lid):
    sw = ((a_to - a_from) * dr) % 360 or 360
    ts = np.arange(0, sw + 1e-6, 0.15); ok = []
    for t in ts:
        p = P(a_from + dr * t, r, Cc); good = True
        for nm in (src, dst):
            if nm in HUB:
                if math.dist(p, HUB[nm]) < HR + 5: good = False
            elif inbox(p, BOX[(lid, nm)], 3): good = False
        ok.append(good)
    idx = np.where(np.array(ok))[0]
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
            dash = '' if vd == '지지' else f' stroke-dasharray="{DASH}"'
            svg.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{LW}"{dash}/>')
            svg.append(arrow(P(a2, g['r'], g['C']), tangent(a2, g['dir'])))
        sw = ((a2 - a1) * g['dir']) % 360
        for t in np.arange(0, sw, 0.5): ALLPTS.append(P(a1 + g['dir'] * t, g['r'], g['C']))
        LINKS.append((lid, num, vd, a1, sw))
for lid in ORDER:
    for i, (nm, tgt, num, vd) in enumerate(LOOPS[lid].get('tails', [])):
        q, p = tail_pos(G, lid, tgt, i, par); bq, bp = BOX[(lid, nm)], BOX[(lid, tgt)]
        pts = [(q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t) for t in np.linspace(0, 1, 400)]
        pts = [x for x in pts if not inbox(x, bq, 4) and not inbox(x, bp, 4)]
        a, b = pts[0], pts[-1]; d = ((b[0] - a[0]), (b[1] - a[1])); L = math.hypot(*d); d = (d[0] / L, d[1] / L)
        svg.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="{DASH}"/>')
        svg.append(arrow(b, d)); ALLPTS += pts
        if num: LINKS.append((lid, num, vd, None, (a, b)))
gdeg = math.degrees(2 * math.asin((HR + 5) / (2 * RR)))
for a1, a2 in ((315 + gdeg, 405 - gdeg), (45 + gdeg, 315 - gdeg)):
    p1, p2 = P(a1, RR, APT), P(a2, RR, APT); sw = (a2 - a1) % 360
    svg.append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f}A{RR} {RR} 0 {1 if sw > 180 else 0} 1 {p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
    for t in np.arange(0, sw, 0.5): ALLPTS.append(P(a1 + t, RR, APT))
ALLPTS = np.array(ALLPTS)
for nm, pc, r in [('소유', HUB['소유'], HR), ('구매', HUB['구매'], HR), ('아파트', APT, RAPT)]:
    svg.append(f'<circle cx="{pc[0]:.1f}" cy="{pc[1]:.1f}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="{LW}"/>')
    svg.append(f'<text class="a" x="{pc[0]:.1f}" y="{pc[1] + A * 0.36:.1f}" text-anchor="middle">{EN[nm]}</text>')
for b in allb:
    p, ls = b[6], b[7]; h = len(ls) * A * 1.2
    for k, l in enumerate(ls):
        svg.append(f'<text class="a" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (k + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')
# 남향 선호의 별표
bs = BOX[('10', '남향 선호')]
svg.append(link(URL['*'], f'<text class="b" x="{bs[2] - 12:.1f}" y="{bs[1] + 17:.1f}">*</text>'))

FIX = [(HUB['소유'], HR + 8), (HUB['구매'], HR + 8), (APT, RAPT + 8)]
def free(r):
    if r[0] < 170 or r[1] < 420 or r[2] > W - 20 or r[3] > H - 20: return 1e6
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
for lid, num, vd, a1, sw in LINKS:
    txt = num; w = twB(txt); h = B * 1.25; best = None; g = G[lid]; cands = []
    if a1 is None:
        a, b = sw; d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); nx, ny = -d[1] / L, d[0] / L
        for t in (0.5, 0.4, 0.6):
            for sg in (1, -1):
                m = (a[0] + d[0] * t, a[1] + d[1] * t); off = 14 + abs(nx) * w / 2 + abs(ny) * h / 2
                cands.append((m[0] + sg * nx * off, m[1] + sg * ny * off))
    else:
        span = sw if vd != '자료 없음' else 13
        for t in (0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74):
            for sg in (1, -1):
                aa = a1 + g['dir'] * span * t; m = P(aa, g['r'], g['C']); n = ((m[0] - g['C'][0]) / g['r'], (m[1] - g['C'][1]) / g['r'])
                off = 13 + abs(n[0]) * w / 2 + abs(n[1]) * h / 2
                cands.append((m[0] + sg * n[0] * off, m[1] + sg * n[1] * off))
    for k, cpt in enumerate(cands):
        r = (cpt[0] - w / 2, cpt[1] - h / 2, cpt[0] + w / 2, cpt[1] + h / 2); f = free(r) + k * 0.01
        if best is None or f < best[0]: best = (f, cpt, r)
    if best[0] >= 1: print('  번호 겹침', num, round(best[0], 1))
    smalls.append(best[2])
    svg.append(link(URL.get(num), f'<text class="b" x="{best[1][0]:.1f}" y="{best[1][1] + B * 0.36:.1f}" text-anchor="middle">{esc(txt)}</text>'))

# 범례 (그림 안, 작은 글자)
lx, ly = W - 560, H - 190
leg = [('line', 'SOLID — SUPPORTED'), ('dash', 'DASHED — PARTIAL'), ('stop', 'LINE THAT STOPS — NO DATA'), ('circ', 'CIRCLE — SHARED BY LOOPS'), ('num', 'NUMBER — NOTE ON THE RIGHT')]
for i, (k, t) in enumerate(leg):
    y = ly + i * 34
    if k == 'line': svg.append(f'<path d="M{lx} {y}H{lx + 92}" stroke="{INK}" stroke-width="{LW}"/>' + arrow((lx + 92, y), (1, 0)))
    if k == 'dash': svg.append(f'<path d="M{lx} {y}H{lx + 92}" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="{DASH}"/>' + arrow((lx + 92, y), (1, 0)))
    if k == 'stop': svg.append(f'<path d="M{lx} {y}H{lx + 46}" stroke="{INK}" stroke-width="{LW}"/>')
    if k == 'circ': svg.append(f'<circle cx="{lx + 46}" cy="{y}" r="13" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
    if k == 'num': svg.append(f'<text class="b" x="{lx + 46}" y="{y + 5}" text-anchor="middle">05–1</text>')
    svg.append(f'<text class="b" x="{lx + 120}" y="{y + 5}">{esc(t)}</text>')

# ── 한 장: 왼쪽 그림, 오른쪽 주석
VX, VY, VW, VH = 150, 400, W - 150, H - 400
NCOL = 860; NX0 = PW - MG - NCOL; NB = 14; NXT = NX0 + 72; NWMAX = PW - MG - NXT
SC = (NX0 - 70 - MG) / VW
DX = MG - VX * SC; DY = (PH - VH * SC) / 2 - VY * SC
page = [f'<g transform="translate({DX:.1f} {DY:.1f}) scale({SC:.4f})">' + ''.join(svg) + '</g>']
page.append(f'<text class="n" x="{MG}" y="{MG + NB}">A-01 PARTIAL — NUMBERS ON THE DRAWING, EVIDENCE IN THE NOTES</text>')
def wrap(t, wmax):
    out = []; cur = ''
    for wd in t.split(' '):
        nxt = (cur + ' ' + wd).strip()
        if partial_en.P0.FB.getlength(nxt) * NB / 100 <= wmax or not cur: cur = nxt
        else: out.append(cur); cur = wd
    if cur: out.append(cur)
    return out
LH = NB * 1.5; y = MG + NB
page.append(f'<path d="M{NX0} {y - NB - 14:.1f}H{NX0 + 150}" stroke="{INK}" stroke-width="{LW}"/>')
nlines = 0
for lid, name, ns in NOTES:
    page.append(f'<text class="n" x="{NX0}" y="{y:.1f}">{lid} {esc(name)}</text>'); y += LH + 6
    for num, txt, src, u in ns:
        body = [f'<text class="n" x="{NX0}" y="{y:.1f}">{esc(num)}</text>']
        for l in wrap(txt, NWMAX) + wrap(src, NWMAX):
            body.append(f'<text class="n" x="{NXT}" y="{y:.1f}">{esc(l)}</text>'); y += LH; nlines += 1
        page.append(link(u, ''.join(body))); y += 9
    y += 20
print('주석 줄 수', nlines, '· 끝 y', round(y), '/', PH - MG)

css = (f".a{{font-family:'Space Mono',monospace;font-weight:400;font-size:{A}px;fill:{INK}}}"
       f".b{{font-family:'Space Mono',monospace;font-weight:400;font-size:{B}px;fill:{INK}}}"
       f".n{{font-family:'Space Mono',monospace;font-weight:400;font-size:{NB}px;fill:{INK}}}a{{text-decoration:none}}")
out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="420mm" height="297mm"><style>{css}</style>'
       f'<rect width="{PW}" height="{PH}" fill="#fff"/>' + ''.join(page) + '</svg>')
open(f'{OUT}/{NAME}.svg', 'w', encoding='utf8').write(out)
print('ok', len(out) // 1024, 'KB', '주석', round(NB * 420 / PW, 2), 'mm · 이름', round(A * SC * 420 / PW, 2), 'mm · 그림 번호', round(B * SC * 420 / PW, 2), 'mm (A3)')
