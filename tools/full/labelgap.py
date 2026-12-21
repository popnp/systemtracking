import pikepdf, pymupdf, re, math, collections
def paths(src):
    pdf=pikepdf.open(src); ops=list(pikepdf.parse_content_stream(pdf.pages[0]))
    P=[];cur=[];col=(0,0,0);pt=None
    for a,o in ops:
        o=str(o); a=[float(x) for x in a] if o in('m','l','c','RG') else a
        if o=='RG': col=tuple(a)
        if o=='m': cur.append([(a[0],a[1])]); pt=(a[0],a[1])
        elif o=='l': cur[-1].append((a[0],a[1])); pt=(a[0],a[1])
        elif o=='c':
            p0=pt; p1=(a[0],a[1]);p2=(a[2],a[3]);p3=(a[4],a[5])
            for k in range(1,13):
                t=k/12; u=1-t
                cur[-1].append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
            pt=p3
        elif o in('S','f','n','B'):
            closed=any(str(x)=='h' for x in [])  # unused
            pts=[p for sub in cur for p in sub]
            if pts and max(col)<0.5 and len(pts)>2:
                xs=[p[0] for p in pts];ys=[p[1] for p in pts]
                span=max(max(xs)-min(xs),max(ys)-min(ys))
                # 닫힌 원(시작=끝, 13점×4) 제외
                isclosed = math.dist(pts[0],pts[-1])<0.5 and len(pts)>40
                if not isclosed and span>8: P.append(pts)
            cur=[]
    return P
def segdist(p,a,b):
    ax,ay=a;bx,by=b;px,py=p;dx,dy=bx-ax,by-ay;L=dx*dx+dy*dy
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/L))
    q=(ax+t*dx,ay+t*dy);return math.dist(p,q),q
def rectdist(q,r):  # 점과 사각형 사이 거리
    x0,y0,x1,y1=r;dx=max(x0-q[0],0,q[0]-x1);dy=max(y0-q[1],0,q[1]-y1);return math.hypot(dx,dy)
