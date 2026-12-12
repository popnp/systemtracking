#!/usr/bin/env python3
"""A-01 아파트 시스템 지도 — 원형 배치 생성기
입력 : /home/claude/site/data.json  (기존 지도 133노드 + 루프 근거 164건 + 끊기는 조건)
출력 : circ/out/apartment-circular.svg, circ/out/placed.json (일대일 대조용)

구조
  중심 고리 = 아파트. 고리의 호 네 개 = 소유 · 구매 · 공급 · 재고.
  루프 = 원. 루프의 단계가 소유/구매/공급/재고이면 그 원은 고리의 해당 호에 닿는다.
  두 호를 지나는 루프(02, 03)는 고리를 가로지르고, 닿지 않는 루프(01)는 떨어져 있다.
  선 = 판정. 실선 지지 / 파선 부분 / 열린 끝 자료 없음.
"""
import json, math, re, sys, html, os
import numpy as np
from PIL import ImageFont

SRC = '/home/claude/site/data.json'
OUT = '/home/claude/circ/out'
os.makedirs(OUT, exist_ok=True)
D = json.load(open(SRC, encoding='utf8'))
N = {n['id']: n for n in D['nodes']}
LEG = {n['id']: n for n in D['nodes'] if n.get('kind') in ('node', 'insight', 'hub')}
LINK = {}
for e in D['edges']:
    if e.get('g') == 'loop' and re.fullmatch(r'L\d\de\d', e['id']):
        LINK[(e['loop'], int(e['id'][4:]))] = e
LOOPMETA = {l['id']: l for l in D['loops']}

# ------------------------------------------------------------------ 글자 재기
FD = '/usr/share/fonts/opentype/noto/'
_fonts = {}
def _font(fam, wt):
    k = (fam, wt)
    if k not in _fonts:
        f = {('sans', 'regular'): 'NotoSansCJK-Regular.ttc', ('sans', 'medium'): 'NotoSansCJK-Medium.ttc',
             ('sans', 'bold'): 'NotoSansCJK-Bold.ttc', ('serif', 'regular'): 'NotoSerifCJK-Regular.ttc',
             ('serif', 'semibold'): 'NotoSerifCJK-SemiBold.ttc'}[k]
        _fonts[k] = ImageFont.truetype(FD + f, 100, index=1)
    return _fonts[k]

INK, INK2, GR, GR2, ACC = '#141414', '#2b2b2b', '#6f6f6f', '#9a9a9a', '#b8432b'
#        fam     weight      size  color  line-height
ST = {
    'apt':   ('sans', 'bold', 168, INK, 1.0),
    'aptko': ('sans', 'regular', 70, INK, 1.0),
    'hub':   ('sans', 'bold', 124, INK, 1.0),
    'hubs':  ('sans', 'regular', 24, GR, 1.3),
    'lt':    ('sans', 'bold', 76, INK, 1.12),
    'len':   ('sans', 'regular', 23, GR, 1.3),
    'lvd':   ('sans', 'bold', 30, INK, 1.3),
    'lcl':   ('sans', 'regular', 15.5, INK2, 1.42),
    'step':  ('sans', 'bold', 54, INK, 1.12),
    'tail':  ('sans', 'bold', 46, INK, 1.12),
    'rn':    ('sans', 'bold', 29, INK, 1.2),
    'rns':   ('sans', 'regular', 15, GR, 1.3),
    'bh':    ('sans', 'bold', 15.5, INK, 1.4),
    'fig':   ('sans', 'bold', 17, INK, 1.36),
    'claim': ('sans', 'regular', 15, INK2, 1.42),
    'figs':  ('sans', 'bold', 15, INK, 1.42),
    'src':   ('sans', 'regular', 11.5, GR, 1.4),
    'note':  ('sans', 'regular', 12.5, GR, 1.45),
    'brk':   ('sans', 'medium', 15, INK, 1.42),
    'gt':    ('sans', 'bold', 17, INK, 1.36),
    'gl':    ('sans', 'regular', 15, INK2, 1.42),
    'tr':    ('sans', 'regular', 12, '#4a4a4a', 1.42),
    'ins':   ('serif', 'semibold', 17.5, INK, 1.4),
    'insl':  ('serif', 'regular', 15.5, INK2, 1.5),
    'ct':    ('sans', 'bold', 34, INK, 1.2),
    'acc':   ('sans', 'bold', 17, ACC, 1.36),
    'accl':  ('sans', 'regular', 15, ACC, 1.42),
    'ttl':   ('serif', 'regular', 150, INK, 1.0),
    'sub':   ('sans', 'regular', 40, INK2, 1.3),
    'meta':  ('sans', 'regular', 26, GR, 1.4),
    'leg':   ('sans', 'regular', 26, INK2, 1.4),
    'legb':  ('sans', 'bold', 30, INK, 1.4),
    'x':     ('sans', 'regular', 13, GR, 1.35),
    'cap':   ('sans', 'medium', 12.5, GR, 1.4),
    'ct2':   ('sans', 'bold', 23, INK, 1.25),
    'tag':   ('sans', 'bold', 17, INK, 1.2),
}
def TW(t, s):
    fam, wt, sz = ST[s][:3]
    return _font(fam, wt).getlength(t) * sz / 100.0
def LH(s): return ST[s][2] * ST[s][4]

def wrap(text, s, width):
    out = []
    for para in str(text).split('\n'):
        cur = ''
        for w in para.split(' '):
            t = (cur + ' ' + w) if cur else w
            if TW(t, s) <= width: cur = t; continue
            if cur: out.append(cur); cur = ''
            while TW(w, s) > width:
                k = len(w)
                while k > 1 and TW(w[:k], s) > width: k -= 1
                out.append(w[:k]); w = w[k:]
            cur = w
        if cur: out.append(cur)
    return out or ['']

# ------------------------------------------------------------------ 블록 (글 덩어리)
class Block:
    def __init__(self, kind, key, width):
        self.kind, self.key, self.cw = kind, key, width
        self.items = []          # each: dict(rows=[(style,text)], href, h, gap)
        self.cols = 1; self.w = width; self.h = 0; self.rect = None; self.anchor = None
        self.loop = None; self.align = 'start'; self.ids = []; self.lead = True
    def add(self, segs, href=None, gap=11, ident=None):
        rows = []
        for s, t in segs:
            if t is None or str(t).strip() == '': continue
            for ln in wrap(str(t).strip(), s, self.cw): rows.append((s, ln))
        if not rows: return
        h = sum(LH(s) for s, _ in rows)
        self.items.append(dict(rows=rows, href=href, h=h, gap=gap))
        if ident: self.ids.append(ident)
    def finish(self, cols=1, colgap=30):
        self.cols = cols; self.colgap = colgap
        tot = sum(i['h'] + i['gap'] for i in self.items)
        if cols == 1:
            self.colsplit = [self.items]; self.h = max(1, tot - (self.items[-1]['gap'] if self.items else 0))
        else:
            target = tot / cols; cur = []; acc = 0; sp = []
            for it in self.items:
                if acc + (it['h'] + it['gap']) / 2 > target and len(sp) < cols - 1 and cur:
                    sp.append(cur); cur = []; acc = 0
                cur.append(it); acc += it['h'] + it['gap']
            sp.append(cur); self.colsplit = sp
            self.h = max(sum(i['h'] + i['gap'] for i in c) - c[-1]['gap'] for c in sp)
        self.w = self.cw * len(self.colsplit) + colgap * (len(self.colsplit) - 1)
        return self

def esc(t): return html.escape(str(t), quote=True)

# ------------------------------------------------------------------ 기하
W = 9500; CX = CY = W / 2; R0 = 1780; RAPT = 360; RMAX = W / 2 - 235
def P(theta, rho, c=(CX, CY)):
    t = math.radians(theta); return (c[0] + rho * math.sin(t), c[1] - rho * math.cos(t))
