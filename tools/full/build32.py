# 32판: 31판(30판 PDF + Courier)에서 ① 6.58pt 항 이름의 행간 축소 ② 선 굵기 70% ③ 화살표 머리 70%
import os, sys, pikepdf, pymupdf, collections
src, dst, fontfile = sys.argv[1], sys.argv[2], sys.argv[3]
LEAD = float(sys.argv[4]) if len(sys.argv) > 4 else 1.10   # 행간 = 글자 크기 × LEAD (원래 약 1.33)
W, AH = 0.7, 0.7
FAINT_W = 0.15   # 연한 원(은선) 굵기 pt
d = pymupdf.open(src); tr = d[0].get_texttrace(); d.close()
spans = [s for s in tr if 'SpaceMono' in s['font']]
# --- 글자 목록 (위치 보정 가능하게)
chars = []
for s in spans:
    for u, gid, o, bb in s['chars']:
        if u == 32: continue
        chars.append(dict(u=u, x=o[0], y=o[1], size=s['size'], col=s['color'], dir=s['dir'], adv=bb[2]-bb[0], sp=id(s)))
# --- 붉은 문장 바꾸기 (지도만): v, viii — 옛 문장의 곡선 줄을 따라 새 문장을 다시 놓음
import math as _m
REPL = {'v': "v Pay a deposit that becomes someone else's home.",
        'viii': "viii Buy a home with your parents' money, a tenant's deposit and your future wages."}
if '_map' in dst:
    red = [s for s in spans if s['color'][0] > 0.6 and s['color'][2] < 0.45]
    txt = [''.join(chr(c[0]) for c in s['chars']) for s in red]
    def sentence(start_text):
        for i in range(len(txt)):
            if ''.join(txt[i:i+len(start_text)]) == start_text: return i
    def grab(i0, last):            # i0부터 마침표 last까지
        j = i0; out = []
        while True:
            out.append(red[j]); 
            if ''.join(txt[i0:j+1]).endswith(last): return out
            j += 1
    for key, start, last in (('v', 'vYour', 'ownership.'), ('viii', 'viiiBuy', 'future.')):
        i0 = sentence(start); sp = grab(i0, last)
        pts = [(s['chars'][0][2], s) for s in sp]
        lines = [[pts[0]]]
        for p in pts[1:]:
            if _m.dist(p[0], lines[-1][-1][0]) > 9: lines.append([p])
            else: lines[-1].append(p)
        size = sp[0]['size']; col = sp[0]['color']; a = 0.6 * size
        polys = [[q[0] for q in L] for L in lines]
        def arclen(P): return sum(_m.dist(P[i], P[i+1]) for i in range(len(P)-1))
        caps = [int(arclen(P) / a + 0.5) + 1 for P in polys]
        words = REPL[key].split(' '); n = len(polys)
        best = None
        import itertools
        for cuts in itertools.combinations(range(1, len(words)), n - 1):
            ls = [' '.join(words[a_:b_]) for a_, b_ in zip((0,) + cuts, cuts + (len(words),))]
            over = max(len(l) - c for l, c in zip(ls, caps))
            if best is None or over < best[0]: best = (over, ls)
        print(key, 'caps', caps, 'over', best[0], best[1])
        ids = {id(s) for s in sp}
        chars = [c for c in chars if c['sp'] not in ids]
        for P, line in zip(polys, best[1]):
            seg = [_m.dist(P[i], P[i+1]) for i in range(len(P)-1)]
            def at(sv):
                acc = 0
                for i, L in enumerate(seg):
                    if sv <= acc + L or i == len(seg) - 1:
                        t = (sv - acc) / L if L else 0
                        x = P[i][0] + (P[i+1][0]-P[i][0]) * t; y = P[i][1] + (P[i+1][1]-P[i][1]) * t
                        dx, dy = P[i+1][0]-P[i][0], P[i+1][1]-P[i][1]; dl = _m.hypot(dx, dy) or 1
                        return x, y, (dx/dl, dy/dl)
                    acc += L
            for j, chh in enumerate(line):
                if chh == ' ': continue
                x, y, d_ = at(j * a)
                chars.append(dict(u=ord(chh), x=x, y=y, size=size, col=col, dir=d_, adv=a, sp=0))
