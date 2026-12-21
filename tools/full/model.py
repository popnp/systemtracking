#!/usr/bin/env python3
"""A-01 전체 지도 — 구조 정의(다섯 접점 + 공유 노드)와 배치 계산.
고리 = 원. 원 안의 글자 = 접점 또는 여러 고리가 지나는 항. 글자만 = 한 고리의 단계."""
import ctypes, json, math, os, subprocess, sys, itertools
import numpy as np
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FM = '/root/.fonts/SpaceMono_400Regular.ttf'
F100 = ImageFont.truetype(FM, 100)
A, B = 26, 17
LW = 2.3; INK = '#151515'
RR, RAPT = 450, 104
RMAX = float(os.environ.get('RMAX', 1180))
MAXM = 10
def tw(t, s): return F100.getlength(t) * s / 100
def P(a, r, c=(0, 0)):
    t = math.radians(a); return (c[0] + r * math.sin(t), c[1] - r * math.cos(t))
def ang(p, c=(0, 0)): return math.degrees(math.atan2(p[0] - c[0], -(p[1] - c[1]))) % 360

HUBANG = {'A': 0, 'S': 98, 'K': 148, 'D': 212, 'O': 262}
# 이름 (영문은 제가 옮긴 것 — 확인 필요)
NAMES = {
 'APT': (['APARTMENT'], '아파트'), 'A': (['ACQUISITION'], '거래 · 취득'), 'S': (['PRODUCTION', '· SUPPLY'], '생산 · 공급'),
 'K': (['EXISTING', 'STOCK'], '기존 재고'), 'D': (['DWELLING', '· USE'], '거주 · 사용'), 'O': (['OWNERSHIP'], '소유'),
 'V': (['HOUSE PRICE', '· ASSET', 'VALUE'], '주택가격 · 자산가치'), 'P': (['PURCHASE', 'FUNDS'], '취득자금'),
 'HPD': (['HOUSING', 'PREFERENCE', '· DEMAND'], '주거 선호 · 수요'), 'R': (['RENEWAL ·', 'DEVELOPMENT', 'PROJECTS'], '정비 · 개발사업'),
 'LJ': (['LEASE', '· JEONSE'], '임대차 · 전세'),
 'GIFT': (['GIFT ·', 'INHERITANCE'], '증여 · 상속'),
 'SCHOOLING': (['ACCESS TO', 'SCHOOLING'], '교육환경 접근'), 'UNIV': (['TOP UNIVERSITY', 'ADMISSION'], '상위 대학 진학'), 'JOB': (['JOB · INCOME'], '직업 · 소득'),
 'AGEING': (['AGEING ·', '30-YEAR RULE'], '노후화(재건축 연한)'),
 'LOWRISE': (['LOW-RISE', 'HOUSING'], '저층 주거지 · 비아파트'), 'EXPECT': (['EXPECTATION OF', 'DEVELOPMENT'], '개발 기대'),
 'LOANS': (['HOUSING', 'LOANS'], '주택 관련 대출'), 'PROFIT': (["LENDERS'", 'PROFIT'], '금융기관 수익'), 'INCENT': (['INCENTIVE', 'TO LEND'], '주택금융 공급 유인'),
 'REVENUE': (["BUILDERS'", 'REVENUE'], '건설 · 개발사업 수익'), 'DEPEND': (['DEPENDENCE ON', 'HOUSING WORK'], '주택사업 의존'),
 'TAX': (['TAX', 'REVENUE'], '조세 수입'), 'PUBINV': (['PUBLIC', 'INVESTMENT'], '공공투자'),
 'HPROB': (['HOUSING', 'PROBLEM'], '주택 · 부동산 문제'), 'DEMAND': (['ELECTORAL', 'DEMAND'], '선거의 공급 · 개발 요구'),
 'PLEDGES': (['CAMPAIGN', 'PLEDGES'], '정치적 공약'), 'VOTERS': (['OWNERS AS', 'BENEFICIARIES'], '수혜 집단(소유자)'),
 'SIGN': (['SIGN OF', 'SUCCESS'], '성공의 표상'), 'ADS': (['ADVERTISING', '· MEDIA'], '광고 · 미디어'),
 'LAYOUT': (['BLOCK LAYOUT', '· FORM'], '주동 배치 · 형태'), 'FACADE': (['MASSIVE', 'CONTINUOUS', 'FACADE'], '거대한 연속 입면'),
 'ARTIC': (['VISUAL', 'ARTICULATION'], '시각적 분절'), 'SALE': (['SALE PRICE', 'SETTING'], '분양가 산정'),
 'SUN': (['SUNLIGHT ·', 'BLOCK SPACING', '· FEASIBILITY'], '일조 · 인동간격 · 사업성'),
 'UNRET': (['UNRETURNED', 'DEPOSITS'], '보증금 미반환'),
}
CIRCLED = ['APT', 'A', 'S', 'K', 'D', 'O', 'V', 'P', 'HPD', 'R', 'LJ']
T, F_ = True, False
# 고리: 원 위의 항을 도는 순서대로. seg[k] = 항 k → k+1 의 (번호, 판정, 화살촉). None = 선 없음.
CIRCLES = [
 dict(id='02', a=('O', 'A'), long1=T, h=(90, 520, 260), nodes=['O', 'V', 'GIFT', 'P', 'A'],
      seg=[('02–1', '부분', T), ('02–2', '지지', T), ('02–3', '지지', F_), ('02–3', '지지', T), ('02–4', '부분', T)]),
 dict(id='10', a=('A', 'S'), long1=T, h=(160, 560, 330), nodes=['A', 'HPD', 'LAYOUT', 'FACADE', 'ARTIC', 'SALE', 'S'],
      seg=[('10–6', '지지', T), ('10–2', '부분', T), ('10–3', '지지', T), ('10–4', '지지', T), ('10–5', '부분', F_), ('10–5', '부분', T), None]),
 dict(id='03', a=('K', 'S'), long1=T, h=(80, 460, 250), nodes=['K', 'AGEING', 'R', 'S'],
      seg=[('03–1', '지지', T), ('03–2', '지지', T), ('03–3', '지지', T), ('03–4', '자료 없음', F_)]),
 dict(id='05', a=('A', 'P'), long1=T, h=(60, 460, 240), nodes=['A', 'LOANS', 'PROFIT', 'INCENT', 'P'],
      seg=[('05–1', '지지', T), ('05–2', '부분', T), ('05–3', '지지', T), ('05–4', '지지', F_), ('05–4', '지지', T)]),
 dict(id='07', a=('A', 'V'), long1=T, h=(40, 620, 260), nodes=['A', 'TAX', 'PUBINV', 'V'],
      seg=[('07–1', '지지', T), ('07–2', '부분', T), ('07–3', '지지', T), ('07–4', '부분', T)]),
 dict(id='09', a=('A', 'HPD'), long1=T, h=(60, 460, 240), nodes=['A', 'SIGN', 'ADS', 'HPD'],
      seg=[('09–3', '부분', T), ('09–4', '부분', T), ('09–5', '자료 없음', F_), ('09–2', '부분', T)]),
 dict(id='04', a=('R', 'S'), long1=F_, h=(30, 460, 200), nodes=['R', 'S', 'EXPECT'],
      seg=[('04–2', '부분', T), ('04–3', '부분', T), ('04–4', '부분', T)]),
 dict(id='06', a=('S', 'R'), long1=T, h=(60, 520, 260), nodes=['S', 'REVENUE', 'DEPEND', 'R'],
      seg=[('06–1', '지지', T), ('06–2', '지지', T), ('06–3', '지지', T), ('06–4', '부분', T)]),
 dict(id='08', a=('R', None), r=(240, 400, 300), nodes=['R', 'VOTERS', 'DEMAND', 'PLEDGES'],
      seg=[('08–4', '부분', T), ('08–5', '지지', T), ('08–2', '지지', T), ('08–3', '부분', T)]),
 dict(id='01', a=('D', None), r=(240, 400, 290), nodes=['D', 'SCHOOLING', 'UNIV', 'JOB'],
      seg=[('01–1', '부분', T), ('01–2', '지지', T), ('01–3', '지지', T), ('01–4', '부분', T)]),
]
# 원 밖의 선: (출발, 도착, 번호, 판정, 휘는가)
EXTRAS = [
 ('LJ', 'P', 'J–1', '지지', T), ('LJ', 'UNRET', 'J–2', '지지', F_), ('O', 'LJ', 'J–3', '자료 없음', F_), ('LJ', 'D', 'J–3', '자료 없음', F_),
 ('LOWRISE', 'R', '04–1', '지지', F_), ('HPROB', 'DEMAND', '08–1', '지지', F_), ('SUN', 'FACADE', '10–c', '부분', F_),
]
TAILS = {'UNRET': 'LJ', 'LOWRISE': 'R', 'HPROB': 'DEMAND', 'SUN': 'FACADE'}
FREE = {'LJ': ((-1100, -560), (-250, 640), (-760, 300))}
STYLE = {'지지': 1, '부분': 2, '자료 없음': 3}
# 둘째 원 등 고정점: {항: (각도, 반지름)} — 비어 있으면 예전과 같다(33판부터 씀)
FIXED = {}
R2 = 0.0
INSIDE_W = 0.8   # 첫째 원 안을 지나는 선의 벌점(표본 한 점마다)

