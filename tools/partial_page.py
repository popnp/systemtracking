#!/usr/bin/env python3
"""부분 시안 — 포트폴리오 한 장 시험. 그림에는 번호만, 근거는 오른쪽 주석으로."""
import json, math, html
import numpy as np
from partial import *

NAME = 'A01_partial_purchase_v4_notes'
PW, PH, MG = 3060, 2164, 90            # 420 × 297 mm 비례 (A3 · A4 가로)
par = json.load(open(OUT + '/partial_par.json'))
c, notes_, G, allb = cost(par, True)
print('배치 비용', round(c, 1), notes_)
BOX = {(b[4], b[5]): b for b in allb}
DASH = '4.3 3'

# ── 주석 (번호순). 글: 선마다 근거 하나를 한두 줄로 줄인 것. 출처 줄: 기관 · 보도 매체 연도 · 외 n건
NOTES = [
 ('01', '교육', [
  ('01–1', '서울 일반고 정원의 40%를 거주지 학교군에서 추첨. 주소 기준이고 주택 유형과 무관.', '2026학년도 배정 · 내일교육 2025 · 외 3건', 'https://www.localnaeil.com/News/View/653692/1'),
  ('01–2', '강남 3구는 고교 졸업생의 4%, 서울대 입학생의 12%. 2018년 기준.', '한국은행 2024 · 뉴시스 · 외 3건', 'https://mobile.newsis.com/view/NISX20240826_0002863161'),
  ('01–3', '상위 16개 대학 졸업자의 임금이 최하위 그룹보다 40~44세에 50.5% 높음.', '경제학연구 2023 · 아시아경제 · 외 1건', 'https://view.asiae.co.kr/en/article/2023071120121638698'),
  ('01–4', '초등학생 순유입 전국 1위 강남구 +2,575명(2024). 주택 유형, 매매 · 전세 구분 없음.', '종로학원 · 내일교육 2025 · 외 3건', 'https://www.localnaeil.com/News/View/653129/1')]),
 ('02', '세대 · 자산 이전', [
  ('02–1', '서울 아파트 매매가격지수 48.31(2003.10) → 95.90(2022.5). 하락 구간 2회.', '한국부동산원 · 한국경제 2026', 'https://www.hankyung.com/article/202607067660i'),
  ('02–2', '서울 아파트 거래 중 증여 29.9%(2022.12, 역대 최고). 2023 상반기는 9.2%.', '한국부동산원 · 이투데이 2023 · 외 3건', 'https://www.etoday.co.kr/news/view/2274709'),
  ('02–3', '서울 주택 매수에 증여 · 상속 자금을 쓴 사람 중 30대가 50.0%(2026 1분기).', '국토교통부 자금조달계획서 · 더팩트 2026 · 외 2건', 'https://news.tf.co.kr/read/economy/2317590.htm'),
  ('02–4', '부모의 순자산은 중산층 이상 청년가구의 자산만 늘림(노동패널 1999~2023). 손자녀 세대까지 추적한 자료는 없음.', '한국금융연구원 2026 · SBS Biz · 외 1건', 'https://biz.sbs.co.kr/amp/article/20000294435')]),
 ('05', '금융', [
  ('05–1', '예금은행 가계대출 1,022.9조 중 주택 관련 대출 76.08%. 아파트 담보는 분리되지 않음.', '한국은행 2026 2분기 · 아이뉴스24 · 외 1건', 'https://inews24.com/view/2014977'),
  ('05–2', '국내은행 이자이익 60.4조(2025). 주택담보대출만의 이자수익은 찾지 못함.', '금융감독원 · 헤럴드경제 2026', 'https://www.heraldk.com/article/2026031814222735256'),
  ('05–3', '위험가중치: 주택담보대출 15 → 20%, 기업대출 평균 43%.', '금융위원회 2025 · 다음뉴스 · 외 2건', 'https://v.daum.net/v/20250919102347696'),
  ('05–4', '6 · 27 대출규제가 2025 하반기 서울 아파트 가격 상승률을 1.6~2.1%p 낮춤(모형 추정).', '한국은행 이슈노트 2025 · 뉴시스 · 외 1건', 'https://www.newsis.com/view/NISX20250919_0003336230')]),
 ('09', '문화 · 선망', [
  ('09–2', '주택 매매 중 아파트 76.6%(2024, 집계 이래 최고). 2022년은 58.7%.', '한국부동산원 · SBS Biz 2025 · 외 1건', 'https://biz.sbs.co.kr/amp/article/20000218182'),
  ('09–3', '혼합단지 공용시설에서 차별을 겪음: 장기전세 45.9%, 국민임대 35.6%.', '서울시 공공임대 입주자 패널 · 이코노미스트 2022 · 외 3건', 'https://economist.co.kr/article/view/ecn202212300018'),
  ('09–4', '분양 단지 이름의 평균 글자 수 4.2자(1990년대) → 9.86자(2023).', '부동산인포 · 서울신문 2024 · 외 3건', 'https://seoul.co.kr/news/plan/therefore/2024/08/21/20240821500190'),
  ('09–5', '미디어 노출이 선망을 만든다는 연구는 찾지 못함. 청년층 첫 집 아파트 선호 79.7%는 결과이고 원인은 나뉘지 않음.', '자료 없음', None)]),
 ('10', '건축설계', [
  ('10–2', '서울 · 경기 74단지 919동 중 판상형 56.8%, 그 가운데 일자형 68.1%. 법은 남향이 아니라 정북 이격과 인동간격을 요구.', '최두성 · 조균형 2010 · 건축법 61조 · 외 3건', 'https://koreascience.kr/article/JAKO201030159717174.pdf'),
  ('10–3', '2007.8 서울시 ‘성냥갑 아파트 퇴출’. 서울 아파트 대부분이 판상형이라는 진단.', '아시아경제 2023 · 외 3건', 'https://view.asiae.co.kr/article/2023041700273406524'),
  ('10–4', '주동 외관 최소 2개 유형 의무. 300세대 또는 5개 동 이상에 적용.', '서울시 공동주택 심의기준 2008 · 머니투데이 · 외 3건', 'https://www.mt.co.kr/estate/2008/06/14/2008061109314101187'),
  ('10–5', '기준을 채우면 디자인 비용을 공사비의 5% 한도에서 분양가에 더할 수 있음.', '서울시 2008 · 머니투데이 · 외 2건', 'https://www.mt.co.kr/estate/2008/06/14/2008061109314101187'),
  ('10–6', '청약 경쟁률 4Bay 판상형 144.63 : 타워형 31.74. 단지 한 곳(의정부 2018.11).', '디지털타임스 2018 · 외 3건', 'https://www.dt.co.kr/article/11207856'),
  ('*', '판정하지 않고 두 기록을 나란히 둠. 청약 경쟁률은 판상형 144.63 : 31.74(2018), 17.28 : 5.65(2026). 설문은 ‘조망이 좋으면 남향이 아니어도 된다’ 42.6%, ‘꼭 남향’ 35.8%(2005, 704명).', '디지털타임스 2018 · 청약홈 2026 · 부동산114 2005', 'https://www.newswire.co.kr/newsRead.php?no=64675')]),
]
URL = {n[0]: n[3] for _, _, ns in NOTES for n in ns}

