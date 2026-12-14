#!/usr/bin/env python3
"""V21 구조 — 도시 스케일의 관계 여섯(11–16)을 01–10과 같은 문법(원 = 고리, 원 위의 항, 실선 · 파선 · 끊긴 선)으로 모델에 넣는다.
주석에만 있던 중간 단계를 항으로 만들고, 여러 관계에 되풀이되던 항은 하나로 합친다:
 · 공공보행통로 + 기부채납(도로 · 공원 · 학교용지) → CONTRIB 하나 (둘 다 용적률과 바꾸는 공공 기여)
 · 펜스 · 출입문 + 커뮤니티 이용 규칙 → RULES 하나 (입주자대표회의가 정하는 단지의 규칙)
 · 미분양 · 미거주 · 84㎡ · 발코니 · 단지 안 임대 세대는 꼬리 항
그림이 쓰는 넓이를 약 두 배로(RMAX × √2). 글자 · 원의 크기는 그대로."""
import os, math
os.environ.setdefault('RMAX', str(round(1180 * math.sqrt(2))))
import model as M
from model import T, F_

M.NAMES.update({
 'ASSEMBLY': (['LAND', 'ASSEMBLY'], '합필'),
 'FAR': (['FLOOR AREA', 'RATIO'], '용적률'),
 'CONTRIB': (['ROADS · PARKS', '· SCHOOLS', '· PASSAGES'], '기부채납 · 공공보행통로'),
 'RELOC': (['RELOCATION'], '이주'),
 'RENTUP': (['NEARBY RENTS'], '주변 전월세'),
 'TRANSIT': (['ROADS · RAIL'], '도로 · 철도'),
 'LANDVAL': (['LAND VALUE', 'NEARBY'], '주변 지가'),
 'NEWTOWN': (['NEW TOWNS'], '신도시'),
 'CAPREQ': (['CAPITAL', 'REQUIRED'], '필요 자본'),
 'SORTED': (['WHO CAN', 'LIVE THERE'], '거주 가능한 계층'),
 'FEES': (['MANAGEMENT', 'FEES'], '관리비'),
 'COUNCIL': (["RESIDENTS'", 'COUNCIL'], '입주자대표회의'),
 'RULES': (['FENCES · RULES', '· ACCESS'], '펜스 · 규칙 · 이용'),
 'PLAN84': (['84 SQ M', 'STANDARD UNIT'], '84㎡ 표준 평면'),
 'BALCONY': (['BALCONY', 'EXTENSION'], '발코니 확장'),
 'MIX': (['RENTAL UNITS', 'IN THE ESTATE'], '단지 안의 임대 세대'),
 'UNSOLD': (['UNSOLD AFTER', 'COMPLETION'], '준공 후 미분양'),
 'EMPTY': (['UNOCCUPIED', 'HOMES'], '미거주 주택'),
})
# 기존 고리 09–5는 v16에서 뺐다
for C in M.CIRCLES:
    for k, s in enumerate(C['seg']):
        if s and s[0] == '09–5': C['seg'][k] = None

