"""1/2 제이: 사이트 목록 하나 → ☰ 메뉴 · 뱀서 대문 · 📚 전체 글이 같이 씀 (기준 = claude/site_frame.md)
페이지를 새로 만들면 여기 한 줄만 추가 · (아이콘, 이름, 주소, 한 줄 설명)"""
import re,html,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
CLS=[('🔓','해금','/vs/unlocks.html','체크 · 먼저 할 것 · 추천'),('🗺️','지도','/vs/map.html','관 · 보스 · 유물 자리'),('🧛','캐릭터','/vs/chars.html','스킨별 시작 스킬'),('✨','진화','/vs/evo.html','재료 조합'),('📦','컬렉션','/vs/collection.html','스킬 · 아이템 · 유물'),('📖','우화집','/vs/bestiary.html','몹 그림 · 나오는 곳')]
ADV=[('📖','이야기','/vs/adv/','세계 9개 · 에피소드별 공략'),('🔓','해금','/vs/adv/unlocks.html','세계별 목록 · 체크'),('🗺️','지도','/vs/adv/maps.html','에피소드별 지도'),('🧛','캐릭터','/vs/adv/chars.html','합류하는 때'),('✨','진화','/vs/evo.html','Classic과 같은 조합'),('📦','컬렉션','/vs/adv/collection.html','세계별 무기 · 상인')]
COM=[('❓','사용법','/vs/howto.html','처음이면 여기부터'),('📌','공통 팁','/vs/tips.html','알아 두면 빨라지는 것'),('🎬','영상 공략','/vs/videos.html','사용법 · 블러드문'),('📰','1.17 업데이트','/vs/update-1-17.html','비거스 디스커스'),('📊','진행 현황','/vs/progress.html','공략 확인 · 업데이트 기록')]
REV=[]   # 뱀서 리뷰 글 (첫 글이 생기면 여기에 · 비어 있으면 안 보임)
BAR={'cls':CLS,'adv':ADV}   # 1/2 08:13 제이: 대문 카드와 똑같이 여섯 개 (좁으면 뒤쪽부터 숨음)
AF='<span class="fl">Adventure</span><span class="sh">Adv</span>'
SHARED='/vs/evo.html'
up=lambda u:'<i class="nw">↗</i>' if u==SHARED else ''
def side(rel):
    if rel.startswith('vs/adv/'):return 'adv'
    if re.match(r'vs/(unlocks|map|chars|collection|bestiary|secrets)\.html|vs/(secret|base|ed)/',rel):return 'cls'
    return ''
def bar(rel):
    s=side(rel)
    if s:return '<nav class="nbl" aria-label="'+('Classic' if s=='cls' else 'Adventure')+'">'+''.join(f'<a href="{u}">{i} {n}{up(u)}</a>' for i,n,u,_ in BAR[s])+'</nav>'
    if rel=='vs/evo.html':return '<button type="button" class="evx" hidden>✕ 닫기</button>'
    return '<button type="button" class="gd" aria-haspopup="dialog"><span class="gl">☑ 깬 것 체크 <i>→</i> 🧭 다음 할 것 추천 <i>→</i> 🌳 막히면 먼저 할 것 <u>자세히</u></span><span class="gs">❓ 처음이에요</span><span class="gu">❓ 사용법</span></button>'
def chips(L):return '<div class="chips">'+''.join(f'<a href="{u}">{i} {n}{up(u)}</a>' for i,n,u,_ in L)+'</div>'
def menu(rel):
    G=[('🏰 Classic',CLS),('⚔️ Adventure',ADV),('📌 공통',COM)]+([('🎬 리뷰',REV)] if REV else [])
    if side(rel)=='adv':G[0],G[1]=G[1],G[0]
    return '<a class="gmh" href="/vs/">🧛 뱀파이어 서바이벌 <span>›</span></a>'+''.join(f'<div class="gm">{t}</div>{chips(L)}' for t,L in G)
