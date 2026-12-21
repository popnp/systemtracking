#!/usr/bin/env python3
# 33판 배치에서 다섯 접점으로부터 각 항까지 선 몇 개 거리인지 세고(/tmp/hops.json), 고리마다 같은 거리의 항이 몇 개인지 본다. 실행: PYTHONPATH=. python3 hops33.py
import os, sys, io, contextlib, math, json, collections
sys.argv=['draw33.py']
import draw33
import draw26 as D26, model as M
with contextlib.redirect_stdout(io.StringIO()): d, cnt = D26.make()
hubs=list(M.HUBANG)
adj=collections.defaultdict(set)
for pc in d.pieces:
    a,b=pc['n1'],pc['n2']
    if a==b: continue
    adj[a].add(b); adj[b].add(a)
dist={h:0 for h in hubs}; q=list(hubs)
while q:
    u=q.pop(0)
    for v in adj[u]:
        if v not in dist: dist[v]=dist[u]+1; q.append(v)
nodes=[k for k in d.pos if k!='APT']
by=collections.defaultdict(list)
for k in nodes: by[dist.get(k,-1)].append(k)
R=lambda k: math.hypot(*d.pos[k])
for h in sorted(by): print(h, len(by[h]), sorted((round(R(k)),k) for k in by[h]))
# which hubs each hop-1 node touches
for k in by[1]: print(k, M.NAMES.get(k,[[k]])[0], sorted(adj[k]&set(hubs)), round(math.degrees(math.atan2(d.pos[k][0],-d.pos[k][1]))%360))
json.dump(dict(pos={k:list(map(float,d.pos[k])) for k in d.pos}, dist=dist, lab={k:d.lab[k] for k in d.pos}), open('/tmp/hops.json','w'), default=float)
print('---- loops')
import model25
for C in M.CIRCLES:
    seq=[(k,dist.get(k,'?')) for k in C['nodes']]
    c1=sum(1 for k,h in seq if h==1)
    print(C['id'], ' '.join(f'{k}:{h}' for k,h in seq), '  <-- ring2 x%d'%c1 if c1>2 else '')
print('extras', [(a,b,num) for a,b,num,v,bend in M.EXTRAS])
print('pieces not in loops', sorted({(pc['num'],pc['n1'],pc['n2']) for pc in d.pieces if pc['num'] and pc['num'][:2] not in {C['id'] for C in M.CIRCLES}}))