NEW_LOOPS = [
 # 11 땅의 울타리: 필지 → 한 단지 → 공공 기여 → 용적률 → 다음 사업. 기록으로 닫힌다.
 dict(id='11', a=('R', None), r=(240, 460, 320), nodes=['R', 'ASSEMBLY', 'CONTRIB', 'FAR'],
      seg=[('U–1', '지지', T), ('I–1', '지지', T), ('G–1', '지지', T), ('U–3', '지지', T)]),
 # 12 기반시설: 공급 → 도로 · 철도 → 주변 지가 → (다음 개발: 자료 없음) · 신도시 → 공급
 dict(id='12', a=('S', None), r=(240, 460, 320), nodes=['S', 'TRANSIT', 'LANDVAL', 'NEWTOWN'],
      seg=[('12–1', '부분', T), ('12–2', '지지', T), ('12–3', '자료 없음', F_), ('I–3', '지지', T)]),
 # 13 공간적 선별: 가격 → 필요 자본 → 거주 가능한 계층 → (가격으로: 자료 없음)
 dict(id='13', a=('V', None), r=(240, 440, 300), nodes=['V', 'CAPREQ', 'SORTED'],
      seg=[('13–1', '지지', T), ('13–2', '부분', T), ('13–3', '자료 없음', F_)]),
 # 14 밀려남: 정비 → 이주 → 주변 전월세 → (정비로 돌아오지 않음)
 dict(id='14', a=('R', None), r=(220, 420, 280), nodes=['R', 'RELOC', 'RENTUP'],
      seg=[('E–1', '지지', T), ('14–1', '부분', T), None]),
 # 15 단지의 사적 관리: 거주 → 관리비 → 입주자대표회의 → 규칙 · 이용 → 거주
 dict(id='15', a=('D', None), r=(240, 440, 300), nodes=['D', 'FEES', 'COUNCIL', 'RULES'],
      seg=[('15–1', '지지', T), ('15–2', '부분', T), ('15–3', '지지', T), ('15–4', '부분', T)]),
 # 16 도시 유형의 표준화: 공급 → 84㎡ → 재고 (재고 → 공급은 고리 03이 맡는다)
 dict(id='16', a=('S', 'K'), long1=F_, h=(60, 520, 260), nodes=['S', 'PLAN84', 'K'],
      seg=[('N–1', '지지', T), ('16–1', '지지', T), None]),
]
M.CIRCLES[:] = M.CIRCLES + NEW_LOOPS
M.EXTRAS[:] = M.EXTRAS + [
 ('RELOC', 'R', 'E–2', '지지', T),
 ('CONTRIB', 'RULES', 'G–2', '지지', T),
 ('R', 'MIX', 'G–3', '지지', F_), ('MIX', 'RULES', 'G–4', '부분', T),
 ('PLAN84', 'HPD', 'N–2', '지지', T), ('PLAN84', 'BALCONY', 'N–3', '지지', F_), ('BALCONY', 'SALE', 'N–4', '부분', T),
 ('NEWTOWN', 'AGEING', 'I–4', '지지', T),
 ('S', 'UNSOLD', 'W–1', '지지', F_), ('K', 'EMPTY', 'W–2', '지지', F_),
 ('ASSEMBLY', 'FAR', 'U–2', '부분', T),
]
M.TAILS.update({'MIX': 'R', 'BALCONY': 'PLAN84', 'UNSOLD': 'S', 'EMPTY': 'K'})
MODEL_NODES = ['ASSEMBLY', 'FAR', 'CONTRIB', 'RELOC', 'RENTUP', 'TRANSIT', 'LANDVAL', 'NEWTOWN', 'CAPREQ', 'SORTED',
               'FEES', 'COUNCIL', 'RULES', 'PLAN84', 'BALCONY', 'MIX', 'UNSOLD', 'EMPTY']

if __name__ == '__main__':
    import sys, json, time, itertools, ctypes, numpy as np
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300000
    seeds = [int(s) for s in sys.argv[2].split(',')] if len(sys.argv) > 2 else [1]
    tag = sys.argv[3] if len(sys.argv) > 3 else 'v21'
    part = int(os.environ.get('PART', 0)); nparts = int(os.environ.get('NPARTS', 1))
    import random; rnd = random.Random(5); variants = []
    for s16 in (1, -1):
        for _ in range(4):
            dd = {k: rnd.choice((1, -1)) for k in ('11', '12', '13', '14', '15')}
            variants.append(dict(side={'04': 1, '06': 1, '09': 1, '16': s16}, dir=dict({'08': -1, '01': 1}, **dd)))
    variants = variants[part::nparts]
    t = time.time(); res = []
    for vi, v in enumerate(variants):
        L, x, lo, hi, sig, meta = M.build(v)
        SH = [float(v_) for v_ in os.environ.get('SHAPE', '1,1,0,0').split(',')]
        L.set_shape.argtypes = [ctypes.c_double] * 4; L.set_shape(*SH)
        for sd in seeds:
            c, xb = M.anneal(L, x, lo, hi, sig, iters, sd * 1000 + vi + 7 * part)
            res.append((c, v, sd, xb.tolist()))
        print(vi, round(res[-1][0], 1), round(time.time() - t), 's', flush=True)
    res.sort(key=lambda r: r[0])
    json.dump([dict(cost=c, variant=v, x=xb) for c, v, sd, xb in res[:8]], open(f'{M.HERE}/best_{tag}_{part}.json', 'w'))
    Lb = M.build(res[0][1])[0]; Lb.set_shape.argtypes = [ctypes.c_double] * 4; Lb.set_shape(*SH); print('best', round(res[0][0], 1), M.parts(Lb, np.array(res[0][3]))[1])
