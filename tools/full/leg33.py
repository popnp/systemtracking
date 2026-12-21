# 33판 범례: 32판 범례(leg32.py)와 같고, RING 줄에 둘째 줄(첫째 원의 호)을, 그 아래에 RING 2 줄을 더한다.
# 32판 범례: 행간 0.9배, 설명 글 5.84→6.2pt, 왼쪽 기호 글(ABC·RING·RED)과 소제목 LEGEND는 6.578pt(지도 항 이름 크기),
# 선 굵기·화살표 머리 70%, 글꼴 Courier(Nimbus Mono PS). 원본: 28판 범례 PDF.
import os, sys, pikepdf, pymupdf, bisect
src, dst, fontfile = sys.argv[1], sys.argv[2], sys.argv[3]
F, BODY, HEAD, W, AH = 0.9, 6.2, 6.578, 0.7, 0.7
d = pymupdf.open(src); tr = d[0].get_texttrace(); d.close()
base = sorted({round(c[2][1], 2) for s in tr for c in s['chars']})
new = [base[0]]
for a, b in zip(base, base[1:]): new.append(new[-1] + (b - a) * F)
RING_Y = 178.14; CONT, ROW = 7.7 * F, 11.3 * F          # 원본에서 이어지는 줄 · 새 줄 간격
iR = min(range(len(base)), key=lambda i: abs(base[i] - RING_Y)); yR = new[iR]
ARCS = os.environ.get('ARCS', '1') == '1'   # 34판: 첫째 원 호 설명 줄 / 35판: 없음
C_ = CONT if ARCS else 0.0
new = [v + (C_ + ROW if i > iR else 0) for i, v in enumerate(new)]
ADD = ([(85.4, yR + CONT, 'ARCS ON IT: DIRECT RELATIONS; FAINT: NONE RECORDED', 6.2)] if ARCS else []) + [
       (50.4, yR + C_ + ROW, 'RING 2', 6.578),
       (85.4, yR + C_ + ROW, 'THE FIVE TERMS SHARED BY LOOPS, ON A 36° GRID', 6.2)]
def ymap(y):  # 기준선 사이는 선형으로
    i = bisect.bisect_left(base, y)
    if i <= 0: return y - base[0] + new[0]
    if i >= len(base): return y - base[-1] + new[-1]
    a, b = base[i-1], base[i]; t = (y - a) / (b - a); return new[i-1] + t * (new[i] - new[i-1])
def gmap(y): return ymap(y + 2.4) - 2.4   # 기호(선·원·획)는 그 줄 기준선보다 약 2.4pt 위
chars = []
for s in tr:
    if 'SpaceMono' not in s['font']: continue
    sz = s['size']
    for u, gid, o, bb in s['chars']:
        if u == 32: continue
        x, y = o
        if x >= 80:   ns, x0 = BODY, 85.4                       # 오른쪽 설명 열
        elif sz > 7 or ''.join(chr(c[0]) for c in s['chars']).strip() == 'LEGEND': ns, x0 = (HEAD if sz < 9 else sz), 50.4
        else: ns, x0 = sz, 50.4
        if sz > 9: ns = sz                                      # 맨 아래 붉은 두 문장은 크기 그대로
        k = ns / sz
        chars.append(dict(u=u, x=x0 + (x - x0) * k, y=ymap(y), size=ns, col=s['color']))
pdf = pikepdf.open(src); pg = pdf.pages[0]
mono = [k for k, v in pg.Resources.Font.items() if 'SpaceMono' in str(v.get('/BaseFont'))]
ops = list(pikepdf.parse_content_stream(pg)); out = []; cur = None; pend = []
for a, op in ops:
    o = str(op); a = list(a)
    if o == 'Tf':
        cur = str(a[0])
        if cur in mono: continue
    if o in ('Tj', 'TJ') and cur in mono: continue
    if o == 'Tm': a[5] = ymap(float(a[5]))                      # 한글(코드) 줄 이동
    if o == 'w': a = [float(a[0]) * W]
    if o in ('m', 'l', 'c'):
        v = [float(x) for x in a]
        for i in range(1, len(v), 2): v[i] = gmap(v[i])
        pend.append([v, op]); continue
    if o == 'h': pend.append([[], op]); continue
    if o in ('S', 'f', 'B', 'n'):
        if ''.join(str(p[1]) for p in pend) == 'mll':
            P = [p[0] for p in pend]; tip = P[1]
            for k in (0, 2): pend[k][0] = [tip[0] + (P[k][0]-tip[0])*AH, tip[1] + (P[k][1]-tip[1])*AH]
        out += [(p[0], p[1]) for p in pend]; pend = []
    out.append((a, op))
pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
for k in mono: del pg.Resources.Font[k]
pdf.save('/tmp/_l32.pdf'); pdf.close()
d = pymupdf.open('/tmp/_l32.pdf'); p = d[0]; p.insert_font(fontname='NMono', fontfile=fontfile)
col0 = next(c['col'] for c in chars if abs(c['size'] - BODY) < 0.01)
for c in chars: p.insert_text((c['x'], c['y']), chr(c['u']), fontname='NMono', fontsize=c['size'], color=c['col'])
for x, y, txt, sz in ADD: p.insert_text((x, y), txt, fontname='NMono', fontsize=sz, color=col0)
d.subset_fonts(); d.save(dst, garbage=3, deflate=True); print(dst, len(chars))