def ang_of(p, c=(CX, CY)):
    return math.degrees(math.atan2(p[0] - c[0], -(p[1] - c[1]))) % 360
def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
def unit(a, b):
    d = dist(a, b); return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
def norm(v):
    d = math.hypot(*v) or 1; return (v[0] / d, v[1] / d)

SPEC = [
 dict(id='L08', ko='정치', en='POLITICS', theta=234, kind='kiss', r=700, dir=1,
      nodes=[('H', 180, '수혜 집단 · 이해관계', '소유'), ('S2', -62, '공급 · 개발 요구', None), ('S3', 8, '정치적 공약', None), ('S4', 80, '정책 · 개발사업', None)],
      tails=[('T', '주택 · 부동산 문제', 'S2', 1)],
      links=[(2, 'S2', 'S3'), (3, 'S3', 'S4'), (4, 'S4', 'H'), (5, 'H', 'S2')]),
 dict(id='L02', ko='세대 · 자산 이전', en='INHERITANCE', theta=270, kind='cut', r=740, delta=12.5, dir=1,
      nodes=[('HA', None, '부모의 아파트 소유', '소유'), ('S2', -58, '자산가치 상승', None), ('S3', 58, '증여 · 상속', None), ('HB', None, '자녀의 주택 구매', '구매')],
      links=[(1, 'HA', 'S2'), (2, 'S2', 'S3'), (3, 'S3', 'HB'), (4, 'HB', 'HA')]),
 dict(id='L01', ko='교육', en='EDUCATION', theta=306, kind='float', r=660, gap=170, dir=1,
      nodes=[('S1', -128, '학군지 거주', None), ('S2', -45, '교육환경 접근', None), ('S3', 45, '상위 대학 진학', None), ('S4', 128, '직업 · 소득', None)],
      links=[(1, 'S1', 'S2'), (2, 'S2', 'S3'), (3, 'S3', 'S4'), (4, 'S4', 'S1')]),
 dict(id='L09', ko='문화 · 선망', en='CULTURE', theta=342, kind='kiss', r=700, dir=1,
      nodes=[('S1', 92, '아파트 선망', None), ('H', 180, '구매', '구매'), ('S3', -92, '성공의 표상', None), ('S4', -10, '광고 · 미디어', None)],
      links=[(2, 'S1', 'H'), (3, 'H', 'S3'), (4, 'S3', 'S4'), (5, 'S4', 'S1')], nodeev={'S1': 1}),
 dict(id='L10', ko='건축설계', en='ARCHITECTURAL DESIGN', theta=18, kind='kiss', r=700, dir=1,
      nodes=[('H', 180, '상품으로 수용 · 청약', '구매'), ('S2', -62, '주동 배치 · 형태', None), ('S3', 8, '거대한 연속 입면', None), ('S4', 80, '시각적 분절', None)],
      tails=[('T', '남향 선호', 'S2', 2), ('C', '남향 외의 원인', 'S3', None)],
      links=[(3, 'S2', 'S3'), (4, 'S3', 'S4'), (5, 'S4', 'H'), (6, 'H', 'S2')], nodeev={'T': 1}),
 dict(id='L05', ko='금융', en='FINANCE', theta=54, kind='kiss', r=700, dir=1,
      nodes=[('H', 180, '아파트 구매', '구매'), ('S2', -78, '주택 관련 대출', None), ('S3', 0, '금융기관 수익', None), ('S4', 78, '주택금융 공급 유인', None)],
      links=[(1, 'H', 'S2'), (2, 'S2', 'S3'), (3, 'S3', 'S4'), (4, 'S4', 'H')]),
 dict(id='L07', ko='재정', en='PUBLIC FINANCE', theta=90, kind='kiss', r=700, dir=1,
      nodes=[('H', 180, '개발 · 거래 · 보유', '경계'), ('S2', -78, '조세 수입', None), ('S3', 0, '공공투자', None), ('S4', 78, '입지 가치 변화', None)],
      links=[(1, 'H', 'S2'), (2, 'S2', 'S3'), (3, 'S3', 'S4'), (4, 'S4', 'H')]),
 dict(id='L06', ko='건설산업', en='CONSTRUCTION INDUSTRY', theta=126, kind='kiss', r=700, dir=1,
      nodes=[('H', 180, '아파트 공급', '공급'), ('S2', -78, '건설 · 개발사업 수익', None), ('S3', 0, '주택사업 의존', None), ('S4', 78, '신규 수주', None)],
      links=[(1, 'H', 'S2'), (2, 'S2', 'S3'), (3, 'S3', 'S4'), (4, 'S4', 'H')]),
 dict(id='L04', ko='도시의 유형 수렴', en='URBAN CONVERGENCE', theta=162, kind='kiss', r=700, dir=1,
      nodes=[('JB', None, '정비사업', None), ('H', 180, '아파트 공급', '공급'), ('S4', -52, '주변 개발 기대', None)],
      tails=[('T', '저층 주거지 · 비아파트', 'JB', 1)],
      links=[(2, 'JB', 'H'), (3, 'H', 'S4'), (4, 'S4', 'JB')]),
 dict(id='L03', ko='재건축', en='RECONSTRUCTION', theta=198, kind='cut', r=740, delta=12.5, dir=-1,
      nodes=[('HA', None, '아파트 재고', '재고'), ('S2', 40, '노후화', None), ('JB', None, '정비사업', None), ('HB', None, '더 많은 아파트', '공급')],
      links=[(1, 'HA', 'S2'), (2, 'S2', 'JB'), (3, 'JB', 'HB'), (4, 'HB', 'HA')]),
]
LP = {s['id']: s for s in SPEC}
for s in SPEC:
    th, r = s['theta'], s['r']
    if s['kind'] == 'kiss': s['D'] = R0 + r
    elif s['kind'] == 'float': s['D'] = R0 + r + s['gap']
    else:
        dl = math.radians(s['delta'])
        s['D'] = R0 * math.cos(dl) + math.sqrt(r * r - (R0 * math.sin(dl)) ** 2)
    s['C'] = P(th, s['D']); s['u'] = unit((CX, CY), s['C'])
# L04가 L03에 정비사업 한 점에서 접하도록 반지름을 푼다
l3, l4 = LP['L03'], LP['L04']
lo, hi = 400, 900
for _ in range(60):
    mid = (lo + hi) / 2; c4 = P(l4['theta'], R0 + mid)
    if dist(c4, l3['C']) > l3['r'] + mid: lo = mid
    else: hi = mid
l4['r'] = (lo + hi) / 2; l4['D'] = R0 + l4['r']; l4['C'] = P(l4['theta'], l4['D']); l4['u'] = unit((CX, CY), l4['C'])
JB = (l3['C'][0] + l3['r'] * unit(l3['C'], l4['C'])[0], l3['C'][1] + l3['r'] * unit(l3['C'], l4['C'])[1])

def rel_angle(s, p):          # 원 위의 점 p의 상대각 (바깥쪽 = 0, 시계 방향 +)
    return (ang_of(p, s['C']) - s['theta'] + 180) % 360 - 180
def node_pos(s, a): return P(s['theta'] + a, s['r'], s['C'])
for s in SPEC:
    nd = {}
    for key, a, label, hub in s['nodes']:
        if key == 'JB': a = rel_angle(s, JB)
        if s['kind'] == 'cut' and key in ('HA', 'HB'):
            # 02: HA는 08쪽(반시계), HB는 01쪽(시계).  03: HA(재고)는 08쪽(시계), HB(공급)는 04쪽(반시계)
            sign = {'L02': {'HA': -1, 'HB': 1}, 'L03': {'HA': 1, 'HB': -1}}[s['id']][key]
            a = rel_angle(s, P(s['theta'] + sign * s['delta'], R0))
        nd[key] = dict(key=key, a=a, label=label, hub=hub, p=node_pos(s, a), loop=s['id'])
    s['nd'] = nd
