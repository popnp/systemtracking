#!/usr/bin/env python3
"""25판 B안 — 고리 17이 DWELLING · USE와 HOUSING PREFERENCE · DEMAND 두 항을 지나는 원.
D → INVESTMENT VALUE · BRAND · STATUS → HPD (둘 다 파선). HPD → D 구간은 기록 없음(선 없음).
배치는 23판(best_v23)에서 출발해 새 원과 함께 다시 계산한다."""
import os, sys, json, math, time, ctypes
os.environ.setdefault('RMAX', str(round(1180 * math.sqrt(2))))
import numpy as np
import model20
import model as M
from model import T, F_

M.NAMES['VALUES'] = (['INVESTMENT VALUE', '· BRAND · STATUS'], '투자 가치 · 브랜드 · 지위')
LONG = int(os.environ.get('LONG17', 1))
M.CIRCLES.append(dict(id='17', a=('D', 'HPD'), long1=bool(LONG), h=(0, 900, 300), nodes=['D', 'VALUES', 'HPD'],
                      seg=[('17–1', '부분', T), ('17–2', '부분', T), None]))

M.NAMES['RESALE'] = (['SALE OF THE', 'CURRENT HOME'], '기존 주택 처분')
LONG18 = int(os.environ.get('LONG18', 1))
M.CIRCLES.append(dict(id='18', a=('V', 'P'), long1=bool(LONG18), h=(0, 700, 200), nodes=['V', 'RESALE', 'P'],
                      seg=[('18–1', '지지', T), ('18–2', '지지', T), None]))

def warm(best):
    x = list(best['x']); nb = sum(1 for e in M.EXTRAS if e[4]); ij = len(x) - nb
    x[ij:ij] = ([300.0, 0.6, 0.6, 0.6] if best.get('n17') is None else []) + [200.0, 0.6, 0.6, 0.6]
    return x

if __name__ == '__main__':
    side = int(sys.argv[1]); seed = int(sys.argv[2]); iters = int(sys.argv[3]); out = sys.argv[4]
    best = json.load(open(f'{M.HERE}/best_v25_l1s1.json'))[0]; best['n17'] = 1
    v = dict(best['variant']); v['side'] = dict(v['side'], **{'18': side})
    L, x0, lo, hi, sig, meta = M.build(v)
    L.set_shape.argtypes = [ctypes.c_double] * 4; L.set_shape(1.6, 0.62, 90, 2.0)
    x = np.clip(np.array(warm(best), float), lo, hi)
    t = time.time()
    c, xb = M.anneal(L, x, lo, hi, sig, iters, seed, T0=25.0, T1=0.2)
    print('long18', LONG18, 'side', side, 'seed', seed, 'cost', round(c, 1), round(time.time() - t), 's', M.parts(L, xb)[1], flush=True)
    json.dump([dict(cost=c, variant=v, x=xb.tolist(), long17=LONG, long18=LONG18)], open(out, 'w'))
