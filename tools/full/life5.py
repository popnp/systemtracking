#!/usr/bin/env python3
"""V16 — 15판까지의 파란 것은 검정으로 돌리고, 이번에 더한 것만 파랑.
· 더함: 이주 · 재정착(E–1 나감, E–2 돌아옴, E–3 끊긴 선), 도시 형태(U–1 합필, U–2 용적률, U–3 사업성)
· 뺌: 09–5(광고 → 다음 세대의 선망), X–2(현금청산 끊긴 선) — 현금청산은 E–3의 주석으로
· 가운데: APARTMENT를 제목 크기로, 두른 원 없이, 아래에 작은 글씨 두 줄
· 붉은 글: 가운데 원이 없어졌으므로 그 원을 기준선으로 쓰지 않는다"""
import math, json
import numpy as np
from scipy.spatial import cKDTree
import model as M
from model import A, B, LW, INK, P, tw, NAMES
from draw import esc
import notes_en as N
import life, life3, life4
from life3 import BLUE, BLUE_EDGES, quad, Drawing5
from life4 import Drawing6, CHANGED

TS = A * 1.7                                   # 제목 크기
SUB = ['THROUGH RECORDS', 'FROM 1999 TO THE PRESENT']

NAMES.update({
 'RELOC': (['RELOCATION'], '이주'),
 'ASSEMBLY': (['LAND', 'ASSEMBLY'], '합필'), 'FAR': (['FLOOR AREA', 'RATIO'], '용적률'),
})
NEW7 = ['RELOC', 'ASSEMBLY', 'FAR']

for C in M.CIRCLES:                             # 09–5는 그리지 않는다
    for k, s in enumerate(C['seg']):
        if s and s[0] == '09–5': C['seg'][k] = None
for i, row in enumerate(life.LIFE):             # 가운데 원을 기준선으로 쓰지 않는다
    life.LIFE[i] = (row[0], row[1], row[2], [h for h in row[3] if h != ('', 'APT', 'APT')])

E_NOTES = [
 ('E–1', "Seoul expects 194,906 households to relocate for renewal projects in 2026–2031 (83,630 by 2028). At Hannam 3 about 9,000 had to move, tenants included, against some 3,800 members, of whom about 15% lived there. Rents nearby rise for a short time; Seoul delayed two approvals in 2015 to spread the moves.",
  'Seoul Metropolitan Government · Hankyung 2025 · MTN 2026', 'https://v.daum.net/v/20250802070211410'),
 ('E–2', "On average 27.7% of original residents resettle after a renewal project in Seoul.",
  'Seoul Institute · Kyunghyang Shinmun 2024', 'https://www.khan.co.kr/article/202402221051001'),
 ('E–3', "Where the others go is not recorded. Of the owners who took cash settlement instead of a unit, 4 in 10 named the extra contribution as the reason; sellers of rights and tenants leave too. No record follows them to another apartment or elsewhere.",
  'Kyunghyang Shinmun 2024 · destinations: no data', 'https://www.khan.co.kr/article/202402221051001'),
]
U_NOTES = [
 ('U–1', "A renewal zone is rebuilt as one site. Hannam 3: 386,395.5 sq m of old low-rise housing held by some 3,800 members becomes one estate, 197 blocks and 5,816 homes in the 2023 plan, 5,970 homes at ground-breaking (Nov 2026; a new-town area since 2003).",
  'Yongsan-gu notice · Asia Economy 2023 · MTN 2026 · +1', 'https://view.asiae.co.kr/article/2023062207292690342'),
 ('U–2', "Hannam 3 is set at 232.47%. The 2024 act on aged planned cities allows up to 150% of the legal limit on condition that several complexes are rebuilt as one block. Part of the site goes to public use: Haengdang 7 gave 31% of its zone to roads and parks; Dunchon donated 16,124.9 sq m as school land. No before-and-after ratio by site size was found.",
  'Asia Economy 2023, 2024 · Seoul 2026 · +2', 'https://view.asiae.co.kr/article/2024071216202508239'),
 ('U–3', "Seoul raised allowed ratios in 2024 so that projects short of feasibility could proceed: a factor of up to 2.0 on the bonus, and existing over-dense ratios accepted. The 57 sites approved with the factor gained 47 homes for general sale each on average.",
  'Seoul Metropolitan Government 2024, 2026', 'https://www.seoul.go.kr/news/news_report.do?nttNo=452930'),
]
RENAME = {'F': 'FAMILY', 'L': 'LATER LIFE', 'X': 'RENEWAL · COSTS', 'Q': 'SUBSCRIPTION', 'J': 'LEASE · JEONSE'}
NEW_GROUPS = {'E': 'RELOCATION · RESETTLEMENT', 'U': 'URBAN FORM'}
NEW_NUMS = {n[0] for n in E_NOTES + U_NOTES}
MOVED = ' Seoul expects 194,906 households to relocate in 2026–2031.'      # X–4에서 E–1로 옮긴 문장

