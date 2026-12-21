#!/usr/bin/env python3
"""33판 — 27판 내용 그대로, 다섯 접점을 첫째 원 위 72°씩, 원형 다섯을 둘째 원(반지름 = 첫째 원의 2배) 위 36° 격자 칸에 고정하고
다시 계산한 배치(best_v33.json, anneal33.py)로 지도만 그린다. 둘째 원은 은선으로 그린다.
이후 tools/full/build32.py로 32판과 같은 후처리(Courier · 행간 · 선 굵기 · 화살표 · 문장 v/viii · 간격 · 겹침)를 한다."""
import os, sys, json, subprocess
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
        d.svg = [f'<circle cx="0" cy="0" r="{M.R2:.1f}" fill="none" stroke="{M.INK}" stroke-opacity="0.22" stroke-width="{M.LW * 0.5:.2f}"/>'] + d.svg
    D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.CODE_LEGEND = True; D21.NAME = NAME
    D21.page1(d, mode='map', out=f'{OUT}/{NAME}_map.svg')
    subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_map.svg', '-o', f'{OUT}/{NAME}_map.pdf'])
    print('done', NAME, OUT)