def frame(h,rel):
    h=h.replace('{{BAR}}',bar(rel)).replace('{{MENU}}',menu(rel)).replace('{{SIDE}}',side(rel) or '-')
    if rel in('vs/unlocks.html','vs/adv/unlocks.html','vs/secret/spells.html') or rel in FR2:h=h.replace('</head>','<link rel="expect" href="#pgend" blocking="render">\n</head>',1)   # 다 읽힌 뒤 한 번에 그리기
    return h.replace('<div id="dkReco"></div>','') if side(rel)!='cls' else h
# 본문: 경로 · 제목 · 전환 스위치
PAIR={'vs/unlocks.html':'/vs/adv/unlocks.html','vs/map.html':'/vs/adv/maps.html','vs/chars.html':'/vs/adv/chars.html','vs/collection.html':'/vs/adv/collection.html'}
RP={v.strip('/'):'/'+k for k,v in PAIR.items()}
VS='<a href="/vs/">뱀파이어 서바이벌</a>'
VSN='<a href="/vs/"><span class="fl">뱀파이어 서바이벌</span><span class="sh">뱀서</span></a>'
def body(t,rel):
    s=side(rel)
    if not rel.startswith('vs/'):return t
    t=re.sub(r'<a href="/vs/adv/">🧭 어드벤처</a>|(?<=› )🧭 어드벤처(?=</div>)',lambda m:f'<a href="/vs/adv/">⚔️ {AF}</a>' if m.group(0)[0]=='<' else f'⚔️ {AF}',t)
    if s=='cls':t=t.replace(VS+' ›',VS+' › <a href="/vs/unlocks.html">🏰 Classic</a> ›',1)
    t=t.replace(VS,VSN,1)
    if s:
        o=(PAIR.get(rel) or '/vs/adv/') if s=='cls' else (RP.get(rel) or '/vs/unlocks.html')
        sw=f'<nav class="sdsw" aria-label="Classic · Adventure 바꾸기">'+(f'<b>🏰 Classic</b><a href="{o}">⚔️ {AF}</a>' if s=='cls' else f'<a href="{o}">🏰 Classic</a><b>⚔️ {AF}</b>')+'</nav>'
        t=re.sub(r'<div class="crumb">.*?</div>',lambda m:'<div class="crl">'+m.group(0)+sw+'</div>',t,count=1,flags=re.S)
    if rel in PAIR or rel=='vs/bestiary.html':t=re.sub(r'(<div class="cphead">.*?)<h1>',r'\1<h1><span class="sd">Classic</span> ',t,count=1,flags=re.S)
    if s=='adv':
        t=re.sub(r'(<div class="cphead">.*?)<h1>어드벤처 ',lambda m:m.group(1)+f'<h1><span class="sd">{AF}</span> ',t,count=1,flags=re.S)
        t=t.replace('<h1>🧭 어드벤처</h1>',f'<h1>📖 <span class="sd">{AF}</span> 이야기</h1>')
        t=re.sub(r'<p class="awnav">.*?</p>\n?','',t,count=1,flags=re.S)
    return t
# 사이트 글의 "어드벤처" → Adventure (게임 원문 · 게임 소개 글은 그대로 · 구글용 title/desc 도 그대로)
KEEP=re.compile(r'「[^」]*」|리듬 어드벤처|어드벤처 플레이셋|🏆 어드벤처 완료|(?:각|모든 항목은) 어드벤처[^<]*|<p class="advsm">[^<]*(?:기본 게임|상인에게서)[^<]*|href="[^"]*"|src="[^"]*"')
def name(t):
    out=[];i=0
    for m in KEEP.finditer(t):
        if '어드벤처' not in m.group(0):continue
        out.append(t[i:m.start()].replace('🧭 어드벤처','⚔️ Adventure').replace('어드벤처','Adventure'));out.append(m.group(0));i=m.end()
    return ''.join(out)+t[i:].replace('🧭 어드벤처','⚔️ Adventure').replace('어드벤처','Adventure')
def title(p):
    t=p.read_text(encoding='utf-8');m=re.search(r'<h1[^>]*>(.*?)</h1>',t,re.S);return re.sub(r'<small.*?</small>|<[^>]+>','',m.group(1),flags=re.S).strip() if m else p.stem
