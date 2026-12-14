#!/usr/bin/env python3
"""V19 — 17판 + 고리 이름(18판 시안) + 새로 더한 것 다섯:
 N 표준 평면(84㎡ · 발코니 확장) · G 단지의 경계(공공보행통로 · 펜스 · 임대 세대) · I 기반시설 · 신도시
 F–4 · F–5 가족이 취득으로 돌아오는 선(특별공급) · W 시스템이 멈추는 자리(준공 후 미분양 · 미거주 주택)
그림의 범위(BOX)를 넓혀 새 항이 들어갈 자리를 만든다."""
import os, sys, math
os.environ.setdefault('NAME', 'A01_apartment_map_v19_en')
import numpy as np
import model as M
from model import NAMES, INK
import notes_en as N
import onepage11 as O
import onepage12 as O12
from life3 import quad

NAMES.update({
 'PLAN84': (['84 SQ M', 'STANDARD UNIT'], '84㎡ 표준 평면'),
 'BALCONY': (['BALCONY', 'EXTENSION'], '발코니 확장'),
 'PASSAGE': (['PUBLIC', 'PASSAGE'], '공공보행통로'),
 'GATES': (['FENCES', '· GATES'], '펜스 · 출입문'),
 'MIX': (['RENTAL UNITS', 'IN THE ESTATE'], '단지 안의 임대 세대'),
 'CONTRIB': (['ROADS · PARKS', '· SCHOOL LAND'], '도로 · 공원 · 학교용지'),
 'NEWTOWN': (['NEW TOWNS'], '신도시'),
 'SPECIAL': (['SPECIAL', 'SUPPLY'], '특별공급'),
 'UNSOLD': (['UNSOLD AFTER', 'COMPLETION'], '준공 후 미분양'),
 'EMPTY': (['UNOCCUPIED', 'HOMES'], '미거주 주택'),
})
NEW19 = ['PLAN84', 'BALCONY', 'PASSAGE', 'GATES', 'MIX', 'CONTRIB', 'NEWTOWN', 'SPECIAL', 'UNSOLD', 'EMPTY']

# (번호, 출발, 도착, 판정, 새로 놓을 항(출발 둘레))
EDGES19 = [
 ('N–1', 'S', 'PLAN84', '지지', ('S', 'PLAN84')),
 ('N–2', 'PLAN84', 'HPD', '지지', None),
 ('N–3', 'PLAN84', 'BALCONY', '지지', ('PLAN84', 'BALCONY')),
 ('N–4', 'BALCONY', 'SALE', '부분', None),
 ('I–3', 'NEWTOWN', 'S', '지지', ('S', 'NEWTOWN')),
 ('I–4', 'NEWTOWN', 'AGEING', '지지', None),
 ('W–1', 'S', 'UNSOLD', '지지', ('S', 'UNSOLD')),
 ('W–2', 'K', 'EMPTY', '지지', ('K', 'EMPTY')),
 ('I–1', 'R', 'CONTRIB', '지지', ('R', 'CONTRIB')),
 ('I–2', 'CONTRIB', 'FAR', '지지', None),
 ('G–1', 'PASSAGE', 'FAR', '지지', ('FAR', 'PASSAGE')),
 ('G–2', 'PASSAGE', 'GATES', '지지', ('PASSAGE', 'GATES')),
 ('G–3', 'R', 'MIX', '지지', ('R', 'MIX')),
 ('G–4', 'MIX', 'GATES', '부분', None),
 ('F–4', 'KIDS', 'SPECIAL', '지지', ('KIDS', 'SPECIAL')),
 ('F–5', 'SPECIAL', 'A', '지지', None),
]

