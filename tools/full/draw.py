#!/usr/bin/env python3
"""A-01 전체 지도 그리기 — 배치 결과(best_*.json)를 받아 그림을 만든다.
글자 크기 둘(이름 A / 번호 B), 선 굵기 하나, 실선 = 지지 · 파선 = 부분 · 끊긴 선 = 자료 없음, 열린 화살촉."""
import json, math, html, sys
import numpy as np
import model as M
from model import A, B, LW, INK, RR, P, ang, tw, CIRCLES, EXTRAS, NAMES, CIRCLED

DASH = '4.3 3'
def esc(t): return html.escape(str(t))
def arrow(tip, d, s=17, a=29):
    pts = []
    for sg in (1, -1):
        t = math.radians(a * sg); bx = -(d[0] * math.cos(t) - d[1] * math.sin(t)); by = -(d[0] * math.sin(t) + d[1] * math.cos(t))
        pts.append((tip[0] + bx * s, tip[1] + by * s))
    return (f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f}L{tip[0]:.1f} {tip[1]:.1f}L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" stroke="{INK}" '
            f'stroke-width="{LW}" stroke-linecap="round" stroke-linejoin="round"/>')

class Drawing:
    def __init__(self, variant, x, urls=None):
        self.L, _, _, _, _, self.meta = M.build(variant)
        self.x = np.array(x, float); m = self.meta; self.ix = m['ix']; self.ids = m['ids']
        g = M.geom(self.L, self.x, m['n'], m['nc'], m['nx']); self.g = g
        self.pos = {k: (g['px'][i], g['py'][i]) for k, i in self.ix.items()}
        self.lab = m['lab']; self.urls = urls or {}
        self.svg = []; self.pts = []; self.numbers = []; self.smalls = []; self.placed = {}
    # 글자 영역 안인가
    def inside(self, k, p, pad=0):
        q = self.pos[k]; l = self.lab[k]
        if l['shape'] == 1: return math.dist(p, q) < l['rad'] + pad
        return abs(p[0] - q[0]) < l['hw'] - 7 + pad and abs(p[1] - q[1]) < l['hh'] - 2 + pad
    def clip(self, f, n1, n2, steps=1500):
        """f(t), t∈[0,1] 곡선에서 양 끝 글자 밖의 구간 → (t0, t1)"""
        ts = np.linspace(0, 1, steps); ok = [not (self.inside(n1, f(t), 4) or self.inside(n2, f(t), 4)) for t in ts]
        idx = np.where(ok)[0]
        if len(idx) == 0: return None
        # 가운데 쪽의 연속 구간만
        mid = idx[len(idx) // 2]; a = mid; b = mid
        while a - 1 >= 0 and ok[a - 1]: a -= 1
        while b + 1 < steps and ok[b + 1]: b += 1
        return ts[a], ts[b]
    def piece(self, kind, geo, n1, n2, style, arrowhead, num, put_number):
        """kind 'arc': geo=(cx,cy,r,a0,sweep부호) / 'line': geo=(x0,y0,x1,y1)"""
        if kind == 'arc':
            cx, cy, r, a0, sw = geo
            f = lambda t: P(a0 + sw * t, r, (cx, cy)); length = r * abs(sw) * math.pi / 180
        else:
            x0, y0, x1, y1 = geo
            f = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); length = math.hypot(x1 - x0, y1 - y0)
        tt = self.clip(f, n1, n2)
        if tt is None: print('  ! 보이는 구간 없음', num, n1, n2); return
        t0, t1 = tt
        if style == 3: t1 = min(t1, t0 + 72 / length)
        def path(ta, tb):
            p1, p2 = f(ta), f(tb)
            if kind == 'arc':
                span = abs(sw) * (tb - ta)
                return f'M{p1[0]:.1f} {p1[1]:.1f}A{r:.1f} {r:.1f} 0 {1 if span > 180 else 0} {1 if sw > 0 else 0} {p2[0]:.1f} {p2[1]:.1f}'
            return f'M{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}'
        dash = f' stroke-dasharray="{DASH}"' if style == 2 else ''
        self.svg.append(f'<path d="{path(t0, t1)}" fill="none" stroke="{INK}" stroke-width="{LW}"{dash}/>')
        if arrowhead and style != 3:
            e = 1e-4; pa, pb = f(t1 - e), f(t1); d = (pb[0] - pa[0], pb[1] - pa[1]); n = math.hypot(*d); self.svg.append(arrow(pb, (d[0] / n, d[1] / n)))
        for t in np.linspace(t0, t1, max(8, int(length * (t1 - t0) / 6))): self.pts.append(f(t))
        vis = length * (t1 - t0)
        if put_number: self.numbers.append((num, f, t0, t1, vis, kind == 'arc' and (geo[0], geo[1])))
    def build(self):
        g = self.g; m = self.meta
        # 고리
        for c, C in enumerate(CIRCLES):
            cx, cy, r = g['cc'][c]; dr = m['dir'][c]; nn = C['nodes']; k_n = len(nn)
            for k, s in enumerate(C['seg']):
                if not s: continue
                num, vd, ah = s; a1 = g['ang'][c][k]; a2 = g['ang'][c][(k + 1) % k_n]
                sw = ((a2 - a1) * dr) % 360 or 360.0
                # 같은 번호가 이어지는 두 조각이면 긴 쪽에만 번호
                nxt = C['seg'][(k + 1) % k_n]; prv = C['seg'][k - 1]
                put = True
                if not ah and vd != '자료 없음' and nxt and nxt[0] == num:
                    a3 = g['ang'][c][(k + 2) % k_n]; sw2 = ((a3 - a2) * dr) % 360; put = sw >= sw2
                if prv and prv[0] == num and not prv[2] and prv[1] != '자료 없음':
                    a0 = g['ang'][c][k - 1]; sw0 = ((a1 - a0) * dr) % 360; put = sw > sw0
                self.piece('arc', (cx, cy, r, a1, dr * sw), nn[k], nn[(k + 1) % k_n], M.STYLE[vd], ah, num, put)
        # 원 밖의 선
        for e, (a, b, num, vd, bend) in enumerate(EXTRAS):
            q = g['xg'][e]
            if q[2] == 0: self.piece('line', (q[0], q[1], q[3], q[4]), a, b, M.STYLE[vd], True, num, bool(num))
            else: self.piece('arc', tuple(q), a, b, M.STYLE[vd], True, num, bool(num))
        # 아파트를 두른 고리
        hubs = sorted(M.HUBANG.items(), key=lambda kv: kv[1])
        for (k1, a1), (k2, a2) in zip(hubs, hubs[1:] + hubs[:1]):
            sw = (a2 - a1) % 360; self.piece('arc', (0, 0, RR, a1, sw), k1, k2, 1, False, '', False)
        self.pts = np.array(self.pts)
        # 글자
        for k in self.ids:
            p = self.pos[k]; ls = NAMES[k][0]; h = len(ls) * A * 1.2
            if k in CIRCLED:
                self.svg.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{self.lab[k]["rad"]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
            for i, l in enumerate(ls):
                self.svg.append(f'<text class="a" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (i + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')
        # 주거 선호의 별표
        p = self.pos['HPD']; rr = self.lab['HPD']['rad'] + 11; best = None
        for aa in range(0, 360, 15):
            q = P(aa, rr, p); n = int(((self.pts[:, 0] - q[0]) ** 2 + (self.pts[:, 1] - q[1]) ** 2 < 38 ** 2).sum())
            if best is None or n < best[0]: best = (n, q)
        sx, sy = best[1][0] - 5, best[1][1] + 8
        self.svg.append(self.link('*', f'<text class="b" x="{sx:.1f}" y="{sy:.1f}">*</text>')); self.smalls.append((sx - 4, sy - B, sx + 14, sy + 4))
        self.place_numbers()
        return self
    def link(self, num, body):
        u = self.urls.get(num); return f'<a href="{esc(u)}" target="_blank">{body}</a>' if u else body
    def free(self, r):
        s = 0
        for k in self.ids:
            q = self.pos[k]; l = self.lab[k]
            if l['shape'] == 1:
                dx = max(r[0] - q[0], 0, q[0] - r[2]); dy = max(r[1] - q[1], 0, q[1] - r[3])
                if math.hypot(dx, dy) < l['rad'] + 5: s += 50
            elif min(r[2], q[0] + l['hw'] - 6) > max(r[0], q[0] - l['hw'] + 6) and min(r[3], q[1] + l['hh']) > max(r[1], q[1] - l['hh']): s += 50
        for b in self.smalls:
            if min(r[2], b[2]) > max(r[0], b[0]) - 6 and min(r[3], b[3]) > max(r[1], b[1]) - 4: s += 50
        mk = (self.pts[:, 0] > r[0] - 5) & (self.pts[:, 0] < r[2] + 5) & (self.pts[:, 1] > r[1] - 4) & (self.pts[:, 1] < r[3] + 4)
        return s + int(mk.sum())
    def place_numbers(self):
        bad = 0
        for num, f, t0, t1, vis, cen in sorted(self.numbers, key=lambda q: q[4]):
            w = tw(num, B); h = B * 1.25; best = None; cands = []
            for t in (0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74, 0.18, 0.82):
                tm = t0 + (t1 - t0) * t; p = f(tm); q = f(tm + 1e-4); d = (q[0] - p[0], q[1] - p[1]); n = math.hypot(*d) or 1
                nx, ny = -d[1] / n, d[0] / n
                for sg in (1, -1):
                    off = 12 + abs(nx) * w / 2 + abs(ny) * h / 2
                    cands.append((p[0] + sg * nx * off, p[1] + sg * ny * off))
            for k, cp in enumerate(cands):
                r = (cp[0] - w / 2, cp[1] - h / 2, cp[0] + w / 2, cp[1] + h / 2); c = self.free(r) + k * 0.01
                if best is None or c < best[0]: best = (c, cp, r)
            if best[0] >= 1: bad += 1; print('  번호 겹침', num, round(best[0], 1))
            self.smalls.append(best[2]); self.placed[num] = self.placed.get(num, 0) + 1
            self.svg.append(self.link(num, f'<text class="b" x="{best[1][0]:.1f}" y="{best[1][1] + B * 0.36:.1f}" text-anchor="middle">{esc(num)}</text>'))
        self.bad_numbers = bad
    def extent(self):
        r = 0
        for k in self.ids:
            q = self.pos[k]; l = self.lab[k]
            r = max(r, math.hypot(q[0], q[1]) + l['rad'] if l['shape'] == 1 else math.hypot(abs(q[0]) + l['hw'], abs(q[1]) + l['hh']))
        return max(r, float(np.hypot(self.pts[:, 0], self.pts[:, 1]).max()))
CSS = (f".a{{font-family:'Space Mono',monospace;font-weight:400;font-size:{A}px;fill:{INK}}}"
       f".b{{font-family:'Space Mono',monospace;font-weight:400;font-size:{B}px;fill:{INK}}}a{{text-decoration:none}}")

if __name__ == '__main__':
    tag = sys.argv[1] if len(sys.argv) > 1 else 'a'; k = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    best = json.load(open(f'{M.HERE}/best_{tag}.json'))[k]
    d = Drawing(best['variant'], best['x']).build(); R = d.extent() + 30
    print('비용', round(best['cost'], 1), '반지름', round(R), '번호 겹침', d.bad_numbers)
    out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-R:.0f} {-R:.0f} {2 * R:.0f} {2 * R:.0f}" width="{2 * R:.0f}" height="{2 * R:.0f}"><style>{CSS}</style>'
           f'<rect x="{-R:.0f}" y="{-R:.0f}" width="{2 * R:.0f}" height="{2 * R:.0f}" fill="#fff"/>' + ''.join(d.svg) + '</svg>')
    open(f'{M.HERE}/preview_{tag}{k}.svg', 'w', encoding='utf8').write(out)