svg = []; smalls = []
def esc(t): return html.escape(str(t))
def tangent(a, dr):
    t = math.radians(a); return (math.cos(t) * dr, math.sin(t) * dr)
def arrow(tip, d, s=17, ang=29):
    pts = []
    for sg in (1, -1):
        t = math.radians(ang * sg); bx = -(d[0] * math.cos(t) - d[1] * math.sin(t)); by = -(d[0] * math.sin(t) + d[1] * math.cos(t))
        pts.append((tip[0] + bx * s, tip[1] + by * s))
    return (f'<path d="M{pts[0][0]:.1f} {pts[0][1]:.1f}L{tip[0]:.1f} {tip[1]:.1f}L{pts[1][0]:.1f} {pts[1][1]:.1f}" fill="none" stroke="{INK}" '
            f'stroke-width="{LW}" stroke-linecap="round" stroke-linejoin="round"/>')
def inbox(p, b, pad=0): return b[0] - pad < p[0] < b[2] + pad and b[1] - pad < p[1] < b[3] + pad
def link(u, body): return f'<a href="{esc(u)}" target="_blank">{body}</a>' if u else body
ALLPTS = []

def run(Cc, r, a_from, a_to, dr, src, dst, lid):
    sw = ((a_to - a_from) * dr) % 360 or 360
    ts = np.arange(0, sw + 1e-6, 0.15); ok = []
    for t in ts:
        p = P(a_from + dr * t, r, Cc); good = True
        for nm in (src, dst):
            if nm in HUB:
                if math.dist(p, HUB[nm]) < HR + 5: good = False
            elif inbox(p, BOX[(lid, nm)], 3): good = False
        ok.append(good)
    idx = np.where(np.array(ok))[0]
    return a_from + dr * ts[idx[0]], a_from + dr * ts[idx[-1]]
