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
