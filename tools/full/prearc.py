# 30판 PDF 전처리: 거의 직선인 관계선(HOUSING LOANS → PURCHASE FUNDS)을 원호로, 그 화살표 머리도 새 방향으로
import sys, math, pikepdf
src, dst = sys.argv[1], sys.argv[2]
pdf = pikepdf.open(src); pg = pdf.pages[0]
ops = list(pikepdf.parse_content_stream(pg))
# 대상 경로 찾기: 점 100개 이상, 끝점 (597,213)→(483,177) 근처, 거의 직선
segs = []; cur = []; st = None
for i, (a, o) in enumerate(ops):
    o = str(o)
    if o == 'm': cur = [(float(a[0]), float(a[1]))]; st = i
    elif o == 'l': cur.append((float(a[0]), float(a[1])))
    elif o == 'S': segs.append((st, i, cur)); cur = []
tgt = None
for st, en, pts in segs:
    if len(pts) > 50 and math.dist(pts[0], (597, 213)) < 3 and math.dist(pts[-1], (483, 177)) < 3: tgt = (st, en, pts)
st, en, pts = tgt
p0, p1 = pts[0], pts[-1]; c = math.dist(p0, p1); SAG = 0.12 * c
mx, my = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2; nx, ny = -(p1[1]-p0[1])/c, (p1[0]-p0[0])/c
AC = (507, 236)                                   # ACQUISITION 쪽으로 휘지 않게 반대쪽으로
if (mx+nx-AC[0])**2 + (my+ny-AC[1])**2 < (mx-nx-AC[0])**2 + (my-ny-AC[1])**2: nx, ny = -nx, -ny
r = (c*c/4 + SAG*SAG) / (2*SAG); cx, cy = mx - nx*(r-SAG), my - ny*(r-SAG)
a0 = math.atan2(p0[1]-cy, p0[0]-cx); a1 = math.atan2(p1[1]-cy, p1[0]-cx)
d = (a1 - a0 + math.pi) % (2*math.pi) - math.pi
new = [(cx + r*math.cos(a0 + d*i/(len(pts)-1)), cy + r*math.sin(a0 + d*i/(len(pts)-1))) for i in range(len(pts))]
out = list(ops)
k = 0
for i in range(st, en):
    a, o = ops[i]
    if str(o) in ('m', 'l'): out[i] = ([new[k][0], new[k][1]], o); k += 1
# 끝점의 화살표 머리(mll, 꼭짓점이 p1)를 새 접선으로 돌림
tang_old = math.atan2(pts[-1][1]-pts[-2][1], pts[-1][0]-pts[-2][0]); tang_new = math.atan2(new[-1][1]-new[-2][1], new[-1][0]-new[-2][0])
rot = tang_new - tang_old; n = 0
for i in range(len(ops) - 3):
    if [str(ops[i+j][1]) for j in range(4)] == ['m', 'l', 'l', 'S']:
        tip = (float(ops[i+1][0][0]), float(ops[i+1][0][1]))
        if math.dist(tip, p1) < 0.6:
            for j in (0, 2):
                x, y = float(ops[i+j][0][0]) - tip[0], float(ops[i+j][0][1]) - tip[1]
                out[i+j] = ([tip[0] + x*math.cos(rot) - y*math.sin(rot), tip[1] + x*math.sin(rot) + y*math.cos(rot)], ops[i+j][1]); n += 1
pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out)); pdf.save(dst)
print('arc r', round(r, 1), 'sag', round(SAG, 1), 'head pts rotated', n)
