#!/usr/bin/env python3
"""V18 시안 — 17판 + 고리(원) 열 개에 이름을 원을 따라 쓴다. 어느 원이 금융이고 어느 원이 교육인지, 원끼리 어디서 만나는지 보이게.
이름은 주석 제목 그대로(번호 + 이름). 검정, 붉은 글과 같은 크기."""
import os, sys, math, json
os.environ.setdefault('NAME', 'A01_apartment_map_v18_loopnames_en')
import numpy as np
from scipy.spatial import cKDTree
import model as M
from model import A, INK, P, tw
from draw import esc
import notes_en as N
import onepage11 as O
from life import AR

LOOPNAME = {g: nm for g, nm, _ in N.NOTES}
CWL = tw('M', AR) * 1.08

class Drawing(O.Drawing):
    def build(self):
        r = super().build()
        g = self.g; pts = np.asarray(self.pts); tree = cKDTree(pts)
        rects = list(self.smalls)
        for k in self.ids:
            q = self.pos[k]; l = self.lab[k]
            e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
            rects.append((q[0] - e[0] - 6, q[1] - e[1] - 6, q[0] + e[0] + 6, q[1] + e[1] + 6))
        placed = []
        for c, C in enumerate(M.CIRCLES):
            cx, cy, rr = g['cc'][c]; txt = f"{C['id']} {LOOPNAME.get(C['id'], '')}"
            best = None
            for off in (AR * 0.75 + 4, -(AR * 0.75 + 4)) + ((AR * 1.9 + 10, -(AR * 1.9 + 10)) if getattr(M, 'RINGREL', False) else ()):
                R = rr + off; dth = math.degrees(CWL / R); span = dth * (len(txt) - 1)
                for a0 in np.arange(0, 360, 1.5):
                    mid = a0 + span / 2; up = math.cos(math.radians(mid)) > 0
                    angs = [a0 + i * dth for i in range(len(txt))]
                    if not up: angs = angs[::-1]
                    G = np.array([P(a, R, (cx, cy)) for a in angs])
                    d, _ = tree.query(G); cost = (np.clip(16 - d, 0, None) ** 2).sum()
                    for (x0, y0, x1, y1) in rects + placed:
                        ins = (G[:, 0] > x0 - 8) & (G[:, 0] < x1 + 8) & (G[:, 1] > y0 - 8) & (G[:, 1] < y1 + 8)
                        cost += 400 * ins.sum()
                    cost += 0.02 * abs(off)
                    if getattr(M, 'RINGREL', False): cost += 400 * int((np.hypot(G[:, 0], G[:, 1]) < M.RR - 10).sum())   # 33판: 첫째 원 안에는 두지 않는다
                    if best is None or cost < best[0]: best = (cost, angs, R, up, G)
            cost, angs, R, up, G = best
            print(f'  고리 이름 {txt:32s} 비용 {cost:.0f}')
            body = []
            for ch, a, (x, y) in zip(txt, angs, G):
                if ch == ' ': continue
                rot = a if up else a + 180
                body.append(f'<text transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})" y="{AR * 0.34:.1f}">{esc(ch)}</text>')
            self.svg.append(f'<g text-anchor="middle" style="font-family:\'Space Mono\',monospace;font-size:{AR:.2f}px;fill:{INK}">' + ''.join(body) + '</g>')
            placed += [(x - CWL / 2, y - CWL / 2, x + CWL / 2, y + CWL / 2) for x, y in G]
        self.smalls += placed
        return r

O.Drawing = Drawing
if __name__ == '__main__':
    import runpy; sys.argv = ['onepage11.py']
    src = open(os.path.join(M.HERE, 'onepage11.py'), encoding='utf8').read().split("if __name__ == '__main__':")[1]
    exec(compile('if True:' + src, 'onepage11-main', 'exec'), vars(O) | {'Drawing': Drawing})
