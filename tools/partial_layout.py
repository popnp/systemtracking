#!/usr/bin/env python3
"""A-01 부분 시안 — 구매 노드에 매달린 고리들. 롬바르디식 문법으로 줄인 판.
글자 크기 둘(이름 / 작은 글자), 선 둘(실선 = 지지, 파선 = 부분) + 끊긴 선(자료 없음).
글자만 = 한 고리의 단계, 원 안의 글자 = 여러 고리가 지나는 항. 붉은색 없음(보류).
"""
import math, random, sys, os, html
import numpy as np
from PIL import ImageFont

OUT = '/home/claude/circ/out'
FD = '/usr/share/fonts/opentype/noto/'
FA = ImageFont.truetype(FD + 'NotoSansCJK-Medium.ttc', 100, index=1)
FB = ImageFont.truetype(FD + 'NotoSansCJK-Regular.ttc', 100, index=1)
A, B = 31, 15.5                 # 글자 크기 둘
LW = 2.3; INK = '#151515'
W, H = 2360, 2120
def twA(t): return FA.getlength(t) * A / 100
def twB(t): return FB.getlength(t) * B / 100
RINGFULL = False
def LABEL(t): return t
def P(a, r, c):
    t = math.radians(a); return (c[0] + r * math.sin(t), c[1] - r * math.cos(t))
def ang(p, c): return math.degrees(math.atan2(p[0] - c[0], -(p[1] - c[1]))) % 360

APT = (800, 1950); RR = 430; RAPT = 96; HR = 60
HUB = {'소유': P(315, RR, APT), '구매': P(45, RR, APT)}

def split(t):
    if twA(t) <= 175 or ' ' not in t: return [t]
    parts = t.split(' '); best = None
    for k in range(1, len(parts)):
        a, b = ' '.join(parts[:k]), ' '.join(parts[k:])
        if a.endswith('·'): a = a[:-1].strip(); b = '· ' + b
        m = max(twA(a), twA(b))
        if best is None or m < best[0]: best = (m, [a, b])
    return best[1]

# 고리: 구매(또는 소유)에서 출발해 한 바퀴. (이름, 다음 항으로 가는 연결 번호, 판정, 선 위에 둘 수치 하나)
LOOPS = {
 '02': dict(name='02 세대 · 자산 이전', hubs=['소유', '구매'], seq=[
        ('소유', '02–1', '부분', '48.3 → 95.9'), ('자산가치 상승', '02–2', '지지', '29.9%'),
        ('증여 · 상속', '02–3', '지지', '50.0%'), ('구매', '02–4', '부분', '')]),
 '10': dict(name='10 건축설계', hubs=['구매'], seq=[
        ('구매', '10–6', '지지', '144.63 : 31.74'), ('주동 배치 · 형태', '10–3', '지지', ''),
        ('거대한 연속 입면', '10–4', '지지', '2유형 이상'), ('시각적 분절', '10–5', '부분', '공사비의 5%')],
        tails=[('남향 선호', '주동 배치 · 형태', '10–2', '부분'), ('일조 · 인동간격 · 사업성', '거대한 연속 입면', '', '부분')]),
 '09': dict(name='09 문화 · 선망', hubs=['구매'], seq=[
        ('구매', '09–3', '부분', '45.9%'), ('성공의 표상', '09–4', '부분', '4.2 → 9.86자'),
        ('광고 · 미디어', '09–5', '자료 없음', ''), ('아파트 선망', '09–2', '부분', '76.6%')]),
 '05': dict(name='05 금융', hubs=['구매'], seq=[
        ('구매', '05–1', '지지', '76%'), ('주택 관련 대출', '05–2', '부분', '60.4조'),
        ('금융기관 수익', '05–3', '지지', '20% : 43%'), ('주택금융 공급 유인', '05–4', '지지', '−1.6~2.1%p')]),
 '01': dict(name='01 교육', hubs=[], seq=[
        ('학군지 거주', '01–1', '부분', ''), ('교육환경 접근', '01–2', '지지', '4% → 12%'),
        ('상위 대학 진학', '01–3', '지지', '+50.5%'), ('직업 · 소득', '01–4', '부분', '')]),
}
ORDER = ['02', '10', '09', '05', '01']