NOTES19 = {
 'N': ('STANDARD UNIT', [
  ('N–1', "The 'national housing size', 85 sq m of floor area or less, has been fixed in housing law since the 1970s. Of apartments sold since 2000, 18.1% were larger. 84 sq m units for sale: 150,176 in 2022, 89,769 in 2023 (rentals excluded).",
   'R114 · Economist 2022 · SBS Biz 2024', 'https://economist.co.kr/2022/01/13/realEstate/realEstateNormal/20220113091625586.html'),
  ('N–2', "In 2021 more than half of all subscription applications went to 84 sq m units. The size also decides who may apply: newlywed and newborn special supply in private estates covers only homes of 85 sq m or less.",
   'Economist 2021 · Easylaw (Rules on Housing Supply art. 41)', 'https://economist.co.kr/article/view/ecn202112210023'),
  ('N–3', "Converting the balcony into rooms was legalised by decree in Dec 2005, brought forward at residents' request for 78,000 homes due that winter. Extension then became a standard paid option in new sales.",
   'MOLIT 2005 · Policy Briefing 2005 · iNews24', 'https://www.korea.kr/briefing/policyBriefingView.do?newsId=100083081'),
  ('N–4', "Options are priced outside the capped sale price, so the cap does not reach them; an extension priced near KRW 100m on a KRW 500m home was reported in 2021. Whether this is general is not measured.",
   'Economist 2021', 'https://economist.co.kr/2021/05/31/realEstate/realEstateNormal/20210531060124346.html'),
 ]),
 'G': ('ESTATE BOUNDARY', [
  ('G–1', "Of 13 Seoul renewal plans passed in one year, 10 received a floor-area bonus for a public passage or an open estate. Sinbanpo 4: 10% of its 299.98% is for a passage open 24 hours.",
   'SBS Biz · Seoul Urban Planning Committee', 'https://biz.sbs.co.kr/amp/article/20000161351'),
  ('G–2', "After completion estates fence these passages. The penalty is up to one year or KRW 10m, with no recurring fine and no rule in the apartment management act. Cases: Gaepo and Banpo (2023), Godeok and Yongdu (2025); Seocho refused outer gates at Raemian One Bailey and the matter is in court (2026).",
   'Seoul Shinmun 2023 · Herald 2025 · Bizwatch 2026', 'https://m.seoul.co.kr/news/2023/11/21/20231121006006'),
  ('G–3', "Renewal adds public rental units inside the estate. Since 2021–22 Seoul requires a full social mix as a permit condition: unit numbers drawn by lottery, no separate rental blocks. In 2025 it held Jamsil Jugong 5's plan for placing rentals low and away from the river.",
   'Seoul Metropolitan Government 2022 · Hankyung 2025', 'https://www.hankyung.com/article/2025052816481'),
  ('G–4', "Divisions inside the estate persist: rental blocks with their own gates, exclusion from community facilities, rental status shown at car barriers, colour-coded unit charts shared online. SH manages 448 mixed estates, 59% of its 758 (end 2024).",
   'MTN 2026 · Segye 2022 · Newsis 2025', 'https://news.mtn.co.kr/news-detail/2026042912025994978'),
 ]),
 'I': ('INFRASTRUCTURE · NEW TOWNS', [
  ('I–1', "Renewal gives land for roads, parks and schools in return for density: Han River estates 10% (cut from 15% in 2021), Eunma 13.2%, Yeouido Sibeom 20% at 400%.",
   'Seoul Metropolitan Government · MTN 2023', 'https://news.mtn.co.kr/news-detail/2023050811050370622/share-modal'),
  ('I–2', "Seoul's standard since 2011 converts donated land into a floor-area bonus. Seminar papers (2026) note that charges are stacked: infrastructure at approval, donations tied to the bonus, then development and reconstruction levies.",
   'Seoul standard (rev. 2024) · Law Times 2026', 'https://www.lawtimes.co.kr/news/articleViewAmp.html?idxno=230975'),
  ('I–3', "The 1989 plan for two million homes built five new towns 20–25 km from Seoul, occupied 1991–93, and large land developments in Busan, Incheon, Daejeon, Gwangju and Daegu.",
   'Journal of Korean Urban Regeneration · Financial News', 'https://accesson.kr/jkurs/assets/pdf/42343/journal-1-1-0.pdf'),
  ('I–4', "Thirty years on, a 2024 special act makes them renewal sites. Pilot zones: Bundang 10,948, Ilsan 8,912, Jungdong 5,957, Pyeongchon 5,460, Sanbon 4,620 homes; moves from late 2026, wider transport upgrades in three stages.",
   'MOLIT · Newsis 2024 · New Daily 2024', 'https://www.newsis.com/view/NISX20241127_0002974552'),
 ]),
 'W': ('UNSOLD · UNOCCUPIED', [
  ('W–1', "Unsold after completion: 31,307 homes (Feb 2026), the most since 2012; 86% outside the capital region. What happens to them next is not tracked here.",
   'MOLIT housing statistics Feb 2026 · New Daily', 'https://biz.newdaily.co.kr/site/data/html/2026/03/31/2026033100001.amp.html'),
  ('W–2', "Unoccupied homes: 1.722 million, 8.5% of all housing (Nov 2025), the most since 1995; 20.6% of homes built in 2025 stood empty, including new homes not yet moved into.",
   'Statistics Korea census 2025 · Newsis · Financial News', 'https://www.newsis.com/view/NISX20260728_0003726109'),
 ]),
}
FAMILY19 = [
 ('F–4', "From 31 Mar 2025 households with a child under two get 50% of general supply in public sale homes; newlywed special supply in private estates rose from 18% to 23%; a birth after 19 Jun 2024 gives one more special-supply chance.",
  'MOLIT 2025 · Bokjiro · SBS Biz 2025', 'https://www.bokjiro.go.kr/ssis-tbu/cms/pc/news/news/1307974_1114.html'),
 ('F–5', "Homes allotted to newlywed and birth households rise from about 70,000 to 120,000 a year. With F–4 the family lines return to acquisition.",
  'SBS Biz 2025', 'https://biz.sbs.co.kr/amp/article/20000224883'),
]

