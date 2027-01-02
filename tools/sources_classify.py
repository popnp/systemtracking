import json,re,collections
from urllib.parse import urlparse, unquote
R='/home/claude/systemtracking/live/'
L=lambda n:json.load(open(R+n,encoding='utf-8'))
rows=[]  # (where, id, role, label, url)
def add(where,i,role,label,url):
    if url and isinstance(url,str) and url.startswith('http'): rows.append((where,i,role,label or '',url))
S=L('scene_v35.json')
for k,n in S['notes'].items(): add('note',k,'main',n.get('src'),n.get('url'))
for t in S['tags']:
    if t.get('href'): add('tag',t.get('t'),'main','',t['href'])
def walk(x,where,i):
    if isinstance(x,dict):
        if 'href' in x and where=='node': add(where,i,'main',x.get('t'),x['href'])
        for v in x.values(): walk(v,where,i)
    elif isinstance(x,list):
        for v in x: walk(v,where,i)
for k,n in S['nodes'].items(): walk(n,'node',k)
for d in L('data.json')['data']:
    add('data',d['id'],'main',d.get('src'),d.get('url'))
    for m in d.get('more',[]): add('data',d['id'],'more',m[0],m[-1])
    if d.get('law'): 
        lw=d['law'] if isinstance(d['law'],list) else [d['law']]
        for w in lw: add('data',d['id'],'law',w.get('ref'),w.get('url'))
for m in L('measures.json')['measures']:
    add('measure',m['id'],'main',m.get('src'),m.get('url'))
    for q in m.get('more',[]): add('measure',m['id'],'more',q[0],q[-1])
for c in L('codes.json')['codes']: add('code',c['id'],'main',c.get('src'),c.get('url'))
for l in L('sketch.json')['lines']: add('line',l['id'],'main',l.get('src'),l.get('url'))
G=L('grammar.json')
for k,u in G.get('note_urls',{}).items(): add('note',k,'override','',u)
def gw(x,i):
    if isinstance(x,dict):
        if x.get('url'): add('life',i,'main',x.get('src') or x.get('text','')[:40],x['url'])
        for v in x.values(): gw(v,i)
    elif isinstance(x,list):
        for v in x: gw(v,i)
for k,v in G.get('support',{}).items(): gw(v,k)
for r in L('ledger.json')['records']: add('ledger',r['num'],'main',r.get('src'),r.get('url'))
for z in L('zones.json')['zones']: add('zone',z['id'],'main',z.get('notice'),z.get('url'))
def cw(x,i):
    if isinstance(x,dict):
        if x.get('url'): add('circuit',i,'main',x.get('src') or x.get('ref') or '',x['url'])
        for v in x.values(): cw(v,i)
    elif isinstance(x,list):
        for v in x: cw(v,i)
for c in L('circuits.json')['circuits']: cw(c,c['id'])
def dom(u):
    h=urlparse(u).netloc.lower(); h=re.sub(r'^(www|m|mobile|view|news|biz|amp|en|eng|english)\.','',h); return h
