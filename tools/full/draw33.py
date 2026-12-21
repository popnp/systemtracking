#!/usr/bin/env python3
"""33판 — 27판 내용 그대로, 다섯 접점을 첫째 원 위 72°씩, 원형 다섯을 둘째 원(반지름 = 첫째 원의 2배) 위 36° 격자 칸에 고정하고
다시 계산한 배치(best_v33.json, anneal33.py)로 지도만 그린다. 둘째 원은 은선으로 그린다.
이후 tools/full/build32.py로 32판과 같은 후처리(Courier · 행간 · 선 굵기 · 화살표 · 문장 v/viii · 간격 · 겹침)를 한다."""
import os, sys, json, math, subprocess
os.environ['NAME'] = 'A01_apartment_map_v33_en'
import draw27
import draw26 as D26
import draw21 as D21
import onepage11 as O
import model as M
M.HUBANG.update({'A': 0, 'S': 72, 'K': 144, 'D': 216, 'O': 288})
BEST = os.environ.get('BEST', f'{M.HERE}/best_v33.json')
_b = json.load(open(BEST))[0]
if _b.get('fixed'): M.FIXED.update({k: tuple(v) for k, v in _b['fixed'].items()}); M.R2 = _b['r2']
# 첫째 원 안은 아파트만(CLEAR=1, 기본): 이웃한 접점끼리의 관계는 첫째 원의 호 위에(overlay.RINGREL),
# 그릴 때 고르는 곡선 · 항 자리(LOAN REPAYMENT · FUTURE INCOME 등)도 첫째 원 안을 피한다.
CLEAR = os.environ.get('CLEAR', '1') == '1' and bool(M.FIXED)
if CLEAR:
    import numpy as _np
    import overlay as _OV, life5 as _L5
    M.RINGREL = True
    _RIN = M.RR - 20
    def _ins(S): S = _np.asarray(S, float); return int((_np.hypot(S[:, 0], S[:, 1]) < _RIN).sum())
    _pc = _OV.Drawing2.path_cost
    def _path_cost(self, f, skip, n=120): return _pc(self, f, skip, n) + 40 * _ins([f(t) for t in _np.linspace(0, 1, n)])
    _OV.Drawing2.path_cost = _path_cost
    _bc = _OV.Drawing2.box_cost
    def _box_cost(self, r, skip=()):
        dx = max(r[0], 0, -r[2]); dy = max(r[1], 0, -r[3])
        return _bc(self, r, skip) + (600 if math.hypot(dx, dy) < M.RR + 30 else 0)
    _OV.Drawing2.box_cost = _box_cost
    _cc = _L5.Drawing7.cost
    def _cost(self, f, skip, n=90, extra=None): return _cc(self, f, skip, n, extra) + 40 * _ins([f(t) for t in _np.linspace(0, 1, n)])
    _L5.Drawing7.cost = _cost
    _bb = _L5.Drawing7.best_bend
    def _best_bend(self, a, b, skip, fr=(0.14, 0.22, 0.32, 0.44), extra=None):
        return _bb(self, a, b, skip, tuple(fr) + (0.6, 0.75, 0.9, 1.1), extra)
    _L5.Drawing7.best_bend = _best_bend
    import life2 as _L2
    _L2.Drawing4.GMAX = dict(_L2.Drawing4.GMAX, **{'Q–1': 145, '03–4': 145, '02–4': 145})   # 첫째 원 위 관계: 바깥으로 더 띄워도 된다
# 32판(28~30판)과 같은 글자 크기: 항 이름 · 붉은 글 · 고리 이름을 90%로(선 번호 B, 길 이름, 파란 글은 그대로)
SC = 0.9
for _m in list(sys.modules.values()):
    _n = getattr(_m, '__name__', '')
    if _n == 'draw27' or not (_n in ('model', 'draw', 'overlay') or _n.startswith(('draw2', 'life', 'onepage'))): continue
    if getattr(_m, 'A', None) == 26: _m.A = 26 * SC
    if hasattr(_m, 'AR') and isinstance(_m.AR, float): _m.AR = _m.A * 0.8
    if hasattr(_m, 'LHR') and isinstance(_m.LHR, float) and hasattr(_m, 'AR'): _m.LHR = _m.AR * 1.22
    if isinstance(getattr(_m, 'CSS', None), str): _m.CSS = _m.CSS.replace('font-size:26px', f'font-size:{26*SC}px')
class _J:
    @staticmethod
    def load(f): return json.load(open(BEST))
D26.json = _J
NAME = os.environ['NAME']; OUT = O.OUT
if __name__ == '__main__':
    d, cnt = D26.make()
    if M.R2:   # 둘째 원 — 고리 원들과 같은 은선
        FA = f'fill="none" stroke="{M.INK}" stroke-opacity="0.22" stroke-width="{M.LW * 0.5:.2f}"'
        if CLEAR:
            # 고리 원들의 은선은 첫째 원 밖에서만 보이게(첫째 원 안은 아파트만)
            r_ = M.RR - 3
            clip = (f'<clipPath id="out1"><path clip-rule="evenodd" d="M-9000 -9000H9000V9000H-9000Z'
                    f'M{r_:.1f} 0A{r_:.1f} {r_:.1f} 0 1 0 {-r_:.1f} 0A{r_:.1f} {r_:.1f} 0 1 0 {r_:.1f} 0Z"/></clipPath>')
            faint = [e for e in d.svg if 'stroke-opacity="0.22"' in e and e.startswith('<circle')]
            rest = [e for e in d.svg if not ('stroke-opacity="0.22"' in e and e.startswith('<circle'))]
            used = {a for a in M.FIXED.values()}
            ticks = []
            for a in range(0, 360, 36):   # 둘째 원의 36° 눈금 — 원형이 없는 칸만
                if any(abs((a - fa) % 360) < 1e-6 for fa, _ in used): continue
                p1, p2 = M.P(a, M.R2 - 40), M.P(a, M.R2 + 40)
                ticks.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" {FA}/>')
            d.svg = ([clip, '<g clip-path="url(#out1)">'] + faint + ['</g>', f'<circle cx="0" cy="0" r="{M.RR:.1f}" {FA}/>',
                     f'<circle cx="0" cy="0" r="{M.R2:.1f}" {FA}/>'] + ticks + rest)
        else:
            d.svg = [f'<circle cx="0" cy="0" r="{M.R2:.1f}" {FA}/>'] + d.svg
    D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.CODE_LEGEND = True; D21.NAME = NAME
    D21.page1(d, mode='map', out=f'{OUT}/{NAME}_map.svg')
    subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_map.svg', '-o', f'{OUT}/{NAME}_map.pdf'])
    print('done', NAME, OUT)
