#!/usr/bin/env python3
"""움직이는 지도(live/)의 바탕 — 35판 지도(best_v33.json, CLEAR=0)를 그대로 계산해서
노드 · 선 · 선에 걸린 글(번호 · 길 이름 · 붉은 문장) · 노드에 걸린 글(파란 코드 · 획) · 고리 원과 고리 이름을
'누구에게 걸려 있는가'와 함께 live/scene_v35.json으로 내보낸다.

선은 두 끝 노드를 잇는 현(chord)의 좌표계(u, v)로 적어 둔다. 노드를 옮기면 선은 같은 모양으로 늘고 돌고,
선에 걸린 글은 선을 따라, 노드에 걸린 글은 노드를 따라, 고리 원과 고리 이름은 고리의 노드들을 따라 움직인다.
build32.py(PDF 후처리)의 문장 v · viii 교체, 항 이름 행간(1.10)도 여기서 같이 한다."""
import os, sys, io, re, json, math, contextlib, itertools
HERE = os.path.dirname(os.path.abspath(__file__)); FULL = os.path.normpath(os.path.join(HERE, '..', 'full'))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'live', 'scene_v35.json'))
sys.path.insert(0, FULL); os.chdir(FULL)
os.environ['CLEAR'] = '0'; os.environ['BEST'] = FULL + '/best_v33.json'
sys.argv = ['x']
with contextlib.redirect_stdout(io.StringIO()):
    import numpy as np
    import draw33, draw26 as D26, model as M, notes_en as N, draw22 as D22, draw27 as D27, life as LIFE
    d, cnt = D26.make()

INK = M.INK; RED = '#B44338'
def num(s): return float(s)
def attrs(e): return dict(re.findall(r'([\w:-]+)="([^"]*)"', e.split('>')[0]))

# ---------- 노드
nodes = {}
for k in d.ids:
    q = d.pos[k]; l = d.lab[k]
    kind = 'center' if k == 'APT' else 'ring1' if k in M.HUBANG else 'ring2' if k in M.FIXED else 'free'
    nm = M.NAMES.get(k, ([k], ''))
    nodes[k] = dict(x=round(float(q[0]), 2), y=round(float(q[1]), 2), kind=kind, shape=int(l['shape']),
                    rad=round(float(l['rad']), 2), hw=round(float(l['hw']), 2), hh=round(float(l['hh']), 2),
                    en=' '.join(nm[0]) if isinstance(nm[0], (list, tuple)) else str(nm[0]), ko=nm[1] if len(nm) > 1 else '',
                    label=[], extras=[], circle=False)

def inside(k, p, pad=4):
    n = nodes[k]; dx = p[0] - n['x']; dy = p[1] - n['y']
    if n['shape'] == 1: return math.hypot(dx, dy) < n['rad'] + pad
    return abs(dx) < n['hw'] + pad and abs(dy) < n['hh'] + pad
def node_dist(k, p):
    n = nodes[k]; dx = p[0] - n['x']; dy = p[1] - n['y']
    if n['shape'] == 1: return max(0.0, math.hypot(dx, dy) - n['rad'])
    return math.hypot(max(0.0, abs(dx) - n['hw']), max(0.0, abs(dy) - n['hh']))

