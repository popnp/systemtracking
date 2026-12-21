# Space Mono 글자만 지우고 같은 자리·각도·크기·색으로 Courier 글자를 다시 놓는다. 선·도형·한글(Noto)은 그대로.
import sys, pikepdf, pymupdf
src, dst, fontfile = sys.argv[1], sys.argv[2], sys.argv[3]
# 1) 글자 위치 기록
d = pymupdf.open(src); tr = d[0].get_texttrace(); d.close()
spans = [s for s in tr if 'SpaceMono' in s['font']]
# 2) 내용 스트림에서 Space Mono로 찍는 글자 연산만 삭제
pdf = pikepdf.open(src); pg = pdf.pages[0]
mono = [k for k, v in pg.Resources.Font.items() if 'SpaceMono' in str(v.get('/BaseFont'))]
out = []; cur = None; removed = 0
for operands, op in pikepdf.parse_content_stream(pg):
    o = str(op)
    if o == 'Tf':
        cur = str(operands[0])
        if cur in mono: continue
    if o in ('Tj', 'TJ', "'", '"') and cur in mono:
        removed += 1; continue
    out.append((operands, op))
pg.Contents = pdf.make_stream(pikepdf.unparse_content_stream(out))
for k in mono: del pg.Resources.Font[k]
pdf.save('/tmp/_stripped.pdf'); pdf.close()
# 3) Courier 글자 다시 놓기 (글꼴 자원은 하나만 등록)
d = pymupdf.open('/tmp/_stripped.pdf'); p = d[0]
p.insert_font(fontname='NMono', fontfile=fontfile)
n = 0
for s in spans:
    c, sn = s['dir']; size = s['size']; col = s['color']
    m = pymupdf.Matrix(c, -sn, sn, c, 0, 0)
    for u, gid, origin, bbox in s['chars']:
        if u == 32: continue
        o = pymupdf.Point(origin)
        p.insert_text(o, chr(u), fontname='NMono', fontsize=size, color=col, morph=(o, m))
        n += 1
d.subset_fonts()
d.save(dst, garbage=3, deflate=True)
print(dst, 'spans', len(spans), 'ops removed', removed, 'chars placed', n)