def hub():
    n=len(set(re.findall(r'<details class="ul[^>]*data-id="([^"]+)"',(R/'_src/vs/unlocks.html').read_text(encoding='utf-8'))));a=len(set(re.findall(r'data-k="(ADV_[^"]+)"',(R/'_src/vs/adv/unlocks.html').read_text(encoding='utf-8'))))
    def card(c,ic,nm,ds,L,t,u):return f'<section class="hubc {c}"><a class="hubh" href="{u}"><i>{ic}</i><span><b>{nm}</b><small>{ds}</small></span></a><div class="hubp" data-hub="{c}" data-n="{t}" hidden><span><i></i></span><small></small></div><div class="hubl">'+''.join(f'<a href="{u2}">{i} {n2}{up(u2)}</a>' for i,n2,u2,_ in L)+'</div></section>'
    sm=lambda t,L:f'<h2>{t}</h2><div class="tiles hubt">'+''.join(f'<a class="tile" href="{u}"><b>{i} {n2}</b><span>{d}</span></a>' for i,n2,u,d in L)+'</div>'
    return ('title: 뱀파이어 서바이벌\ndesc: 뱀파이어 서바이벌 Classic(본편 · DLC)과 어드벤처 공략 · 해금 · 지도 · 캐릭터 · 진화 · 컬렉션.\n<div class="crumb"><a href="/">홈</a> › 뱀파이어 서바이벌</div>\n<h1>🧛 뱀파이어 서바이벌</h1>\n<div class="hub">'
        +card('cls','🏰','Classic','본편 + DLC 8개',CLS,n,'/vs/unlocks.html')+card('adv','⚔️','Adventure','이야기 모드 · 세계 9개',ADV,a,'/vs/adv/')+'</div>\n'+sm('📌 공통',COM)+(sm('🎬 리뷰',REV) if REV else '')+'\n')
def allp():
    T=lambda L:'<div class="tiles">'+''.join(f'<a class="tile" href="{u}"><b>{i} {n}{up(u)}</b><span>{d}</span></a>' for i,n,u,d in L)+'</div>'
    W=[(p.stem,title(p)) for p in sorted((R/'_src/vs/adv').glob('*.html')) if p.stem not in('index','unlocks','maps','chars','collection')]
    S=[(p.stem,title(p)) for p in sorted((R/'_src/vs/secret').glob('*.html'))]
    C=sorted([(p.stem,title(p)) for p in (R/'_src/vs/base/c').glob('*.html')],key=lambda x:x[1])
    fold=lambda t,L,b:f'<details class="alld"><summary>{t} <small>{len(L)}</small></summary><div class="chips">'+''.join(f'<a href="{b}{k}.html">{html.escape(html.unescape(n))}</a>' for k,n in L)+'</div></details>'
    return ('title: 전체 글\ndesc: LucKey\'s Lab 전체 글 목록 · 뱀파이어 서바이벌 Classic · 어드벤처 공략과 게임 소식.\n<div class="crumb"><a href="/">홈</a> › 전체 글</div>\n<h1>📚 전체 글</h1>\n<h2>🏰 Classic</h2>'+T(CLS)+fold('🤫 비밀 공략',S,'/vs/secret/')+fold('🧛 본편 캐릭터',C,'/vs/base/c/')
        +'<h2>⚔️ Adventure</h2>'+T([x for x in ADV if x[2]!=SHARED])+fold('📖 세계별 이야기',W,'/vs/adv/')+'<h2>📌 뱀서 공통</h2>'+T(COM)+('<h2>🎬 리뷰</h2>'+T(REV) if REV else '')+'<h2>🎮 게임 소식</h2>'+T([('🎮','게임 소식','/review/free.html','이번주 무료게임 · 세일 · 매주 금요일')])+'\n')