def arc_d(Cc, r, a1, a2, dr):
    p1, p2 = P(a1, r, Cc), P(a2, r, Cc); sw = ((a2 - a1) * dr) % 360
    return f'M{p1[0]:.1f} {p1[1]:.1f}A{r:.1f} {r:.1f} 0 {1 if sw > 180 else 0} {1 if dr > 0 else 0} {p2[0]:.1f} {p2[1]:.1f}', sw

LINKS = []
for lid in ORDER:
    g = G[lid]; seq = LOOPS[lid]['seq']; n = len(seq)
    for i in range(n):
        nm, num, vd, fig = seq[i]; nxt = seq[(i + 1) % n][0]
        a1, a2 = run(g['C'], g['r'], g['a'][i], g['a'][(i + 1) % n], g['dir'], nm, nxt, lid)
        if vd == '자료 없음':
            a2 = a1 + g['dir'] * 13; d, sw = arc_d(g['C'], g['r'], a1, a2, g['dir'])
            svg.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
        else:
            d, sw = arc_d(g['C'], g['r'], a1, a2, g['dir'])
            dash = '' if vd == '지지' else f' stroke-dasharray="{DASH}"'
            svg.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{LW}"{dash}/>')
            svg.append(arrow(P(a2, g['r'], g['C']), tangent(a2, g['dir'])))
        sw = ((a2 - a1) * g['dir']) % 360
        for t in np.arange(0, sw, 0.5): ALLPTS.append(P(a1 + g['dir'] * t, g['r'], g['C']))
        LINKS.append((lid, num, vd, a1, sw))
for lid in ORDER:
    for i, (nm, tgt, num, vd) in enumerate(LOOPS[lid].get('tails', [])):
        q, p = tail_pos(G, lid, tgt, i, par); bq, bp = BOX[(lid, nm)], BOX[(lid, tgt)]
        pts = [(q[0] + (p[0] - q[0]) * t, q[1] + (p[1] - q[1]) * t) for t in np.linspace(0, 1, 400)]
        pts = [x for x in pts if not inbox(x, bq, 4) and not inbox(x, bp, 4)]
        a, b = pts[0], pts[-1]; d = ((b[0] - a[0]), (b[1] - a[1])); L = math.hypot(*d); d = (d[0] / L, d[1] / L)
        svg.append(f'<path d="M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="{DASH}"/>')
        svg.append(arrow(b, d)); ALLPTS += pts
        if num: LINKS.append((lid, num, vd, None, (a, b)))
