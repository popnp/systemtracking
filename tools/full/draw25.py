#!/usr/bin/env python3
"""V25 — 24판에서:
 · Q–1(생산 · 공급 → 취득)을 휘는 곡선이 아니라 고리 10의 빈 구간(S → A)의 호로 그린다. 고리 10이 한 원으로 닫힌다.
 · 빨강을 사용자가 준 사진(닭의 볏)의 빨강으로.
 · 파란 글(코드 층)을 한국어로. 비석은 명지국제신도시.
 · 고리 17(거주 경험 → 가치관 → 선호)을 새 원으로. LOOP17=0 이면 넣지 않는다."""
import os, sys, json, math
os.environ.setdefault('NAME', 'A01_apartment_map_v25_en')
import draw24 as D24
import draw23 as D23
import draw22 as D22
import draw21 as D21
import onepage11 as O
import onepage12 as O12
import numpy as np
import model as M
from model import A, B, LW, INK, NAMES, T, F_
from PIL import ImageFont
import notes_en as N
import life
import twopage as TP

NAME = os.environ['NAME']
LOOP17 = int(os.environ.get('LOOP17', 1))

# ── 1 Q–1을 고리 10의 호로
for C in M.CIRCLES:
    if C['id'] == '10': C['seg'][6] = ('Q–1', '지지', True)

# ── 2 빨강: 닭의 볏(밝은 쪽 중앙값)
ROOSTER = os.environ.get('RED', '#C0304C')
O.RED17 = ROOSTER

# ── 3 파란 글을 한국어로
KOFONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def _kr_index():
    for i in range(12):
        try:
            f = ImageFont.truetype(KOFONT, 100, index=i)
        except Exception: break
        if 'KR' in f.getname()[0]: return i
    return 0
K100 = ImageFont.truetype(KOFONT, 100, index=_kr_index())
KOFAM = "font-family:'Noto Sans CJK KR','Space Mono',monospace"
_tw0 = D22.tw
def tw_ko(t, s):
    return K100.getlength(t) * s / 100 if any(ord(ch) > 0x2E7F for ch in t) else _tw0(t, s)
D22.tw = tw_ko
D22.CODES = [
 ('A', ['코드: 청약 가점표 (입주자모집공고)', '무주택 기간 · 부양가족 · 통장 가입 기간', '→ 점수 (84점 만점)']),
 ('LOANS', ['코드: 대출 심사 기준', '소득 · 부채 → 대출 한도 (DSR 40%)']),
 ('CONTRIB', ['코드: 기부채납 계획과 용적률 완화 (정비계획 결정도)', '공공에 내놓은 땅 → 추가 용적률']),
 ('HPEN', ['코드: 주택연금 월지급금표', '나이 · 주택 가격 → 월 지급액']),
 ('PLAN84', ['코드: 84㎡ 평면도']),
 ('ASSEMBLY', ['코드: 명지국제신도시의 비석']),
 ('RULES', ['코드: 도면의 공공보행통로,', '현장의 담장']),
 ('MIX', ['코드: 분양동과 임대동의 외관']),
 ('SCHOOLING', ['코드: 학군 지도']),
 ('ARTIC', ['코드: 내가 설계한 입면']),
]

# ── 4 고리 17: 거주 경험 → 가치관 → 선호. HOUSING PREFERENCE · DEMAND에 매달린 작은 원.
#    거주 경험은 설문의 범주 그대로(LIVED ONLY IN APARTMENTS). 선호 → 거주 경험은 기록이 없어 긋지 않는다(연한 원만).
L17 = dict(r=float(os.environ.get('R17', 220)), pd=float(os.environ.get('PD17', 5)), dir=int(os.environ.get('DIR17', -1)),
           w=[float(v) for v in os.environ.get('W17', '0.84,0.44,0.72').split(',')])
