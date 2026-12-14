#!/usr/bin/env python3
"""V21 — 도시 스케일의 관계 11–16을 01–10과 같은 원 · 선의 문법으로 지도 안에 넣은 판 (model20).
바깥 타원과 색인형 연결(20판)은 없앤다. 그림이 쓰는 넓이는 약 두 배, 글자 · 원의 크기는 17판과 같다.
1쪽: 그림(쪽의 가운데) · 양옆 빈 띠(평면 · 법규표 · 사진을 넣을 자리) · 범례 · 붉은 줄. 2쪽: 주석 전부."""
import os, sys, json, math
os.environ.setdefault('RMAX', str(round(1180 * math.sqrt(2))))
os.environ.setdefault('NAME', 'A01_apartment_map_v21_en')
import numpy as np
import onepage13 as O13          # 19판의 주석(N · G · I · W · F–4 · F–5)과 이름
import model20 as M20            # 고리 11–16 · 합친 항 · 꼬리 (이름을 마지막에 덮어쓴다)
import model as M
from model import A, B, LW, INK, NAMES, tw
from draw import CSS, DASH, arrow, esc
import notes_en as N
import life
from life import RED
import life3
from life3 import BLUE, BLUE_EDGES, quad, Drawing5
import onepage11 as O
import onepage12 as O12
import twopage as T

NAME = os.environ['NAME']; OUT = O.OUT

NOTES21 = [
 ('11', 'TERRITORIAL ENCLOSURE', [
  ('11–1', "The loop closes on records: parcels are assembled into one site (U–1), the site gives land for roads, parks, schools and public passages (I–1), the gift buys floor area (G–1, I–2), and floor area makes the next project feasible (U–3). After completion the passages are fenced (G–2).",
   'Drawn from U–1, I–1, I–2, G–1, G–2, U–3', ''),
 ]),
 ('12', 'INFRASTRUCTURE', [
  ('12–1', "New towns were planned with their own roads and rail; the renewal of the first new towns now comes with a three-stage regional transport plan. How much road and rail each estate brings is not measured here.",
   'MOLIT · New Daily 2024', 'https://biz.newdaily.co.kr/site/data/html/2024/12/19/2024121900322.html'),
  ('12–2', "Apartments within 500 m rose about 6.5% when a rail extension passed its feasibility review (Suwon, Q1 2020); the rise came at the announcement, before the line opened. The same record as 07–3.",
   'Oh, Sogang University thesis', N.URL.get('07–3', '')),
  ('12–3', "Whether higher land value then leads to the next development or the next new-town designation is not recorded here.",
   'no data', ''),
 ]),
 ('13', 'SPATIAL SORTING', [
  ('13–1', "Price sets the capital required: the average Seoul apartment sold for about KRW 1.42bn (Aug 2025), while loans are capped by income (DSR 40%, 05–6).",
   'Segye 2025 · Financial Services Commission', 'https://www.segye.com/newsView/20250826516868'),
  ('13–2', "Who can buy follows capital more than income: half of Seoul buyers using gifted or inherited funds were in their 30s (02–3). Between regions, Seoul prices rose 3.93% in the first half of 2026 against 0.16% outside the capital region. Income by place of residence is not collected here.",
   'MOLIT funding statements · Korea Real Estate Board via Newsis 2026', 'https://www.newsis.com/view/NISX20260610_0003663519'),
  ('13–3', "Whether this sorting feeds back into prices is not recorded here.", 'no data', ''),
 ]),
 ('14', 'DISPLACEMENT', [
  ('14–1', "Moves for renewal push up rents nearby for a short time; Seoul delayed two approvals in 2015 to spread them. Whether the displaced return to renewal (E–2: 27.7% resettle) or go elsewhere (E–3) is only partly recorded.",
   'Seoul Metropolitan Government · Hankyung 2025', N.URL.get('E–1', '')),
 ]),
 ('15', 'PRIVATE GOVERNANCE', [
  ('15–1', "Living in an estate means paying into its own economy: management fees reported to K-apt rose from KRW 24.9tn (2022) to 27.6tn (2023) and 30.6tn (2024), partly because disclosure widened to estates of 100+ homes in Oct 2024.",
   'K-apt (Korea Real Estate Board) via Segye 2026', 'https://www.segye.com/newsView/20260820503895'),
  ('15–2', "The residents' council approves the budget and the long-term repair reserve; using that reserve for other purposes is fined up to KRW 10m. The average reserve rose from KRW 195 to 279 per sq m (2020–2024).",
   'Apartment Act · Hankyung 2025', 'https://www.hankyung.com/article/202503193465i'),
  ('15–3', "Councils decide fences, bollards and automatic doors (Godeok Arteon, 2025) and who may use shared facilities (long-term rental tenants excluded at Jamsil Raemian I-Park).",
   'Herald 2025 · MTN 2026', 'https://www.heraldk.com/article/2025122500000060675'),
  ('15–4', "The rules decide how the estate is lived in: separate gates, excluded facilities, rental blocks set apart ('rental islands').",
   'MTN 2026 · drawn from G–4', 'https://news.mtn.co.kr/news-detail/2026042912025994978'),
 ]),
 ('16', 'URBAN STANDARDISATION', [
  ('16–1', "Apartments were 47.7% of all homes in 2000, 59% in 2010, 63% in 2020 and 65.8% in 2025; of apartments sold since 2000 only 18.1% were larger than 85 sq m.",
   'Statistics Korea census · Herald 2025 · R114', 'https://v.daum.net/v/20250209120012152'),
 ]),
]

