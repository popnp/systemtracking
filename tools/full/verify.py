import json, sys, numpy as np
import model as M, notes_en as N
from pages import build, NAME, OUT
tag, k = sys.argv[1], int(sys.argv[2])
d = build(tag, k)
data = json.load(open('/home/claude/systemtracking/data.json', encoding='utf8'))
E = {e['id']: e for e in data['edges'] if e.get('g') == 'loop' and e['id'] != 'L10cause'}
want = {f"{i[1:3]}–{i[4:]}": e['verdict'] for i, e in E.items()}
drawn = {}
for C in M.CIRCLES:
    for s in C['seg']:
        if s: drawn.setdefault(s[0], set()).add(s[1])
for a, b, num, v, bend in M.EXTRAS: drawn.setdefault(num, set()).add(v)
bad = [(n, v, drawn.get(n)) for n, v in want.items() if drawn.get(n) != {v}]
print('고리 연결', len(want), '· 그림에 있고 판정이 같은 것', len(want) - len(bad), '· 어긋난 것', bad)
notes = {num for _, _, ns in N.NOTES for num, _, _, _ in ns}
print('그림의 번호', len(d.placed), '· 주석', len(notes), '· 주석 없는 번호', sorted(set(d.placed) - notes), '· 그림에 없는 주석', sorted(notes - set(d.placed) - {'*'}))
best = json.load(open(f'{M.HERE}/best_{tag}.json'))[k]
L, x, lo, hi, sig, meta = M.build(best['variant']); c, parts = M.parts(L, np.array(best['x']))
print('배치:', {k2: v for k2, v in parts.items() if k2 in ('글자겹침', '선-글자', '간격', '바깥')}, '· 번호 겹침', d.bad_numbers)
import subprocess, pypdf
subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_p1.svg', f'{OUT}/{NAME}_p2.svg', '-o', f'{OUT}/{NAME}.pdf'])
subprocess.check_call(['rsvg-convert', '-f', 'pdf', f'{OUT}/{NAME}_drawing.svg', '-o', f'{OUT}/{NAME}_drawing.pdf'])
for i in (1, 2): subprocess.check_call(['rsvg-convert', '-w', '3000', f'{OUT}/{NAME}_p{i}.svg', '-o', f'{OUT}/{NAME}_p{i}.png'])
r = pypdf.PdfReader(f'{OUT}/{NAME}.pdf')
links = [len(p.get('/Annots') or []) for p in r.pages]; t = [p.extract_text() for p in r.pages]
fonts = subprocess.run(['pdffonts', f'{OUT}/{NAME}.pdf'], capture_output=True, text=True).stdout.splitlines()[2:]
print('PDF 쪽', len(r.pages), '· 링크', links, '· 글꼴', sorted({f.split()[0].split('+')[-1] for f in fonts}), '· 글자층', '76.08%' in t[1], 'ACQUISITION' in t[0], '�' in ''.join(t))