# ---------- 선
pieces = []
for i, pc in enumerate(d.pieces):
    f = pc['f']; P1 = np.array(f(0.0), float); P2 = np.array(f(1.0), float)
    a1 = np.array(d.pos[pc['n1']], float); a2 = np.array(d.pos[pc['n2']], float)
    ts = np.linspace(0, 1, 161); mode = 'chord'; uv = None; rel = None; note = ''
    if pc['n1'] == pc['n2']:                      # 한 노드에서 나가 끝이 열린 선(E–3): 노드를 따라 옮기기만
        mode = 'rel'; rel = [[round(float(f(t)[0] - a1[0]), 2), round(float(f(t)[1] - a1[1]), 2)] for t in ts]
    elif not (np.allclose(P1, a1, atol=0.5) and np.allclose(P2, a2, atol=0.5)):
        # 35판에서 시작점이 노드가 아니던 선(X–5가 가운데서 출발) → 두 노드를 잇는 완만한 호로 바로잡음
        mode = 'chord'; note = 'fixed: start was not at its node in v35'
        D = a2 - a1; Nn = np.array([-D[1], D[0]]); b = 0.16
        if np.hypot(*((a1 + a2) / 2 + b * Nn)) < np.hypot(*((a1 + a2) / 2 - b * Nn)): b = -b
        rr = (0.25 + b * b) / (2 * abs(b)); cyv = (b - rr) if b > 0 else (b + rr)
        th0 = math.atan2(0 - cyv, 0 - 0.5); th1 = math.atan2(0 - cyv, 1 - 0.5)
        dth = ((th1 - th0 + math.pi) % (2 * math.pi)) - math.pi
        uv = [[round(0.5 + rr * math.cos(th0 + dth * t), 5), round(cyv + rr * math.sin(th0 + dth * t), 5)] for t in ts]
    if mode == 'chord' and uv is None:
        D = a2 - a1; L2 = float(D @ D); Nn = np.array([-D[1], D[0]])
        uv = [[round(float((np.array(f(t)) - a1) @ D / L2), 5), round(float((np.array(f(t)) - a1) @ Nn / L2), 5)] for t in ts]
    dense = np.array([f(t) for t in np.linspace(pc['t0'], pc['t1'], 400)])
    pieces.append(dict(num=pc['num'], n1=pc['n1'], n2=pc['n2'], style=int(pc['style']), ah=bool(pc['ah']), arrow=False,
                       mode=mode, uv=uv, rel=rel, note=note, cap=72 if pc['style'] == 3 else 0,
                       _dense=dense, _f=f, _t0=float(pc['t0']), _t1=float(pc['t1'])))

def curve_pts(pi, n=600):
    f = pieces[pi]['_f']; return np.array([f(t) for t in np.linspace(0, 1, n)])
_CP = {}
def proj(pi, p):
    """p를 선 pi(t∈[0,1], 노드 중심에서 중심)에 내려 (t, 부호 있는 거리, 접선 각도°)"""
    if pi not in _CP: _CP[pi] = curve_pts(pi)
    C = _CP[pi]; dd = np.hypot(C[:, 0] - p[0], C[:, 1] - p[1]); j = int(dd.argmin())
    j0, j1 = max(0, j - 1), min(len(C) - 1, j + 1); tx, ty = C[j1] - C[j0]; tl = math.hypot(tx, ty) or 1; tx /= tl; ty /= tl
    nx, ny = -ty, tx; off = (p[0] - C[j][0]) * nx + (p[1] - C[j][1]) * ny
    return j / (len(C) - 1), off, math.degrees(math.atan2(ty, tx)), float(dd[j])
def dist_to_piece(pi, p):
    D_ = pieces[pi]['_dense']; return float(np.hypot(D_[:, 0] - p[0], D_[:, 1] - p[1]).min())

def path_points(dstr):
    toks = re.findall(r'[MLAVHCQZmlavhcqz]|-?\d+\.?\d*(?:e-?\d+)?', dstr); pts = []; cmd = None; i = 0; cur = [0, 0]
    while i < len(toks):
        t = toks[i]
        if t.isalpha(): cmd = t; i += 1; continue
        if cmd in 'ML': cur = [num(toks[i]), num(toks[i + 1])]; i += 2
        elif cmd == 'A': cur = [num(toks[i + 5]), num(toks[i + 6])]; i += 7
        elif cmd == 'V': cur = [cur[0], num(toks[i])]; i += 1
        elif cmd == 'H': cur = [num(toks[i]), cur[1]]; i += 1
        elif cmd == 'C': cur = [num(toks[i + 4]), num(toks[i + 5])]; i += 6
        elif cmd == 'Q': cur = [num(toks[i + 2]), num(toks[i + 3])]; i += 4
        else: i += 1; continue
        pts.append(tuple(cur))
    return pts

# ---------- 고리
loops = []
LOOPNAME = {g: nm for g, nm, _ in N.NOTES}
for C in M.CIRCLES:
    loops.append(dict(id=C['id'], name=LOOPNAME.get(C['id'], ''), nodes=list(dict.fromkeys(C['nodes'])), circle=None, chars=[]))
loop_by_id = {L['id']: L for L in loops}

fixed, tags, reds, codes, unknown = [], [], [], [], []
ROUTE_TXT = {v[1]: (k, v[0]) for k, v in D27.ROUTES.items()}
CODE_OWNER = {}
for k, lines in D22.CODES:
    for ln in lines: CODE_OWNER[ln] = k