# --- 범례 소제목 LEGEND를 지도 항 이름 크기(6.578pt)로
for s_ in spans:
    if ''.join(chr(c[0]) for c in s_['chars']).strip() == 'LEGEND':
        k = 6.578 / s_['size']; x0 = s_['chars'][0][2][0]
        for c in chars:
            if c['size'] == s_['size'] and abs(c['y'] - s_['chars'][0][2][1]) < 0.01 and c['x'] < s_['bbox'][2] + 0.1:
                c['x'] = x0 + (c['x'] - x0) * k; c['size'] = 6.578
# --- 고리 이름 "10 ARCHITECTURAL DESIGN"을 고리 10 원 위, FACADE → VISUAL ARTICULATION 구간 바깥으로 옮김 (지도만)
#     바깥쪽 고리 이름과 같은 규칙: 글자 머리가 바깥, 기준선은 선에서 3.28pt. 자리를 내주려고
#     MY INTERVENTION은 오른쪽으로, "06 CONSTRUCTION INDUSTRY"는 고리 06 원을 따라 시계 방향으로 조금 민다.
if '_map' in dst and os.environ.get('MOVE10', '1') == '1':
    import math
    def gpts(c):
        cs, sn = c['dir']; up = (sn, -cs); h = 0.6 * c['size']
        return [(c['x'] + t*cs + v*up[0], c['y'] + t*sn + v*up[1]) for t in (0, c['adv']/2, c['adv']) for v in (0, h/2, h)]
    def dmin(A, B): return min(math.dist(p, q) for p in A for q in B)
    dk = [c for c in chars if abs(c['size'] - 5.26) < 0.05 and c['col'][0] < 0.2]
    tx_ = ''.join(chr(c['u']) for c in dk)
    i0 = tx_.find('10ARCHITECTURALDESIGN')
    if i0 >= 0:
        old = dk[i0:i0 + 21]; ids_old = {id(c) for c in old}; sz = old[0]['size']; col = old[0]['col']
        chars = [c for c in chars if id(c) not in ids_old]
        C10 = (659.7, 230.1, 152.6); rb = C10[2] + 3.28; th = math.radians(float(os.environ.get('TH10', -48.2)))
        new10 = []
        for chh in '10 ARCHITECTURAL DESIGN':
            if chh != ' ':
                new10.append(dict(u=ord(chh), x=C10[0] + rb*math.cos(th), y=C10[1] + rb*math.sin(th), size=sz, col=col,
                                  dir=(-math.sin(th), math.cos(th)), adv=0.6*sz, sp=-10))
            th += 0.6*sz / rb
        chars += new10
        P10 = [q for c in new10 for q in gpts(c)]
        # MY INTERVENTION → 오른쪽으로
        red = [c for c in chars if abs(c['size'] - 5.26) < 0.05 and c['col'][0] > 0.6 and abs(c['dir'][1]) < 1e-3]
        rt = ''.join(chr(c['u']) for c in red); j = rt.find('MYINTERVENTION'); my = red[j:j + 14] if j >= 0 else []
        dx = 0.0
        while my and dmin([q for c in my for q in gpts(c)], P10) < 2.0 and dx < 30:
            for c in my: c['x'] += 0.25
            dx += 0.25
        # 06 CONSTRUCTION INDUSTRY → 고리 06 원을 따라 시계 방향으로
        j6 = tx_.find('06CONSTRUCTIONINDUSTRY'); l6 = dk[j6:j6 + 22] if j6 >= 0 else []
        C6 = (773.5, 310.9); dth = 0.0; step = math.radians(0.1)
        def rot(c, a):
            x, y = c['x'] - C6[0], c['y'] - C6[1]; ca, sa = math.cos(a), math.sin(a)
            c['x'], c['y'] = C6[0] + x*ca - y*sa, C6[1] + x*sa + y*ca
            cs, sn = c['dir']; c['dir'] = (cs*ca - sn*sa, cs*sa + sn*ca)
        PM = [q for c in my for q in gpts(c)]
        while l6 and min(dmin([q for c in l6 for q in gpts(c)], P10), dmin([q for c in l6 for q in gpts(c)], PM) if PM else 99) < 2.0 and dth < math.radians(10):
            for c in l6: rot(c, step)
            dth += step
        print('loop 10 name moved; MY INTERVENTION +%.2fpt; 06 label +%.1f deg' % (dx, math.degrees(dth)))