# 꼬리(바깥에서 들어오는 항)
for s in SPEC:
    s['tl'] = {}
    for key, label, tgt, ln in s.get('tails', []):
        tp = s['nd'][tgt]['p']; n = unit(s['C'], tp)
        if tgt == 'JB': v = unit((CX, CY), tp); L = 560
        else: v = norm((n[0] + 0.35 * s['u'][0], n[1] + 0.35 * s['u'][1])); L = 330
        s['tl'][key] = dict(key=key, label=label, tgt=tgt, ln=ln, p=(tp[0] + v[0] * L, tp[1] + v[1] * L), v=v, loop=s['id'])

# 이웃 원끼리 겹치지 않는지 확인 (L03–L04만 접함)
for i, a in enumerate(SPEC):
    for b in SPEC[i + 1:]:
        g = dist(a['C'], b['C']) - a['r'] - b['r']
        if g < 30: print('  원 간격', a['id'], b['id'], round(g, 1))

# 고리의 호
def ring_theta(lid, key): return ang_of(LP[lid]['nd'][key]['p'])
ARCS = {
    '소유': (ring_theta('L08', 'H') - 11, ring_theta('L02', 'HA') + 4),
    '구매': (ring_theta('L02', 'HB') - 4, 88.6),
    '공급': (91.4, ring_theta('L03', 'HB') + 4),
    '재고': (ring_theta('L03', 'HA') - 4, ring_theta('L03', 'HA') + 9),
}
HUBLAB = {'소유': 246, '구매': 0, '공급': 141, '재고': 214}

# ------------------------------------------------------------------ 자료 배정 (기존 133노드)
ASSIGN = {
 ('L01', 'S1'): ['SCHPREM'], ('L01', 'S2'): ['SCHOOLNET'],
 ('L02', 'HA'): ['PAR', 'AP'], ('L02', 'S2'): ['SP', 'WI', 'A', 'LV0'], ('L02', 'S3'): ['INH', 'INHERIT'],
 ('L03', 'S2'): ['AGE', 'U6'], ('L03', 'HA'): ['U3', 'U7'], ('L03', 'JB'): ['DESIG', 'AM'],
 ('L04', 'T'): ['U70', 'U96', 'U11', 'I9'],
 ('L05', 'S2'): ['RC', 'HD', 'NWLOAN', 'HAI'], ('L05', 'S3'): ['BANKINT', 'AF'], ('L05', 'S4'): ['RW', 'LS', 'GC', 'I2'],
 ('L06', 'S2'): ['CI', 'AC', 'SUBCON', 'WAGE'], ('L06', 'S3'): ['AD'],
 ('L07', 'H'): ['ACQ_PAYER', 'HOLD_PAYER', 'SELLER', 'LANDLORD', 'DEVELOPER'],
 ('L07', 'S3'): ['BUDGET', 'PI', 'INFRA', 'GRANT', 'LOCALDEP', 'I12'],
 ('L07', 'S4'): ['LANDVALUE', 'DEMAND', 'NEXTDEV'],
 ('L08', 'S4'): ['REG', 'AG'], ('L08', 'H'): ['AO'],
 ('L09', 'H'): ['U4', 'NWHOME'], ('L09', 'S3'): ['TYPE', 'GATE'],
 ('L10', 'S2'): ['STD'], ('L10', 'H'): ['AB'],
}
EXTRA = {  # 단계에 붙는 두 번째 묶음 (제목 있는 보조 자료)
 ('L02', 'S2', '노후의 자산'): ['OWN', 'OLDRE', 'OLDPOV', 'HPEN', 'I7'],
 ('L09', 'S3', '분양 뒤의 생활 · 관리'): ['MFEE', 'MHH', 'COUNCIL', 'AL', 'I8'],
 ('L07', 'S2', '세수의 규모'): ['TX', 'TT', 'HT', 'I3'],
 ('L07', 'S2', '주택분 세목'): ['HACQ', 'HPROP', 'HNP', 'PTOT', 'ACQTOT', 'DEVLEVY', 'TAXCAVEAT'],
 ('L07', 'S2', '세수의 구조'): ['LOCAL_TAX', 'NATIONAL_TAX', 'LEVY', 'TAXEXP', 'TAXRELIEF'],
}
MEMO = {   # 사용자의 기존 메모(A-01 원형 스터디 PDF)에만 있던 항목
 'M_GARAK1': dict(title='가락시영 → 헬리오시티', lines=['6,600 → 9,510가구 · +44%'], src='기존 메모 (원형 스터디) · 원문 확인 필요'),
 'M_GARAK2': dict(title='학교 신설 계획', lines=['학생 증가에 대응한 학교 신설 계획', '학교용지 12,705㎡ (2013 협약)', '학교 건축비 계획 363억 원 (2017 자료)'],
                  src='서울시교육청 2018년도 계획안 · 기존 메모 · 원문 확인 필요'),
 'M_BLANK': dict(title='정비사업표의 빈칸', lines=['가옥주 · 세입자 수 칸 공란 (두 사례)', '실제 재정착 인원은 자료 미확인'],
                 src='서울시 정비사업표 2022.09.30 · 기존 메모 · 원문 확인 필요'),
}
CLUSTERS = [  # 중심부: 여러 고리에 걸리는 사례와 기록  (이름, 씨앗 각도, 씨앗 반지름, 항목, 닿는 고리점, 단 수)
 ('둔촌주공 재건축', 150, 820, ['UNITS', 'LAND', 'MEM', 'VAL', 'CC', 'STOP', 'PFL', 'LENDERS', 'ABSTB', 'COSTSTEP', 'SHAREFEE',
                          'CASHOUT', 'GENSALE', 'GUAR', 'NEWRES', 'SOCIAL', 'PUBLIC_HOUSING', 'I10'],
  [('L03', 'HB'), ('L06', 'H'), ('L05', 'H')], 3),
 ('가락시영 재건축', 193, 1000, ['M_GARAK1', 'FAR', 'M_GARAK2'], [('L03', 'HB')], 1),
 ('재건축 이주비 금융', 98, 880, ['MOVELOAN', 'BUILDERLEND', 'MOVEVOL'], [('L05', 'H'), ('L06', 'H'), ('L03', 'HB')], 1),
 ('공급에 관한 기록', 122, 1200, ['RD', 'START', 'I5'], [('L06', 'H'), ('L04', 'H')], 1),
 ('전세보증금과 손실', 42, 860, ['JD', 'AR', 'JDLOSS', 'LHSTEP', 'LHBUY', 'GAPSTOCK', 'HUGPAY'], [('L05', 'H'), ('L08', 'H')], 2),
 ('가계 구매 자금', 318, 980, ['SALE', 'SALEPROC', 'HOI', 'JDINHERIT', 'I1'], [('L02', 'HB')], 1),
 ('가족 · 출산', 275, 830, ['NWOWN', 'NWKIDS', 'BIR', 'I4', 'I6'], [('L02', 'HB'), ('L02', 'HA')], 1),
 ('기존 거주자 · 결정권 없는 자리', 232, 880, ['AT', 'TENANTCOMP', 'ORIG', 'RENT', 'M_BLANK', 'I11', 'I13'], [('L03', 'HA'), ('L04', 'H')], 2),
]
seen = {}
def _mark(i, where):
    assert i not in seen, (i, where, seen[i]); seen[i] = where
for k, v in ASSIGN.items():
    for i in v: _mark(i, k)
for k, v in EXTRA.items():
    for i in v: _mark(i, k)
for c in CLUSTERS:
    for i in c[3]: _mark(i, c[0])
_mark('H', 'center')
missing = [i for i in LEG if i not in seen]
assert not missing, missing
for i in seen: assert i in LEG or i in MEMO, i

