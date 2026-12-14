#!/usr/bin/env python3
"""26판 — 25판(Q–1을 고리 10의 호로, 볏의 빨강, 한국어 파란 글) 위에 배치를 다시 계산(best_v25b_l0s-1):
 · 고리 17 DWELLING EXPERIENCE: DWELLING · USE → INVESTMENT VALUE · BRAND · STATUS → HOUSING PREFERENCE · DEMAND (파선 둘, 닫히지 않음)
 · 고리 18 TRADING UP: HOUSE PRICE · ASSET VALUE → SALE OF THE CURRENT HOME → PURCHASE FUNDS (실선 둘).
   그 뒤 PURCHASE FUNDS → ACQUISITION → OWNERSHIP → HOUSE PRICE는 이미 있는 선(고리 02 · 05)이라 갈아타기가 한 바퀴로 읽힌다.
지도 · 범례 · 데이터 한 장씩."""
import os, sys, json, subprocess
os.environ['LOOP17'] = '0'
os.environ.setdefault('NAME', 'A01_apartment_map_v26_en')
os.environ['LONG17'] = '1'; os.environ['LONG18'] = '0'
import draw25 as D25
import draw23 as D23
import draw22 as D22
import draw21 as D21
import onepage11 as O
import onepage12 as O12
import model25
import model as M
import notes_en as N
import life
import twopage as TP

NAME = os.environ['NAME']; OUT = O.OUT
NOTES26 = [
 ('17', 'DWELLING EXPERIENCE', [
  ('17–1', "A survey of 2,000 urban adults (Sep 2023, 7-point scale) compares people who have lived only in apartments with people who have also lived in detached houses: a home's investment value 4.07 against 3.72, brand-name housing 4.50 against 4.06, the home as social status 4.35 against 3.85. One survey at one time: an association, not a cause.",
   'AURI 2023 (Seong et al.), table 3-11', 'https://www.auri.re.kr/publication/view.es?mid=a10312000000&publication_type=research&publication_id=2067'),
  ('17–2', "That these values become demand is recorded only in part. In the same survey 64.1% name an apartment as the home they would own to live in. A 2026 report finds housing other than apartments avoided as something to own, because it is seen as temporary and hard to sell.",
   'AURI 2023, p.68 · KRIHS 2026 via Newsis', 'https://www.newsis.com/view/NISX20260529_0003649849'),
 ]),
 ('18', 'TRADING UP', [
  ('18–1', "A rise in price becomes cash when the home is sold. A household's only home, held two years, pays no capital-gains tax up to a sale price of KRW 1.2bn; a household moving may hold the old and the new home together for up to three years without losing this (two years in regulated areas from Oct 2026).",
   'Income Tax Act art. 89 · Enforcement Decree art. 155 · MTN 2026', 'https://news.mtn.co.kr/news-detail/2026092910590919669'),
  ('18–2', "Money from selling property paid for 39.6% of home purchases in Gangnam, 38.1% in Seocho and 41.9% in Songpa in 2025, up from 28.2%, 27.1% and 32.1% in 2021; in the other 22 Seoul districts, 29.8% to 32.0%. Of 35 sales above KRW 1.5bn registered in five Han River districts (Feb–Apr 2026), 15 were by owners who sold one home to buy the next.",
   'MOLIT funding-source statements via Newsis 2026 · Herald registry survey 2026', 'https://www.newsis.com/view/NISX20260213_0003515467'),
 ]),
]
if not any(g == '17' for g, _, _ in N.NOTES):
    j = [i for i, (g, _, _) in enumerate(N.NOTES) if g == '16'][0] + 1
    for k, grp in enumerate(NOTES26): N.NOTES.insert(j + k, grp)
    for _, _, ns in NOTES26: N.URL.update({n[0]: n[3] for n in ns if n[3]})
O12.LOOPNAME.update({g: nm for g, nm, _ in NOTES26})

life.LIFE += [
 ('', 'VALUES', 'Learn to value a home as an investment, a brand, a status.', [('17–1', 'D', 'VALUES'), ('17–2', 'VALUES', 'HPD')]),
 ('', 'TRADE UP', 'Sell this home to buy the next, better-placed one.', [('18–2', 'RESALE', 'P'), ('18–1', 'V', 'RESALE')]),
]
ORD26 = list(D23.ORD)
ORD26.insert(ORD26.index('STANDARD PLAN') + 1, 'VALUES')
ORD26.insert(ORD26.index('OWNERSHIP') + 1, 'TRADE UP')
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv']
for i, row in enumerate(life.LIFE):
    if row[1] in ORD26: life.LIFE[i] = (ROMAN[ORD26.index(row[1])],) + tuple(row[1:])
D22.CODES.append(('RESALE', ['코드: 1세대 1주택 양도세 비과세 (12억 원)', '· 일시적 2주택 처분 기한']))

def make():
    best = json.load(open(f'{M.HERE}/best_v25b_l0s-1.json'))[0]
    D25.Drawing.GUIDE = 0; D25.Drawing.ORDER = [len(life.LIFE) - 2, len(life.LIFE) - 1] + D22.ORDER
    d = D25.Drawing(best['variant'], best['x'], N.URL).build()
    rel = {}
    for pc in d.pieces:
        if pc['num']: k = (pc['num'], pc['n1'], pc['n2']); rel[k] = max(rel.get(k, 0), pc['style'])
    from life3 import BLUE_EDGES
    defs = [(sg[0], C['nodes'][k], C['nodes'][(k + 1) % len(C['nodes'])], M.STYLE[sg[1]]) for C in M.CIRCLES for k, sg in enumerate(C['seg']) if sg]
    defs += [(num, a, b, M.STYLE[v]) for a, b, num, v, _ in M.EXTRAS] + [(num, a, b, M.STYLE[v]) for num, a, b, v in BLUE_EDGES if num != 'X–2']
    for num, a, b, st in defs:
        if not any(k[0] == num and {k[1], k[2]} == {a, b} for k in rel): rel[(num, a, b)] = st
    cnt = {}
    for v in rel.values(): cnt[v] = cnt.get(v, 0) + 1
    print('관계 수', cnt, sum(cnt.values()))
    return d, cnt

if __name__ == '__main__':
    d, cnt = make()
    D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.CODE_LEGEND = True; D21.NAME = NAME
    D21.page1(d, mode='map', out=f'{OUT}/{NAME}_map.svg')
    D21.page1(d, mode='legend', out=f'{OUT}/{NAME}_legend.svg')
    p = f'{OUT}/{NAME}_legend.svg'; s = open(p, encoding='utf8').read()
    a = "font-family:'Space Mono',monospace;"; k = 'fill:#0050FF">CODE</text>'
    i = s.index(k); j = s.rindex(a, 0, i)
    s = s[:j] + D25.KOFAM + ';' + s[j + len(a):i] + 'fill:#0050FF">코드</text>' + s[i + len(k):]
    open(p, 'w', encoding='utf8').write(s)
    TP.NAME = NAME; TP.page2(); os.replace(f'{OUT}/{NAME}_p2.svg', f'{OUT}/{NAME}_data.svg')
    for part in ('map', 'legend', 'data'):
        subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_{part}.svg', '-o', f'{OUT}/{NAME}_{part}.pdf'])
    print('done', NAME)