# --- 항 이름(가로, 6.58pt) 줄 묶기
lab = [c for c in chars if abs(c['dir'][1]) < 1e-3 and abs(c['size'] - 6.578) < 0.05]
lines = collections.defaultdict(list)
for c in lab: lines[round(c['y'], 1)].append(c)
segs = []
for y, cs in lines.items():
    cs.sort(key=lambda c: c['x']); g = [cs[0]]
    for c in cs[1:]:
        if c['x'] - g[-1]['x'] > c['size'] * 1.6: segs.append(g); g = [c]
        else: g.append(c)
    segs.append(g)
info = [dict(y=g[0]['y'], cx=(g[0]['x'] + g[-1]['x'] + g[-1]['adv']) / 2, chs=g) for g in segs]
info.sort(key=lambda s: s['y'])
used = set(); blocks = []
for i, s in enumerate(info):
    if i in used: continue
    b = [s]; used.add(i)
    while True:
        last = b[-1]; nxt = None
        for j, t in enumerate(info):
            if j in used: continue
            dy = t['y'] - last['y']
            if 7.5 < dy < 10.0 and abs(t['cx'] - last['cx']) < 3.0: nxt = j; break
        if nxt is None: break
        b.append(info[nxt]); used.add(nxt)
    blocks.append(b)
moved = 0
for b in blocks:
    if len(b) < 2: continue
    n = len(b); yc = (b[0]['y'] + b[-1]['y']) / 2; step = b[0]['chs'][0]['size'] * LEAD
    for k, s in enumerate(b):
        ny = yc + (k - (n - 1) / 2) * step
        for c in s['chs']: c['y'] = ny
        moved += 1

# --- 선 번호(4.78pt) 라벨을 자기 선 쪽으로 당김: 선과 글자 상자 사이 간격을 GAP으로
import re, math, sys as _s; _s.path.insert(0, '/home/claude/v31')
from labelgap import paths, segdist, rectdist
GAP = 1.5
P = paths(src)
small = [c for c in chars if abs(c['dir'][1]) < 1e-3 and abs(c['size'] - 4.78) < 0.05]
ln = collections.defaultdict(list)
for c in small: ln[round(c['y'], 1)].append(c)
labs = []
for y, cs in ln.items():
    cs.sort(key=lambda c: c['x']); g = [cs[0]]
    for c in cs[1:]:
        if c['x'] - g[-1]['x'] > 4.78 * 1.6: labs.append(g); g = [c]
        else: g.append(c)
    labs.append(g)
def rect(g, dx=0, dy=0):
    s = g[0]['size']; return (g[0]['x']+dx, g[0]['y']-s*0.62+dy, g[-1]['x']+g[-1]['adv']+dx, g[0]['y']+dy)
def nearest(r, skip=None):
    c = ((r[0]+r[2])/2, (r[1]+r[3])/2); best = (1e9, None, None)
    for i, pts in enumerate(P):
        if i == skip: continue
        for a, b in zip(pts, pts[1:]):
            d, q = segdist(c, a, b); rd = rectdist(q, r)
            if rd < best[0]: best = (rd, q, i)
    return best
npull = 0
for g in labs:
    t = ''.join(chr(c['u']) for c in g)
    if '_legend' in dst or not re.match(r'^[0-9A-Z]{1,2}–[0-9a-z]+$', t): continue
    r = rect(g); gap, q, pi = nearest(r)
    if gap <= GAP: continue
    c = ((r[0]+r[2])/2, (r[1]+r[3])/2); L = math.dist(c, q) or 1
    ux, uy = (q[0]-c[0])/L, (q[1]-c[1])/L
    mv = gap - GAP
    while mv > 0.2:
        r2 = rect(g, ux*mv, uy*mv)
        if nearest(r2, skip=pi)[0] >= 1.0 and nearest(r2)[0] >= GAP - 0.3: break
        mv *= 0.7
    if mv <= 0.2: continue
    for ch in g: ch['x'] += ux*mv; ch['y'] += uy*mv
    npull += 1