def geom(par):
    """par → 각 고리의 중심·반지름·방향·항의 각도"""
    G = {}
    # 02: 소유와 구매를 지나는 원
    r = par['02r']; m = ((HUB['소유'][0] + HUB['구매'][0]) / 2, (HUB['소유'][1] + HUB['구매'][1]) / 2)
    d = math.dist(HUB['소유'], m); k = math.sqrt(r * r - d * d); C = (m[0], m[1] - k)
    a0, a1 = ang(HUB['소유'], C), ang(HUB['구매'], C); T = (a1 - a0) % 360
    G['02'] = dict(C=C, r=r, dir=1, a=[a0, a0 + T * par['02t'][0], a0 + T * par['02t'][1], a1])
    for lid in ('10', '09', '05'):
        r = par[lid + 'r']; C = P(par[lid + 'd'], r, HUB['구매']); aH = ang(HUB['구매'], C); dr = par[lid + 's']
        G[lid] = dict(C=C, r=r, dir=dr, a=[aH] + [aH + dr * t for t in par[lid + 't']])
    C = par['01c']; r = par['01r']
    G['01'] = dict(C=C, r=r, dir=1, a=[par['01a'] + t for t in (0,) + tuple(par['01t'])])
    return G

def node_boxes(G):
    """글자 상자: (x0,y0,x1,y1, 고리, 항 이름)"""
    out = []
    for lid in ORDER:
        g = G[lid]
        for i, (nm, *_r) in enumerate(LOOPS[lid]['seq']):
            if nm in HUB: continue
            p = P(g['a'][i], g['r'], g['C']); ls = split(nm)
            w = max(twA(l) for l in ls); h = len(ls) * A * 1.2
            out.append((p[0] - w / 2 - 12, p[1] - h / 2 - 7, p[0] + w / 2 + 12, p[1] + h / 2 + 7, lid, nm, p, ls))
    return out

def tail_pos(G, lid, tgt, i, par):
    g = G[lid]; k = [s[0] for s in LOOPS[lid]['seq']].index(tgt); p = P(g['a'][k], g['r'], g['C'])
    a = par[lid + 'tail'][i]; L = par[lid + 'tailL'][i]
    return (p[0] + L * math.sin(math.radians(a)), p[1] - L * math.cos(math.radians(a))), p