def label_geom(k):
    ls = NAMES[k][0]; w = max(tw(l, A) for l in ls); h = len(ls) * A * 1.2
    if k in CIRCLED:
        return dict(shape=1, hw=0, hh=0, rad=(RAPT if k == 'APT' else math.hypot(w / 2, h / 2) + 13))
    return dict(shape=0, hw=w / 2 + 11, hh=h / 2 + 6, rad=0)

def build(variant):
    """variant: {'side': {id: ±1 (바깥=+1)}, 'dir': {id: ±1}} → C 모델을 세우고 (ids, x0, lo, hi, sig, meta)"""
    ids = ['APT'] + list(HUBANG) + [k for k in NAMES if k not in HUBANG and k != 'APT']
    ix = {k: i for i, k in enumerate(ids)}; n = len(ids)
    typ = np.zeros(n, np.int32); fx = np.zeros(n); fy = np.zeros(n); p0 = -np.ones(n, np.int32); tgt = -np.ones(n, np.int32)
    shape = np.zeros(n, np.int32); hw = np.zeros(n); hh = np.zeros(n); rad = np.zeros(n); ring = np.zeros(n, np.int32)
    x0, lo, hi, sig = [], [], [], []
    def par(v, a, b, s): x0.append(v); lo.append(a); hi.append(b); sig.append(s); return len(x0) - 1
    for k in ids:
        g = label_geom(k); i = ix[k]; shape[i] = g['shape']; hw[i] = g['hw']; hh[i] = g['hh']; rad[i] = g['rad']
        if k == 'APT': typ[i] = 0
        elif k in HUBANG: typ[i] = 0; fx[i], fy[i] = P(HUBANG[k], RR); ring[i] = 1
        elif k in FIXED:
            typ[i] = 0; fx[i], fy[i] = P(*FIXED[k]); ring[i] = 2
            if k in FREE: (xa, xb), (ya, yb), (xi, yi) = FREE[k]; par(xi, xa, xb, 1e-9); par(yi, ya, yb, 1e-9)
        elif k in FREE:
            typ[i] = 2; (xa, xb), (ya, yb), (xi, yi) = FREE[k]; p0[i] = par(xi, xa, xb, 60); par(yi, ya, yb, 60)
        elif k in TAILS:
            typ[i] = 3; tgt[i] = ix[TAILS[k]]; p0[i] = par(0, -150, 150, 25); par(250, 190, 340, 25)
        else: typ[i] = 1
    nc = len(CIRCLES)
    a1 = np.zeros(nc, np.int32); a2 = -np.ones(nc, np.int32); ja = np.zeros(nc, np.int32); m = np.zeros(nc, np.int32)
    dr = np.ones(nc, np.int32); side = np.ones(nc, np.int32); pr = np.zeros(nc, np.int32); pd = -np.ones(nc, np.int32); pw = np.zeros(nc, np.int32)
    node = -np.ones((nc, MAXM), np.int32); style = np.zeros((nc, MAXM), np.int32)
    meta = dict(two=[])
    for c, C in enumerate(CIRCLES):
        a1[c] = ix[C['a'][0]]; m[c] = len(C['nodes'])
        for k, nm in enumerate(C['nodes']): node[c, k] = ix[nm]
        for k, s in enumerate(C['seg']): style[c, k] = STYLE[s[1]] if s else 0
        if C['a'][1]:
            a2[c] = ix[C['a'][1]]; ja[c] = C['nodes'].index(C['a'][1])
            h0, h1, hi_ = C['h']; pr[c] = par(hi_, h0, h1, 30)
            side[c] = variant['side'].get(C['id'], 1); meta['two'].append(c)
        else:
            r0, r1, ri = C['r']; pr[c] = par(ri, r0, r1, 18); pd[c] = par(variant.get('d0', {}).get(C['id'], 0), -105, 105, 14)
            dr[c] = variant['dir'].get(C['id'], 1)
        pw[c] = len(x0)
        for k in range(len(C['nodes'])): par(0.6, 0.22, 1.0, 0.12)
    xe = [(ix[a], ix[b], (par(0.0, -0.42, 0.42, 0.08) if bend else -1), STYLE[v]) for a, b, num, v, bend in EXTRAS]
    L = lib()
    I = lambda a: np.ascontiguousarray(a, np.int32).ctypes.data_as(ctypes.POINTER(ctypes.c_int))
    D = lambda a: np.ascontiguousarray(a, np.float64).ctypes.data_as(ctypes.POINTER(ctypes.c_double))
    keep = [typ, fx, fy, p0, tgt, shape, hw, hh, rad, ring]
    L.set_items(n, I(typ), D(fx), D(fy), I(p0), I(tgt), I(shape), D(hw), D(hh), D(rad), I(ring))
    L.set_globals(ctypes.c_double(RR), ctypes.c_double(RMAX))
    L.set_ring2(ctypes.c_double(R2)); L.set_inside(ctypes.c_double(INSIDE_W))
    xe = np.array(xe, np.int32)
    L.set_extras(len(xe), I(xe[:, 0].copy()), I(xe[:, 1].copy()), I(xe[:, 2].copy()), I(xe[:, 3].copy()))
    # 두 점을 지나는 원: 중심의 쪽(side)과 도는 방향(dir)을 정한다. 앞의 원이 정해져야 뒤의 원의 점이 나오므로 차례로.
    x = np.array(x0, float)
    fixedset = set(HUBANG) | set(FIXED)
    def _cc(p, q, r_):
        (ax, ay), (bx, by), (cx_, cy_) = p, q, r_; dd = 2 * (ax * (by - cy_) + bx * (cy_ - ay) + cx_ * (ay - by))
        ux = ((ax*ax + ay*ay) * (by - cy_) + (bx*bx + by*by) * (cy_ - ay) + (cx_*cx_ + cy_*cy_) * (ay - by)) / dd
        uy = ((ax*ax + ay*ay) * (cx_ - bx) + (bx*bx + by*by) * (ax - cx_) + (cx_*cx_ + cy_*cy_) * (bx - ax)) / dd
        return ux, uy
    meta['three'] = []
    for c, C in enumerate(CIRCLES):
        fk = [k for k, nm in enumerate(C['nodes']) if nm in fixedset]
        if len(fk) < 3: continue
        pts = [P(HUBANG[C['nodes'][k]], RR) if C['nodes'][k] in HUBANG else P(*FIXED[C['nodes'][k]]) for k in fk]
        cen = _cc(*pts[:3]); an = [ang(p, cen) for p in pts]
        tot = {d: sum(((an[(i + 1) % len(an)] - an[i]) * d) % 360 for i in range(len(an))) for d in (1, -1)}
        dr[c] = 1 if tot[1] <= tot[-1] else -1; meta['three'].append(c)
    for c in range(nc):
        if a2[c] < 0 or c in meta['three']: continue
        best = None
        for sd in (1, -1):
            side[c] = sd
            L.set_circles(nc, I(a1), I(a2), I(ja), I(m), I(dr), I(side), I(pr), I(pd), I(pw), I(node.ravel().copy()), I(style.ravel().copy()))
            g = geom(L, x, n, nc, len(xe)); cx, cy, r = g['cc'][c]
            dist = math.hypot(cx, cy)
            if best is None or dist > best[0]: best = (dist, sd)
        out = best[1]; side[c] = out if variant['side'].get(CIRCLES[c]['id'], 1) == 1 else -out
        dr[c] = 1
        L.set_circles(nc, I(a1), I(a2), I(ja), I(m), I(dr), I(side), I(pr), I(pd), I(pw), I(node.ravel().copy()), I(style.ravel().copy()))
        g = geom(L, x, n, nc, len(xe)); cx, cy, r = g['cc'][c]
        pa = (g['px'][a1[c]], g['py'][a1[c]]); pb = (g['px'][a2[c]], g['py'][a2[c]])
        sw = (ang(pb, (cx, cy)) - ang(pa, (cx, cy))) % 360
        dr[c] = 1 if (sw > 180) == bool(CIRCLES[c]['long1']) else -1
    L.set_circles(nc, I(a1), I(a2), I(ja), I(m), I(dr), I(side), I(pr), I(pd), I(pw), I(node.ravel().copy()), I(style.ravel().copy()))
    meta.update(ids=ids, ix=ix, n=n, nc=nc, nx=len(xe), dir=[int(v) for v in dr], side=[int(v) for v in side], pdix=[int(v) for v in pd],
                lab={k: label_geom(k) for k in ids})
    return L, x, np.array(lo, float), np.array(hi, float), np.array(sig, float), meta