NOTES25 = [
 ('17', 'DWELLING EXPERIENCE', [
  ('17–1', "A survey of 2,000 urban adults (Sep 2023, 7-point scale) compares people who have lived only in apartments with people who have also lived in detached houses: a home's investment value 4.07 against 3.72, brand-name housing 4.50 against 4.06, the home as social status 4.35 against 3.85. One survey at one time: an association, not a cause.",
   'AURI 2023 (Seong et al.), table 3-11', 'https://www.auri.re.kr/publication/view.es?mid=a10312000000&publication_type=research&publication_id=2067'),
  ('17–2', "That these values become demand is recorded only in part. In the same survey 64.1% name an apartment as the home they would own to live in. A 2026 report finds housing other than apartments avoided as something to own, because it is seen as temporary and hard to sell.",
   'AURI 2023, p.68 · KRIHS 2026 via Newsis', 'https://www.newsis.com/view/NISX20260529_0003649849'),
 ]),
]
if LOOP17:
    NAMES.update({'APTONLY': (['LIVED ONLY', 'IN APARTMENTS'], '아파트에만 거주'),
                  'VALUES': (['INVESTMENT VALUE', '· BRAND · STATUS'], '투자 가치 · 브랜드 · 지위')})
    M.CIRCLES.append(dict(id='17', a=('HPD', None), r=(190, 400, 220), nodes=['HPD', 'APTONLY', 'VALUES'],
                          seg=[None, ('17–1', '부분', T), ('17–2', '부분', T)]))
    if not any(g == '17' for g, _, _ in N.NOTES):
        j = [i for i, (g, _, _) in enumerate(N.NOTES) if g == '16'][0] + 1
        for k, grp in enumerate(NOTES25): N.NOTES.insert(j + k, grp)
        for _, _, ns in NOTES25: N.URL.update({n[0]: n[3] for n in ns if n[3]})
    O12.LOOPNAME.update({g: nm for g, nm, _ in NOTES25})
    # 붉은 문장: 표준 평면(ix) 다음 자리. 뒤의 서수는 하나씩 밀린다.
    ORD25 = list(D23.ORD); ORD25.insert(ORD25.index('STANDARD PLAN') + 1, 'VALUES')
    ROMAN25 = D23.ROMAN + ['xiv']
    for i, row in enumerate(life.LIFE):
        if row[1] in ORD25: life.LIFE[i] = (ROMAN25[ORD25.index(row[1])],) + tuple(row[1:])
    S17 = ROMAN25[ORD25.index('VALUES')] + ' Learn to value a home as an investment, a brand, a status.'

from life import AR, CW, LHR, RED
from model import P
from draw import esc