# 끊기는 조건 → 어느 연결 위에서 끊기는가
BRKMAP = {
 'L01': [1, 4, 1, 3], 'L02': [2, 1, 3], 'L03': [4, 2, 3], 'L04': [2, 2, 4, 3], 'L05': [4, 1, 4],
 'L06': [1, 2, 4, 3], 'L07': [1, 2, 2, 4], 'L08': [3, 1, 2, 2, 4, 4, 5], 'L09': [2, 2, 3], 'L10': [6, 2, 5],
}
for k, v in BRKMAP.items(): assert len(v) == len(N[k + 'BRK']['brk']), k

# 기존 지도의 이전(자금·가치·비용·권한) 선은 글로 남긴다
TRANS = {}
for e in D['edges']:
    if e.get('g') in ('money', 'val', 'cost', 'pow'):
        TRANS.setdefault(e['a'], []).append(e)
INS_OF = {}
for e in D['edges']:
    if e.get('g') == 'ins':
        a, b = e['a'], e['b']
        k, o = (a, b) if N[a]['kind'] == 'insight' else (b, a)
        INS_OF.setdefault(k, []).append(o)
VTAG = {'check': '원문 미확인', 'nodata': '수치 없음', 'study': '연구 1건', 'concept': '구조 · 수치 없음'}

def leg_item(b, i):
    if i in MEMO:
        m = MEMO[i]; b.add([('gt', m['title'])] + [('gl', l) for l in m['lines']] + [('src', m['src'])], ident=i); return
    n = LEG[i]
    if n['kind'] == 'insight':
        segs = [('ins', n['title'])] + [('insl', l) for l in n['lines']]
        if i in INS_OF: segs.append(('src', '근거 — ' + ' · '.join(LEG[o]['title'] for o in INS_OF[i])))
        b.add(segs, ident=i, gap=14); return
    segs = [('gt', n['title'])] + [('gl', l) for l in n.get('lines', [])]
    tag = VTAG.get(n.get('verify'))
    segs.append(('src', (n.get('src') or '') + (' · ' + tag if tag else '')))
    for e in TRANS.get(i, []):
        segs.append(('tr', '→ ' + N[e['b']]['title'] + (' : ' + e['l'] if e.get('l') else '') + ' 〔' + e['kind'] + '〕'))
    b.add(segs, href=(n.get('urls') or [None])[0], ident=i)

def ev_item(b, v, ident):
    meta = ' · '.join(x.strip() for x in (v.get('scope', ''), v.get('source', '')) if x and x.strip())
    if v.get('checked'): meta += ('  ' if meta else '') + '[' + v['checked'] + ']'
    f = (v.get('figure', '') or '').strip()
    if f and len(f) <= 26 and re.search(r'없음|미기재', f) and not re.search(r'\d', f):   # '수치 없음'은 굵은 숫자 자리에 두지 않는다
        meta = f + (' · ' + meta if meta else ''); f = ''
    b.add([('fig' if len(f) <= 40 else 'figs', f), ('claim', v.get('claim', '')), ('src', meta)], href=v.get('url') or None, ident=ident)

NEV = 0; EVIDS = []
def link_block(lid, n, width=400):
    global NEV
    e = LINK[(lid, n)]
    b = Block('ev', (lid, n), width); b.loop = lid
    b.add([('bh', f"{lid[1:]}–{n}  {e['verdict']} · {e['rel']}")], gap=7)
    for k, v in enumerate(e['ev']):
        ev_item(b, v, f'{lid}e{n}#{k}'); NEV += 1
    if e.get('note'): b.add([('note', '한계 — ' + e['note'])], ident=f'{lid}e{n}#note')
    return b.finish(cols=2 if len(e['ev']) >= 6 else 1)

def nodeev_block(lid, n, width=400):
    global NEV
    nd = N[f'{lid}S1']
    b = Block('ev', (lid, n), width); b.loop = lid
    b.add([('bh', f"{lid[1:]}–{n}  {nd.get('verdict', '')}")], gap=7)
    for k, v in enumerate(nd['ev']):
        ev_item(b, v, f'{lid}e{n}#{k}'); NEV += 1
    if nd.get('note'): b.add([('note', '한계 — ' + nd['note'])], ident=f'{lid}e{n}#note')
    return b.finish(cols=2 if len(nd['ev']) >= 6 else 1)

def brk_block(lid, idxs, width=380, head='끊기는 조건', src=None):
    src = src or N[lid + 'BRK']['brk']
    b = Block('brk', (lid, tuple(idxs)), width); b.loop = lid
    b.add([('bh', head)], gap=7)
    for i in idxs:
        c = src[i]; segs = [('brk', '✕ ' + c['condition'])]
        b.add(segs, gap=4, ident=f'{lid}{"C" if src is not N[lid + "BRK"]["brk"] else "B"}{i}')
        for v in c['ev']:
            t = ' · '.join(x.strip() for x in (v.get('figure', ''), v.get('claim', ''), v.get('scope', ''), v.get('source', '')) if x and x.strip())
            if v.get('checked'): t += '  [' + v['checked'] + ']'
            b.add([('src', t)], href=v.get('url') or None, gap=4)
        b.items[-1]['gap'] = 12
    return b.finish()

def group_block(ids, width=370, title=None, cols=1, cap=None, tstyle='ct'):
    b = Block('grp', tuple(ids), width)
    if title: b.add([(tstyle, title)], gap=12)
    if cap: b.add([('cap', cap)], gap=7)
    for i in ids: leg_item(b, i)
    return b.finish(cols=cols)

# ------------------------------------------------------------------ 배치기
RECTS = np.zeros((0, 4)); PAD = 16
def add_rect(r, pad=0):
    global RECTS
    RECTS = np.vstack([RECTS, [r[0] - pad, r[1] - pad, r[2] + pad, r[3] + pad]])
    return len(RECTS) - 1
def hits(r, pad=PAD):
    if len(RECTS) == 0: return False
    return bool(np.any((r[0] - pad < RECTS[:, 2]) & (r[2] + pad > RECTS[:, 0]) & (r[1] - pad < RECTS[:, 3]) & (r[3] + pad > RECTS[:, 1])))
def seg_hits(a, b, skip=()):
    n = max(2, int(dist(a, b) / 10)); ts = np.linspace(0.04, 0.96, n)
    xs = a[0] + (b[0] - a[0]) * ts; ys = a[1] + (b[1] - a[1]) * ts
    R = RECTS
    m = (xs[:, None] > R[None, :, 0]) & (xs[:, None] < R[None, :, 2]) & (ys[:, None] > R[None, :, 1]) & (ys[:, None] < R[None, :, 3])
    for k in skip: m[:, k] = False
    return bool(m.any())
def dmin_rect(c, r):
    dx = max(r[0] - c[0], 0, c[0] - r[2]); dy = max(r[1] - c[1], 0, c[1] - r[3]); return math.hypot(dx, dy)
def dmax_rect(c, r):
    return max(dist(c, q) for q in ((r[0], r[1]), (r[2], r[1]), (r[0], r[3]), (r[2], r[3])))
O = (CX, CY)
WEDGE = 18.2; WCUR = [18.2]; CTRMAX = [R0 - 56]
def region_ok(r, mode, lid):
    if mode == 'in':
        s = LP[lid]; return dmax_rect(s['C'], r) <= s['r'] - 34 and (s['kind'] != 'cut' or dmin_rect(O, r) >= R0 + 40)
    if mode == 'ctr':
        if dmax_rect(O, r) > CTRMAX[0] or dmin_rect(O, r) < RAPT - 10: return False
        return all(dmin_rect(s['C'], r) >= s['r'] + 36 for s in SPEC if s['kind'] == 'cut')
    if dmax_rect(O, r) > RMAX or dmin_rect(O, r) < R0 + 50: return False
    if not all(dmin_rect(s['C'], r) >= s['r'] + 38 for s in SPEC): return False
    if lid:
        for q in ((r[0], r[1]), (r[2], r[1]), (r[0], r[3]), (r[2], r[3])):
            da = (ang_of(q) - LP[lid]['theta'] + 180) % 360 - 180
            if abs(da) > WCUR[0]: return False
    return True