_lib = None
def lib():
    global _lib
    if _lib is None:
        so = HERE + '/layout.so'
        if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(HERE + '/layout.c'):
            subprocess.check_call(['gcc', '-O3', '-march=native', '-shared', '-fPIC', '-o', so, HERE + '/layout.c', '-lm'])
        _lib = ctypes.CDLL(so)
        _lib.anneal.restype = ctypes.c_double; _lib.cost_parts.restype = ctypes.c_double
        _lib.anneal.argtypes = [ctypes.POINTER(ctypes.c_double)] * 4 + [ctypes.c_int, ctypes.c_long, ctypes.c_double, ctypes.c_double, ctypes.c_ulonglong]
    return _lib
def geom(L, x, n, nc, nx):
    D = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double))
    x = np.ascontiguousarray(x, float); px = np.zeros(n); py = np.zeros(n); cc = np.zeros(nc * 3); an = np.zeros(nc * MAXM); xg = np.zeros(max(nx, 1) * 5)
    L.get_geom(D(x), D(px), D(py), D(cc), D(an), D(xg))
    return dict(px=px, py=py, cc=cc.reshape(nc, 3), ang=an.reshape(nc, MAXM), xg=xg.reshape(-1, 5))
def parts(L, x):
    D = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double)); p = np.zeros(8); x = np.ascontiguousarray(x, float)
    c = L.cost_parts(D(x), D(p)); return c, dict(zip(['글자겹침', '선-글자', '간격', '바깥', '원 스침', '긴 선', '고리 안', '엇갈림'], [round(float(v), 1) for v in p[:8]]))
