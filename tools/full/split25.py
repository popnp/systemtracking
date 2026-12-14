#!/usr/bin/env python3
"""25판을 InDesign용 한 장짜리 PDF 셋으로: 지도 · 범례 · 데이터(주석).
LOOP17=0 → 고리 17 없이, LOOP17=1 → 고리 17(거주 경험 → 가치관 → 선호) 시안."""
import os, sys, subprocess
os.environ.setdefault('LOOP17', '0')
os.environ.setdefault('NAME', 'A01_apartment_map_v25_en' if os.environ['LOOP17'] == '0' else 'A01_apartment_map_v25_loop17_en')
import draw25 as D25
import draw21 as D21
import onepage11 as O
import twopage as T

NAME = os.environ['NAME']; OUT = O.OUT
d, cnt = D25.make()
D21.LEGEND_COUNTS = cnt; D21.TALLY_LEGEND = True; D21.CODE_LEGEND = True; D21.NAME = NAME
D21.page1(d, mode='map', out=f'{OUT}/{NAME}_map.svg')
D21.page1(d, mode='legend', out=f'{OUT}/{NAME}_legend.svg')
# 범례의 파란 열쇠말도 한국어로
p = f'{OUT}/{NAME}_legend.svg'; s = open(p, encoding='utf8').read()
a = "font-family:'Space Mono',monospace;"; k = 'fill:#0050FF">CODE</text>'
i = s.index(k); j = s.rindex(a, 0, i)
s = s[:j] + D25.KOFAM + ';' + s[j + len(a):i] + 'fill:#0050FF">코드</text>' + s[i + len(k):]
open(p, 'w', encoding='utf8').write(s)
T.NAME = NAME; T.page2(); os.replace(f'{OUT}/{NAME}_p2.svg', f'{OUT}/{NAME}_data.svg')
for part in ('map', 'legend', 'data'):
    subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_{part}.svg', '-o', f'{OUT}/{NAME}_{part}.pdf'])
print('done', NAME)
