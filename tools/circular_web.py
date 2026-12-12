"""원형 지도 SVG → 웹 페이지 (확대 · 이동 · 고리 선택 · 숫자를 누르면 출처)"""
import json, re, os
OUT = '/home/claude/circ/web'; os.makedirs(OUT, exist_ok=True)
svg = open('/home/claude/circ/out/apartment-circular.svg', encoding='utf8').read()
P = json.load(open('/home/claude/circ/out/placed.json', encoding='utf8'))
D = json.load(open('/home/claude/site/data.json', encoding='utf8'))
W = P['W']
svg = re.sub(r'viewBox="[^"]*" width="[^"]*" height="[^"]*" id="map"', f'viewBox="0 0 {W} {W}" id="map" preserveAspectRatio="xMidYMid meet" role="img" aria-label="아파트 시스템 지도"', svg, count=1)
order = ['L01', 'L02', 'L03', 'L04', 'L05', 'L06', 'L07', 'L08', 'L09', 'L10']
closes = {l['id']: l['closes'].split('—')[0].strip() for l in D['loops']}
loops = [dict(id=i, ko=P['loops'][i]['ko'], c=P['loops'][i]['C'], r=P['loops'][i]['r'], v=closes[i]) for i in order]
REPO = 'https://github.com/popnp/systemtracking/blob/main/'
html = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>아파트 시스템 지도</title>
<meta name="claude:search" content="한국의 아파트가 스스로를 재생산하는 열 개의 고리를 원으로 그린 근거 지도. 가운데 고리는 소유·구매·공급·재고이고, 각 원의 선은 지지·부분·자료 없음으로 판정되어 실선·파선·열린 끝으로 그려진다. 끌어서 이동하고 확대하며, 숫자를 누르면 그 수치의 출처 원문이 열린다. 흑백의 큰 도면 한 장.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@400;600&display=swap">
<style>
:root{color-scheme:light dark;--bg:#fff;--ink:#141414;--mut:#6f6f6f;--line:#d6d6d6}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#000;--ink:#ececec;--mut:#9a9a9a;--line:#333}}
:root[data-theme=dark]{--bg:#000;--ink:#ececec;--mut:#9a9a9a;--line:#333}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box}
html,body{height:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 'Noto Sans KR',system-ui,sans-serif;display:flex;flex-direction:column;overflow:hidden}
header{display:flex;gap:8px;align-items:center;padding:8px 12px;border-bottom:1px solid var(--line);flex-wrap:wrap}
h1{font-size:15px;font-weight:700;margin:0 6px 0 0;white-space:nowrap}
select,button,header a{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--ink);border-radius:4px;min-height:36px;padding:5px 10px;text-decoration:none;display:inline-flex;align-items:center}
select{max-width:58vw}
button{min-width:36px;justify-content:center;cursor:pointer}
header a{border-color:var(--line);color:var(--mut);font-size:13px}
.sp{flex:1}
:focus-visible{outline:2px solid #2f6fde;outline-offset:2px}
#vp{flex:1;position:relative;overflow:hidden;touch-action:none;cursor:grab;background:var(--bg);min-height:0}
#vp.drag{cursor:grabbing}
#map{width:100%;height:100%;display:block;user-select:none;-webkit-user-select:none}
#map.dim g.lp{opacity:.1}#map.dim g.lp.on{opacity:1}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) #map,:root:not([data-theme=light]) #map image{filter:invert(1) hue-rotate(180deg)}}
:root[data-theme=dark] #map,:root[data-theme=dark] #map image{filter:invert(1) hue-rotate(180deg)}
#mini{position:absolute;right:12px;bottom:12px;width:148px;height:148px;border:1px solid var(--line);background:var(--bg);cursor:pointer;touch-action:none}
#mini circle{fill:none;stroke:var(--ink);stroke-width:60}#mini .r{stroke-width:150}#mini .on{stroke-width:220}
#mini rect{fill:rgba(47,111,222,.14);stroke:#2f6fde;stroke-width:70}
#hint{position:absolute;left:12px;bottom:12px;max-width:calc(100% - 190px);font-size:12px;color:var(--mut);background:var(--bg);padding:5px 9px;border:1px solid var(--line);border-radius:4px}
@media (max-width:600px){h1{width:100%}#mini{width:104px;height:104px}#hint{max-width:calc(100% - 140px)}header a{display:none}}
</style>
</head>
<body>
<header>
  <h1>아파트 시스템 지도</h1>
  <select id="loop" aria-label="고리 보기"><option value="">고리 보기 — 전체</option></select>
  <button id="zo" aria-label="축소">−</button><button id="zi" aria-label="확대">+</button><button id="fit">전체</button>
  <span class="sp"></span>
  <a href="__REPO__A01_apartment_circular_v2.pdf" target="_blank" rel="noopener">PDF</a>
  <a href="__REPO__A01_apartment_circular_v2.svg" target="_blank" rel="noopener">SVG</a>
  <a href="regions.html">이전 판 · 영역 지도</a>
</header>
<div id="vp">
__SVG__
<svg id="mini" viewBox="0 0 __W__ __W__" aria-hidden="true"></svg>
<div id="hint">끌어서 이동 · 휠이나 두 손가락으로 확대 · 숫자를 누르면 출처가 열립니다</div>
</div>
<script>
{
const W=__W__, LOOPS=__LOOPS__, R0=__R0__;
const svg=document.getElementById('map'), vp=document.getElementById('vp'), mini=document.getElementById('mini'), sel=document.getElementById('loop');
let v={x:0,y:0,w:W,h:W}, raf=0;
const box=()=>vp.getBoundingClientRect();
function draw(){ raf=0; svg.setAttribute('viewBox',v.x+' '+v.y+' '+v.w+' '+v.h); mr.setAttribute('x',v.x); mr.setAttribute('y',v.y); mr.setAttribute('width',v.w); mr.setAttribute('height',v.h); }
function apply(){ if(!raf) raf=requestAnimationFrame(draw); }
function frame(cx,cy,half){ const b=box(), a=b.width/b.height; let w=half*2, h=half*2; if(a>1) w=h*a; else h=w/a; v={x:cx-w/2,y:cy-h/2,w,h}; apply(); }
function fit(){ frame(W/2,W/2,W/2); }
function zoom(k,px,py){ const b=box(); if(px==null){px=b.width/2;py=b.height/2;}
  const nw=Math.min(W*2.2,Math.max(260,v.w/k)), f=nw/v.w, sx=v.x+px/b.width*v.w, sy=v.y+py/b.height*v.h;
  v={x:sx-(sx-v.x)*f,y:sy-(sy-v.y)*f,w:nw,h:v.h*f}; apply(); }
// 작은 지도
const NS='http://www.w3.org/2000/svg';
function el(n,a){ const e=document.createElementNS(NS,n); for(const k in a) e.setAttribute(k,a[k]); mini.appendChild(e); return e; }
el('circle',{cx:W/2,cy:W/2,r:R0,class:'r'});
const mc={}; LOOPS.forEach(l=>{ mc[l.id]=el('circle',{cx:l.c[0],cy:l.c[1],r:l.r}); });
const mr=el('rect',{});
function miniGo(e){ const b=mini.getBoundingClientRect(); v.x=(e.clientX-b.left)/b.width*W-v.w/2; v.y=(e.clientY-b.top)/b.height*W-v.h/2; apply(); }
let md=false; mini.addEventListener('pointerdown',e=>{md=true;mini.setPointerCapture(e.pointerId);miniGo(e);e.stopPropagation();});
mini.addEventListener('pointermove',e=>{if(md)miniGo(e);}); mini.addEventListener('pointerup',()=>md=false);
// 이동 · 확대
const pts=new Map(); let moved=0, pd=0;
vp.addEventListener('pointerdown',e=>{ if(e.target.closest('#mini'))return; pts.set(e.pointerId,[e.clientX,e.clientY]); moved=0; vp.classList.add('drag'); });
vp.addEventListener('pointermove',e=>{ if(!pts.has(e.pointerId))return; const p=pts.get(e.pointerId), b=box();
  if(pts.size===1){ const dx=e.clientX-p[0], dy=e.clientY-p[1]; moved+=Math.abs(dx)+Math.abs(dy); if(moved>4){ if(!vp.hasPointerCapture(e.pointerId)) vp.setPointerCapture(e.pointerId); v.x-=dx/b.width*v.w; v.y-=dy/b.height*v.h; apply(); } }
  pts.set(e.pointerId,[e.clientX,e.clientY]);
  if(pts.size===2){ const [a,c]=[...pts.values()], d=Math.hypot(a[0]-c[0],a[1]-c[1]); if(pd) zoom(d/pd,(a[0]+c[0])/2-b.left,(a[1]+c[1])/2-b.top); pd=d; moved=9; } });
const up=e=>{ pts.delete(e.pointerId); pd=0; if(!pts.size) vp.classList.remove('drag'); };
vp.addEventListener('pointerup',up); vp.addEventListener('pointercancel',up);
vp.addEventListener('click',e=>{ if(moved>4){ e.preventDefault(); e.stopPropagation(); } },true);
vp.addEventListener('wheel',e=>{ e.preventDefault(); const b=box(); zoom(Math.exp(-e.deltaY*(e.ctrlKey?0.01:0.0016)),e.clientX-b.left,e.clientY-b.top); },{passive:false});
document.getElementById('zi').onclick=()=>zoom(1.5); document.getElementById('zo').onclick=()=>zoom(1/1.5); document.getElementById('fit').onclick=()=>{show('');fit();};
addEventListener('keydown',e=>{ if(e.target.tagName==='SELECT')return; const s=v.w*0.12;
  if(e.key==='+'||e.key==='=')zoom(1.3); else if(e.key==='-')zoom(1/1.3); else if(e.key==='0')fit();
  else if(e.key==='ArrowLeft'){v.x-=s;apply();} else if(e.key==='ArrowRight'){v.x+=s;apply();} else if(e.key==='ArrowUp'){v.y-=s;apply();} else if(e.key==='ArrowDown'){v.y+=s;apply();} });
// 고리 선택
sel.innerHTML+=LOOPS.map(l=>'<option value="'+l.id+'">'+l.id.slice(1)+' '+l.ko+' — '+l.v+'</option>').join('');
function show(id,move){ sel.value=id; svg.classList.toggle('dim',!!id);
  svg.querySelectorAll('g.lp').forEach(g=>g.classList.toggle('on',!!id&&g.classList.contains(id)));
  for(const k in mc) mc[k].classList.toggle('on',k===id);
  try{ history.replaceState(null,'',id?'#'+id:location.pathname+location.search); }catch(_){}
  if(id&&move!==false){ const l=LOOPS.find(x=>x.id===id), u=[l.c[0]-W/2,l.c[1]-W/2], d=Math.hypot(u[0],u[1]); frame(l.c[0]+u[0]/d*350,l.c[1]+u[1]/d*350,l.r+1250); } }
sel.onchange=()=>{ show(sel.value); if(!sel.value) fit(); };
let rs=0; addEventListener('resize',()=>{ clearTimeout(rs); rs=setTimeout(()=>{ const cx=v.x+v.w/2, cy=v.y+v.h/2, b=box(), a=b.width/b.height, s=Math.max(v.w,v.h)/2; frame(cx,cy,s/(Math.max(a,1/a))); },120); });
fit(); const h=location.hash.slice(1); if(LOOPS.some(l=>l.id===h)) show(h);
}
</script>
</body>
</html>
'''
html = html.replace('__SVG__', svg).replace('__W__', str(W)).replace('__R0__', str(P['R0'])).replace('__LOOPS__', json.dumps(loops, ensure_ascii=False)).replace('__REPO__', REPO)
open(OUT + '/index.html', 'w', encoding='utf8').write(html)
print('page', len(html) // 1024, 'KB')