def cost(par, detail=False):
    G = geom(par); boxes = node_boxes(G); c = 0.0; notes = []
    # 꼬리 글자 상자
    tb = []
    for lid in ORDER:
        for i, (nm, tgt, num, vd) in enumerate(LOOPS[lid].get('tails', [])):
            q, p = tail_pos(G, lid, tgt, i, par); ls = split(nm) if twA(nm) < 260 else [LABEL(nm)]
            w = max(twA(l) for l in ls); h = len(ls) * A * 1.2
            tb.append((q[0] - w / 2 - 12, q[1] - h / 2 - 7, q[0] + w / 2 + 12, q[1] + h / 2 + 7, lid, nm, q, ls))
    allb = boxes + tb
    R = np.array([b[:4] for b in allb])
    # 글자끼리
    for i in range(len(allb)):
        for j in range(i + 1, len(allb)):
            ox = min(R[i, 2], R[j, 2]) - max(R[i, 0], R[j, 0]); oy = min(R[i, 3], R[j, 3]) - max(R[i, 1], R[j, 1])
            if ox > 0 and oy > 0: c += 40 + ox * oy * 0.05
    # 글자가 화면 밖 / 허브 · 아파트 원 위
    for b in allb:
        if b[0] < 150 or b[1] < 330 or b[2] > W - 30 or b[3] > H - 40: c += 200
        for hc, hr in [(HUB['소유'], HR), (HUB['구매'], HR), (APT, RAPT)]:
            dx = max(b[0] - hc[0], 0, hc[0] - b[2]); dy = max(b[1] - hc[1], 0, hc[1] - b[3])
            if math.hypot(dx, dy) < hr + 14: c += 150
    # 선이 남의 글자를 지나가는가 (자기 양 끝 글자는 제외)
    def arc_samples(Cc, r, a_from, a_to, dr):
        sw = ((a_to - a_from) * dr) % 360 or 360
        ts = a_from + dr * np.arange(0, sw, 0.6); t = np.radians(ts)
        return Cc[0] + r * np.sin(t), Cc[1] - r * np.cos(t)
    for lid in ORDER:
        g = G[lid]; seq = LOOPS[lid]['seq']; n = len(seq)
        for i in range(n):
            if seq[i][2] == '자료 없음': continue
            xs, ys = arc_samples(g['C'], g['r'], g['a'][i], g['a'][(i + 1) % n], g['dir'])
            inside = (xs[:, None] > R[None, :, 0]) & (xs[:, None] < R[None, :, 2]) & (ys[:, None] > R[None, :, 1]) & (ys[:, None] < R[None, :, 3])
            for k, b in enumerate(allb):
                if b[4] == lid and b[5] in (seq[i][0], seq[(i + 1) % n][0]): continue
                hit = int(inside[:, k].sum())
                if hit: c += 30 + hit * 4; notes.append((lid, seq[i][1], b[5], hit))
            # 남의 허브나 아파트 원을 지나가면
            for hn, hc, hr in [('소유', HUB['소유'], HR), ('구매', HUB['구매'], HR), ('아파트', APT, RAPT)]:
                if hn in LOOPS[lid]['hubs']: continue
                dd = np.hypot(xs - hc[0], ys - hc[1])
                if (dd < hr + 16).any(): c += 300
        # 간격: 항 사이가 너무 좁으면
        for i in range(n):
            sw = ((g['a'][(i + 1) % n] - g['a'][i]) * g['dir']) % 360
            if sw * math.pi / 180 * g['r'] < 330: c += 120
    # 아파트 고리(소유–구매 구간 주변)가 글자를 지나가면
    t = np.radians(np.arange(0, 360, 0.6) if RINGFULL else np.arange(270, 451, 0.6)); xs = APT[0] + RR * np.sin(t); ys = APT[1] - RR * np.cos(t)
    inside = (xs[:, None] > R[None, :, 0]) & (xs[:, None] < R[None, :, 2]) & (ys[:, None] > R[None, :, 1]) & (ys[:, None] < R[None, :, 3])
    c += inside.sum() * (30 if RINGFULL else 6)
    # 꼬리 선이 글자를 지나가면
    for lid in ORDER:
        for i, (nm, tgt, num, vd) in enumerate(LOOPS[lid].get('tails', [])):
            q, p = tail_pos(G, lid, tgt, i, par)
            xs = np.linspace(q[0], p[0], 60); ys = np.linspace(q[1], p[1], 60)
            inside = (xs[:, None] > R[None, :, 0]) & (xs[:, None] < R[None, :, 2]) & (ys[:, None] > R[None, :, 1]) & (ys[:, None] < R[None, :, 3])
            for k, b in enumerate(allb):
                if b[5] in (nm, tgt): continue
                if inside[:, k].any(): c += 60
            # 꼬리 글자는 자기 원 밖에
            if math.dist(q, G[lid]['C']) < G[lid]['r'] + 60: c += 200
    # 원의 방향이 너무 가까우면 (겹쳐 보임)
    ds = sorted([par['10d'], par['09d'], par['05d']])
    for a, b in zip(ds, ds[1:]):
        if b - a < 46: c += (46 - (b - a)) * 12
    # 원이 화면 아래 · 오른쪽으로 잘리지 않게
    for lid in ('10', '09', '05', '01', '02'):
        g = G[lid]
        if g['C'][1] + g['r'] > H - 70: c += (g['C'][1] + g['r'] - (H - 70)) * 8
        if g['C'][0] + g['r'] > W - 60: c += (g['C'][0] + g['r'] - (W - 60)) * 8
        if g['C'][1] - g['r'] < 330: c += (330 - (g['C'][1] - g['r'])) * 8
    # 01은 다른 원과 닿지 않게
    for lid in ('02', '10', '09', '05'):
        gap = math.dist(G['01']['C'], G[lid]['C']) - G['01']['r'] - G[lid]['r']
        if gap < 90: c += (90 - gap) * 6
    return (c, notes, G, allb) if detail else c