# ── 1/2 07:57 제이: 해금 페이지 틀 (Classic · Adventure 같은 줄 · 같은 높이) — 기준 claude/site_frame.md
import json
VER17=json.loads((R/'data/vs/new.json').read_text(encoding='utf-8'))['ver']
A2G={'moonspell':'ms','foscari':'fs','emergency':'em','guns':'og','otc':'cv','bloodmoon':'bm'}
OWNBAN=True   # 새 배너 3장 (assets/vs/adv/ban · tools/proto/banners.py) · 1/2 08:10 제이 OK
STEAM='https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/'
BASEBAN=STEAM+'1794680/2ca07b690dde645771125ed9d9206c4c5fde4dd4/header.jpg'
TPROW=lambda allb,new=True:'<div class="tprow">'+(f'<button type="button" class="onlynew" disabled>🆕 {VER17} 새것만 <b>0</b></button>' if new else '')+('<button type="button" class="allchk">☑ 모두 해금</button>' if allb else '')+'</div>'
def _bans():
    h=(R/'_src/vs/unlocks.html').read_text(encoding='utf-8');H=dict(re.findall(r'apps/(\d+)/([0-9a-f]{40})/header\.jpg',(R/'_src/index.html').read_text(encoding='utf-8')))   # 1/2 안테 챔버 · 블러드문 · 디오라마 = 스팀 새 주소 (해시 들어감) · 옛 주소로는 안 뜸
    return {g:re.sub(r'apps/(\d+)/header',lambda m:f'apps/{m.group(1)}/{H[m.group(1)]}/header' if m.group(1) in H else m.group(0),u) for g,u in re.findall(r'<div class="rsw rsbg" data-grp="(\w+)" style="--rsbg:url\(([^)]*)\)"',h)}
def bnr(url,name,act,cls='',attr=''):return f'<div class="bnr{cls}"{attr} style="--bn:url({url})"><b class="bnt">{name}</b>{act}</div>'
ONLY=lambda c,x='':f'<div class="onrow"><label class="only"><input type="checkbox" class="{c}"> 미해금만 보기</label>{x}</div>'
def unlock(t,rel):
    B=_bans();note='<p class="sub cpsub">👇 해금 제목을 클릭하면 보상과 공략이 나옵니다</p>'
    t=t.replace('<span class="cpc"></span>','',1);t=re.sub(r'<p class="sub cpsub">.*?</p>',note,t,count=1,flags=re.S)
    if rel=='vs/unlocks.html':
        t=re.sub(r' data-intro="[^"]*"','',t)
        def rs(m):
            g=m.group(1);lb=re.search(r'data-tab="%s" data-lb="([^"]*)"'%g,t).group(1)
            return bnr(B.get(g,BASEBAN),lb,f'<span class="bna">🧭 추천</span><button type="button" class="sw" role="switch" aria-checked="false" aria-label="{lb} 추천 켜기"><i></i></button>',' rsw',f' data-grp="{g}"')
        t=re.sub(r'<div class="rsw[^"]*" data-grp="(\w+)".*?</button></div>',rs,t,flags=re.S)
        t=re.sub(r'(<div class="fbar[^>]*>(?:(?!</div>).)*?)<label class="only">.*?</label></div>',lambda m:'<div class="frow">'+m.group(1)+'</div>'+ONLY('onlyLeft')+'</div>',t,flags=re.S)
        t=re.sub(r'<p class="secnav">.*?</p>','',t,flags=re.S);t=re.sub(r'<a class="vidban rsbg".*?</a>','',t,flags=re.S)
    else:
        t=t.replace(note,note+'\n<div class="prog"><div class="pb"><i id="pbar"></i></div><span id="ptxt"></span></div>',1)
        def aw(m):
            s=m.group(1);lb=m.group(2);u=B[A2G[s]] if s in A2G else (f'/assets/vs/adv/ban/{s}.jpg' if OWNBAN else BASEBAN)
            return m.group(0)[:m.group(0).index('<div class="awh"')]+bnr(u,lb,f'<a class="bnb" href="/vs/adv/{s}.html">📖 이야기</a>',' own' if u[0]=='/' and 'ban' in u else '')
        t=re.sub(r'<section class="aw sec cpt" id="t-\w+" data-tab="(\w+)" data-lb="([^"]*)"[^>]*><div class="awh".*?<b class="awc"></b></div>',aw,t,flags=re.S)
        bar='<div class="lctl"><span class="lord"><button type="button" class="on" data-ao="ep">📖 에피 순서</button><button type="button" data-ao="num">🔢 번호 순서</button></span><input class="lfind" type="search" placeholder="🔍 번호·이름으로 찾기" autocomplete="off"></div><div class="frow"><div class="fbar agx"><button type="button" class="on" data-ag="">전체</button><button type="button" data-ag="1">⭐ 다음 에피 여는 것</button></div>'+ONLY('advonly','<button type="button" class="ulref aupd">🔄 갱신</button>')+'</div>'
        t,n=re.subn(r'<div class="advbar">.*?</button></div>',lambda m:bar,t,flags=re.S);assert n==9,n
    return t