gdeg = math.degrees(2 * math.asin((HR + 5) / (2 * RR)))
for a1, a2 in ((315 + gdeg, 405 - gdeg), (45 + gdeg, 315 - gdeg)):
    p1, p2 = P(a1, RR, APT), P(a2, RR, APT); sw = (a2 - a1) % 360
    svg.append(f'<path d="M{p1[0]:.1f} {p1[1]:.1f}A{RR} {RR} 0 {1 if sw > 180 else 0} 1 {p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
    for t in np.arange(0, sw, 0.5): ALLPTS.append(P(a1 + t, RR, APT))
ALLPTS = np.array(ALLPTS)
for nm, pc, r in [('소유', HUB['소유'], HR), ('구매', HUB['구매'], HR), ('아파트', APT, RAPT)]:
    svg.append(f'<circle cx="{pc[0]:.1f}" cy="{pc[1]:.1f}" r="{r}" fill="#fff" stroke="{INK}" stroke-width="{LW}"/>')
    svg.append(f'<text class="a" x="{pc[0]:.1f}" y="{pc[1] + A * 0.36:.1f}" text-anchor="middle">{nm}</text>')
for b in allb:
    p, ls = b[6], b[7]; h = len(ls) * A * 1.2
    for k, l in enumerate(ls):
        svg.append(f'<text class="a" x="{p[0]:.1f}" y="{p[1] - h / 2 + A * 1.2 * (k + 0.8):.1f}" text-anchor="middle">{esc(l)}</text>')
# 남향 선호의 별표
bs = BOX[('10', '남향 선호')]
svg.append(link(URL['*'], f'<text class="b" x="{bs[2] - 12:.1f}" y="{bs[1] + 17:.1f}">*</text>'))

FIX = [(HUB['소유'], HR + 8), (HUB['구매'], HR + 8), (APT, RAPT + 8)]
def free(r):
    if r[0] < 170 or r[1] < 420 or r[2] > W - 20 or r[3] > H - 20: return 1e6
    s = 0
    for b in allb:
        if min(r[2], b[2]) > max(r[0], b[0]) and min(r[3], b[3]) > max(r[1], b[1]): s += 50
    for b in smalls:
        if min(r[2], b[2]) > max(r[0], b[0]) - 6 and min(r[3], b[3]) > max(r[1], b[1]) - 4: s += 50
    for pc, rr in FIX:
        dx = max(r[0] - pc[0], 0, pc[0] - r[2]); dy = max(r[1] - pc[1], 0, pc[1] - r[3])
        if math.hypot(dx, dy) < rr: s += 50
    m = (ALLPTS[:, 0] > r[0] - 5) & (ALLPTS[:, 0] < r[2] + 5) & (ALLPTS[:, 1] > r[1] - 4) & (ALLPTS[:, 1] < r[3] + 4)
    return s + int(m.sum())
for lid, num, vd, a1, sw in LINKS:
    txt = num; w = twB(txt); h = B * 1.25; best = None; g = G[lid]; cands = []
    if a1 is None:
        a, b = sw; d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); nx, ny = -d[1] / L, d[0] / L
        for t in (0.5, 0.4, 0.6):
            for sg in (1, -1):
                m = (a[0] + d[0] * t, a[1] + d[1] * t); off = 14 + abs(nx) * w / 2 + abs(ny) * h / 2
                cands.append((m[0] + sg * nx * off, m[1] + sg * ny * off))
    else:
        span = sw if vd != '자료 없음' else 13
        for t in (0.5, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74):
            for sg in (1, -1):
                aa = a1 + g['dir'] * span * t; m = P(aa, g['r'], g['C']); n = ((m[0] - g['C'][0]) / g['r'], (m[1] - g['C'][1]) / g['r'])
                off = 13 + abs(n[0]) * w / 2 + abs(n[1]) * h / 2
                cands.append((m[0] + sg * n[0] * off, m[1] + sg * n[1] * off))
    for k, cpt in enumerate(cands):
        r = (cpt[0] - w / 2, cpt[1] - h / 2, cpt[0] + w / 2, cpt[1] + h / 2); f = free(r) + k * 0.01
        if best is None or f < best[0]: best = (f, cpt, r)
    if best[0] >= 1: print('  번호 겹침', num, round(best[0], 1))
    smalls.append(best[2])
    svg.append(link(URL.get(num), f'<text class="b" x="{best[1][0]:.1f}" y="{best[1][1] + B * 0.36:.1f}" text-anchor="middle">{esc(txt)}</text>'))