print('labels pulled', npull)
# --- 길 이름(4.53pt, 화살표를 따라 쓴 글)을 선에서 띄움: 글자 상자와 선 사이 ROUTE_GAP
ROUTE_GAP = 1.5
def glyph_pts(c, dx=0, dy=0):
    cs, sn = c["dir"]; ux, uy = -sn, cs; s_ = c["size"]; out = []
    for a_ in (0, 0.5, 1):
        for b_ in (-0.2, 0.25, 0.75):
            out.append((c['x'] + dx + cs*c['adv']*a_ + ux*s_*b_, c['y'] + dy + sn*c['adv']*a_ + uy*s_*b_))
    return out
from labelgap import segdist as _sd
def mind(ptsx, skip=None):
    m = 1e9
    for i, pts in enumerate(P):
        if i == skip: continue
        for a_, b_ in zip(pts, pts[1:]):
            for q in ptsx:
                d_, _ = _sd(q, a_, b_)
                if d_ < m: m = d_
    return m
route = [c for c in chars if abs(c['size'] - 4.53) < 0.05 and abs(c['dir'][1]) > 1e-3 or (abs(c['size'] - 4.53) < 0.05)]
groups = []
for c in sorted(route, key=lambda c: (c['sp'] if False else 0)):
    pass
# 같은 방향·가까운 글자끼리 한 라벨
for c in route:
    for g in groups:
        if math.dist((g[-1]['x'], g[-1]['y']), (c['x'], c['y'])) < c['size']*1.6: g.append(c); break
    else: groups.append([c])