_body0=body
def body(t,rel):
    t=_body0(t,rel)
    if rel in('vs/unlocks.html','vs/adv/unlocks.html'):t=unlock(t,rel)
    if rel=='vs/unlocks.html':t=re.sub(r'(<b>비밀 주문</b><small>)[^<]*',lambda m:m.group(1)+str((R/'_src/vs/secret/spells.html').read_text(encoding='utf-8').count('data-id="s-'))+'개',t)
    if rel in('vs/unlocks.html','vs/adv/unlocks.html','vs/chars.html','vs/collection.html','vs/bestiary.html','vs/map.html','vs/evo.html'):
        t=re.sub(r'(<div class="crl">|<div class="crumb">)',lambda m:TPROW('unlocks' in rel,not rel.startswith('vs/adv/'))+m.group(1),t,count=1)
    if rel in('vs/unlocks.html','vs/adv/unlocks.html'):t+=EARLY   # 1/2 탭 · 높이를 스크립트보다 먼저 맞춤 (깜빡임 · 밀림 막기)
    return t
# ── 1/2 08:16 제이: 지도 · 캐릭터 · 컬렉션 (+ 우화집 · 진화)도 같은 틀 — 막대 · 정렬 줄은 해금에만
NOTE={'maps':'👆 지도의 그림을 클릭하면 설명이 나옵니다','chars':'👆 캐릭터를 클릭하면 능력치가 나옵니다','collection':'👆 그림을 클릭하면 설명이 나옵니다','bestiary':'👆 이야기를 클릭하면 게임 속 글이 나옵니다','evo':'✨ 스킬 최고 레벨 + 재료 → 보물상자에서 진화'}
FR2={'vs/map.html':'maps','vs/chars.html':'chars','vs/collection.html':'collection','vs/bestiary.html':'bestiary','vs/evo.html':'evo','vs/adv/maps.html':'maps','vs/adv/chars.html':'chars','vs/adv/collection.html':'collection'}
def frame2(t,rel):
    B=_bans();k=FR2[rel];A=rel.startswith('vs/adv/')
    a,b=t.split('<div class="cpw">',1);a=a.replace('<span class="cpc"></span>','',1);a=re.sub(r'<p class="sub(?: cpsub)?">.*?</p>','',a,flags=re.S).rstrip()+f'\n<p class="sub cpsub">{NOTE[k]}</p>\n'
    P=re.split(r'(?=<(?:div|section) class="(?:aw )?sec cpt" id="t-)',b);o=[P[0]]
    for s in P[1:]:
        m=re.match(r'<(?:div|section)[^>]*data-tab="(\w+)" data-lb="([^"]*)"[^>]*>',s);g,lb=m.groups();hd=m.group(0);s=s[m.end():]
        if A:
            s=re.sub(r'^\s*<div class="awh".*?<b class="awc"></b></div>','',s,flags=re.S)
            u=B[A2G[g]] if g in A2G else (f'/assets/vs/adv/ban/{g}.jpg' if g in('garlic','lightdark','iceage') else BASEBAN)
            ban=bnr(u,lb,f'<a class="bnb" href="/vs/adv/{g}.html">📖 이야기</a>' if g!='market' else '',' own' if u[0]=='/' else '')
        else:ban=bnr(B.get(g,BASEBAN),lb,f'<a class="bnb" href="/vs/unlocks.html#{"base" if g=="extra" else g}">🔓 해금</a>' if k!='evo' else '')
        nv=''
        if k=='maps':
            if A:
                L=[];n=[0]
                def hs(x):
                    n[0]+=1;q=re.sub('<[^>]+>','',x.group(1)).split(' · ');L.append((f'e-{g}-{n[0]}',' · '.join(q[:2]).replace('제 ','')));return f'<div class="sec amap" id="e-{g}-{n[0]}"><h3>{x.group(1)}</h3>'
                s=re.sub(r'<div class="sec amap"><h3>(.*?)</h3>',hs,s,flags=re.S)
                s=re.sub(r'(</section>)',r'<p class="note">⭐ 시작 · ⚰️ 관 · 🛒 상인 · 📚 공통 상인 · 🟪 아르카나 상자 · 장비는 100% 나오는 것만</p>\1',s,count=1)
            elif g=='cv':L=[('cvmap','전체')]+[(f'cz{i+1}',f'{i} 구역') for i in range(7)]+[('m-castle','보스 · 장비')]
            elif g=='ed':L=[('z7','정션')]+[(f'z{i}',n) for i,n in enumerate(('미야코시','풀크라','그렐론','아발론','요미','프로비던스'),1)]+[('z9','숨은 오우거')]
            else:
                q=re.search(r'<p class="secnav">(.*?)</p>',s,re.S);L=re.findall(r'href="#([^"]+)">(.*?)</a>',q.group(1),re.S) if q else []
            for i,_ in L:assert f'id="{i}"' in s,(g,i)
            s=re.sub(r'<p class="secnav">.*?</p>','',s,count=1,flags=re.S);nv='<nav class="mnav" aria-label="지도 바로가기">'+''.join(f'<a href="#{i}">{n}</a>' for i,n in L)+'</nav>'
        if k=='evo':s=re.sub(r'^\s*<p class="sub">[^<]*?진화 (\d+) · 기본 스킬[^<]*</p>',r'<h3>진화 \1</h3>',s)
        elif not(k=='chars' and g=='ed'):s=re.sub(r'^\s*<p class="sub">.*?</p>','',s,count=1,flags=re.S)
        elif k=='chars':s=re.sub(r'^\s*<p class="sub">.*?</p>','',s,count=1,flags=re.S)
        o.append(hd+ban+nv+s)
    return a+'\n<div class="cpw">'+''.join(o)