def patch_notes21():
    if any(g == '16' for g, _, _ in N.NOTES): return
    j = [i for i, (g, _, _) in enumerate(N.NOTES) if g == 'F'][0]       # 01–10 다음, 꼬리 묶음 앞
    for k, grp in enumerate(NOTES21): N.NOTES.insert(j + k, grp)
    for _, _, ns in NOTES21: N.URL.update({n[0]: n[3] for n in ns if n[3]})
patch_notes21()
O12.LOOPNAME.update({g: nm for g, nm, _ in NOTES21})

class Drawing(O12.Drawing):
    NEW = Drawing5.NEW
    BOX = (-1770, -1580, 1720, 1310)
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        for n in ('SPECIAL', 'GATES', 'PASSAGE'):
            while n in self.ids: self.ids.remove(n)
    def place_urban(self): pass                     # 합필 · 용적률은 이제 고리 11의 항
    def red_notes(self):
        ST = M.STYLE
        self.pts = list(map(tuple, self.pts)) if not isinstance(self.pts, list) else self.pts
        old_nums = []; self.blue_numbers = old_nums
        for num in ['07–5', 'L–1', 'L–2', 'L–3', 'F–3', 'F–1', 'F–2', '07–6', 'X–1', 'X–3', 'X–4']:
            num_, a, b, vd = [e for e in BLUE_EDGES if e[0] == num][0]
            if num == '07–6':
                r = self.place_blue('NEWLY', 'TAXRELIEF'); s, q = self.pos['TAXRELIEF'], self.pos['NEWLY']
                f = quad(s, q, -r[2] if r else 60)
            else:
                r = self.place_blue(a, b); f = quad(self.pos[a], self.pos[b], r[2] if r else 60)
            self.blue_curve(f, a, b, ST[vd], num)
        pS, pA = self.pos['S'], self.pos['A']; cands = []
        for s in range(-320, 321, 20):
            if abs(s) < 60: continue
            f = quad(pS, pA, s); cands.append((self.path_cost(f, ('S', 'A'), 200) + abs(s) * 0.02, s, f))
        cands.sort(key=lambda c: c[0])
        self.blue_curve(cands[0][2], 'S', 'A', 1, 'Q–1')
        # 가족이 취득으로 돌아오는 선(특별공급)
        r = self.place_blue('KIDS', 'SPECIAL')
        if r is not None:
            self.blue_curve(quad(self.pos['KIDS'], self.pos['SPECIAL'], r[2]), 'KIDS', 'SPECIAL', 1, 'F–4')
            c, s = self.best_bend(self.pos['SPECIAL'], self.pos['A'], ('SPECIAL', 'A'), fr=(0.2, 0.32, 0.45, 0.6))
            self.blue_curve(quad(self.pos['SPECIAL'], self.pos['A'], s), 'SPECIAL', 'A', 1, 'F–5')
        self.stub('RELOC', 'E–3')
        self.labels_of(Drawing5.NEW + ['SPECIAL'], INK); self.numbers_of(old_nums, INK)
        life.Drawing3.red_notes(self)

