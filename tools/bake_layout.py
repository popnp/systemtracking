"""영어판에서 상자 크기 · 자리를 재어 live/grammar.json의 layout에 적는다. live/를 8765 포트로 띄워 두고 돌린다."""
import asyncio, json, os
from playwright.async_api import async_playwright
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'live', 'grammar.json')
JS = """() => { const o = {box: {}, at: {}, gate: {}, key: {}}, r = v => Math.round(v * 10) / 10;
  for (const m of MEAS) if (m.kind !== 'mark') for (const s of [0, 1]) { const g = el('g', {}, L.sketch), b = formBlock(m, g, !!s); g.remove(); o.box[m.id + (s ? 's' : '')] = b.map(r); }
  for (const d of SK.nodes) { _cv.font = `${SKFS}px ${NM}`; o.box[d.id] = [r(Math.max(...d.en.map(l => _cv.measureText(l).width))), d.en.length]; }
  for (const id in SK_EL) if (!id.startsWith('_') && !(SK.at || {})[id]) { const p = skPos(id); if (p) o.at[id] = p.map(r); }
  for (const c of CODES) o.gate[c.id] = [Math.round(c._f * 100) / 100, c._side];
  for (const k in KEYDIR) o.key[k] = KEYDIR[k]; return o; }"""
async def main():
    j = json.load(open(G, encoding='utf-8')); j.pop('layout', None); json.dump(j, open(G, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME', '/usr/bin/google-chrome'), args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1200, 'height': 800}); await pg.goto('http://localhost:8765/index.html?lang=en#map'); await pg.wait_for_timeout(5000)
        j['layout'] = await pg.evaluate(JS); await b.close()
    json.dump(j, open(G, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print({k: len(v) for k, v in j['layout'].items()})
asyncio.run(main())