def chars_of(g):
    out = []
    for m in re.finditer(r'<text transform="translate\(([-\d.]+) ([-\d.]+)\) rotate\(([-\d.]+)\)" y="([-\d.]+)">([^<]*)</text>', g):
        out.append(dict(x=num(m[1]), y=num(m[2]), r=num(m[3]), dy=num(m[4]), c=m[5].replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&#x27;', "'").replace('&quot;', '"')))
    return out

life_hosts = {e['num']: e['host'] for e in d.life}
for e in d.svg:
    if e.startswith('<circle'):
        a = attrs(e); cx, cy, r = num(a['cx']), num(a['cy']), num(a['r'])
        if a.get('stroke-opacity') == '0.22':
            if abs(cx) < 1 and abs(cy) < 1: fixed.append(dict(kind='circle', r=r, faint=True)); continue
            best = None
            for L in loops:
                dev = max(abs(math.hypot(nodes[k]['x'] - cx, nodes[k]['y'] - cy) - r) for k in L['nodes'])
                if best is None or dev < best[0]: best = (dev, L)
            if best[0] < 3 and best[1]['circle'] is None: best[1]['circle'] = [cx, cy, r]; continue
            unknown.append(('faint', e[:120], best[0])); continue
        own = [k for k in nodes if nodes[k]['shape'] == 1 and abs(nodes[k]['x'] - cx) < 0.6 and abs(nodes[k]['y'] - cy) < 0.6]
        if own: nodes[own[0]]['circle'] = True; continue
        if abs(cx) < 1 and abs(cy) < 1: fixed.append(dict(kind='circle', r=r, faint=False)); continue
        unknown.append(('circle', e[:120])); continue
    if e.startswith('<path'):
        a = attrs(e); P = path_points(a['d'])
        if len(P) == 3 and 'stroke-linecap="round"' in e and 'stroke-linejoin="round"' in e:   # 화살표 머리
            tip = P[1]; best = None
            for i, pc in enumerate(pieces):
                q = pc['_f'](pc['_t1']); dd = math.dist(tip, q)
                if best is None or dd < best[0]: best = (dd, i)
            if best[0] < 1.0: pieces[best[1]]['arrow'] = True; continue
        hit = None
        for i, pc in enumerate(pieces):
            if math.dist(P[0], pc['_f'](pc['_t0'])) < 1.0 and math.dist(P[-1], pc['_f'](pc['_t1'] if pc['style'] != 3 else pc['_t1'])) < 80:
                if all(dist_to_piece(i, p) < 1.5 for p in P): hit = i; break
        if hit is not None: pieces[hit]['_seen'] = pieces[hit].get('_seen', 0) + 1; continue
        if 'stroke-width="4.37"' in e and len(P) == 2:   # 자료 없음 · 열린 끝의 막대
            mid = ((P[0][0] + P[1][0]) / 2, (P[0][1] + P[1][1]) / 2)
            i = min(range(len(pieces)), key=lambda i: dist_to_piece(i, mid))
            if dist_to_piece(i, mid) < 3: pieces[i]['bar'] = True; continue
        nv = a['d'].count('V') + a['d'].count('L')
        if a['d'].count('V') >= 3 and nv in dict(d.hubs).values():   # 접점의 획(다섯씩)
            k = [h for h, c in d.hubs if c == nv][0]; n = nodes[k]; n['extras'].append(dict(svg=e, ox=n['x'], oy=n['y'])); continue
        cen = np.mean(P, axis=0); k = min(nodes, key=lambda k: node_dist(k, cen))
        if node_dist(k, cen) < 60:
            n = nodes[k]; nodes[k]['extras'].append(dict(svg=e, ox=n['x'], oy=n['y'])); continue
        unknown.append(('path', e[:160])); continue
    if e.startswith('<g'):
        cs = chars_of(e); col = RED if RED in e else INK if INK in e else '?'
        fs = re.search(r'font-size:([\d.]+)px', e); fs = float(fs[1]) if fs else 18.72
        txt = ''.join(c['c'] for c in cs)
        if col == RED:
            cen = (np.mean([c['x'] for c in cs]), np.mean([c['y'] for c in cs]))
            best = None
            mrn = re.match(r'([ivx]+)(?=[A-Z])', txt)
            if mrn and mrn[1] in life_hosts:     # 문장 앞의 서수로 고른다(같은 선에 두 문장이 걸린 경우)
                host = life_hosts[mrn[1]]
                cand = [i for i, pc in enumerate(pieces) if pc['num'] == host[0] and pc['n1'] == host[1] and pc['n2'] == host[2]]
                if cand:
                    i = min(cand, key=lambda i: np.mean([dist_to_piece(i, (c['x'], c['y'])) for c in cs]))
                    reds.append(dict(piece=i, roman=mrn[1], size=fs, chars=cs, _dm=0.0)); continue
            for rn, host in life_hosts.items():
                cand = [i for i, pc in enumerate(pieces) if pc['num'] == host[0] and pc['n1'] == host[1] and pc['n2'] == host[2]]
                for i in cand:
                    dm = np.mean([dist_to_piece(i, (c['x'], c['y'])) for c in cs])
                    if best is None or dm < best[0]: best = (dm, i, rn)
            reds.append(dict(piece=best[1], roman=best[2] if mrn else '', size=fs, chars=cs, _dm=best[0])); continue
        m = re.match(r'(\d+)', txt)
        if col == INK and m and m[1] in loop_by_id:
            loop_by_id[m[1]]['chars'] = cs; loop_by_id[m[1]]['size'] = fs; continue
        unknown.append(('g', txt[:60])); continue
    if e.startswith('<a') or e.startswith('<text'):
        href = re.search(r'href="([^"]*)"', e); href = href[1].replace('&amp;', '&') if href else ''
        te = e[e.index('<text'):]; a = attrs(te); body = re.search(r'>([^<]*)</text>', te)[1]
        body = body.replace('&amp;', '&').replace('&#x27;', "'").replace('&quot;', '"').replace('&lt;', '<').replace('&gt;', '>')
        if 'transform' in a:
            m = re.match(r'translate\(([-\d.]+) ([-\d.]+)\) rotate\(([-\d.]+)\)', a['transform']); x, y, rot = num(m[1]), num(m[2]), num(m[3])
        else: x, y, rot = num(a.get('x', 0)), num(a.get('y', 0)), None
        cls = a.get('class', ''); style = a.get('style', ''); anchor = a.get('text-anchor', 'start'); dy = a.get('dy')
        if body.strip() in ('APARTMENT', 'THROUGH RECORDS') or body.strip().startswith('FROM 1999'):
            k = 'APT'; n = nodes[k]; n['label'].append(dict(dx=round(x - n['x'], 2), dy=round(y - n['y'], 2), t=body, cls=cls, style=style, anchor=anchor)); continue
        if '#0050FF' in style:
            k = CODE_OWNER.get(body) or min(nodes, key=lambda k: node_dist(k, (x, y)))
            n = nodes[k]; codes.append(dict(node=k, dx=round(x - n['x'], 2), dy=round(y - n['y'], 2), t=body, style=style, anchor=anchor)); continue
        if rot is not None and body in ROUTE_TXT:
            rn, tgt = ROUTE_TXT[body]; cand = [i for i, pc in enumerate(pieces) if pc['num'] == rn and pc['n2'] == tgt]
            i = min(cand, key=lambda i: dist_to_piece(i, (x, y))); t, off, tang, _ = proj(i, (x, y))
            tags.append(dict(piece=i, kind='route', t=body, tt=round(t, 5), off=round(off, 2), dr=round(rot - tang, 2), style=style, anchor=anchor, dy=dy, href='')); continue
        if cls == 'a':
            cand = [k for k in nodes if inside(k, (x, y - 8), 30)]
            k = min(cand or nodes, key=lambda k: math.hypot(nodes[k]['x'] - x, nodes[k]['y'] - y))
            n = nodes[k]; n['label'].append(dict(dx=round(x - n['x'], 2), dy=round(y - n['y'], 2), t=body, cls=cls, style=style, anchor=anchor)); continue
        if cls == 'b' or rot is None:
            cand = [i for i, pc in enumerate(pieces) if pc['num'] == body.strip()]
            pool = cand or range(len(pieces))
            i = min(pool, key=lambda i: dist_to_piece(i, (x, y))); dd = dist_to_piece(i, (x, y))
            near_node = min(nodes, key=lambda k: node_dist(k, (x, y)))
            if not cand and dd > 70 and node_dist(near_node, (x, y)) < 80:
                n = nodes[near_node]; n['label'].append(dict(dx=round(x - n['x'], 2), dy=round(y - n['y'], 2), t=body, cls=cls, style=style, anchor=anchor, href=href)); continue
            t, off, tang, _ = proj(i, (x, y))
            tags.append(dict(piece=i, kind='num' if cand else 'mark', t=body, tt=round(t, 5), off=round(off, 2), cls=cls, style=style, anchor=anchor, href=href, dy=dy)); continue
        unknown.append(('text', e[:160])); continue
    unknown.append(('?', e[:120]))

# ---------- 문장 v · viii (build32.py와 같은 교체)
REPL = {'v': "v Pay a deposit that becomes someone else's home.",
        'viii': "viii Buy a home with your parents' money, a tenant's deposit and your future wages.",
        'xii': "xii Live in a home valued for the one that will be rebuilt on it."}   # xii: A Life 장의 문장으로 맞춤(2026-12-24)

def split_lines(cs, a):
    lines = [[cs[0]]]
    for c in cs[1:]:
        p = lines[-1][-1]
        if math.dist((c['x'], c['y']), (p['x'], p['y'])) > 3.2 * a: lines.append([c])
        else: lines[-1].append(c)
    return lines

red_out = []
def walk(P, a, n):
    """점열 P를 따라 간격 a로 n자리 (끝은 직선으로 늘림) → [(x, y, 각도°)]"""
    if len(P) == 1: P = [P[0], (P[0][0] + 1, P[0][1])]
    ext = [(P[0][0] - (P[1][0] - P[0][0]) * 0, P[0][1])] and P
    seg = [math.dist(P[j], P[j + 1]) for j in range(len(P) - 1)]
    out = []
    for k in range(n):
        sv = k * a; acc = 0
        for j, Lg in enumerate(seg):
            if sv <= acc + Lg or j == len(seg) - 1:
                t = (sv - acc) / Lg if Lg else 0
                dx, dy = P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]
                out.append((P[j][0] + dx * t, P[j][1] + dy * t, math.degrees(math.atan2(dy, dx)))); break
            acc += Lg
    return out
for R in reds:
    i = R['piece']; pc = pieces[i]; a = 0.6 * R['size']; cs = R['chars']
    lines = split_lines(cs, a)
    if R['roman'] in REPL:
        caps = []
        for L in lines:
            sl = sum(math.dist((L[j]['x'], L[j]['y']), (L[j + 1]['x'], L[j + 1]['y'])) for j in range(len(L) - 1))
            caps.append(int(sl / a + 0.5) + 1)
        words = REPL[R['roman']].split(' '); best = None
        for cuts in itertools.combinations(range(1, len(words)), len(lines) - 1):
            ls = [' '.join(words[p:q]) for p, q in zip((0,) + cuts, cuts + (len(words),))]
            over = max(len(l) - c for l, c in zip(ls, caps))
            if best is None or over < best[0]: best = (over, ls)
        nl = []
        for L, txt in zip(lines, best[1]):
            P = [(c['x'], c['y']) for c in L]; dr0 = float(np.median([((c['r'] - math.degrees(math.atan2(P[min(j + 1, len(P) - 1)][1] - P[max(j - 1, 0)][1], P[min(j + 1, len(P) - 1)][0] - P[max(j - 1, 0)][0])) + 180) % 360) - 180 for j, c in enumerate(L)])) if len(P) > 1 else 0
            W_ = walk(P, a, len(txt))
            nl.append([dict(x=x, y=y, r=ang + dr0, dy=L[0]['dy'], c=ch) for (x, y, ang), ch in zip(W_, txt) if ch != ' '])
        lines = nl
    a1 = np.array([nodes[pc['n1']]['x'], nodes[pc['n1']]['y']]); a2 = np.array([nodes[pc['n2']]['x'], nodes[pc['n2']]['y']])
    D = a2 - a1; L2 = float(D @ D) or 1.0; Nn = np.array([-D[1], D[0]])
    out_lines = []
    for L in lines:
        A = np.array([np.mean([c['x'] for c in L]), np.mean([c['y'] for c in L])])
        if pc['mode'] == 'rel': u, v = float(A[0] - a1[0]), float(A[1] - a1[1])
        else: u, v = float((A - a1) @ D / L2), float((A - a1) @ Nn / L2)
        out_lines.append(dict(u=round(u, 5), v=round(v, 5), chars=[dict(c=c['c'], dx=round(c['x'] - A[0], 2), dy0=round(c['y'] - A[1], 2), r=round(c['r'], 2), dy=c['dy']) for c in L]))
    red_out.append(dict(piece=i, roman=R['roman'], key=R['roman'] or f'c{len(red_out)}', size=R['size'], lines=out_lines, text=REPL.get(R['roman']) or ''.join(c['c'] for c in cs)))

# ---------- 고리 이름: 고리 원 위의 각도 · 반지름으로
for L in loops:
    if not L['circle'] or not L['chars']: continue
    cx, cy, r = L['circle']; cs = L['chars']
    phis = [math.degrees(math.atan2(c['y'] - cy, c['x'] - cx)) for c in cs]
    base = phis[len(phis) // 2]
    L['name_chars'] = [dict(c=c['c'], dphi=round(((p - base + 180) % 360) - 180, 4), rho=round(math.hypot(c['x'] - cx, c['y'] - cy), 2),
                            dr=round(((c['r'] - p + 180) % 360) - 180, 3), dy=c['dy']) for c, p in zip(cs, phis)]
    L['name_phi'] = round(base, 4); del L['chars']

# ---------- 항 이름 행간: 1.10 (build32 ①)
A_ = 26 * 0.9; PITCH = A_ * 1.10
for k, n in nodes.items():
    ls = [l for l in n['label'] if l['cls'] == 'a']
    if len(ls) > 1:
        ys = sorted({l['dy'] for l in ls}); c = (ys[0] + ys[-1]) / 2
        for l in ls: l['dy'] = round(c + (ys.index(l['dy']) - (len(ys) - 1) / 2) * PITCH, 2)

# ---------- 주석
notes = {}
for g, nm, ns in N.NOTES:
    for n_ in ns:
        notes[n_[0]] = dict(loop=g, loopname=nm, text=n_[1], src=n_[2], url=n_[3] if len(n_) > 3 else '')

UNSEEN = [(p['num'], p['n1'], p['n2']) for p in pieces if not p.get('_seen')]
lifeinfo = [dict(num=e['num'], stage=e['stage'], host=list(e['host'])) for e in d.life]
for p in pieces:
    for k in [k for k in p if k.startswith('_')]: del p[k]
for L in loops: L.pop('chars', None)
scene = dict(version='v35', base='best_v33.json · CLEAR=0', RR=M.RR, R2=M.R2, hubang=M.HUBANG, fixedang={k: v[0] for k, v in M.FIXED.items()},
             ink=INK, red=RED, A=A_, B=None, css=D26.D21.CSS if hasattr(D26, 'D21') else '',
             nodes=nodes, pieces=pieces, tags=tags, reds=red_out, codes=codes, loops=loops, fixed=fixed, notes=notes, life=lifeinfo,
             counts={str(k): v for k, v in cnt.items()})
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(scene, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print('nodes', len(nodes), 'pieces', len(pieces), 'arrows', sum(p['arrow'] for p in pieces), 'tags', len(tags), 'reds', len(red_out),
      'codes', len(codes), 'loops w/ circle', sum(1 for L in loops if L['circle']), 'loop names', sum(1 for L in loops if L.get('name_chars')))
print('unseen pieces', UNSEEN)
print('unknown', len(unknown))
for u in unknown[:40]: print('  ', u)
print('red dm', [round(R['_dm'], 1) for R in reds])
print(os.path.getsize(OUT), OUT)

# ---- 점검: 못 찾은 선
if os.environ.get('CHECK'):
    for e in d.svg:
        if not e.startswith('<path'): continue
        P = path_points(attrs(e)['d'])
        if len(P) < 6: continue
        for i, pc in enumerate(d.pieces):
            if (pc['num'], pc['n1'], pc['n2']) in UNSEEN:
                D_ = np.array([pc['f'](t) for t in np.linspace(0, 1, 800)])
                dm = max(float(np.hypot(D_[:, 0] - p[0], D_[:, 1] - p[1]).min()) for p in P)
                if dm < 3: print('  drawn:', pc['num'], pc['n1'], pc['n2'], 'start', P[0], 'f(t0)', np.round(pc['f'](pc['t0']), 1))
