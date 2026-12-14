import os, sys, json, math
os.environ.setdefault('RMAX', str(round(1180 * math.sqrt(2))))
import numpy as np, model20, model as M
src, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
b = json.load(open(src))[k]
L, x, lo, hi, sig, meta = M.build(b['variant'])
best = (b['cost'], b['x'])
for sd in (11, 12):
    c, xb = M.anneal(L, np.array(b['x']), lo, hi, sig, 600000, sd, T0=15.0, T1=0.2)
    print(k, sd, round(c, 1), flush=True)
    if c < best[0]: best = (c, xb.tolist())
json.dump([dict(cost=best[0], variant=b['variant'], x=best[1])], open(out, 'w'))
print('refined', round(best[0], 1), M.parts(L, np.array(best[1]))[1])
