#!/usr/bin/env python3
"""V13 — V12a(가선 없음)에서: 원 크기 통일, 이름 글자 겹쳐 찍힘 고침, 05–6 두 선을 곡선으로."""
import math, json, os
import numpy as np
import model as M
from model import CIRCLED, INK, LW
from life import Drawing3

class Drawing4(Drawing3):
    GMAX = {'08': 116, '04': 90, '11': 145, '09': 116}
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.RU = max(self.lab[c]['rad'] for c in CIRCLED if c != 'APT')
        for c in CIRCLED:
            if c != 'APT': self.lab[c] = dict(self.lab[c], rad=self.RU)
    def add_node(self, k, p):
        had = k in self.ids
        super().add_node(k, p)
        if had: self.ids.pop()                     # 이름 목록에 이미 있으면 한 번만 쓴다
    def curve(self, f, n1, n2, style, ah, num, put, color=INK, lw=LW):
        if num == '05–6':                          # 직선 → 휘는 곡선 (글자를 피하는 쪽으로)
            a, b = f(0), f(1); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L; best = None
            for s in list(range(-160, -59, 10)) + list(range(60, 161, 10)):
                C = (mx + nx * s, my + ny * s)
                g = (lambda t, C=C: ((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * C[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * C[1] + t * t * b[1]))
                c = self.path_cost(g, (n1, n2), 120) + abs(s) * 0.05
                if best is None or c < best[0]: best = (c, g, s)
            print('  05–6 휨', n1, '→', n2, best[2], round(best[0], 1)); f = best[1]
            if n1 == 'FUTINC': self.fFI = f
        return super().curve(f, n1, n2, style, ah, num, put, color, lw)
