"""1/2 제이: 사이트 목록 하나 → ☰ 메뉴 · 뱀서 대문 · 📚 전체 글이 같이 씀 (기준 = claude/site_frame.md)
페이지를 새로 만들면 여기 한 줄만 추가 · (아이콘, 이름, 주소, 한 줄 설명)"""
import re,html,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
CLS=[('🔓','해금','/vs/unlocks.html','체크 · 먼저 할 것 · 추천'),('🗺️','지도','/vs/map.html','관 · 보스 · 유물 자리'),('🧛','캐릭터','/vs/chars.html','스킨별 시작 스킬'),('✨','진화','/vs/evo.html','재료 조합'),('📦','컬렉션','/vs/collection.html','스킬 · 아이템 · 유물'),('📖','우화집','/vs/bestiary.html','몹 그림 · 나오는 곳')]
ADV=[('📖','이야기','/vs/adv/','세계 9개 · 에피소드별 공략'),('🔓','해금','/vs/adv/unlocks.html','세계별 목록 · 체크'),('🗺️','지도','/vs/adv/maps.html','에피소드별 지도'),('🧛','캐릭터','/vs/adv/chars.html','합류하는 때'),('✨','진화','/vs/evo.html','Classic과 같은 조합'),('📦','컬렉션','/vs/adv/collection.html','세계별 무기 · 상인')]
COM=[('❓','사용법','/vs/howto.html','처음이면 여기부터'),('📌','공통 팁','/vs/tips.html','알아 두면 빨라지는 것'),('🎬','영상 공략','/vs/videos.html','사용법 · 블러드문'),('📰','1.17 업데이트','/vs/update-1-17.html','비거스 디스커스'),('📊','진행 현황','/vs/progress.html','공략 확인 · 업데이트 기록')]
REV=[]   # 뱀서 리뷰 글 (첫 글이 생기면 여기에 · 비어 있으면 안 보임)
BAR={'cls':CLS[:4],'adv':ADV[:5]}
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
