import json, html, re
D=json.load(open('/home/claude/site/data.json',encoding='utf8'))
N={n['id']:n for n in D['nodes']}
P=json.load(open('out/placed.json',encoding='utf8'))
svg=open('out/apartment-circular.svg',encoding='utf8').read()
placed=set(P['ids'])
exp=set(); texts=[]
for e in D['edges']:
    if e.get('g')=='loop' and re.fullmatch(r'L\d\de\d',e['id']):
        lid,n=e['loop'],int(e['id'][4:])
        for k,v in enumerate(e['ev']):
            exp.add(f'{lid}e{n}#{k}'); texts.append((f'{lid}e{n}#{k}', v.get('figure') or v.get('claim')))
        if e.get('note'): exp.add(f'{lid}e{n}#note')
for lid in ('L09','L10'):
    nd=N[lid+'S1']
    for k,v in enumerate(nd['ev']): exp.add(f'{lid}e1#{k}'); texts.append((f'{lid}e1#{k}', v.get('figure') or v.get('claim')))
    if nd.get('note'): exp.add(f'{lid}e1#note')
nb=0
for n in D['nodes']:
    if n.get('kind')=='brk':
        for i,b in enumerate(n['brk']): exp.add(f"{n['id'][:3]}B{i}"); texts.append((n['id'],b['condition'])); nb+=1
    if n.get('kind')=='cause':
        for i,b in enumerate(n['brk']): exp.add(f"L10C{i}"); texts.append((n['id'],b['condition'])); nb+=1
leg=[n for n in D['nodes'] if n.get('kind') in ('node','insight')]
for n in leg:
    exp.add(n['id']); texts.append((n['id'], n['title']))
    for l in n.get('lines',[]): texts.append((n['id'], l))
exp |= {'M_GARAK1','M_GARAK2','M_BLANK','ME'}
print('기대', len(exp), '배치', len(placed), '누락', sorted(exp-placed), '여분', sorted(placed-exp))
miss=[]
for i,t in texts:
    t=(t or '').strip()
    if not t: continue
    key=html.escape(t.split(' ')[0] if len(t.split(' ')[0])>=4 else t[:6], quote=True)
    if key not in svg: miss.append((i,t[:40]))
print('글 대조', len(texts), '건 중 못 찾은 것', len(miss), miss[:10])
print('근거', sum(1 for i in exp if '#' in i and not i.endswith('note')), '끊기는 조건·원인', nb, '기존 노드', len(leg))
tr=[e for e in D['edges'] if e.get('g') in ('money','val','cost','pow')]
print('이전 기록', len(tr), '중 글로 남은 것', sum(1 for e in tr if html.escape('→ '+N[e['b']]['title'][:8],quote=True) in svg))
print('링크 수', svg.count('<a href='))
