#!/usr/bin/env python3
"""부분 시안 영문판 — Space Mono. partial.py의 배치 규칙을 그대로 쓰고 글자만 바꾼다."""
import math, random, sys, json
from PIL import ImageFont
import partial as P0

FM = '/root/.fonts/SpaceMono_400Regular.ttf'
P0.FA = ImageFont.truetype(FM, 100); P0.FB = ImageFont.truetype(FM, 100)
P0.A, P0.B = 26, 15.5
P0.HR = 86; P0.RINGFULL = True; P0.RAPT = 100

# 항 이름 (제가 옮긴 것, 확인 필요)
EN = {
 '소유': 'OWNERSHIP', '구매': 'PURCHASE', '아파트': 'APARTMENT',
 '자산가치 상승': 'RISING ASSET VALUE', '증여 · 상속': 'GIFT · INHERITANCE',
 '주동 배치 · 형태': 'BLOCK LAYOUT · FORM', '거대한 연속 입면': 'MASSIVE CONTINUOUS FACADE',
 '시각적 분절': 'VISUAL ARTICULATION', '남향 선호': 'SOUTH-FACING PREFERENCE',
 '일조 · 인동간격 · 사업성': 'SUNLIGHT · BLOCK SPACING · FEASIBILITY',
 '성공의 표상': 'SIGN OF SUCCESS', '광고 · 미디어': 'ADVERTISING · MEDIA', '아파트 선망': 'ASPIRATION FOR APARTMENTS',
 '주택 관련 대출': 'HOUSING LOANS', '금융기관 수익': "LENDERS' PROFIT", '주택금융 공급 유인': 'INCENTIVE TO LEND ON HOUSING',
 '학군지 거주': 'LIVING IN A SCHOOL DISTRICT', '교육환경 접근': 'ACCESS TO SCHOOLING',
 '상위 대학 진학': 'TOP UNIVERSITY ADMISSION', '직업 · 소득': 'JOB · INCOME',
}
def tw(t, f, s): return f.getlength(EN.get(t, t)) * s / 100
P0.twA = lambda t: tw(t, P0.FA, P0.A)
P0.twB = lambda t: tw(t, P0.FB, P0.B)
def split(t):
    e = EN.get(t, t); ws = e.split(' ')
    if P0.twA(e) <= 200 or len(ws) == 1: return [e]
    best = None
    for n in (2, 3):
        # 단어를 n줄로 나누는 모든 방법 중 가장 넓은 줄이 가장 좁은 것
        import itertools
        for cut in itertools.combinations(range(1, len(ws)), n - 1):
            ls = [' '.join(ws[a:b]) for a, b in zip((0,) + cut, cut + (len(ws),))]
            if any(l.startswith('·') or l.endswith('·') for l in ls): continue
            m = max(P0.twA(l) for l in ls) + (n - 2) * 40
            if best is None or m < best[0]: best = (m, ls)
    return best[1] if best else [e]
P0.split = split
P0.LABEL = lambda t: EN.get(t, t)
P0.OUTPAR = P0.OUT + '/partial_par_en.json'

if __name__ == '__main__':
    best_all = None
    for seed in [int(a) for a in sys.argv[1:]] or [7]:
        random.seed(seed)
        try: best = json.load(open(P0.OUT + '/partial_par.json'))
        except Exception: best = P0.init()
        bc = P0.cost(best)
        for rnd in range(4):
            cur, cc = best, bc; Tm = 60.0
            for it in range(9000):
                q = P0.mutate(cur); qc = P0.cost(q)
                if qc < cc or random.random() < math.exp(-(qc - cc) / max(Tm, 0.01)):
                    cur, cc = q, qc
                    if cc < bc: best, bc = cur, cc
                Tm *= 0.9992
            print('seed', seed, 'round', rnd, 'cost', round(bc, 1), flush=True)
            if bc < 1: break
        if best_all is None or bc < best_all[0]: best_all = (bc, best)
        if bc < 1: break
    json.dump(best_all[1], open(P0.OUTPAR, 'w'))
    c, notes, G, allb = P0.cost(best_all[1], True); print('최종', round(c, 1), notes)