CAND = sorted(((d, s) for d in range(0, 2300, 24) for s in range(-900, 901, 40)), key=lambda t: t[0] + 0.5 * abs(t[1]))
GRID = sorted(((dx, dy) for dx in range(-1700, 1701, 36) for dy in range(-1700, 1701, 36)), key=lambda t: t[0] ** 2 + t[1] ** 2)
PLACED = []; FAILS = []
def _commit(b, r, anchor, cx):
    b.rect = r; b.anchor = anchor; b.ri = add_rect(r)
    b.align = 'end' if (anchor and cx < anchor[0] - b.w * 0.3 and b.cols == 1) else 'start'
    PLACED.append(b); return True
def place(b, anchor, v, mode, lid=None, dmin=30):
    w, h = b.w, b.h; px, py = -v[1], v[0]
    ext = abs(v[0]) * w / 2 + abs(v[1]) * h / 2
    for d, s in CAND:
        if d < dmin: continue
        cx = anchor[0] + v[0] * (d + ext) + px * s; cy = anchor[1] + v[1] * (d + ext) + py * s
        r = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        if not region_ok(r, mode, lid) or hits(r): continue
        return _commit(b, r, anchor, cx)
    return False
def place_near(b, seed, mode, lid=None, anchor=None):
    w, h = b.w, b.h
    for dx, dy in GRID:
        cx, cy = seed[0] + dx, seed[1] + dy
        r = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        if not region_ok(r, mode, lid) or hits(r): continue
        return _commit(b, r, anchor, cx)
    return False
def place_any(b, anchor, n, lid, prefer):
    s = LP[lid]; u = s['u']
    vout = norm((n[0] + 1.1 * u[0], n[1] + 1.1 * u[1])) if (n[0] * u[0] + n[1] * u[1]) < 0.55 else n
    order = [('in', (-n[0], -n[1])), ('out', vout)] if prefer == 'in' else [('out', vout), ('in', (-n[0], -n[1]))]
    try:
        for wd in (WEDGE, 26, 40):
            WCUR[0] = wd
            for mode, v in order:
                if place(b, anchor, v, mode, lid): return True
            if place_near(b, P(s['theta'], s['D'] + s['r'] + 500), 'out', lid, anchor): return True
    finally: WCUR[0] = WEDGE
    FAILS.append(b); return False

# ------------------------------------------------------------------ SVG 층
LAYER = {'lead': {}, 'back': {}, 'ink': {}}
def L(layer, lid): return LAYER[layer].setdefault(lid or 'ctr', [])
S = {'ring': [], 'ref': [], 'top': []}
def back(lid, r, pad=7):
    L('back', lid).append(f'<rect x="{r[0] - pad:.1f}" y="{r[1] - pad:.1f}" width="{r[2] - r[0] + 2 * pad:.1f}" height="{r[3] - r[1] + 2 * pad:.1f}" fill="#fff"/>')
def T(x, y, t, s, anchor='start', extra=''):
    a = '' if anchor == 'start' else f' text-anchor="{anchor}"'
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{s}"{a}{extra}>{esc(t)}</text>'
def label(lines, s, cx, cy, anchor='middle'):
    lh = LH(s); w = max(TW(l, s) for l in lines); h = lh * len(lines)
    x = cx if anchor == 'middle' else (cx - w / 2 if anchor == 'start' else cx + w / 2)
    out = [T(x, cy - h / 2 + lh * (i + 0.78), l, s, anchor) for i, l in enumerate(lines)]
    return ''.join(out), (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
def split_label(t, s, maxw):
    if TW(t, s) <= maxw or ' ' not in t: return [t]
    parts = t.split(' '); best = None
    for k in range(1, len(parts)):
        a, b = ' '.join(parts[:k]), ' '.join(parts[k:])
        if a.endswith('·'): a = a[:-1].strip(); b = '· ' + b
        m = max(TW(a, s), TW(b, s))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]
def arc_path(s, a1, a2, shrink=(0, 0)):
    d = s['dir']; sweep = ((a2 - a1) * d) % 360 or 360
    g1, g2 = math.degrees(shrink[0] / s['r']), math.degrees(shrink[1] / s['r'])
    b1, b2 = a1 + d * g1, a1 + d * (sweep - g2)
    p1, p2 = node_pos(s, b1), node_pos(s, b2)
    large = 1 if (sweep - g1 - g2) > 180 else 0
    return f'M{p1[0]:.1f} {p1[1]:.1f}A{s["r"]:.1f} {s["r"]:.1f} 0 {large} {1 if d > 0 else 0} {p2[0]:.1f} {p2[1]:.1f}', b2, sweep
def arrow(tip, dirv, size=30, color=INK):
    px, py = -dirv[1], dirv[0]
    a = (tip[0] - dirv[0] * size + px * size * 0.42, tip[1] - dirv[1] * size + py * size * 0.42)
    b = (tip[0] - dirv[0] * size - px * size * 0.42, tip[1] - dirv[1] * size - py * size * 0.42)
    return f'<path d="M{tip[0]:.1f} {tip[1]:.1f}L{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}Z" fill="{color}"/>'
def tangent(s, a):
    t = math.radians(s['theta'] + a); return (math.cos(t) * s['dir'], math.sin(t) * s['dir'])
NR = 15
TYPE_OF = {('L03', 3): '재건축', ('L04', 2): '재개발'}