def anneal(L, x, lo, hi, sig, iters, seed, T0=60.0, T1=0.3):
    D = lambda a: a.ctypes.data_as(ctypes.POINTER(ctypes.c_double)); x = np.ascontiguousarray(x.copy(), float)
    c = L.anneal(D(x), D(lo), D(hi), D(sig), len(x), iters, T0, T1, seed); return c, x

if __name__ == '__main__':
    import time
    iters = int(sys.argv[1]) if len(sys.argv) > 1 else 300000
    seeds = [int(s) for s in sys.argv[2].split(',')] if len(sys.argv) > 2 else [1, 2, 3]
    tag = sys.argv[3] if len(sys.argv) > 3 else 'a'
    res = []
    variants = []
    part = int(os.environ.get('PART', 0)); nparts = int(os.environ.get('NPARTS', 1))
    for s04, s06, s09, d08, d01 in itertools.product((1, -1), repeat=5):
        variants.append(dict(side={'04': s04, '06': s06, '09': s09}, dir={'08': d08, '01': d01}))
    variants = variants[part::nparts]
    t = time.time()
    for vi, v in enumerate(variants):
        L, x, lo, hi, sig, meta = build(v)
        for sd in seeds:
            c, xb = anneal(L, x, lo, hi, sig, iters, sd * 1000 + vi)
            res.append((c, vi, sd, xb.tolist()))
    res.sort(key=lambda r: r[0])
    print('걸린 시간', round(time.time() - t, 1), 's · 시도', len(res))
    for c, vi, sd, xb in res[:6]:
        L, x, lo, hi, sig, meta = build(variants[vi]); print(round(c, 1), variants[vi], 'seed', sd, parts(L, np.array(xb))[1])
    json.dump([dict(cost=c, variant=variants[vi], x=xb) for c, vi, sd, xb in res[:8]], open(f'{HERE}/best_{tag}.json', 'w'))
