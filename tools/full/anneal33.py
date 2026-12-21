#!/usr/bin/env python3
"""33판 시험 — 다섯 접점(취득 · 생산공급 · 기존재고 · 거주사용 · 소유)을 아파트 둘레 원 위에 72°씩 같은 간격으로 고정하고,
나머지 배치는 26~27판(best_v25b_l0s-1)에서 출발해 다시 계산한다."""
import os, sys, json, math, time, ctypes
os.environ['LONG17'] = '1'; os.environ['LONG18'] = '0'
import numpy as np
import model25
import model as M
M.HUBANG.update({'A': 0, 'S': 72, 'K': 144, 'D': 216, 'O': 288})
if __name__ == '__main__':
    seed = int(sys.argv[1]); iters = int(sys.argv[2]); out = sys.argv[3]
    best = json.load(open(f'{M.HERE}/best_v25b_l0s-1.json'))[0]
    v = best['variant']
    L, x0, lo, hi, sig, meta = M.build(v)
    L.set_shape.argtypes = [ctypes.c_double] * 4; L.set_shape(1.6, 0.62, 90, 2.0)
    x = np.clip(np.array(best['x'], float), lo, hi)
    print('시작 비용', round(M.parts(L, x)[0], 1), M.parts(L, x)[1], flush=True)
    t = time.time()
    c, xb = M.anneal(L, x, lo, hi, sig, iters, seed, T0=25.0, T1=0.2)
    print('seed', seed, 'cost', round(c, 1), round(time.time() - t), 's', M.parts(L, xb)[1], flush=True)
    json.dump([dict(cost=c, variant=v, x=xb.tolist(), long17=1, long18=0, hubang=M.HUBANG)], open(out, 'w'))