# 범례 (그림 안, 작은 글자)
lx, ly = W - 520, H - 190
leg = [('line', '실선 — 지지'), ('dash', '파선 — 부분'), ('stop', '끊긴 선 — 자료 없음'), ('circ', '원 — 여러 고리가 지나는 항'), ('num', '번호 — 오른쪽 주석의 번호')]
for i, (k, t) in enumerate(leg):
    y = ly + i * 34
    if k == 'line': svg.append(f'<path d="M{lx} {y}H{lx + 92}" stroke="{INK}" stroke-width="{LW}"/>' + arrow((lx + 92, y), (1, 0)))
    if k == 'dash': svg.append(f'<path d="M{lx} {y}H{lx + 92}" stroke="{INK}" stroke-width="{LW}" stroke-dasharray="{DASH}"/>' + arrow((lx + 92, y), (1, 0)))
    if k == 'stop': svg.append(f'<path d="M{lx} {y}H{lx + 46}" stroke="{INK}" stroke-width="{LW}"/>')
    if k == 'circ': svg.append(f'<circle cx="{lx + 46}" cy="{y}" r="13" fill="none" stroke="{INK}" stroke-width="{LW}"/>')
    if k == 'num': svg.append(f'<text class="b" x="{lx + 46}" y="{y + 5}" text-anchor="middle">05–1</text>')
    svg.append(f'<text class="b" x="{lx + 120}" y="{y + 5}">{esc(t)}</text>')

# ── 한 장: 왼쪽 그림, 오른쪽 주석
VX, VY, VW, VH = 150, 400, W - 150, H - 400
NX0 = PW - MG - 600; NXT = NX0 + 62; NWMAX = PW - MG - NXT
DX = MG - VX + (NX0 - 70 - MG - VW) / 2; DY = (PH - VH) / 2 - VY
page = [f'<g transform="translate({DX:.1f} {DY:.1f})">' + ''.join(svg) + '</g>']
page.append(f'<text class="b" x="{MG}" y="{MG + B}">A-01 부분 시안 — 그림에는 번호만 두고 근거는 주석으로</text>')
def wrap(t, wmax):
    out = []; cur = ''
    for wd in t.split(' '):
        nxt = (cur + ' ' + wd).strip()
        if twB(nxt) <= wmax or not cur: cur = nxt
        else: out.append(cur); cur = wd
    if cur: out.append(cur)
    return out
LH = B * 1.42; y = MG + B
page.append(f'<path d="M{NX0} {y - B - 14:.1f}H{NX0 + 150}" stroke="{INK}" stroke-width="{LW}"/>')
nlines = 0
for lid, name, ns in NOTES:
    page.append(f'<text class="b" x="{NX0}" y="{y:.1f}">{lid} {esc(name)}</text>'); y += LH + 6
    for num, txt, src, u in ns:
        body = [f'<text class="b" x="{NX0}" y="{y:.1f}">{esc(num)}</text>']
        for l in wrap(txt, NWMAX) + wrap(src, NWMAX):
            body.append(f'<text class="b" x="{NXT}" y="{y:.1f}">{esc(l)}</text>'); y += LH; nlines += 1
        page.append(link(u, ''.join(body))); y += 9
    y += 20
print('주석 줄 수', nlines, '· 끝 y', round(y), '/', PH - MG)

css = (f".a{{font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:500;font-size:{A}px;fill:{INK}}}"
       f".b{{font-family:'Noto Sans CJK KR','Noto Sans KR',sans-serif;font-weight:400;font-size:{B}px;fill:{INK}}}a{{text-decoration:none}}")
out = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PW} {PH}" width="420mm" height="297mm"><style>{css}</style>'
       f'<rect width="{PW}" height="{PH}" fill="#fff"/>' + ''.join(page) + '</svg>')
open(f'{OUT}/{NAME}.svg', 'w', encoding='utf8').write(out)
print('ok', len(out) // 1024, 'KB', 'B =', round(B * 420 / PW, 2), 'mm · A =', round(A * 420 / PW, 2), 'mm (A3 기준)')