# ---- 중심 고리
S['ring'].append(f'<circle cx="{CX}" cy="{CY}" r="{R0}" fill="none" stroke="{INK}" stroke-width="3"/>')
S['ring'].append(f'<circle cx="{CX}" cy="{CY}" r="{RAPT - 50}" fill="none" stroke="{INK}" stroke-width="5"/>')
S['ring'].append(T(CX, CY - 2, 'APARTMENT', 'apt', 'middle')); S['ring'].append(T(CX, CY + 92, '아파트', 'aptko', 'middle'))
S['ring'].append(T(CX, CY + 150, '한 채 — 매매 · 전세 · 월세가 붙는 곳', 'hubs', 'middle'))
for name, (t1, t2) in ARCS.items():
    p1, p2 = P(t1, R0), P(t2, R0); sw = (t2 - t1) % 360
    S['ring'].append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f}A{R0} {R0} 0 {1 if sw > 180 else 0} 1 {p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{INK}" stroke-width="22"/>')
HUBCOUNT = {'소유': '02 세대 · 08 정치 · 07의 보유세', '구매': '02 · 09 · 10 · 05 · 07의 거래세 — 01은 닿지 않는다', '공급': '06 · 04 · 03 · 07의 개발', '재고': '03'}
for name, th in HUBLAB.items():
    c = P(th, R0 - (255 if name != '재고' else 225))
    svg, r = label([name], 'hub', c[0], c[1]); S['ring'].append(svg); add_rect(r, 10)
    svg2, r2 = label([HUBCOUNT[name]], 'hubs', c[0], r[3] + 22); S['ring'].append(svg2); add_rect(r2, 4)

# ---- 원 · 연결 · 단계 (고정 요소, 장애물로 등록)
TAILTGT = {(s['id'], t['tgt']) for s in SPEC for t in s['tl'].values()}
for s in SPEC:
    lid = s['id']; g = L('ink', lid); nd = s['nd']
    for n, ka, kb in s['links']:
        e = LINK[(lid, n)]; v = e['verdict']
        a1, a2 = nd[ka]['a'], nd[kb]['a']
        if v == '자료 없음':
            d, b2, _ = arc_path(s, a1, a1 + s['dir'] * 15, (NR + 3, 0))
            g.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="3.4" stroke-dasharray="4 9"/>')
            pe = node_pos(s, a1 + s['dir'] * 15)
            g.append(f'<circle cx="{pe[0]:.1f}" cy="{pe[1]:.1f}" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/>')
        else:
            d, b2, _ = arc_path(s, a1, a2, (NR + 3, NR + 8))
            dash = '' if v == '지지' else ' stroke-dasharray="26 15"'
            g.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{4.4 if v == "지지" else 3.6}"{dash}/>')
            g.append(arrow(node_pos(s, b2), tangent(s, b2)))
        sw = ((a2 - a1) * s['dir']) % 360 or 360
        e['_mid'] = a1 + s['dir'] * (sw / 2 if v != '자료 없음' else min(sw / 2, 24)); e['_sweep'] = sw
        # 연결 번호표 (원 안쪽)
        m = node_pos(s, e['_mid']); nin = unit(m, s['C'])
        txt = f'{lid[1:]}–{n}' + (' · ' + TYPE_OF[(lid, n)] if (lid, n) in TYPE_OF else '')
        tw = TW(txt, 'tag'); c = (m[0] + nin[0] * (24 + abs(nin[0]) * tw / 2 + abs(nin[1]) * 11), m[1] + nin[1] * (24 + abs(nin[0]) * tw / 2 + abs(nin[1]) * 11))
        if s['kind'] == 'cut' and ka == 'HB': c = (m[0] - nin[0] * (26 + abs(nin[0]) * tw / 2 + abs(nin[1]) * 11), m[1] - nin[1] * (26 + abs(nin[0]) * tw / 2 + abs(nin[1]) * 11))
        svg, r = label([txt], 'tag', c[0], c[1]); g.append(svg); add_rect(r, 6); back(lid, r, 4)
    for key, t in s['tl'].items():
        tp = nd[t['tgt']]['p']; v = t['v']
        a = (t['p'][0] - v[0] * (NR + 4), t['p'][1] - v[1] * (NR + 4)); b = (tp[0] + v[0] * (NR + 10), tp[1] + v[1] * (NR + 10))
        verdict = LINK[(lid, t['ln'])]['verdict'] if t['ln'] else '원인'
        dash = '' if verdict == '지지' else (' stroke-dasharray="26 15"' if verdict == '부분' else ' stroke-dasharray="6 10"')
        g.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{INK}" stroke-width="{4.4 if verdict == "지지" else 3.6}"{dash}/>')
        g.append(arrow(b, (-v[0], -v[1])))
        g.append(f'<circle cx="{t["p"][0]:.1f}" cy="{t["p"][1]:.1f}" r="{NR}" fill="#fff" stroke="{INK}" stroke-width="4"/>')
        lines = split_label(t['label'], 'tail', 330)
        lw = max(TW(l, 'tail') for l in lines); lh = LH('tail') * len(lines)
        off = 40 + abs(v[0]) * lw / 2 + abs(v[1]) * lh / 2
        c = (t['p'][0] + v[0] * off, t['p'][1] + v[1] * off)
        svg, r = label(lines, 'tail', c[0], c[1]); g.append(svg); add_rect(r, 8); back(lid, r); t['lab'] = r
        for k in range(1, 8):
            q = (a[0] + (b[0] - a[0]) * k / 8, a[1] + (b[1] - a[1]) * k / 8); add_rect((q[0] - 14, q[1] - 14, q[0] + 14, q[1] + 14))
        t['mid'] = ((t['p'][0] + tp[0]) / 2, (t['p'][1] + tp[1]) / 2)
        if t['ln']:
            px, py = -v[1], v[0]; txt = f'{lid[1:]}–{t["ln"]}'; c = (t['mid'][0] + px * 44, t['mid'][1] + py * 44)
            svg, r = label([txt], 'tag', c[0], c[1]); g.append(svg); add_rect(r, 6); back(lid, r, 4)
    for key, n in nd.items():
        p = n['p']; hub = n['hub']
        if key == 'JB' and lid == 'L04': continue
        g.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{NR + (5 if hub else 0)}" fill="#fff" stroke="{INK}" stroke-width="{5 if hub else 4}"/>')
        if lid == 'L10' and key in ('S3', 'S4'): g.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{NR + 13}" fill="none" stroke="{ACC}" stroke-width="4"/>')
        add_rect((p[0] - NR - 8, p[1] - NR - 8, p[0] + NR + 8, p[1] + NR + 8))
        nrm = unit(s['C'], p)
        if hub:
            vin = unit(p, O); lines = split_label(n['label'], 'rn', 250)
            sub = [f'{lid[1:]} {s["ko"]}']
            if lid == 'L07': sub = ['07 재정', '거래세 50.4% → 구매', '보유세 29.4% → 소유', '개발부담금 → 공급']
            lw = max([TW(l, 'rn') for l in lines] + [TW(l, 'rns') for l in sub]); lh = LH('rn') * len(lines) + LH('rns') * len(sub)
            off = 50 + abs(vin[0]) * lw / 2 + abs(vin[1]) * lh / 2
            c = (p[0] + vin[0] * off, p[1] + vin[1] * off)
            if s['kind'] == 'cut':   # 고리를 가로지르는 원: 안쪽 호를 피해서 옆으로
                sg = 1 if ((ang_of(p) - s['theta'] + 180) % 360 - 180) > 0 else -1
                tt = math.radians(ang_of(p)); tv = (math.cos(tt) * sg, math.sin(tt) * sg)
                c = (c[0] + tv[0] * (70 + lw / 2), c[1] + tv[1] * (70 + lw / 2))
            svg, r = label(lines, 'rn', c[0], c[1] - LH('rns') * len(sub) / 2); g.append(svg)
            svg2, r2 = label(sub, 'rns', c[0], r[3] + LH('rns') * len(sub) / 2); g.append(svg2)
            rr = (min(r[0], r2[0]), r[1], max(r[2], r2[2]), r2[3]); add_rect(rr, 8); back(lid, rr); n['lab'] = rr
            continue
        outside = (nrm[0] * s['u'][0] + nrm[1] * s['u'][1]) > 0.42 and (lid, key) not in TAILTGT and key != 'JB'
        lines = split_label(n['label'], 'step', 330)
        lw = max(TW(l, 'step') for l in lines); lh = LH('step') * len(lines)
        sgn = 1 if outside else -1
        off = 40 + abs(nrm[0]) * lw / 2 + abs(nrm[1]) * lh / 2
        c = (p[0] + sgn * nrm[0] * off, p[1] + sgn * nrm[1] * off)
        svg, r = label(lines, 'step', c[0], c[1]); g.append(svg); add_rect(r, 10); back(lid, r); n['lab'] = r; n['outside'] = outside
    c = s['C']; meta = LOOPMETA[lid]; verdict = meta['closes'].split('—')[0].strip()
    reason = meta['closes'].split('—', 1)[1].strip() if '—' in meta['closes'] else ''
    tl = split_label(f"{lid[1:]} {s['ko']}", 'lt', 520); rl = wrap(reason, 'lcl', 430)
    hh = LH('lt') * len(tl) + LH('len') + LH('lvd') + 10 + LH('lcl') * len(rl); y = c[1] - hh / 2
    for l in tl:
        y += LH('lt'); g.append(T(c[0], y - LH('lt') * 0.22, l, 'lt', 'middle'))
    y += LH('len'); g.append(T(c[0], y - 6, s['en'], 'len', 'middle', ' letter-spacing="2"'))
    y += LH('lvd'); g.append(T(c[0], y - 6, verdict, 'lvd', 'middle')); y += 10
    for l in rl:
        y += LH('lcl'); g.append(T(c[0], y - 5, l, 'lcl', 'middle'))
    tw = max([TW(l, 'lt') for l in tl] + [430])
    add_rect((c[0] - tw / 2, c[1] - hh / 2, c[0] + tw / 2, c[1] + hh / 2), 12)

# 01의 가지: 고리에 닿지 않는다
s = LP['L01']; pa = node_pos(s, 180); pr = P(s['theta'], R0)
L('ink', 'L01').append(f'<path d="M{pa[0]:.1f} {pa[1]:.1f}L{pr[0]:.1f} {pr[1]:.1f}" fill="none" stroke="{GR}" stroke-width="2.6" stroke-dasharray="3 9"/>')
vin = unit(pr, O); c = (pr[0] + vin[0] * 150, pr[1] + vin[1] * 150)
svg, r = label(['구매를 거치는가?', '전입 통계는 매매 · 전세를 나누지 않는다'], 'rns', c[0], c[1]); L('ink', 'L01').append(svg); add_rect(r, 8); back('L01', r)
mid = ((pa[0] + pr[0]) / 2, (pa[1] + pr[1]) / 2); add_rect((mid[0] - 30, mid[1] - 30, mid[0] + 30, mid[1] + 30))

# 10: 직접 경험 (강조색)
s = LP['L10']; d, _, _ = arc_path(dict(s, r=s['r'] + 15), s['nd']['S3']['a'], s['nd']['S4']['a'], (NR + 16, NR + 16))
L('ink', 'L10').append(f'<path d="{d}" fill="none" stroke="{ACC}" stroke-width="5"/>')

# 중심부 사례
CL = []
for name, th, rho, ids, refs, cols in CLUSTERS:
    b = group_block(ids, width=350, title=name, cols=cols); b.kind = 'cl'; b.refs = refs; b.linkn = name; b.lead = False
    CTRMAX[0] = R0 - 300
    if not place_near(b, P(th, rho), 'ctr'): FAILS.append(b)
    CTRMAX[0] = R0 - 56
    print('   사례', name, round(b.w), round(b.h), round(dist(((b.rect[0]+b.rect[2])/2,(b.rect[1]+b.rect[3])/2), P(th, rho))) if b.rect else None)
    CL.append(b)
# ---- 글 덩어리 배치
import base64
PH = (215 * 1.6, 136 * 1.6)
for s in SPEC:
    lid = s['id']; nd = s['nd']; u = s['u']; jobs = []
    for n, ka, kb in s['links']:
        e = LINK[(lid, n)]; m = node_pos(s, e['_mid']); nrm = unit(s['C'], m)
        jobs.append((link_block(lid, n), m, nrm, nrm[0] * u[0] + nrm[1] * u[1], s['kind'] == 'cut' and ka == 'HB', n))
    for key, t in s['tl'].items():
        if t['ln']: jobs.append((link_block(lid, t['ln']), t['mid'], t['v'], 1, False, t['ln']))
    for key, n in s.get('nodeev', {}).items():
        src = nd[key] if key in nd else s['tl'][key]
        nrm = unit(s['C'], src['p']); jobs.append((nodeev_block(lid, n), src['p'], nrm, nrm[0] * u[0] + nrm[1] * u[1], False, n))
    if lid == 'L10':
        b = Block('acc', ('L10', 'me'), 390); b.loop = lid
        b.add([('acc', '직접 참여 — 입면 분절 설계'), ('accl', '남향 요구로 길어진 주동. 옹벽처럼 보인 입면을 시각적으로 분절했다.'),
               ('src', '본인 실무 경험 · 단지 · 담당 범위 · 남향 외 조건(일조 · 세대수 · 심의)은 확인 필요 · 준공 사진: 기존 포트폴리오')], ident='ME')
        b.finish(); b.linkn = 4; b.photo = b.h + 14; b.h += 14 + PH[1]
        e = LINK[(lid, 4)]; m = node_pos(dict(s, r=s['r'] + 15), e['_mid'] + 12); place_any(b, m, unit(s['C'], m), lid, 'out')
        t = s['tl']['C']
        b = brk_block(lid, list(range(len(N['L10CAUSE']['brk']))), width=390, head='연속 입면을 만든 다른 조건 — 남향 하나가 아니다', src=N['L10CAUSE']['brk'])
        b.finish(cols=2); b.linkn = 'C'; place_any(b, t['p'], t['v'], lid, 'out')
    for b, m, nrm, cosu, ret, n in sorted(jobs, key=lambda j: -j[0].h):
        b.linkn = n
        if ret:
            if not place(b, m, unit(m, O), 'ctr', None, dmin=60): FAILS.append(b)
        else: place_any(b, m, nrm, lid, 'out' if cosu > -0.3 else 'in')
    bm = {}
    for i, ln in enumerate(BRKMAP[lid]): bm.setdefault(ln, []).append(i)
    for ln, idxs in bm.items():
        b = brk_block(lid, idxs, head=f'{lid[1:]}–{ln} 에서 끊기는 조건'); b.linkn = ln
        tail = next((t for t in s['tl'].values() if t['ln'] == ln), None)
        if tail: m, nrm = (tail['mid'][0] + tail['v'][0] * 70, tail['mid'][1] + tail['v'][1] * 70), tail['v']
        else:
            e = LINK[(lid, ln)]; m = node_pos(s, e['_mid'] + 0.24 * e['_sweep'] * s['dir'] * (1 if e['verdict'] != '자료 없음' else 0.2)); nrm = unit(s['C'], m)
        b.tick = (m, (-tail['v'][1], tail['v'][0]) if tail else nrm)
        ka = next((a for (n2, a, b2) in s['links'] if n2 == ln), None)
        if s['kind'] == 'cut' and ka == 'HB':
            if not place(b, m, unit(m, O), 'ctr', None, dmin=60): FAILS.append(b)
        else:
            cosu = nrm[0] * u[0] + nrm[1] * u[1]
            place_any(b, m, nrm, lid, 'in' if cosu < 0.75 else 'out')
    for (l2, key), ids in ASSIGN.items():
        if l2 != lid: continue
        src = nd.get(key) or s['tl'].get(key)
        b = group_block(ids, cols=3 if len(ids) >= 14 else (2 if len(ids) >= 6 else 1), cap='▸ ' + src['label']); b.loop = lid; b.linkn = key
        if src.get('hub'):
            if not place(b, src['p'], unit(src['p'], O), 'ctr', None, dmin=150): FAILS.append(b)
        elif key == 'JB': place_any(b, src['p'], unit(LP['L03']['C'], src['p']), 'L03', 'in')
        else:
            nrm = unit(s['C'], src['p']) if key in nd else src['v']
            place_any(b, src['p'], nrm, lid, 'out' if (key not in nd or nd[key].get('outside')) else 'in')
    for (l2, key, title), ids in EXTRA.items():
        if l2 != lid: continue
        b = group_block(ids, title=title, cap='▸ ' + nd[key]['label'], tstyle='ct2', cols=2 if len(ids) >= 7 else 1); b.loop = lid; b.linkn = key; b.kind = 'grpx'
        p = nd[key]['p']; place_any(b, p, unit(s['C'], p), lid, 'out')

print('놓지 못한 덩어리:', [(b.kind, str(b.key)[:30]) for b in FAILS])

# ------------------------------------------------------------------ 그리기
def near_pt(r, p): return (min(max(p[0], r[0]), r[2]), min(max(p[1], r[1]), r[3]))
def draw_block(b):
    out = []; r = b.rect; x0 = r[0]
    for ci, col in enumerate(b.colsplit):
        cx0 = x0 + ci * (b.cw + b.colgap); y = r[1]
        for it in col:
            rows = []
            for st, t in it['rows']:
                y += LH(st)
                rows.append(T(cx0 + b.cw, y - LH(st) * 0.26, t, st, 'end') if b.align == 'end' else T(cx0, y - LH(st) * 0.26, t, st))
            body = ''.join(rows)
            out.append(f'<a href="{esc(it["href"])}" target="_blank" rel="noopener">{body}</a>' if it['href'] else body)
            y += it['gap']
    return ''.join(out)
NLEAD = 0
for b in PLACED:
    lid = b.loop; back(lid, b.rect, 9)
    if b.lead and b.anchor:
        q = near_pt(b.rect, b.anchor); dd = dist(q, b.anchor)
        if 22 < dd < 520 and not seg_hits(b.anchor, q, skip=(b.ri,)):
            L('lead', lid).append(f'<path d="M{b.anchor[0]:.1f} {b.anchor[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" fill="none" stroke="{ACC if b.kind == "acc" else GR2}" stroke-width="1.6"/>'); NLEAD += 1
    if b.kind == 'brk' and hasattr(b, 'tick'):
        m, tv = b.tick
        L('ink', lid).append(f'<path d="M{m[0] - tv[0] * 26:.1f} {m[1] - tv[1] * 26:.1f}L{m[0] + tv[0] * 26:.1f} {m[1] + tv[1] * 26:.1f}" stroke="{INK}" stroke-width="5.5"/>')
    L('ink', lid).append(draw_block(b))
    if getattr(b, 'photo', None):
        img = base64.b64encode(open('/home/claude/circ/pdfimg-000.png', 'rb').read()).decode(); r = b.rect
        px = r[0] if b.align != 'end' else r[2] - PH[0]
        L('ink', lid).append(f'<image x="{px:.1f}" y="{r[1] + b.photo:.1f}" width="{PH[0]}" height="{PH[1]}" href="data:image/png;base64,{img}"/>')
for b in CL:
    if not b.rect: continue
    for lid, key in b.refs:
        p = LP[lid]['nd'][key]['p']; q = near_pt(b.rect, p)
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; k = 0.10
        S['ref'].append(f'<path d="M{q[0]:.1f} {q[1]:.1f}Q{mx + (CX - mx) * k:.1f} {my + (CY - my) * k:.1f} {p[0]:.1f} {p[1]:.1f}" fill="none" stroke="#b9b9b9" stroke-width="1.5"/>')

# ---- 제목 · 범례
top = S['top']; m = 170
top.append(T(m, m + 120, 'The apartment, again.', 'ttl'))
top.append(T(m, m + 196, 'A-01 / 아파트 시스템 지도 — 열 개의 고리, 고리마다의 판정과 근거', 'sub'))
top.append(T(W - m, m + 60, 'ARCHITECTURE FOR HUMANS', 'sub', 'end'))
top.append(T(W - m, m + 112, '1600 × 1600 mm · 원형 배치 2판 · 2026.12.12', 'meta', 'end'))
ly = W - m - 330
top.append(T(m, ly, '읽는 법', 'legb'))
rows = [('solid', '지지 — 자료가 그 연결을 직접 보여 준다'), ('dash', '부분 — 인접한 자료만 있다 (범위 · 상관 · 한 지역)'),
        ('open', '자료 없음 — 선을 잇지 않았다'), ('tick', '끊기는 조건 — 그 연결이 작동하지 않은 기록'),
        ('acc', '직접 경험 — 저자가 설계자로 있던 자리'), ('ref', '옅은 선 — 자료의 위치. 인과를 주장하지 않는다')]
for i, (k, t) in enumerate(rows):
    y = ly + 58 + i * 50; x1, x2 = m, m + 150
    if k == 'solid': top.append(f'<path d="M{x1} {y - 9}H{x2}" stroke="{INK}" stroke-width="4.4"/>' + arrow((x2 + 6, y - 9), (1, 0), 24))
    if k == 'dash': top.append(f'<path d="M{x1} {y - 9}H{x2}" stroke="{INK}" stroke-width="3.6" stroke-dasharray="26 15"/>' + arrow((x2 + 6, y - 9), (1, 0), 24))
    if k == 'open': top.append(f'<path d="M{x1} {y - 9}H{x1 + 70}" stroke="{INK}" stroke-width="3.4" stroke-dasharray="4 9"/><circle cx="{x1 + 80}" cy="{y - 9}" r="9" fill="#fff" stroke="{INK}" stroke-width="3"/>')
    if k == 'tick': top.append(f'<path d="M{x1} {y - 9}H{x2}" stroke="{INK}" stroke-width="4.4"/><path d="M{x1 + 75} {y - 35}V{y + 17}" stroke="{INK}" stroke-width="5.5"/>')
    if k == 'acc': top.append(f'<path d="M{x1} {y - 9}H{x2}" stroke="{ACC}" stroke-width="5"/>')
    if k == 'ref': top.append(f'<path d="M{x1} {y - 9}H{x2}" stroke="#b9b9b9" stroke-width="1.6"/>')
    top.append(T(m + 190, y, t, 'leg'))
nleg = len([i for i in seen if i in LEG]); nbrk = sum(len(v) for v in BRKMAP.values()) + len(N['L10CAUSE']['brk'])
for i, t in enumerate(['고리 10 · 연결 43 · 근거 %d건 · 끊기는 조건 %d' % (NEV, nbrk),
                       '기존 지도의 기록 %d · 관찰과 질문 I1–I13 · 기존 메모 3 · 이전 기록 %d줄' % (nleg - 13, sum(len(v) for v in TRANS.values())),
                       '고리의 호 길이는 그 호에 닿는 원의 수로 정해졌다',
                       '[원문] 1차 자료를 직접 연 것 · [보도] 1차 자료를 인용한 기사 · [검색 요약] 요약만 본 것',
                       '숫자를 누르면 출처가 열린다 — popnp.github.io/systemtracking']):
    top.append(T(W - m, W - m - 190 + i * 44, t, 'meta', 'end'))

# ---- 출력
FAM = {'serif': "'Noto Serif CJK KR','Noto Serif KR',serif", 'sans': "'Noto Sans CJK KR','Noto Sans KR',sans-serif"}
WT = {'regular': 400, 'medium': 500, 'bold': 700, 'semibold': 600}
css = ''.join('.%s{font-family:%s;font-weight:%d;font-size:%spx;fill:%s}' % (k, FAM[v[0]], WT[v[1]], v[2], v[3]) for k, v in ST.items())
ids = [s['id'] for s in SPEC] + ['ctr']
def layer(name): return ''.join(f'<g class="lp {i}">' + ''.join(LAYER[name].get(i, [])) + '</g>' for i in ids)
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {W}" width="{W}" height="{W}" id="map">',
         f'<style>{css}a text{{cursor:pointer}}a:hover text{{fill:{ACC}}}</style>',
         f'<rect width="{W}" height="{W}" fill="#fff"/>',
         '<g id="ref">' + ''.join(S['ref']) + '</g>', '<g id="lead">' + layer('lead') + '</g>',
         '<g id="back">' + layer('back') + '</g>', '<g id="ring">' + ''.join(S['ring']) + '</g>',
         '<g id="ink">' + layer('ink') + '</g>', '<g id="top">' + ''.join(top) + '</g>', '</svg>']
svg = '\n'.join(parts)
open(OUT + '/apartment-circular.svg', 'w', encoding='utf8').write(svg)
placed_ids = sorted({i for b in PLACED for i in b.ids})
json.dump(dict(ids=placed_ids, nev=NEV, fails=len(FAILS), blocks=len(PLACED), W=W, R0=R0,
               loops={s['id']: dict(C=s['C'], r=s['r'], theta=s['theta'], ko=s['ko']) for s in SPEC}),
          open(OUT + '/placed.json', 'w', encoding='utf8'), ensure_ascii=False)
print('바깥 반지름', round(max(dmax_rect(O, b.rect) for b in PLACED)), '/', RMAX)
print('덩어리', len(PLACED), '지시선', NLEAD, '근거', NEV, 'ids', len(placed_ids), 'svg', len(svg) // 1024, 'KB')
