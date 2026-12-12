import json, sys, numpy as np
import model as M
v = json.loads(sys.argv[1]); iters = int(sys.argv[2]); seeds = [int(s) for s in sys.argv[3].split(',')]; tag = sys.argv[4]
res = []
for sd in seeds:
    L, x, lo, hi, sig, meta = M.build(v)
    c, xb = M.anneal(L, x, lo, hi, sig, iters, sd)
    # 식힌 뒤 한 번 더 (낮은 온도에서 다듬기)
    c2, xb2 = M.anneal(L, xb, lo, hi, sig * 0.4, iters // 3, sd + 77, 6.0, 0.1)
    if c2 < c: c, xb = c2, xb2
    res.append(dict(cost=c, variant=v, x=xb.tolist())); print(tag, sd, round(c, 1), M.parts(L, xb)[1], flush=True)
res.sort(key=lambda r: r['cost']); json.dump(res, open(f'best_{tag}.json', 'w'))