_body1=body
def body(t,rel):
    if rel=='vs/secret/spells.html':return spells_page(t)
    t=_body1(t,rel)
    if rel in FR2:
        if rel.startswith('vs/adv/'):t=t.replace('<div class="crl">',TPROW(False,False)+'<div class="crl">',1)
        t=frame2(t,rel)+EARLY
    return t
EARLY="""<script>(function(){var D=document,P=D.querySelector('.cp');if(!P)return;var h=decodeURIComponent(location.hash.slice(1)).replace(/^sp-/,''),k='',q=function(x){return x&&/^[\\w-]+$/.test(x)?P.querySelector('.cpt[data-tab="'+x+'"]'):null},c=q(h);
if(!c&&h){var r=[].filter.call(P.querySelectorAll('details.ul[data-id]'),function(e){return e.dataset.id===h})[0];c=r&&r.closest('.cpt')}
try{if(!c)c=q(localStorage.getItem('ll_tab'+(P.dataset.tk||'')))}catch(e){}if(!c)c=P.querySelector('.cpt');k=c.dataset.tab;c.classList.add('on');
var b=P.querySelector('.cpt-b[data-tab="'+k+'"]'),n=P.querySelector('.cpn');if(b){b.classList.add('on');P.style.setProperty('--tc',b.style.getPropertyValue('--tc'));var s=b.parentNode;if(s.scrollWidth>s.clientWidth)s.scrollLeft=b.offsetLeft-s.clientWidth/2+b.offsetWidth/2}if(n)n.textContent='· '+c.dataset.lb;
try{var z=(sessionStorage.getItem('ll_sw')||'').split('|');if(z[1]&&Date.now()-z[1]<15000)scrollTo(0,+z[0])}catch(e){}})()</script><i id="pgend"></i>
"""