import collections
uu={}
for w,i,role,label,u in rows: uu.setdefault(u,[]).append((w,i,role,label))
LAW={'law.go.kr','easylaw.go.kr','opinion.lawmaking.go.kr','scourt.go.kr','olta.re.kr'}
LAWCOPY={'nepla.ai','ko.wikisource.org','alphalaw.co.kr','kbthink.com'}
GOV={'data.go.kr','index.go.kr','korea.kr','molit.go.kr','urban.seoul.go.kr','mediahub.seoul.go.kr','seoul.go.kr','fsc.go.kr','nts.go.kr','hf.go.kr','bokjiro.go.kr','suncheon.go.kr','incheon.go.kr','eiec.kdi.re.kr','files-scs.pstatic.net'}
INTL={'oecd.org','t4.oecd.org','ec.europa.eu','fred.stlouisfed.org'}
PAPER={'koreascience.kr','koreascience.or.kr','scholar.kyobobook.co.kr','dcollection.sogang.ac.kr','accesson.kr','dbpia.co.kr','journals.jps.jp','scispace.com','academia.edu','kieae.kr','journals.open.tudelft.nl','research.uos.ac.kr'}
INST={'auri.re.kr':'건축공간연구원(국책)','si.re.kr':'서울연구원(시정)','cerik.re.kr':'건설산업연구원(업계)'}
FIRM={'r114.com':'부동산R114','kebhana.com':'하나은행','image.kebhana.com':'하나은행','toss.im':'토스','realty.daangn.com':'당근','supple.kr':'서플','now.rememberapp.co.kr':'리멤버','midascad.com':'마이다스(책 인용)','newswire.co.kr':'보도자료(부동산114)'}
PERSONAL={'brunch.co.kr','wikidocs.net'}
# 매체: (이름, 유형)
P={'ebn.co.kr':('EBN','경제지'),'ekn.kr':('에너지경제','경제지'),'journalist.or.kr':('기자협회보','전문지 · 지역지'),'newspost.kr':('뉴스포스트','인터넷 매체'),'newsis.com':('뉴시스','통신사'),'knnews.co.kr':('연합뉴스(경남신문 게재)','통신사'),'koreancenter.or.kr':('연합뉴스(재외동포신문 게재)','통신사'),
'sbs.co.kr':('SBS · SBS Biz','방송'),'premium.sbs.co.kr':('SBS · SBS Biz','방송'),'mtn.co.kr':('MTN 머니투데이방송','방송'),'nocutnews.co.kr':('노컷뉴스(CBS)','방송'),
'seoul.co.kr':('서울신문','종합일간지'),'go.seoul.co.kr':('서울신문','종합일간지'),'khan.co.kr':('경향신문','종합일간지'),'weekly.khan.co.kr':('경향신문','종합일간지'),'segye.com':('세계일보','종합일간지'),'hankookilbo.com':('한국일보','종합일간지'),'kmib.co.kr':('국민일보','종합일간지'),
'fnnews.com':('파이낸셜뉴스','경제지'),'hankyung.com':('한국경제','경제지'),'landvalueup.hankyung.com':('한국경제','경제지'),'asiae.co.kr':('아시아경제','경제지'),'etoday.co.kr':('이투데이','경제지'),'sedaily.com':('서울경제','경제지'),'economist.co.kr':('이코노미스트','경제지'),'bizwatch.co.kr':('비즈워치','경제지'),'mt.co.kr':('머니투데이','경제지'),'heraldk.com':('헤럴드경제','경제지'),'heraldcorp.com':('헤럴드경제','경제지'),'newspim.com':('뉴스핌','경제지'),'inews24.com':('아이뉴스24','경제지'),'dt.co.kr':('디지털타임스','경제지'),'viva100.com':('브릿지경제','경제지'),'ajunews.com':('아주경제','경제지'),'g-enews.com':('글로벌이코노믹','경제지'),'asiatime.co.kr':('아시아타임즈','경제지'),'seoulfn.com':('서울파이낸스','경제지'),'dnews.co.kr':('대한경제','경제지'),'dealsite.co.kr':('딜사이트','경제지'),'bizhankook.com':('비즈한국','경제지'),'blockmedia.co.kr':('블록미디어','경제지'),'topdaily.kr':('탑데일리','경제지'),'ceoscoredaily.com':('CEO스코어데일리','경제지'),'sidae.com':('머니S','경제지'),'jkn.co.kr':('재경일보','경제지'),
'newdaily.co.kr':('뉴데일리','인터넷 매체'),'newstapa.org':('뉴스타파','인터넷 매체'),'newstomato.com':('뉴스토마토','인터넷 매체'),'tf.co.kr':('더팩트','인터넷 매체'),'dailian.co.kr':('데일리안','인터넷 매체'),'wikitree.co.kr':('위키트리','인터넷 매체'),'insight.co.kr':('인사이트','인터넷 매체'),
'localnaeil.com':('내일교육','전문지 · 지역지'),'lawtimes.co.kr':('법률신문','전문지 · 지역지'),'housingherald.co.kr':('하우징헤럴드','전문지 · 지역지'),'arunews.com':('아유경제','전문지 · 지역지'),'rcnews.co.kr':('알씨뉴스','전문지 · 지역지'),'housingwatch.co.kr':('하우징워치','전문지 · 지역지'),'kgnews.co.kr':('경기신문','전문지 · 지역지')}
DAUM={'20260414050249959':('중앙일보(다음 게재)','종합일간지'),'20260725074150551':('서울경제','경제지'),'20250802070211410':('한국경제','경제지'),'20250209120012152':('헤럴드경제','경제지'),'20260616144745775':('연합뉴스(다음 게재)','통신사'),'XeCZ3KTsGI':('헤럴드경제','경제지')}
YON={'https://www.fnnews.com/news/202608261202208775','https://www.fnnews.com/news/202607050605254091'}
def cls(u):
    d=dom(u)
    if d in LAW: return ('법령 · 판례 원문',d)
    if d in LAWCOPY: return ('법령 · 판례 (민간 사이트 사본)',d)
    if d in GOV: return ('정부 · 지자체 · 공공기관',d)
    if d in INTL: return ('국제기구 · 해외 통계',d)
    if d in PAPER: return ('학술 논문',d)
    if d in INST: return ('연구기관',INST[d])
    if d in FIRM: return ('기업 · 업계 자료',FIRM[d])
    if d in PERSONAL: return ('개인 글',d)
    if d=='v.daum.net':
        for k,v in DAUM.items():
            if k in u: return ('언론: '+v[1],v[0])
        return ('포털 게재 글 (매체 미확인)',d)
    if u in YON: return ('언론: 통신사','연합뉴스(파이낸셜뉴스 게재)')
    if d in P: return ('언론: '+P[d][1],P[d][0])
    return ('??',d)
