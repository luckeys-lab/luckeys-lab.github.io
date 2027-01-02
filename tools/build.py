#!/usr/bin/env python3
"""LucKey's Lab 페이지 찍어내기 (PHP include 대신)
_src/경로.html 맨 위 두 줄:  title: 제목 / desc: 설명  → 나머지는 본문
틀(위쪽 줄·메뉴·꼬리말)을 끼워서 같은 경로에 완성 HTML을 씀."""
import pathlib,re
R=pathlib.Path(__file__).resolve().parent.parent
HEAD=(R/'tools/head.html').read_text(encoding='utf-8')
FOOT=(R/'tools/foot.html').read_text(encoding='utf-8')
# 1/1 제이: 사이트에 "럭키 확인" 같은 이름 문구 안 보이게 (뻘쭘 · 내용만 남김) → 찍을 때 한 번에 걸러냄 (페이지 + 사이트가 읽는 json)
_LK=[(re.compile(r'\s*\(\d+/\d+ 럭키 확인\)'),''),(re.compile(r'럭키 영상 확인'),'영상 확인'),(re.compile(r'\s*\(럭키 확인\)'),''),(re.compile(r'\s*·\s*럭키 확인(?=\))'),''),(re.compile(r'\(럭키:\s*'),'('),(re.compile(r'럭키 추천'),'추천'),
     (re.compile(r'럭키 검수 중'),'검수 중'),(re.compile(r'럭키 게임 스샷 기준'),'게임 스샷 기준'),(re.compile(r'럭키는 '),'실제로 '),(re.compile(r'\s*·\s*럭키 확인'),'')]
def unlk(t):
    for rx,b in _LK:t=rx.sub(b,t)
    return t
for _j in list((R/'data/vs').rglob('*.json'))+[R/'data/free.json']:
    if _j.name=='graph.json':continue
    _t=_j.read_text(encoding='utf-8')
    if '럭키' in _t:
        _u=unlk(_t)
        if _u!=_t:_j.write_text(_u,encoding='utf-8')
# 캐시 번호 자동: css·js·items.json 내용이 바뀌면 ?v= 도 자동으로 바뀜 (손으로 안 올려도 됨)
import hashlib
V=hashlib.md5(b''.join((R/f).read_bytes() for f in ['assets/site.css','assets/site.js','assets/reco2.js','assets/cmt.js','data/free.json']+sorted(str(x.relative_to(R)) for x in (R/'data/vs').rglob('*.json')))).hexdigest()[:8]   # 12/9: 사이트가 읽는 데이터 json 전부 (폰 캐시에 옛 데이터 섞이지 않게)
import sys;sys.path.insert(0,str(R/'tools'));import nav
(R/'_src/vs/index.html').write_text(nav.hub(),encoding='utf-8');(R/'_src/all.html').write_text(nav.allp(),encoding='utf-8')   # 1/2 목록 하나 (tools/nav.py)
HEAD=re.sub(r'site\.css\?v=\w+','site.css?v='+V,HEAD);FOOT=re.sub(r'site\.js\?v=\w+','site.js?v='+V,FOOT)
# [[이름]] 태그 → 카드 링크 (카드집 이름으로 찾음 · 캐릭터는 앞 이름만 써도 됨)
import json,html as _h
ITEMS=json.loads((R/'data/vs/items.json').read_text(encoding='utf-8'))
TAG={}
for k,it in ITEMS.items():TAG.setdefault(it['n'],k)
for k,it in ITEMS.items():
    if k.startswith('CH_'):
        f=it['n'].split(' ')[0]
        if f and sum(1 for x in ITEMS.values() if x['n'].split(' ')[0]==f)==1:TAG.setdefault(f,k)
TCLS=lambda t:'hb' if t.startswith('보스') else 'hc' if t.startswith('캐릭터') else 'hi'
MISS=set()
def tag(m):
    w=m.group(1).strip();k=TAG.get(w)
    if not k:MISS.add(w);return _h.escape(w)
    it=ITEMS[k];ic=f'<img class="ic" src="{it["i"]}" alt="">' if it.get('i') else ''
    return f'<span class="pop tg {TCLS(it.get("t",""))}" data-pop="{k}">{ic}{_h.escape(w)}</span>'
