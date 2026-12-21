# 32판: 31판(30판 PDF + Courier)에서 ① 6.58pt 항 이름의 행간 축소 ② 선 굵기 70% ③ 화살표 머리 70%
import sys, pikepdf, pymupdf, collections
src, dst, fontfile = sys.argv[1], sys.argv[2], sys.argv[3]
LEAD = float(sys.argv[4]) if len(sys.argv) > 4 else 1.10   # 행간 = 글자 크기 × LEAD (원래 약 1.33)
W, AH = 0.7, 0.7
d = pymupdf.open(src); tr = d[0].get_texttrace(); d.close()
spans = [s for s in tr if 'SpaceMono' in s['font']]
# --- 글자 목록 (위치 보정 가능하게)
chars = []
for s in spans:
    for u, gid, o, bb in s['chars']:
        if u == 32: continue
        chars.append(dict(u=u, x=o[0], y=o[1], size=s['size'], col=s['color'], dir=s['dir'], adv=bb[2]-bb[0]))
# --- 범례 소제목 LEGEND를 지도 항 이름 크기(6.578pt)로
for s_ in spans:
    if ''.join(chr(c[0]) for c in s_['chars']).strip() == 'LEGEND':
        k = 6.578 / s_['size']; x0 = s_['chars'][0][2][0]
        for c in chars:
            if c['size'] == s_['size'] and abs(c['y'] - s_['chars'][0][2][1]) < 0.01 and c['x'] < s_['bbox'][2] + 0.1:
                c['x'] = x0 + (c['x'] - x0) * k; c['size'] = 6.578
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
    if o == 'w': a = [pikepdf.objects.Object.parse(b'%f' % (float(a[0]) * W)) if False else float(a[0]) * W]; nw += 1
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