class Drawing(D24.Drawing):
    def blue_curve(self, f, n1, n2, style, num):
        if num == 'Q–1': return                      # 이제 고리 10의 조각으로 그려진다
        return super().blue_curve(f, n1, n2, style, num)
    # 파란 글 · 획의 자리: 22판의 방식에 (1) 한글 너비 (2) 선을 지나는 자리를 더 무겁게 (3) MY INTERVENTION이 먼저 고른다
    def _spot(self, k, lines, fs, taken):
        q0 = np.array(self.pos[k]); w = max(tw_ko(l, fs) for l in lines); h = len(lines) * fs * 1.3
        R = []
        for kk in self.ids:
            q = self.pos[kk]; l = self.lab[kk]; e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
            R.append((q[0] - e[0] - 8, q[1] - e[1] - 8, q[0] + e[0] + 8, q[1] + e[1] + 8))
        R = np.array(R); SM = np.array(self.smalls); PA = np.array(self.pts); best = None
        for ang in range(0, 360, 10):
            th = math.radians(ang)
            for dist in range(90, 520, 18):
                cx, cy = q0[0] + dist * math.cos(th), q0[1] + dist * math.sin(th)
                r = (cx - w / 2 - 6, cy - h / 2 - 4, cx + w / 2 + 6, cy + h / 2 + 4)
                if r[0] < self.BOX[0] or r[2] > self.BOX[2] or r[1] < self.BOX[1] or r[3] > self.BOX[3]: continue
                hit = lambda X: ((np.minimum(X[:, 2], r[2]) > np.maximum(X[:, 0], r[0])) & (np.minimum(X[:, 3], r[3]) > np.maximum(X[:, 1], r[1]))).sum() if len(X) else 0
                nl = int(((PA[:, 0] > r[0]) & (PA[:, 0] < r[2]) & (PA[:, 1] > r[1]) & (PA[:, 1] < r[3])).sum())
                c = 5000 * hit(R) + 800 * hit(SM) + 400 * (hit(np.array(taken)) if taken else 0) + 30 * nl + dist * 0.4
                if best is None or c < best[0]: best = (c, r, cx, cy)
        return best
    def free_spot(self, k, lines, fs, taken):
        if k == 'ARTIC' and lines != ['MY INTERVENTION'] and not hasattr(self, '_mi'):
            self._mi = self._spot('ARTIC', ['MY INTERVENTION'], A * 0.8, taken)
            return self._spot(k, lines, fs, taken + [self._mi[1]])
        if lines == ['MY INTERVENTION'] and hasattr(self, '_mi'): return self._mi
        return self._spot(k, lines, fs, taken)
    # 고리 17의 붉은 문장: 원의 위쪽 바깥을 따라 (다른 붉은 글과 같은 크기 · 같은 방식)
    def arc_sentence(self):
        ci = [i for i, C in enumerate(M.CIRCLES) if C['id'] == '17'][0]; cx, cy, r = self.g['cc'][ci]
        R0 = self.label_rects(); SM = np.array(self.smalls); PA = self.pts_arr(); HS = AR * 0.42; best = None
        def rows_of(nl):
            ws = S17.split(' ')
            if nl == 1: return [S17]
            b = None
            for i in range(1, len(ws)):
                a_, b_ = ' '.join(ws[:i]), ' '.join(ws[i:])
                if len(a_) > len(b_): continue           # 바깥 줄(위)이 더 짧게
                if b is None or abs(len(a_) - len(b_)) < b[0]: b = (abs(len(a_) - len(b_)), [a_, b_])
            return b[1]
        for nl in (1, 2):
            rows = rows_of(nl)
            for Rin in range(int(r) + 40, int(r) + 180, 6):
                for a0 in range(-24, 25, 3):
                    G = []
                    for j, l in enumerate(rows):
                        Rr = Rin + (nl - 1 - j) * LHR; da = math.degrees(CW / Rr)
                        G.append([(P(a0 + (i - (len(l) - 1) / 2) * da, Rr, (cx, cy)), a0 + (i - (len(l) - 1) / 2) * da, ch) for i, ch in enumerate(l)])
                    X = np.array([g[0][0] for row in G for g in row]); Y = np.array([g[0][1] for row in G for g in row])
                    hl = ((R0[:, 0][None] - 9 < X[:, None]) & (R0[:, 2][None] + 9 > X[:, None]) & (R0[:, 1][None] - 12 < Y[:, None]) & (R0[:, 3][None] + 12 > Y[:, None])).any(1).sum()
                    hs = ((SM[:, 0][None] - 6 < X[:, None]) & (SM[:, 2][None] + 6 > X[:, None]) & (SM[:, 1][None] - 6 < Y[:, None]) & (SM[:, 3][None] + 6 > Y[:, None])).any(1).sum() if len(SM) else 0
                    cr = sum(int(((np.abs(PA[:, 0] - x) < HS + 3) & (np.abs(PA[:, 1] - y) < HS + 3)).any()) for x, y in zip(X, Y))
                    c = 1000 * (hl + hs) + 110 * cr + 1.5 * (Rin - r) + (60 if nl == 2 else 0) + 2 * abs(a0) + 3.0 * max(0, -(Y.min()) - 1300)
                    if best is None or c < best[0]: best = (c, G, nl, Rin, a0, int(hl + hs), cr)
        c, G, nl, Rin, a0, nh, cr = best
        body = []; boxes = []
        for row in G:
            for (x, y), a, ch in row:
                if ch != ' ': body.append(f'<text transform="translate({x:.1f} {y:.1f}) rotate({a:.1f})" y="{AR * 0.34:.1f}">{esc(ch)}</text>')
            for i in range(0, len(row), 4):
                xs = [g[0][0] for g in row[i:i + 4]]; ys = [g[0][1] for g in row[i:i + 4]]; boxes.append((min(xs) - HS, min(ys) - HS, max(xs) + HS, max(ys) + HS))
        self.svg.append(f'<g text-anchor="middle" style="font-family:\'Space Mono\',monospace;font-size:{AR:.2f}px;fill:{RED}">' + ''.join(body) + '</g>')
        self.smalls += boxes
        print(f'  붉은 17: 줄 {nl} 반지름 {Rin} 기울기 {a0} 비용 {c:.0f} | 글자·번호와 겹침 {nh} 선과 겹친 글자 {cr}')
    def red_notes(self):
        if LOOP17: self.arc_sentence()
        super().red_notes()
    def build(self):
        r = super().build()
        blue = f'fill:{D22.CODEBLUE}'
        self.svg = [s.replace("font-family:'Space Mono',monospace", KOFAM) if (isinstance(s, str) and s.startswith('<text') and blue in s) else s for s in self.svg]
        return r

def make():
    best = json.load(open(f'{M.HERE}/best_v23.json'))[0]
    Drawing.GUIDE = 0; Drawing.ORDER = D22.ORDER
    x = list(best['x']); nb = sum(1 for e in M.EXTRAS if e[4]); ij = len(x) - nb
    if abs(x[ij]) < 0.05: x[ij] = 0.16
    variant = best['variant']
    if LOOP17:                                       # 새 원의 값(반지름 · 기울기 · 항 사이)을 원들의 값 끝에 끼운다. 다른 자리는 그대로.
        x[ij:ij] = [L17['r'], L17['pd']] + L17['w']
        variant = dict(variant, dir=dict(variant['dir'], **{'17': L17['dir']}))
    d = Drawing(variant, x, N.URL).build()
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
    D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.NAME = NAME; D21.CODE_LEGEND = True
    D21.page1(d, mode='map', out=f'{O.OUT}/{NAME}_map.svg')