for src in sorted((R/'_src').rglob('*.html')):
    rel=src.relative_to(R/'_src'); t=src.read_text(encoding='utf-8')
    t=re.sub(r'\[\[([^\]]+)\]\]',tag,t)
    meta={};lines=t.split('\n')
    while lines and re.match(r'^(title|desc):',lines[0]):
        k,v=lines.pop(0).split(':',1);meta[k]=v.strip()
    title=meta.get('title',"LucKey's Lab");desc=meta.get('desc','게임 공략 연구소')
    full=f"{title} · LucKey's Lab" if title!="LucKey's Lab" else "LucKey's Lab · 게임 공략 연구소"
    _rel=rel.as_posix();_bd='\n'.join(lines);_bd=nav.body(_bd,_rel)
    if _rel.startswith('vs/') and not _rel.startswith('vs/test/'):_bd=nav.name(_bd)
    out=nav.frame(HEAD,_rel).replace('{{TITLE}}',full).replace('{{DESC}}',desc)+_bd+FOOT
    if rel.as_posix() in ('vs/unlocks.html','vs/adv/unlocks.html'):out=out.replace('</body>',f'<script src="/assets/cmt.js?v={V}" defer></script>\n</body>')   # 1/2 💬 댓글
    out=re.sub(r'reco2\.js\?v=\w+','reco2.js?v='+V,out)   # 12/12 추천 v2 테스트
    out=unlk(out)
    dst=R/rel;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(out,encoding='utf-8');print('찍음',rel)

# 1/2 제이: 통계 페이지 랭킹용 이름표 {경로#탭: 이름}
import json as _js,html as _ht
def _pages():
    N={};tx=lambda s:re.sub(r'\s+',' ',_ht.unescape(re.sub(r'<[^>]+>','',re.sub(r'<span class="sh">.*?</span>','',s)))).strip()
    for src in sorted((R/'_src').rglob('*.html')):
        rel=src.relative_to(R/'_src').as_posix()
        if rel=='404.html' or rel.startswith(('tools/','vs/test/')) or not (R/rel).exists():continue
        h=(R/rel).read_text(encoding='utf-8');u='/'+(rel[:-10] if rel.endswith('index.html') else rel)
        m=re.search(r'<h1[^>]*>(.*?)</h1>',h,re.S);n='홈' if u=='/' else '뱀서 대문' if u=='/vs/' else tx(m.group(1)) if m else tx(re.search(r'<title>(.*?)</title>',h).group(1).split(' · LucKey')[0])
        if re.match(r'/vs/adv/[a-z]+\.html$',u) and not re.search('해금|지도|캐릭터|컬렉션',n):n='Adventure 이야기 · '+n
        N[u]=_ht.escape(n)
        for k,b in re.findall(r'class="cpt-b[^"]*"[^>]*data-tab="([\w-]+)"[^>]*>.*?<b>(.*?)</b>',h):N[u+'#'+k]=_ht.escape(n+' · '+tx(b))
    return N
_st=R/'tools/stats.html';_st.write_text(_st.read_text(encoding='utf-8').replace('{{PAGES}}',_js.dumps(_pages(),ensure_ascii=False).replace('</','<\\/')),encoding='utf-8')

# 사이트맵 + robots.txt (검색엔진용, 404는 제외)
import datetime
BASE='https://luckeys-lab.github.io/';today=datetime.date.today().isoformat()
urls=[]
for src in sorted((R/'_src').rglob('*.html')):
    rel=src.relative_to(R/'_src').as_posix()
    if rel in ('404.html','vs/secrets.html') or rel.startswith(('tools/','vs/test/')):continue   # 12/14 비밀 페이지 = 해금으로 넘기기만   # 테스트 도구는 검색 등록 안 함
    urls.append(BASE+(rel[:-10] if rel.endswith('index.html') else rel))
sm='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls)+'</urlset>\n'
(R/'sitemap.xml').write_text(sm,encoding='utf-8')
(R/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n',encoding='utf-8')
print('사이트맵',len(urls))
if MISS:print('⚠ 못 찾은 이름:',', '.join(sorted(MISS)))