nmov = 0
for g in groups:
    cs, sn = g[len(g)//2]["dir"]; ux, uy = -sn, cs
    pts0 = [q for c in g for q in glyph_pts(c)]
    if mind(pts0) >= ROUTE_GAP: continue
    best = None
    for sgn in (1, -1):
        for k_ in range(1, 40):
            d_ = k_ * 0.1 * sgn
            pp = [q for c in g for q in glyph_pts(c, ux*d_, uy*d_)]
            if mind(pp) >= ROUTE_GAP:
                if best is None or abs(d_) < abs(best): best = d_
                break
    if best is not None:
        for c in g: c['x'] += ux*best; c['y'] += uy*best
        nmov += 1
print('route labels moved', nmov, 'of', len(groups))
# --- 겹침 정리: 작은 글(선 번호 4.78pt, 길 이름 4.53pt)이 다른 글과 겹치면 작은 글을 옮김
_d = pymupdf.open(src); noto = [tuple(c[3]) for s_ in _d[0].get_texttrace() if 'Noto' in s_['font'] for c in s_['chars']]; _d.close()
def cbox(c, dx=0, dy=0):
    if abs(c['dir'][1]) < 1e-3:
        s_ = c['size']; return (c['x']+dx, c['y']+dy-0.9*s_, c['x']+dx+c['adv'], c['y']+dy+0.3*s_)
    pp = glyph_pts(c, dx, dy); xs = [p[0] for p in pp]; ys = [p[1] for p in pp]; return (min(xs), min(ys), max(xs), max(ys))
def ovl(a, b, m=0.6): return not (a[2]+m <= b[0] or b[2]+m <= a[0] or a[3]+m <= b[1] or b[3]+m <= a[1])
movable = [g for g in labs if re.match(r'^[0-9A-Z]{1,2}–[0-9a-z]+$', ''.join(chr(c['u']) for c in g))] + groups
gid = {}
for i, g in enumerate(movable):
    for c in g: gid[id(c)] = i
def others(i): return [cbox(c) for c in chars if gid.get(id(c)) != i] + noto
nfix = 0
for i, g in enumerate(movable):
    obs = others(i)
    boxes = [cbox(c) for c in g]
    if not any(ovl(b, o) for b in boxes for o in obs): continue
    best = None
    for r_ in [x*0.5 for x in range(1, 41)]:
        for k_ in range(24):
            a_ = 2*math.pi*k_/24; dx, dy = r_*math.cos(a_), r_*math.sin(a_)
            bx = [cbox(c, dx, dy) for c in g]
            if any(ovl(b, o) for b in bx for o in obs): continue
            gl = [q for c in g for q in glyph_pts(c, dx, dy)] if abs(g[0]['dir'][1]) > 1e-3 else [(b[0], b[1]) for b in bx] + [(b[2], b[3]) for b in bx] + [(b[0], b[3]) for b in bx] + [(b[2], b[1]) for b in bx]
            m_ = mind(gl)
            if m_ < 1.0 or m_ > 4.5: continue
            best = (dx, dy); break
        if best: break
    if best:
        for c in g: c['x'] += best[0]; c['y'] += best[1]
        nfix += 1
    else:
        cs, sn = g[len(g)//2]['dir']; done = False
        for t_ in [x*0.5*sg for x in range(1, 61) for sg in (1, -1)]:
            for nrm in [0, 0.5, -0.5, 1.0, -1.0, 1.5, -1.5, 2.0, -2.0, 3.0, -3.0]:
                dx, dy = cs*t_ - sn*nrm, sn*t_ + cs*nrm
                bx = [cbox(c, dx, dy) for c in g]
                if any(ovl(b, o) for b in bx for o in obs): continue
                if mind([q for c in g for q in glyph_pts(c, dx, dy)]) < 1.0: continue
                for c in g: c['x'] += dx; c['y'] += dy
                nfix += 1; done = True; break
            if done: break
        if not done: print('  겹침 못 풂:', ''.join(chr(c['u']) for c in g))
print('overlaps fixed', nfix)
# --- 내용 스트림: Space Mono 글자 삭제, 선 굵기·화살표 머리 수정
pdf = pikepdf.open(src); pg = pdf.pages[0]
mono = [k for k, v in pg.Resources.Font.items() if 'SpaceMono' in str(v.get('/BaseFont'))]
ops = list(pikepdf.parse_content_stream(pg)); out = []; cur = None; pend = []; nw = nah = 0
for a, op in ops:
    o = str(op)
    if o == 'Tf':
        cur = str(a[0])
        if cur in mono: continue
    if o in ('Tj', 'TJ', "'", '"') and cur in mono: continue
    if o == 'w': a = [FAINT_W if abs(float(a[0]) - 0.323266) < 0.001 else float(a[0]) * W]; nw += 1   # 연한 원(은선)은 따로 FAINT_W
    if o in ('m', 'l', 'c', 'h'): pend.append([a, op]); continue
    if o in ('S', 'f', 'f*', 'n', 'B'):
        if ''.join(str(p[1]) for p in pend) == 'mll':
            P = [[float(v) for v in p[0]] for p in pend]; tip = P[1]
            for k in (0, 2):
                pend[k][0] = [tip[0] + (P[k][0] - tip[0]) * AH, tip[1] + (P[k][1] - tip[1]) * AH]
            nah += 1
        out += [(p[0], p[1]) for p in pend]; pend = []
    out.append((a, op))
pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
for k in mono: del pg.Resources.Font[k]
pdf.save('/tmp/_s32.pdf'); pdf.close()
# --- Courier 다시 놓기
d = pymupdf.open('/tmp/_s32.pdf'); p = d[0]; p.insert_font(fontname='NMono', fontfile=fontfile)
for c in chars:
    cs, sn = c['dir']; o = pymupdf.Point(c['x'], c['y'])
    p.insert_text(o, chr(c['u']), fontname='NMono', fontsize=c['size'], color=c['col'],
                  morph=(o, pymupdf.Matrix(cs, -sn, sn, cs, 0, 0)))
d.subset_fonts(); d.save(dst, garbage=3, deflate=True)
print(dst, 'blocks', sum(1 for b in blocks if len(b) > 1), 'lines moved', moved, 'w ops', nw, 'arrowheads', nah)
