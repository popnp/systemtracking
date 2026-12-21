#!/usr/bin/env python3
"""33판 — 다섯 접점(취득 · 생산공급 · 기존재고 · 거주사용 · 소유)을 아파트 둘레 첫째 원 위에 72°씩 고정하고,
원형 다섯(취득자금 P · 주거 선호수요 HPD · 정비개발사업 R · 임대차전세 LJ · 주택가격 V)을 둘째 원(반지름 R2 = 첫째 원의 2배) 위
36° 격자 칸에 고정한 뒤 나머지를 다시 계산한다.
GRID=36: P 0° · HPD 36° · R 108° · LJ 252° · V 288°  (고리 02 · 03 · 10이 모두 한 원으로 자연스럽게 돈다)
GRID=72: P 0° · HPD 72° · R 144° · LJ 216° · V 288°  (접점과 같은 방향 다섯 칸 — 고리 10 · 03이 252° 돌아간다, 비교용)
실행: GRID=36 python3 anneal33.py 시드 반복수 출력.json"""
import os, sys, json, math, time, ctypes
os.environ['LONG17'] = '1'; os.environ['LONG18'] = '0'
import numpy as np
import model25
import model as M
M.HUBANG.update({'A': 0, 'S': 72, 'K': 144, 'D': 216, 'O': 288})
GRIDS = {'36': {'P': 0, 'HPD': 36, 'R': 108, 'LJ': 252, 'V': 288},
         '72': {'P': 0, 'HPD': 72, 'R': 144, 'LJ': 216, 'V': 288}}
GRID = os.environ.get('GRID', '36'); M.R2 = 2 * M.RR
M.FIXED.update({k: (a, M.R2) for k, a in GRIDS[GRID].items()})
# 첫째 원 안은 아파트만: 원 안을 지나는 선의 벌점을 10배로. 이웃한 두 접점을 바로 잇는 관계(02–4 · 03–4, 그리고 그릴 때의 Q–1)는
# 첫째 원의 호 위에 그리므로 배치 계산에서는 고리 원의 조각으로 세지 않는다. 27판에서 더한 02–5도 계산에 넣는다.
CLEAR = os.environ.get('CLEAR', '1') == '1'
if CLEAR:
    M.INSIDE_W = float(os.environ.get('INW', 8.0))
    for C in M.CIRCLES:
        n_ = C['nodes']
        for k, s_ in enumerate(C['seg']):
            a_, b_ = n_[k], n_[(k + 1) % len(n_)]
            if s_ and a_ in M.HUBANG and b_ in M.HUBANG and (M.HUBANG[b_] - M.HUBANG[a_]) % 360 in (72, 288): C['seg'][k] = None
    M.EXTRAS += [('GIFT', 'O', '02–5', '지지', M.F_)]   # X–5는 그릴 때 더하는 항(조합원 분담금)이라 계산에 못 넣는다
if __name__ == '__main__':
    seed = int(sys.argv[1]); iters = int(sys.argv[2]); out = sys.argv[3]
    src = json.load(open(os.environ.get('SRC', f'{M.HERE}/best_v33_pent.json')))[0]
    v = src['variant']
    L, x0, lo, hi, sig, meta = M.build(v)
    L.set_shape.argtypes = [ctypes.c_double] * 4; L.set_shape(1.6, 0.62, 90, 2.0)
    LOCK = [s_ for s_ in os.environ.get('LOCK', '').split(',') if s_]   # 한 점 고리의 원을 접점 바깥쪽으로(d0 = 0 근처)
    x = np.array(src['x'], float)
    for cid in LOCK:
        c_ = [C['id'] for C in M.CIRCLES].index(cid); j = meta['pdix'][c_]
        lo[j], hi[j] = -25.0, 25.0; x[j] = 0.0
    x = np.clip(x, lo, hi)
    print('GRID', GRID, '세 점 원', [M.CIRCLES[c]['id'] for c in meta['three']], '시작 비용', round(M.parts(L, x)[0], 1), flush=True)
    t = time.time()
    c, xb = M.anneal(L, x, lo, hi, sig, iters, seed, T0=float(os.environ.get('T0', 60)), T1=0.2)
    print('GRID', GRID, 'seed', seed, 'cost', round(c, 1), round(time.time() - t), 's', M.parts(L, xb)[1], flush=True)
    json.dump([dict(cost=c, variant=v, x=xb.tolist(), long17=1, long18=0, hubang=M.HUBANG, fixed=M.FIXED, r2=M.R2, grid=GRID)], open(out, 'w'))
