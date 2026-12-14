import os, sys, json, math
os.environ.setdefault('RMAX', str(round(1180 * math.sqrt(2))))
import numpy as np, ctypes, model20, model as M
src, k, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
b = json.load(open(src))[k]
L, x, lo, hi, sig, meta = M.build(b["variant"]); L.set_shape.argtypes=[ctypes.c_double]*4; L.set_shape(*[float(v) for v in os.environ.get("SHAPE","1.45,0.82,40,1.2").split(",")])
best = (b['cost'], b['x'])
for sd in [int(os.environ.get("SEED",11))]:
    c, xb = M.anneal(L, np.array(b['x']), lo, hi, sig, int(os.environ.get("IT",600000)), sd, T0=15.0, T1=0.2)
    print(k, sd, round(c, 1), flush=True)
    if c < best[0]: best = (c, xb.tolist())
json.dump([dict(cost=best[0], variant=b['variant'], x=best[1])], open(out, 'w'))
print('refined', round(best[0], 1), M.parts(L, np.array(best[1]))[1])