def patch_notes16():
    if any(g == 'E' for g, _, _ in N.NOTES): return
    for i, (g, nm, ns) in enumerate(N.NOTES):
        ns[:] = [((n[0], n[1].replace(MOVED, '')) + tuple(n[2:]) if n[0] == 'X–4' else n) for n in ns if n[0] not in ('09–5', 'X–2')]
        N.NOTES[i] = (g, RENAME.get(g, nm), ns)
    j = [i for i, (g, _, _) in enumerate(N.NOTES) if g == 'Q'][0]
    N.NOTES.insert(j, ('E', NEW_GROUPS['E'], list(E_NOTES))); N.NOTES.insert(j + 1, ('U', NEW_GROUPS['U'], list(U_NOTES)))
    N.URL.update({n[0]: n[3] for n in E_NOTES + U_NOTES if n[3]})
patch_notes16()

class Drawing7(Drawing6):
    NEW = Drawing5.NEW + NEW7
    BOX = (-1250, -1120, 1215, 925)
    LENS_MIN = 290
    Q_BEND = -200                                # Q–1의 휨: 붉은 글 06이 선과 가장 덜 겹치는 값 (선의 값은 -160과 거의 같다)
    U_FROM = 'R'                                 # U–1의 출발: 'R'(사업이 필지를 합친다) 또는 'LOWRISE'
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.pos['APT'] = (0.0, 26.0)
        self.lab['APT'] = dict(shape=0, hw=tw(SUB[1], B) / 2 + 12, hh=54.0, rad=0.1)
    def build(self):
        r = super().build(); out = []
        for s in self.svg:
            if s.startswith('<circle') and 'r="0.1"' in s: continue
            if s.startswith('<text class="a"') and '>APARTMENT</text>' in s: continue
            out.append(s)
        out.append(f'<text x="0" y="{TS * 0.34:.1f}" text-anchor="middle" style="font-family:\'Space Mono\',monospace;font-size:{TS:.1f}px;fill:{INK}">APARTMENT</text>')
        for i, l in enumerate(SUB): out.append(f'<text class="b" x="0" y="{TS * 0.34 + 33 + i * B * 1.35:.1f}" text-anchor="middle">{l}</text>')
        self.svg = out; return r
    def piece(self, kind, geo, n1, n2, style, arrowhead, num, put_number):
        n0 = len(self.svg)
        super().piece(kind, geo, n1, n2, style, arrowhead, num, put_number)
        if num in CHANGED:                       # 지난 판에 판정이 바뀐 선: 다시 검정
            for i in range(n0, len(self.svg)): self.svg[i] = self.svg[i].replace(f'stroke="{BLUE}"', f'stroke="{INK}"')

    # ── 선의 값: 남의 글자 · 번호를 지나는가(크게), 다른 선을 몇 번 건너는가, 얼마나 붙어 가는가
    def cost(self, f, skip, n=90, extra=None):
        S = np.array([f(t) for t in np.linspace(0, 1, n)])
        R = self.label_rects(skip); SM = np.array(self.smalls)
        inl = ((R[None, :, 0] - 14 < S[:, None, 0]) & (R[None, :, 2] + 14 > S[:, None, 0]) & (R[None, :, 1] - 12 < S[:, None, 1]) & (R[None, :, 3] + 12 > S[:, None, 1])).any(1)
        ins = ((SM[None, :, 0] - 4 < S[:, None, 0]) & (SM[None, :, 2] + 4 > S[:, None, 0]) & (SM[None, :, 1] - 4 < S[:, None, 1]) & (SM[None, :, 3] + 4 > S[:, None, 1])).any(1)
        if getattr(self, '_tn', -1) != len(self.pts): self._tr = cKDTree(np.array(self.pts)); self._tn = len(self.pts)
        d, _ = self._tr.query(S, k=1, p=np.inf, distance_upper_bound=6); near = np.isfinite(d)
        if extra is not None and len(extra):
            de, _ = cKDTree(extra).query(S, k=1, p=np.inf, distance_upper_bound=9); near |= np.isfinite(de)
        own = np.zeros(n, bool)                  # 제 양 끝 글자 안은 세지 않는다
        for k in skip:
            q = self.pos[k]; l = self.lab[k]
            if l['shape'] == 1: own |= np.hypot(S[:, 0] - q[0], S[:, 1] - q[1]) < l['rad'] + 26
            else: own |= (np.abs(S[:, 0] - q[0]) < l['hw'] + 8) & (np.abs(S[:, 1] - q[1]) < l['hh'] + 8)
        near &= ~own
        rim = 0                                  # 둥근 항의 테두리에서 다른 선의 끝과 겹치는가
        for k in skip:
            q = self.pos[k]; l = self.lab[k]
            if l['shape'] != 1: continue
            dd = np.hypot(S[:, 0] - q[0], S[:, 1] - q[1]); idx = np.where(dd > l['rad'] + 3)[0]
            if len(idx):
                j = idx[np.argmin(dd[idx])]
                rim += int(np.isfinite(self._tr.query(S[j], k=1, p=np.inf, distance_upper_bound=11)[0]))
        runs = int((near[1:] & ~near[:-1]).sum() + near[0])
        return 40 * int((inl & ~own).sum()) + 40 * int(ins.sum()) + 0.3 * int(near.sum()) + 5 * runs + 25 * rim
    def best_bend(self, a, b, skip, fr=(0.14, 0.22, 0.32, 0.44), extra=None):
        D = math.dist(a, b); best = None
        for sg in (1, -1):
            for k in fr:
                s = sg * k * D; c = self.cost(quad(a, b, s), skip, extra=extra) + abs(s) * 0.015
                if best is None or c < best[0]: best = (c, s)
        return best
    def spots(self, k, region, step=15):
        """region 안에서 글자 k가 설 수 있는 자리 (글자 · 번호 · 선을 피한다)"""
        ls = NAMES[k][0]; w = max(tw(l, A) for l in ls); h = len(ls) * A * 1.2; hw, hh = w / 2 + 11, h / 2 + 6
        R = self.label_rects(); SM = np.array(self.smalls); PA = np.array(self.pts); out = []
        x0, y0, x1, y1 = region
        for x in np.arange(x0, x1 + 1, step):
            for y in np.arange(y0, y1 + 1, step):
                r = (x - hw, y - hh, x + hw, y + hh)
                if r[0] < self.BOX[0] or r[2] > self.BOX[2] or r[1] < self.BOX[1] or r[3] > self.BOX[3]: continue
                if math.hypot(x, y) < M.RR + 90: continue
                if ((np.minimum(R[:, 2], r[2] + 14) > np.maximum(R[:, 0], r[0] - 14)) & (np.minimum(R[:, 3], r[3] + 10) > np.maximum(R[:, 1], r[1] - 10))).any(): continue
                if ((np.minimum(SM[:, 2], r[2] + 6) > np.maximum(SM[:, 0], r[0] - 6)) & (np.minimum(SM[:, 3], r[3] + 6) > np.maximum(SM[:, 1], r[1] - 6))).any(): continue
                if int(((PA[:, 0] > r[0] - 8) & (PA[:, 0] < r[2] + 8) & (PA[:, 1] > r[1] - 8) & (PA[:, 1] < r[3] + 8)).sum()) > 0: continue
                out.append(((float(x), float(y)), (hw, hh)))
        return out
    def tmp(self, k, q):
        self.add_node(k, q); self.ids.remove(k)
    def sample(self, f, n=70): return np.array([f(t) for t in np.linspace(0, 1, n)])

    # ── 이주: 나가는 선과 돌아오는 선(두 곡선이 렌즈를 이룬다)
    def place_lens(self, src, k):
        s0 = self.pos[src]; out = math.atan2(s0[1], s0[0]); best = None
        for q, _ in self.spots(k, (s0[0] + 280, s0[1] - 22, self.BOX[2], s0[1] + 6), 4):       # 현금청산이 있던 자리: 사업의 바로 바깥쪽
            D = math.dist(s0, q)
            if D < self.LENS_MIN or D > 620: continue
            th = math.atan2(q[1] - s0[1], q[0] - s0[0]); base = D * 0.12 + 40 * (1 - math.cos(th - out))
            if best is not None and base >= best[0]: continue
            self.tmp(k, q); cs = []
            for s in [v * D for v in (-0.2, -0.16, -0.12, -0.08, 0.08, 0.12, 0.16, 0.2)]: cs.append((self.cost(quad(s0, q, s), (src, k)), s))
            pair = None
            for c1, s1 in cs:
                for c2, s2 in cs:
                    if s1 > 0 or s2 < 0 or s2 - s1 < 0.22 * D or s2 - s1 > 0.3 * D: continue
                    c = c1 + c2 + (abs(s1) + abs(s2)) * 0.02
                    if pair is None or c < pair[0]: pair = (c, s1, s2)
            c = base + 3 * pair[0]
            if best is None or c < best[0]: best = (c, q, pair[1], pair[2])
        self.add_node(k, best[1]); print(f'  이주 {k} 자리 {[round(v) for v in best[1]]} 휨 {best[2]:.0f} / {best[3]:.0f} 비용 {best[0]:.0f}')
        return best
    def stub(self, a, num):
        p = self.pos[a]; out = math.atan2(p[1], p[0]); best = None
        for deg in range(30, 81, 10):               # 그림의 바깥(오른쪽 아래 빈 곳)을 향한다
            th = math.radians(deg); q = (p[0] + 260 * math.cos(th), p[1] + 260 * math.sin(th))
            for s in (70, -70):
                f = quad(p, q, s); lim = (self.lab[a]['hw'] + 95) / 260
                c = self.cost(lambda t: f(t * lim), (a,), 40) + 12 * (1 - math.cos(th - out))
                e = f(lim)
                if e[0] > self.BOX[2] or e[1] > self.BOX[3] or e[0] < self.BOX[0] or e[1] < self.BOX[1]: c += 500
                if best is None or c < best[0]: best = (c, f, deg)
        print(f'  끊긴 선 {num} 방향 {best[2]} 비용 {best[0]:.1f}'); self.blue_curve(best[1], a, a, 3, num)

    # ── 도시 형태: 합필 → 용적률 → 사업. 두 글자의 자리와 세 선을 함께 찾는다
    def place_urban(self):
        src = self.U_FROM; s0 = self.pos[src]; R0 = self.pos['R']
        reg = (R0[0] - 420, R0[1] + 130, R0[0] + 60, R0[1] + 470)
        SA = self.spots('ASSEMBLY', reg, 15); SF = self.spots('FAR', reg, 15)
        print(f'  합필 자리 후보 {len(SA)} · 용적률 자리 후보 {len(SF)}')
        FR = (0.14, 0.22, 0.32, 0.44)
        def options(a, b, skip):
            D = math.dist(a, b); out = []
            for sg in (1, -1):
                for k in FR:
                    sb = sg * k * D; f = quad(a, b, sb); out.append((self.cost(f, skip) + abs(sb) * 0.015, sb, self.sample(f, 80)))
            return out
        def inrect(S, q, e, pad=9): return int(((np.abs(S[:, 0] - q[0]) < e[0] + pad) & (np.abs(S[:, 1] - q[1]) < e[1] + pad)).sum())
        O1 = {}; O3 = {}
        for q, _ in SA: self.tmp('ASSEMBLY', q); O1[q] = options(s0, q, (src, 'ASSEMBLY'))
        for q, _ in SF: self.tmp('FAR', q); O3[q] = options(q, R0, ('FAR', 'R'))
        pairs = []
        for qa, ea in SA:
            for qf, ef in SF:
                D = math.dist(qa, qf); T = np.linspace(0, 1, 60)[:, None]; G = np.array(qa) + T * (np.array(qf) - np.array(qa))
                vis = D * (1 - (inrect(G, qa, ea, 0) + inrect(G, qf, ef, 0)) / 60)
                if vis < 85 or vis > 260: continue
                b1 = min(((c + 40 * inrect(S, qf, ef), sb) for c, sb, S in O1[qa]), key=lambda v: v[0])
                b3 = min(((c + 40 * inrect(S, qa, ea), sb) for c, sb, S in O3[qf]), key=lambda v: v[0])
                pairs.append((b1[0] + b3[0] + D * 0.04, qa, qf, b1[1], b3[1]))
        pairs.sort(key=lambda p: p[0]); best = None; print(f'  짝 {len(pairs)}')
        for c0, qa, qf, sb1, sb3 in pairs[:400]:
            if best is not None and c0 >= best[0]: break
            self.tmp('ASSEMBLY', qa); self.tmp('FAR', qf)
            f1 = quad(s0, qa, sb1); f3 = quad(qf, R0, sb3); S1 = self.sample(f1, 120); S3 = self.sample(f3, 120)
            d13 = cKDTree(S1).query(S3, k=1, distance_upper_bound=9)[0]
            away = np.hypot(S3[:, 0] - R0[0], S3[:, 1] - R0[1]) > self.lab['R']['rad'] + 45
            x13 = 30 * int((np.isfinite(d13) & away).any())
            c2 = self.best_bend(qa, qf, ('ASSEMBLY', 'FAR'), fr=(0.1, 0.18, 0.28), extra=np.vstack([S1, S3]))
            c = c0 + c2[0] + x13
            if best is None or c < best[0]: best = (c, qa, qf, sb1, c2[1], sb3)
        self.add_node('ASSEMBLY', best[1]); self.add_node('FAR', best[2])
        print(f'  도시 형태({src}) 합필 {[round(v) for v in best[1]]} 용적률 {[round(v) for v in best[2]]} 휨 {best[3]:.0f} {best[4]:.0f} {best[5]:.0f} 비용 {best[0]:.1f}')
        self.blue_curve(quad(s0, best[1], best[3]), src, 'ASSEMBLY', 1, 'U–1')
        self.blue_curve(quad(best[1], best[2], best[4]), 'ASSEMBLY', 'FAR', 2, 'U–2')
        self.blue_curve(quad(best[2], R0, best[5]), 'FAR', 'R', 1, 'U–3')

    def numbers_of(self, lst, color):
        keep = self.numbers; self.numbers = lst; n0 = len(self.svg)
        self.pts = np.array(self.pts); self.place_numbers(); self.pts = list(map(tuple, self.pts)); self.numbers = keep
        for i in range(n0, len(self.svg)): self.svg[i] = self.svg[i].replace('class="b"', f'class="b" style="fill:{color}"')
    def labels_of(self, keys, color):
        for k in keys:
            if k not in self.ids: continue
            p = self.pos[k]; ls = NAMES[k][0]; h = len(ls) * A * 1.2
            for i, l in enumerate(ls):
                self.svg.append(f'<text class="a" style="fill:{color}" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (i + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')

    def red_notes(self):
        ST = M.STYLE
        self.pts = list(map(tuple, self.pts)) if not isinstance(self.pts, list) else self.pts
        old_nums = []; new_nums = []; keep = set()
        # ── 지난 판까지 더한 것: 같은 순서로 놓는다. 현금청산(X–2)의 차례에 이주를 놓는다
        n_old = len(self.svg); self.blue_numbers = old_nums
        for num in ['07–5', 'L–1', 'L–2', 'L–3', 'F–3', 'F–1', 'F–2', '07–6', 'X–1', 'X–2', 'X–3', 'X–4']:
            if num == 'X–2':
                r = self.place_lens('R', 'RELOC'); a, q = self.pos['R'], self.pos['RELOC']
                n0 = len(self.svg); self.blue_numbers = new_nums
                self.blue_curve(quad(a, q, r[2]), 'R', 'RELOC', 1, 'E–1')
                g = quad(a, q, r[3]); self.blue_curve(lambda t: g(1 - t), 'RELOC', 'R', 1, 'E–2')
                self.blue_numbers = old_nums; keep |= set(range(n0, len(self.svg))); continue
            num_, a, b, vd = [e for e in BLUE_EDGES if e[0] == num][0]
            if num == '07–6':
                r = self.place_blue('NEWLY', 'TAXRELIEF'); s, q = self.pos['TAXRELIEF'], self.pos['NEWLY']
                f = quad(s, q, -r[2] if r else 60)
            else:
                r = self.place_blue(a, b); f = quad(self.pos[a], self.pos[b], r[2] if r else 60)
            self.blue_curve(f, a, b, ST[vd], num)
        pS, pA = self.pos['S'], self.pos['A']; cands = []
        for s in range(-320, 321, 20):
            if abs(s) < 60: continue
            f = quad(pS, pA, s); cands.append((self.path_cost(f, ('S', 'A'), 200) + abs(s) * 0.02, s, f))
        cands.sort(key=lambda c: c[0])
        if self.Q_BEND is not None: cands = [c for c in cands if c[1] == self.Q_BEND] or cands
        print('  Q–1 휨', cands[0][1], '비용', round(cands[0][0], 1), '| 다른 후보', [(c[1], round(c[0], 1)) for c in cands[1:7]])
        self.blue_curve(cands[0][2], 'S', 'A', 1, 'Q–1')
        self.labels_of(Drawing5.NEW, BLUE); self.numbers_of(old_nums, BLUE)
        for i in range(n_old, len(self.svg)):
            if i not in keep: self.svg[i] = self.svg[i].replace(BLUE, INK)
        # ── 이번에 더한 것: 파랑
        self.blue_numbers = new_nums
        self.place_urban(); self.stub('RELOC', 'E–3')
        self.labels_of(NEW7, BLUE); self.numbers_of(new_nums, BLUE)
        life.Drawing3.red_notes(self)