def init():
    return {'02r': 440, '02t': [0.33, 0.67],
            '10r': 330, '10d': 2, '10s': -1, '10t': [100, 190, 275], '10tail': [300, 20], '10tailL': [230, 230],
            '09r': 320, '09d': 52, '09s': 1, '09t': [95, 175, 275],
            '05r': 330, '05d': 100, '05s': 1, '05t': [90, 180, 270],
            '01c': (1850, 700), '01r': 280, '01a': 200, '01t': [90, 180, 270]}
def mutate(p):
    q = {k: (list(v) if isinstance(v, list) else v) for k, v in p.items()}
    k = random.choice(list(q.keys()))
    if k == '02r': q[k] = min(520, max(400, q[k] + random.gauss(0, 15)))
    elif k in ('10r', '09r', '05r'): q[k] = min(390, max(290, q[k] + random.gauss(0, 12)))
    elif k == '01r': q[k] = min(320, max(260, q[k] + random.gauss(0, 10)))
    elif k in ('10d', '09d', '05d'):
        lo, hi = {'10d': (-14, 22), '09d': (36, 72), '05d': (88, 118)}[k]; q[k] = min(hi, max(lo, q[k] + random.gauss(0, 5)))
    elif k in ('10s', '09s', '05s'):
        if random.random() < 0.15: q[k] = -q[k]
    elif k == '02t':
        i = random.randrange(2); q[k][i] = min(0.9, max(0.1, q[k][i] + random.gauss(0, 0.04))); q[k].sort()
    elif k.endswith('t') and k != '02t':
        i = random.randrange(3); q[k][i] = min(325, max(35, q[k][i] + random.gauss(0, 9))); q[k].sort()
    elif k == '01a': q[k] = (q[k] + random.gauss(0, 12)) % 360
    elif k == '01c': q[k] = (min(2000, max(1650, q[k][0] + random.gauss(0, 25))), min(900, max(600, q[k][1] + random.gauss(0, 25))))
    elif k.endswith('tail'):
        i = random.randrange(len(q[k])); q[k][i] = (q[k][i] + random.gauss(0, 14)) % 360
    elif k.endswith('tailL'):
        i = random.randrange(len(q[k])); q[k][i] = min(330, max(170, q[k][i] + random.gauss(0, 20)))
    return q

if __name__ == '__main__':
    random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
    best = init(); bc = cost(best)
    for rnd in range(4):
        cur, cc = best, bc; Tm = 60.0
        for it in range(9000):
            q = mutate(cur); qc = cost(q)
            if qc < cc or random.random() < math.exp(-(qc - cc) / max(Tm, 0.01)):
                cur, cc = q, qc
                if cc < bc: best, bc = cur, cc
            Tm *= 0.9992
        print('round', rnd, 'cost', round(bc, 1), flush=True)
        if bc < 1: break
    import json
    json.dump(best, open(OUT + '/partial_par.json', 'w'))
    c, notes, G, allb = cost(best, True); print('최종', round(c, 1), notes)
