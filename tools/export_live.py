# 웹 지도의 지금 상태를 고정된 이름의 PDF로. 사용: python3 export_live.py [layout.json]
import asyncio,sys,json
from playwright.async_api import async_playwright
OUT='/mnt/user-data/outputs/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':1800,'height':1200}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.add_init_script("window.print=()=>{}")
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(4500)
        if len(sys.argv)>1:
            await pg.set_input_files('#fOpen',sys.argv[1]); await pg.wait_for_timeout(1000)
        async def pdf(name):
            await pg.wait_for_timeout(500); await pg.pdf(path=OUT+name,prefer_css_page_size=True,print_background=True)
        # 지도와 What turns는 같은 틀: 겹치면 정확히 맞는다
        JS="""()=>{const h=L.hits.style.display;L.hits.style.display='none';const f=()=>{const b=world.getBBox();return [b.x,b.y,b.x+b.width,b.y+b.height]};
          const a=f();setTurn(true);const b=f();setTurn(false);L.hits.style.display=h;const p=70/0.3905;return [Math.min(a[0],b[0])-p,Math.min(a[1],b[1])-p,Math.max(a[2],b[2])+p,Math.max(a[3],b[3])+p]}"""
        F=await pg.evaluate(JS)
        SHEET="""F=>{let {s}=cleanSVG();const w=F[2]-F[0],h=F[3]-F[1],W=w*PT,H=h*PT;s=s.replace(/viewBox="[^"]*" width="[^"]*" height="[^"]*"/,`viewBox="${F[0]} ${F[1]} ${w} ${h}" width="${W}pt" height="${H}pt" style="width:${W}pt;height:${H-0.6}pt"`);$('pagesize').textContent=`@page{size:${W.toFixed(2)}pt ${H.toFixed(2)}pt;margin:0}`;$('print').innerHTML=s;return [W,H]}"""
        print(await pg.evaluate(SHEET,F)); await pdf('A01_live_map.pdf')
        await pg.evaluate("setTurn(true);$('panel').style.display='none'"); await pg.evaluate(SHEET,F); await pdf('A01_live_what_turns.pdf'); await pg.evaluate("setTurn(false)")
        await pg.evaluate("printLife()"); await pdf('A01_live_life.pdf')
        await pg.evaluate("printRing('deposit')"); await pdf('A01_live_deposit.pdf')   # 꺼낸 고리: A Deposit
        await pg.evaluate("printLegend()"); await pdf('A01_live_legend.pdf')
        await pg.evaluate("printData()"); await pdf('_data_all.pdf')
        # 인디자인에는 한 장씩 넣으므로 쪽마다 파일 하나: A01_live_data_1.pdf, _2.pdf …
        import subprocess,os; subprocess.run(['qpdf','--split-pages=1',OUT+'_data_all.pdf',OUT+'A01_live_data_%d.pdf'],check=True); os.remove(OUT+'_data_all.pdf')
        print(errs); await b.close()
asyncio.run(main())
