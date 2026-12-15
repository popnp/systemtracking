#!/usr/bin/env python3
"""27판 — 26판 배치 그대로, 집을 얻는 길을 구분한다.
 · 새 선 X–5  MEMBERS' CONTRIBUTION → OWNERSHIP  (재건축 조합원은 사지 않고 새 집을 받는다)
 · 새 선 02–g GIFT · INHERITANCE → OWNERSHIP     (돈이 아니라 집 자체를 물려받는다)
 · ACQUISITION · OWNERSHIP으로 들어오는 화살표 끝에 길의 이름(작은 글):
   Q–1 BY SUBSCRIPTION · 02–3 ON THE MARKET · X–5 AS A MEMBER · 02–g BY GIFT OR INHERITANCE
 · 청약 가점표 파란 글에 2025 서울 당첨 평균 가점 한 줄."""
import os, sys, json, subprocess, math
os.environ.setdefault('NAME', 'A01_apartment_map_v27_en')
import draw26 as D26
import draw25 as D25
import draw22 as D22
import draw21 as D21
import onepage11 as O
import model as M
import notes_en as N
import twopage as TP
from model import A, F_
from draw import esc

NAME = os.environ['NAME']; OUT = O.OUT

used = {n[0] for _, _, ns in N.NOTES for n in ns}
G02 = next(f'02–{i}' for i in range(5, 10) if f'02–{i}' not in used)
M.EXTRAS += [('SHAREFEE', 'O', 'X–5', '지지', F_), ('GIFT', 'O', G02, '지지', F_)]

NEW = {
 'X–5': ("A member who joins the renewal does not buy: the old home and a contribution are exchanged for a new one. Dunchon: 5,930 homes demolished, 12,032 built; members took their units first, and 4,786 went to general sale — what was left after them, priced about KRW 10m per 3.3 m² above the members' price.",
         'Economist 2022 · Newsis 2022 · JoongAng 2022', 'https://www.newsis.com/view/NISX20221205_0002112385'),
 G02: ("The home itself is handed down, not only money for one. Gifts of multi-unit buildings (apartments, row houses, officetels) registered Jan–Sep 2025: 26,428 nationwide, 5,877 in Seoul (+19.6% on 2024). Seoul gift-transfer applications, Jan–Jun 2026: 13,518, up 82.9%.",
       'Court registry via SBS Biz 2025 · Segye 2026', 'https://biz.sbs.co.kr/amp/article/20000264916'),
}
for g, nm, ns in N.NOTES:
    if g == '02': ns.append((G02,) + NEW[G02])
if not any(n[0] == 'X–5' for _, _, ns in N.NOTES for n in ns):
    for g, nm, ns in N.NOTES:
        if any(n[0] == 'X–1' for n in ns): ns.append(('X–5',) + NEW['X–5']); break
    else:
        N.NOTES.append(('X', 'RENEWAL — MEMBERS', [('X–5',) + NEW['X–5']]))
N.URL.update({k: v[2] for k, v in NEW.items()})

for i, (k, lines) in enumerate(D22.CODES):
    if k == 'A': D22.CODES[i] = (k, lines + ['2025 서울 당첨 평균 65.81점'])

ROUTES = {'Q–1': ('A', 'BY SUBSCRIPTION'), '02–3': ('A', 'ON THE MARKET'),
          'X–5': ('O', 'AS A MEMBER'), G02: ('O', 'BY GIFT OR INHERITANCE')}

class Drawing(D25.Drawing):
    def route_labels(self):
        fs = A * 0.62; SM = list(self.smalls)
        for pc in self.pieces:
            if pc['num'] not in ROUTES or pc['n2'] != ROUTES[pc['num']][0]: continue
            txt = ROUTES[pc['num']][1]; w = D25.tw_ko(txt, fs); best = None
            for fr in (0.80, 0.72, 0.64, 0.56, 0.48):
                t = pc['t0'] + (pc['t1'] - pc['t0']) * fr
                p = pc['f'](t); q = pc['f'](min(pc['t1'], t + 1e-3))
                ang = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
                if ang > 90: ang -= 180
                if ang < -90: ang += 180
                for side in (1, -1):
                    nx, ny = -math.sin(math.radians(ang)) * 11 * side, math.cos(math.radians(ang)) * 11 * side
                    cx, cy = p[0] + nx, p[1] + ny
                    r = (cx - w / 2, cy - fs * 0.6, cx + w / 2, cy + fs * 0.6)
                    hit = sum(1 for s in SM if min(s[2], r[2]) > max(s[0], r[0]) and min(s[3], r[3]) > max(s[1], r[1]))
                    for kk in self.ids:
                        qq = self.pos[kk]; l = self.lab[kk]; e = (l['rad'], l['rad']) if l['shape'] == 1 else (l['hw'], l['hh'])
                        if min(qq[0] + e[0], r[2]) > max(qq[0] - e[0], r[0]) and min(qq[1] + e[1], r[3]) > max(qq[1] - e[1], r[1]): hit += 3
                    c = hit * 100 + abs(fr - 0.7) * 10
                    if best is None or c < best[0]: best = (c, cx, cy, ang, r)
            c, cx, cy, ang, r = best
            self.svg.append(f'<text transform="translate({cx:.1f} {cy:.1f}) rotate({ang:.1f})" text-anchor="middle" dy="{fs * 0.35:.1f}" style="font-family:\'Space Mono\',monospace;font-size:{fs:.2f}px;fill:{M.INK}">{esc(txt)}</text>')
            SM.append(r); self.smalls.append(r)
            print(f'  길 이름 {pc["num"]:6} {txt:24} 겹침 비용 {c:.0f}')
    def build(self):
        r = super().build()
        self.route_labels()
        return r

D25.Drawing = Drawing

if __name__ == '__main__':
    d, cnt = D26.make()
    D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.CODE_LEGEND = True; D21.NAME = NAME
    D21.page1(d, mode='map', out=f'{OUT}/{NAME}_map.svg')
    D21.page1(d, mode='legend', out=f'{OUT}/{NAME}_legend.svg')
    p = f'{OUT}/{NAME}_legend.svg'; s = open(p, encoding='utf8').read()
    a = "font-family:'Space Mono',monospace;"; k = 'fill:#0050FF">CODE</text>'
    i = s.index(k); j = s.rindex(a, 0, i)
    s = s[:j] + D25.KOFAM + ';' + s[j + len(a):i] + 'fill:#0050FF">코드</text>' + s[i + len(k):]
    open(p, 'w', encoding='utf8').write(s)
    TP.NAME = NAME; TP.page2(); os.replace(f'{OUT}/{NAME}_p2.svg', f'{OUT}/{NAME}_data.svg')
    for part in ('map', 'legend', 'data'):
        subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_{part}.svg', '-o', f'{OUT}/{NAME}_{part}.pdf'])
    print('done', NAME, G02)