def page1(d, pad=70, mode='all', out=None):
    bx = O.bbox(d); SC = 0.3905                     # 17 · 19판과 같은 축척: 글자와 원의 크기가 그대로
    w = (bx[2] - bx[0]) * SC; h = (bx[3] - bx[1]) * SC
    PH = h + 2 * pad + 40; PW = max(2 * PH, w + 760)              # 2 : 1 쪽. 양옆에 빈 띠가 남는다(넣을 자료의 자리)
    tx = PW / 2 - (bx[0] + bx[2]) / 2 * SC; ty = pad - bx[1] * SC
    if mode == 'map': PW = w + 2 * pad; PH = h + 2 * pad; tx = pad - bx[0] * SC; ty = pad - bx[1] * SC
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW:.0f} {PH:.0f}" width="{PW * 0.254:.1f}mm" height="{PH * 0.254:.1f}mm"><style>{CSS}</style>',
         f'<g transform="translate({tx:.3f} {ty:.3f}) scale({SC:.5f})">' + ''.join(d.svg) + '</g>']
    FL = A * SC; LH = FL * 1.55; lw = LW * SC; x0 = 56; y = PH - pad - LH * 10; IW = FL * 4.2
    leg = [('line', 'SUPPORTED BY THE RECORDS'), ('dash', 'PARTLY SUPPORTED'), ('stop', 'NO DATA'), ('circ', 'A POINT OF CONTACT, OR A TERM SHARED BY LOOPS'),
           ('ABC', 'A STEP OF ONE LOOP'), ('05–1', 'LOOP AND LINE; THE NOTE WITH THAT NUMBER (DATA PAGE; +N = FURTHER RECORDS IN THE LEDGER)'), ('*', 'TWO RECORDS SIDE BY SIDE, NO VERDICT'),
           ('RING', 'THE FIVE WAYS THE APARTMENT IS HELD'), ('RED', "THE AUTHOR'S READING")] + ([('CODE', 'A DOCUMENT OR OBJECT THAT RUNS THE SYSTEM, AND WHAT IT CONVERTS; TO BE INSERTED')] if globals().get('CODE_LEGEND') else [])
    if globals().get('TALLY_LEGEND'):
        i = [k for k, _ in leg].index('circ') + 1
        leg.insert(i, ('TALLY', 'NUMBER OF RELATIONS AT A TERM, IN FIVES (THE FOUR LARGEST)'))
    CNT = globals().get('LEGEND_COUNTS')
    if CNT:
        tot = sum(CNT.values()); lab = {'line': 1, 'dash': 2, 'stop': 3}
        leg = [(k, f'{t} · {CNT.get(lab[k], 0)}' if k in lab else t) for k, t in leg]
        i = [k for k, _ in leg].index('stop') + 1
        leg.insert(i, ('SUM', f'{tot} RELATIONS DRAWN · {round(100 * CNT.get(1, 0) / tot)}% SUPPORTED, {round(100 * CNT.get(2, 0) / tot)}% PARTLY, {round(100 * CNT.get(3, 0) / tot)}% NO DATA'))
    y = PH - pad - LH * (len(leg) - 1)
    if mode == 'legend':
        RS = FL * 1.35; x0 = pad
        PW = x0 + IW + 6 + max(tw(t, FL * 0.8) for _, t in leg) + pad; PH = pad + LH * (len(leg) + 1) + RS * 4 + pad
        y = pad + LH * 1.6
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW:.0f} {PH:.0f}" width="{PW * 0.254:.1f}mm" height="{PH * 0.254:.1f}mm"><style>{CSS}</style>']
    if mode == 'map': leg = []
    if leg: o.append(f'<text x="{x0}" y="{y - LH:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL * 0.8:.2f}px;fill:{INK}">LEGEND</text>')
    for k, t in leg:
        iy = y - FL * 0.33
        if k == 'line': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.8:.1f}" stroke="{INK}" stroke-width="{lw:.3f}"/><g transform="translate({x0 + IW * 0.8:.1f} {iy:.1f}) scale({SC:.4f})">{arrow((0, 0), (1, 0))}</g>'
        elif k == 'dash': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.8:.1f}" stroke="{INK}" stroke-width="{lw:.3f}" stroke-dasharray="{4.3 * SC:.2f} {3 * SC:.2f}"/><g transform="translate({x0 + IW * 0.8:.1f} {iy:.1f}) scale({SC:.4f})">{arrow((0, 0), (1, 0))}</g>'
        elif k == 'stop': g = f'<path d="M{x0} {iy:.1f}H{x0 + IW * 0.6:.1f}M{x0 + IW * 0.6:.1f} {iy - FL * 0.35:.1f}V{iy + FL * 0.35:.1f}" stroke="{INK}" stroke-width="{lw:.3f}"/>'
        elif k == 'circ': g = f'<circle cx="{x0 + FL * 0.6:.1f}" cy="{iy:.1f}" r="{FL * 0.55:.1f}" fill="none" stroke="{INK}" stroke-width="{lw:.3f}"/>'
        elif k == 'SUM': g = ''
        elif k == 'TALLY':
            ts = FL * 0.22; th = FL * 0.9; xs = [x0 + 2 + i * ts for i in range(4)]
            g = f'<path d="' + ' '.join(f'M{xx:.1f} {iy - th / 2:.1f}V{iy + th / 2:.1f}' for xx in xs) + f' M{xs[0] - ts * 0.6:.1f} {iy + th * 0.3:.1f}L{xs[-1] + ts * 0.6:.1f} {iy - th * 0.3:.1f}" fill="none" stroke="{INK}" stroke-width="{lw * 0.8:.2f}" stroke-linecap="round"/>'
        elif k == 'CODE': g = f'<text x="{x0}" y="{y:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL * 0.9:.2f}px;fill:#0050FF">CODE</text>'
        elif k == 'RED': g = f'<text x="{x0}" y="{y:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL:.2f}px;fill:{O.RED17}">RED</text>'
        else: g = f'<text x="{x0}" y="{y:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL * (0.66 if k == "05–1" else 1):.2f}px;fill:{INK}">{esc(k)}</text>'
        o.append(g + f'<text x="{x0 + IW + 6:.1f}" y="{y:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{FL * 0.8:.2f}px;fill:{INK}">{esc(t)}</text>')
        y += LH
    RS = FL * 1.35
    for i, t in enumerate(['A life that fits the apartment.', 'A city that fits the apartment.']):
        if mode == 'map': break
        if mode == 'legend': o.append(f'<text x="{x0}" y="{y + RS * (1 + i * 1.5):.1f}" style="font-family:\'Space Mono\',monospace;font-size:{RS:.2f}px;fill:{O.RED17}">{t}</text>'); continue
        o.append(f'<text x="{PW - 56:.1f}" y="{PH - pad - (1 - i) * RS * 1.5:.1f}" text-anchor="end" style="font-family:\'Space Mono\',monospace;font-size:{RS:.2f}px;fill:{O.RED17}">{t}</text>')
    o.append('</svg>')
    svg = ''.join(o).replace(BLUE, INK).replace(RED, O.RED17)
    open(out or f'{OUT}/{NAME}_p1.svg', 'w', encoding='utf8').write(svg)
    print('1쪽', round(PW), '×', round(PH), '단위 =', round(PW * 0.254), '×', round(PH * 0.254), 'mm · 그림', round(w), '×', round(h))

if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else f'{M.HERE}/best_v21.json'
    best = json.load(open(src))[0]
    Drawing.GUIDE = 0; Drawing.ORDER = json.load(open(f'{M.HERE}/out/life_order_v16.json'))
    x = list(best['x']); nb = sum(1 for e in M.EXTRAS if e[4]); ij = len(x) - nb      # J–1(첫 휘는 선)이 곧으면 조금 휘게
    if abs(x[ij]) < 0.05: x[ij] = 0.16
    d = Drawing(best['variant'], x, N.URL).build()
    page1(d); T.NAME = NAME; T.page2()