def patch_notes19():
    if any(g == 'N' for g, _, _ in N.NOTES): return
    for i, (g, nm, ns) in enumerate(N.NOTES):
        if g == 'F': ns.extend(FAMILY19)
    j = [i for i, (g, _, _) in enumerate(N.NOTES) if g == 'Q'][0]
    for k, g in enumerate(['N', 'G', 'I', 'W']):
        nm, ns = NOTES19[g]; N.NOTES.insert(j + k, (g, nm, list(ns)))
    for g in NOTES19: N.URL.update({n[0]: n[3] for n in NOTES19[g][1]})
    N.URL.update({n[0]: n[3] for n in FAMILY19})
patch_notes19()

class Drawing(O12.Drawing):
    BOX = (-1500, -1330, 1480, 1150)
    def place_urban(self):
        super().place_urban()
        ST = M.STYLE
        for num, a, b, vd, new in EDGES19:
            if new is not None:
                src, k = new; r = self.place_blue(src, k)
                if r is None: continue
                s = r[2]
                f = quad(self.pos[a], self.pos[b], s if a == src else -s)
            else:
                if a not in self.pos or b not in self.pos: print('  ! 항 없음', num); continue
                fr = (0.3, 0.45, 0.6, 0.75) if num == 'F–5' else (0.14, 0.22, 0.32, 0.44)
                c, s = self.best_bend(self.pos[a], self.pos[b], (a, b), fr=fr); f = quad(self.pos[a], self.pos[b], s)
            self.blue_curve(f, a, b, ST[vd], num)
        self.labels_of([k for k in NEW19 if k in self.ids], INK)
    def build(self):
        r = super().build()
        bad = {f'>{l}</text>' for k in NEW19 for l in NAMES[k][0]}
        self.svg = [s for s in self.svg if not (s.startswith('<text class="a" x="0.0"') and any(s.endswith(b) for b in bad))]
        return r

O.Drawing = Drawing
if __name__ == '__main__':
    src = open(os.path.join(M.HERE, 'onepage11.py'), encoding='utf8').read().split("if __name__ == '__main__':")[1]
    exec(compile('if True:' + src, 'onepage11-main', 'exec'), vars(O) | {'Drawing': Drawing})