# ── 1/2 08:27 제이 ㄱㄱ: 🔑 비밀 주문 = 해금 페이지와 같은 틀 · 왼쪽 탭 (08:33 제이 확정 · /vs/secret/spells.html)
SPFIX={'s-StarPupil':'엘리노어 유지론 스킨 2개 해금','s-HardCorpsHighSpeed':'스테이지 빡빡한 하이웨이 · 하이퍼 빡빡한 하이웨이 해금','s-differenttypeofstake':'유물 조커 디스크 · 스테이지 안테 챔버 해금','s-MidaDelTu':'하이퍼 붉은 달 장원 해금','s-LiEControSole':'유물 붉은 달 장원 지도 해금'}
def spells(t):
    B=_bans();u=(R/'_src/vs/unlocks.html').read_text(encoding='utf-8');nav=re.search(r'<nav class="cpside".*?</nav>',u,re.S).group(0)
    nav=re.sub(r'<a class="cpt-b cpt-x".*?</a>','<a class="cpt-b cpt-x" href="/vs/unlocks.html" style="--tc:#E8B23C"><i>🔓</i><b>해금으로</b><small class="cn"></small></a>',nav,flags=re.S);nav=re.sub(r'<em class="tst".*?</em>','',nav,flags=re.S)
    TC=dict(re.findall(r'data-tab="(\w+)" style="--tc:([^"]+)"',nav));LB=dict(re.findall(r'id="t-(\w+)" data-tab="\w+" data-lb="([^"]*)"',u));S={k:b for k,b in re.findall(r'<section class="sec" id="sp-(\w+)">(.*?)</section>',t,re.S)}
    for i,n in SPFIX.items():
        for k in S:S[k]=re.sub(r'(data-id="%s".*?<span class="tt">).*?(</span><span class="k">)'%i,lambda m:m.group(1)+n+m.group(2),S[k],count=1,flags=re.S);S[k]=re.sub(r'(data-id="%s".*?)<p class="rw">.*?</p>'%i,lambda m:m.group(1)+'<p class="rw">🎁 보상 → '+n.replace(' 해금','')+'</p>' if 'data-id="' not in m.group(1)[9:] else m.group(0),S[k],count=1,flags=re.S)
    o=''
    for k in TC:
        b=re.sub(r'^<h2>.*?</h2><input class="lfind"[^>]*>','',S[k],flags=re.S);a,m=b.count('data-type="주문"'),b.count('data-type="모드"')
        o+=(f'<div class="sec cpt" id="t-{k}" data-tab="{k}" data-lb="{LB[k]}" style="--tc:{TC[k]}">'+bnr(B.get(k,BASEBAN),LB[k],f'<a class="bnb" href="/vs/unlocks.html#{k}">🔓 해금</a>')
          +'<div class="lctl"><input class="lfind" type="search" placeholder="🔍 이름·주문으로 찾기" autocomplete="off"></div><div class="frow"><div class="fbar fgx"><button type="button" class="on" data-gx="">전체</button>'
          +f'<button type="button" data-gx="k">🔑 해금 주문 {a}</button>'+(f'<button type="button" data-gx="m">🎛️ 모드 {m}</button>' if m else '')+'</div>'+ONLY('onlyLeft')+'</div>'+b+'</div>')
    return ('<div class="crumb"><a href="/">홈</a> › '+VS+' › <a href="/vs/unlocks.html">해금</a> › 비밀 주문</div>\n<div class="cp"><div class="cphead"><span class="cpi">🔑</span><h1><span class="sd">Classic</span> 비밀 주문</h1><span class="cpn"></span></div>\n<p class="sub cpsub">⚠️ 스포일러 · 제목을 클릭하면 주문이 나옵니다</p>\n<div class="prog"><div class="pb"><i id="pbar"></i></div><span id="ptxt"></span></div>\n<div class="cpw">'+nav+'<div class="cpbody" id="ulist" data-group="secret">'+o+'</div></div></div>\n<p class="note">🔑 주문 쓰는 곳: 게임 첫 화면 → 비밀 메뉴 → 주문 칸</p>\n')
def spells_page(t):
    t=t[t.index('<div class="crumb">'):];x=spells(t)
    x=x.replace(VS+' ›',VS+' › <a href="/vs/unlocks.html">🏰 Classic</a> ›',1).replace(VS,VSN,1)
    sw=f'<nav class="sdsw" aria-label="Classic · Adventure 바꾸기"><b>🏰 Classic</b><a href="/vs/adv/unlocks.html">⚔️ {AF}</a></nav>'
    return TPROW(True)+re.sub(r'<div class="crumb">.*?</div>',lambda m:'<div class="crl">'+m.group(0)+sw+'</div>',x,count=1,flags=re.S)+EARLY
