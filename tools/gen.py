import hashlib
#!/usr/bin/env python3
"""카드(JSON) → _src 페이지 만들기. 그다음 build.py가 틀을 끼워 완성.
   python3 tools/gen.py && python3 tools/build.py"""
import json,pathlib,html,re,os
R=pathlib.Path(__file__).resolve().parent.parent
D=R/'data/vs'
items=json.loads((D/'items.json').read_text(encoding='utf-8'))
items['DW_FB_RAPIDPICK']={'n':'래피드 파이어','t':'아이템 · 🔫 작전 총기','d':'잠깐 동안 속도가 두 배, 쿨타임이 절반이 됩니다.','i':'/assets/vs/dlc/og/w_fb_rapidpickup.png','g':'og','nl':1,'u0':1,'hx':1}   # 12/25 제이: 줍는 래피드 파이어 (게임 안 이름표 FB_RAPIDFIRE = 단총이라 따로)
items['DW_LEM_ACC_SABOTEUR']['tipx']='🔧 진화하려면 만렙까지 (메탈리오·반지처럼) → 같이 든 무기에 흡수되며 진화 · 다른 무기도 하려면 다시 뽑아서 만렙'   # 12/26 제이 확인
# 디오라마 그림 (tools/proto/edimg.py → data/vs/ed/img.json)
IMG=json.loads((D/'ed/img.json').read_text(encoding='utf-8'))
for _k,_p in IMG['icons'].items():
    if 'ED_'+_k in items:items['ED_'+_k]['i']=_p
_byname={v['n']:v.get('i') for k,v in items.items() if k.startswith('ED_')}
for _k,_seq in IMG['order'].items():
    c=items.get('CH_'+_k)
    if not c:continue
    _f=next((x for x in _seq if x),None)
    if _f:c['i']=_f
    if c.get('s') and _byname.get(c['s']):c['si']=_byname[c['s']]
esc=html.escape
name2id={}
for k,v in items.items():
    if not v.get('nl'):name2id.setdefault(v['n'],k)   # nl = DLC 팝업 카드 (자동 링크 안 함 · 12/6)
# 11/30: 끝에 마침표 붙은 게임 이름(녹색 눈의 가면.)도 · 캐릭터 풀네임(붉은 죽음의 가면)도 링크
for k,v in list(items.items()):
    if v.get('nl'):continue
    if v['n'].endswith('.'):name2id.setdefault(v['n'].rstrip('.'),k)
    if v.get('fn'):name2id.setdefault(v['fn'],k)
# 짧은 이름이 다른 낱말 속에 들어간 경우 (가면 → 가면무도회) · 링크 안 함
SKIPW=['가면무도회','날개 달린','천둥의 근원']   # 12/4 이름 아닌 말

def pop(name):
    """이름에 미리보기 걸기 (카드에 있으면)"""
    k=name2id.get(name)
    if not k: return esc(name)
    ic=items[k].get('i')
    img=f'<img class="ic" src="{ic}" alt="" loading="lazy">' if ic else ''
    return f'<span class="pop" data-pop="{k}">{img}{esc(name)}</span>'

# ── 🗂 콘텐츠 틀 (11/26 럭키): 위 = 콘텐츠 아이콘 + 이름 · 왼쪽 = DLC 세로 탭 (모바일은 가로 줄) · 탭 주소 #base #ed … ──
TABS=[('base','🧛','본편','#E8B23C'),('extra','➕','추가','#E8B23C'),('ms','🌙','문스펠','#78C8FF'),('fs','🌊','포스카리','#28B4AA'),('em','🚀','긴급회의','#F06EAA'),('og','🔫','작전 총기','#F58C28'),('cv','🦇','캐슬바니아','#A064DC'),('ed','💎','디오라마','#46BE5A'),('ac','🏛️','안테 챔버','#9696A0'),('bm','🌕','블러드문','#C8283C')]
TST={'ed':'💡','base':'🧭','extra':'🧭','ms':'🧭','fs':'🧭','em':'🧭','og':'🧭','cv':'🧭','ac':'🧭','bm':'🧭'};TSTN={'💡':'공략 · 지도 · 추천까지','🧭':'해금 목록 + 추천','📋':'해금 · 비밀 목록만 (공략은 채우는 중)'}
def cpage(icon,name,tabs,top='',wrap='',hide=(),xtab='',intro=None):
    side=[];body=[]
    for k,ic,lb,col in TABS:
        if k in hide:continue
        h=tabs.get(k)
        if h is None:
            side.append(f'<span class="cpt-b off" title="준비 중"><i>{ic}</i><b>{lb}</b><small>준비 중</small></span>');continue
        stt=TST.get(k,'📋');side.append(f'<a class="cpt-b" href="#{k}" data-tab="{k}" style="--tc:{col}"><i>{ic}</i><b>{lb}</b><small class="cn"></small><em class="tst" title="{TSTN[stt]}">{stt}</em></a>')
        _in=(intro or {}).get(k);_ia=(' data-intro="'+esc(_in)+'"') if _in else ''
        body.append(f'<div class="sec cpt" id="t-{k}" data-tab="{k}" data-lb="{ic} {lb}" style="--tc:{col}"{_ia}>\n{h}\n</div>')
    if xtab:side.append(xtab)   # 12/6 럭키: 맨 끝 바로가기 칸 (비밀 주문)
    return f'''<div class="cp"><div class="cphead"><span class="cpi">{icon}</span><h1>{name}</h1><span class="cpn"></span><span class="cpc"></span></div>
{top}
<div class="cpw"><nav class="cpside" aria-label="DLC">{''.join(side)}</nav><div class="cpbody"{(' '+wrap) if wrap else ''}>{''.join(body)}</div></div></div>'''
RSEN={'ms':'Legacy of the Moonspell','fs':'Tides of the Foscari','em':'Emergency Meeting','og':'Operation Guns','cv':'Ode to Castlevania','ed':'Emerald Diorama','ac':'Ante Chamber','bm':'Legacy of the Bloodmoon'}   # 12/25 제이: 스팀 DLC 이름 (PC는 스팀에서 DLC 켜고 끔)
RSAPP={'ms':2230760,'fs':2313550,'em':2690330,'og':2887680,'cv':3210350,'ed':3451100,'ac':3929770,'bm':4781330}   # 12/25 제이: 카드 배경 = 스팀 DLC 배너 (홈 배너랑 같은 그림)
def _mlist(ob,tiled):   # 12/25 제이: 같은 이름 번호 핀은 한 줄로 (①~⑤ 긴급사태 발판)
    out=[];seen=set()
    for o in sorted(ob,key=_mord):
        if o.get('_no'):
            n=o.get('n','')
            if n in seen:continue
            seen.add(n);g=[x['_no'] for x in ob if x.get('_no') and x.get('n','')==n]
            out.append(f'<li><b class="bno">{g[0]}{"~"+g[-1] if len(g)>1 else ""}</b> {esc(n)}</li>');continue
        k=('r',o.get('n',''),o.get('i'))   # 12/25 제이: 같은 이름·아이콘은 한 줄만 (라이케움 관 21개 · 매혹구 2개)
        if k in seen:continue
        seen.add(k);out.append(_mrow(o,tiled))
    return ''.join(out)
def _mord(o):   # 12/25 제이: 지도 목록 순서 = 이벤트형(관 · 번호 핀 · 지도 유물) → 새 스킬 → 메탈리오 · 반지 맨 끝
    t=o['t']
    if t in('CFF','Coffin','COFFIN_LYCA'):return 0
    if o.get('_no') or t=='ARCANACHEST':return 1
    if t.startswith('RELIC_MAP'):return 2
    if t in('LEFT','RIGHT','SILVER','GOLD'):return 9+('LEFT','RIGHT','SILVER','GOLD').index(t)
    return 5
_VID=json.loads((D/'videos.json').read_text(encoding='utf-8'))   # 12/26 제이: 영상 목록
def RSW(k,lb):   # 🧭 추천 ON/OFF (11/27 럭키: 칸마다 맨 위 · 처음엔 본편만 ON) + 바로 아래 정렬 · 찾기
    od='<span class="lord"><button type="button" data-o="game">🎮 게임 순서</button><button type="button" data-o="rec">🧭 추천 순서</button></span>'
    return f'<div class="rsw{" rsbg" if k in RSAPP else ""}" data-grp="{k}"{(f' style="--rsbg:url(https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{RSAPP[k]}/header.jpg)"') if k in RSAPP else ""}><span>🧭 <b>{lb} 추천</b>{(f'<em class="rsen">{RSEN[k]}</em>') if k in RSEN else ''}<small>켜면 위쪽 🧭 추천에 이 칸이 들어갑니다</small></span><button type="button" class="sw" role="switch" aria-checked="false" aria-label="{lb} 추천 켜기"><i></i></button></div><div class="lctl">{od}<input class="lfind" type="search" placeholder="🔍 번호·이름으로 찾기" autocomplete="off"></div>'
def GBAR(lb,n,ns=0):   # 12/6 럭키: DLC 칸 탭 줄 + 미해금만 보기 (본편 #fGrp 와 같은 모양) · 12/9 🤫 비밀 칩
    return f'<div class="fbar fgx"><button type="button" class="on" data-gx="">전체</button><button type="button" data-gx="1">{esc(lb)} {n}</button>'+(f'<button type="button" data-gx="s">🤫 비밀 {ns}</button>' if ns else '')+'<label class="only"><input type="checkbox" class="onlyLeft"> 미해금만 보기</label></div>'
_SECJ=json.loads((R/'data/vs/secrets.json').read_text(encoding='utf-8'));_DPJ=json.loads((R/'data/vs/dlc/pages.json').read_text(encoding='utf-8'))
_HINT=json.loads((R/'data/vs/secret_hints.json').read_text(encoding='utf-8'))   # 1/2 제이: 비밀 = ① 문구 → ② 해석 → ③ 공략 → ④ 나무
def hintp(i):return f'<p class="shint"><b>🔎 해석</b> {esc(_HINT[i]).replace("&quot;",chr(34))}</p>' if i in _HINT else ''
def _DRL(g):   # 12/9 제이: DLC 🤫 비밀 = 게임 수수께끼만 (주문 · 히든은 나중에)
    rows=_DPJ[g]['sec'] if g in _DPJ else next((x['rows'] for x in _SECJ if x['key']==g),[])
    return [r for r in rows if r['kind']=='riddle']
_DRD=lambda g:len(_DRL(g))
def _DSB(g):
    rd=_DRL(g)
    if not rd:return f'<!--SPLX:{g}-->'   # 12/14 제이: 비밀 페이지 → 해금 목록으로 합침 · 주문만 있는 DLC
    def row(r):
        rw=' · '.join(link_names(x) for x in r['rw'] if x!='게임 효과(모드)')
        return f'''<details class="ul" data-grp="secret" data-id="s-{esc(r['id'])}" data-type="수수께끼" data-scope="공통"><summary><input type="checkbox" aria-label="비밀 체크"><span class="tt">{esc(r['d'])}{oyeok('sec',r['id'],txt=r['d'])}</span><span class="k">🧩 수수께끼{' · 📚' if r.get('pile') else ''}</span></summary><div class="bdy">{(f"<!--CVB:{r['id']}-->") if g=='cv' else (('<p class="rw">🎁 보상 → '+rw+'</p>'+hintp(r['id'])) if rw else '')}{(f"<!--EDB:{r['id']}-->") if g=='ed' else ''}{'<p class="note">📚 켜켜히 쌓인 비밀 유물이 있어야 나옵니다</p>' if r.get('pile') else ''}<div class="advpre clpre" data-c="s-{esc(r['id'])}" hidden></div></div></details>'''   # 12/14 성 = 보상 체크 목록 + 공략 (아래 _ut 에서 채움)
    return f'<div class="secblk" data-grp="secret"><div class="lhd sh">🤫 비밀 · 🧩 수수께끼 {len(rd)}</div><!--SPL:{g}-->'+chr(10).join(row(r) for r in rd)+'</div>'
def redir(path,target,dh):
    """옛 주소 → 새 주소 (검색·링크 보존 · ?inv · #해시 그대로)"""
    f=R/'_src'/path
    if f.exists():f.unlink()
    o=R/path;o.parent.mkdir(parents=True,exist_ok=True)
    o.write_text(f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>이동 중 · LucKey's Lab</title><link rel="canonical" href="https://luckeys-lab.github.io{target}">
<meta name="robots" content="noindex"><script>location.replace('{target}'+location.search+(location.hash||'{dh}'))</script><meta http-equiv="refresh" content="0;url={target}{dh}"></head><body><a href="{target}{dh}">새 페이지로 이동</a></body></html>''',encoding='utf-8')

_LNRX=None

# 🖼️ 12/6 럭키: 해금 줄 앞 아이콘 (조건 캐릭터 · 보상 스킬) · 누르면 팝업 카드 (PC 마우스 올리면 · 폰 탭하면 크게)
_DLCN={}
for _k,_v in items.items():
    if _v.get('nl'):_DLCN[(_v.get('g'),_v['n'])]=_k
_RIC=json.loads((D/'dlc/row_icons.json').read_text(encoding='utf-8'))   # 12/6 럭키: 조건 기준 (tools/proto/rowicons.py)
def _ui(k):return f'<span class="pop uicn" data-pop="{k}" title="{esc(items[k]["n"])}"><img src="{items[k]["i"]}" alt="{esc(items[k]["n"])}" loading="lazy"></span>' if k in items and items[k].get('i') else ''
def uicons(rk,txt=''):
    gs=[]
    for g in _RIC.get(rk,[]):
        if len(g)==1 and f'class="pop cchip" data-pop="{g[0]}"' in txt:continue   # 글 속 캐릭터 박스가 있으면 앞 아이콘은 생략
        h=''.join(('<i class="uop">'+x+'</i>') if x in('+','→') else _ui(x) for x in g)
        if h.replace('<i class="uop">+</i>','').replace('<i class="uop">→</i>',''):gs.append(f'<span class="uig{" uevo" if "→" in g else ""}">{h}</span>')
    return f'<span class="uic">{"".join(gs)}</span>' if gs else ''
def rw_skills(parts,pre=('스킬','무기'),g=None):
    out=[]
    for r in parts:
        p_,_,nm=r.strip().partition(' ')
        if p_ in pre:
            k=_DLCN.get((g,nm)) if g else None
            out.append(k or name2id.get(nm) or name2id.get(nm.rstrip('.')))
    return [x for x in out if x]

# 🧍 12/7 럭키: 글 속 캐릭터 이름 → 그림 박스 [그림 이름 시작무기] · 누르면 팝업 카드 (스킨별 시작 스킬은 카드에)
_CHIPN={}
def _chipmap(g):
    if g in _CHIPN and _CHIPN[g][2]:return _CHIPN[g][:2]
    full={};short={}
    for k,v in items.items():
        if not (v.get('t','').startswith('캐릭터') and v.get('i')):continue
        if g=='b' and (v.get('nl') or not k.startswith('CH_')):continue
        if g!='b' and not (k.startswith('DC_') and v.get('g')==g):continue
        full.setdefault(v['n'],k);sp=v['n'].split(' ')[0]
        if ' ' in v['n'] and len(sp)>=2 and '&' not in v['n']:short.setdefault(sp,set()).add(k)
    m=dict(full)
    for sp,ks in short.items():
        if len(ks)==1 and sp not in m:m[sp]=next(iter(ks))
    # 게임 문구의 다른 표기 (지오바나 ↔ 지오반나 · 루치아 ↔ 루시아 …) = 조건 캐릭터가 하나인 해금 문구의 "○○로" 앞부분
    _src=[('b-'+u['id'],u['text_fix']) for u in globals().get('BU',[])]+[('ed-%d'%u['n'],u['text']) for u in U['unlocks']]+[(u['k'],u['text']) for d in globals().get('DLCU',{}).values() for u in d['rows']]
    for rk,tx in _src:
        cs=[gk[0] for gk in _RIC.get(rk,[]) if len(gk)==1 and gk[0].startswith(('CH_','DC_')) and gk[0] in items and items[gk[0]].get('i')]
        if len(cs)!=1:continue
        k=cs[0];kg='b' if k.startswith('CH_') else items[k].get('g')
        if kg!=g and not (g!='b' and kg=='b'):continue
        mm=re.match(r"^(.+?)(?:으로|로)(?: |$)",tx)
        if mm and 2<=len(mm.group(1))<=14 and mm.group(1) not in m and '아무' not in mm.group(1):m[mm.group(1)]=k
    rx=re.compile('(<[^>]+>)|('+'|'.join(map(re.escape,sorted((esc(n) for n in m),key=len,reverse=True)))+')') if m else None
    _CHIPN[g]=({esc(n):k for n,k in m.items()},rx,'BU' in globals() and 'DLCU' in globals());return _CHIPN[g][:2]
def chip(k,lb=None):   # 1/2 검수: lb = 글에 적힌 이름 그대로 (원문 유지 · 바른 이름은 아랫줄)
    it=items[k];return f'<span class="pop cchip" data-pop="{k}"><img class="cci" src="{it["i"]}" alt=""><b>{lb or esc(it["n"])}</b>'+(f'<img class="ccw" src="{it["si"]}" alt="{esc(it.get("s",""))}" title="시작 스킬: {esc(it.get("s",""))}">' if it.get('si') else '')+'</span>'
_SKRX={}
def skillify(h,g='b'):   # 12/8 럭키: 해금 문구 안 스킬 이름 앞 아이콘 (몬스터 X · 캐릭터 칩과 겹치지 않게)
    if g not in _SKRX:
        m={}
        for k,v in items.items():
            t=v.get('t','')
            if not v.get('i') or not (t.startswith('스킬') or t.startswith('진화 스킬') or t.startswith('패시브')):continue
            kg=v.get('g')
            if kg and kg!=g:continue
            if not kg and k.startswith('DW_'):continue
            if kg:m[v['n']]=k
            else:m.setdefault(v['n'],k)
        if g=='ac':m.update({'리치 로켓':'DW_LEM_PLANETS1'})   # 12/25 제이: 오역 이름도 아이콘
        if g=='og':m.update({'장벽':'DW_FB_BARRIER','수류탄':'DW_FB_GRENADE','래피드파이어':'DW_FB_RAPIDPICK','불의 무기':'DW_FB_FIREARM','칼날 석궁':'DW_FB_BLADECROSSBOW','메탈 크로우':'DW_FB_METALCLAW'})   # 12/25 제이: 오역 이름도 아이콘   # 12/25 제이: 줍는 아이템도 아이콘
        if g=='ED':m.update({'스피릿 링':'ED_EME_MAGIC1','에메랄드 황홀감':'ED_EME_WAVE'})   # 12/21 제이: 해금 문구가 다른 이름으로 부름
        ns=sorted((n for n in m if len(n)>=2),key=len,reverse=True)
        _SKRX[g]=(m,re.compile(r'(<span class="pop[^>]*>.*?</span>|<[^>]+>)|('+'|'.join(map(re.escape,ns))+')') if ns else None)
    m,rx=_SKRX[g]
    if not rx:return h
    def f(mm):
        if mm.group(1):return mm.group(1)
        st=mm.start();prev=h[st-1] if st else '';nx=h[mm.end():mm.end()+1]
        if '가'<=prev<='힣':return mm.group(0)
        if '가'<=nx<='힣' and nx not in '을를이가은는로으와과의에도만':return mm.group(0)
        if h[mm.end():mm.end()+4]==' 아르카':return mm.group(0)   # 아르카나 이름 (게임 킬러 아르카…)
        k=m[mm.group(2)];return f'<span class="pop" data-pop="{k}"><img class="ic" src="{items[k]["i"]}" alt="">{mm.group(2)}</span>'
    return rx.sub(f,h)
_BOSSTXT={'자만 자토스를 6000마리 처치하기.':'<span class="pop" data-pop="MOB_BMN_JAMAN_JATO"><img class="ic" src="/assets/vs/bm/e/bmn_jaman_jato.png" alt="">자만 자토스</span>를 6000마리 처치하기.','한 번의 플레이에서 애쉬타르, 사르곤, 신도단, 바알 처치하기.': '한 번의 플레이에서 <span class="pop b25c" data-pop="BOSS_BMN_BOSS_ASHTART"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>애쉬타르</b></span>, <span class="pop b25c" data-pop="BOSS_BMN_BOSS_SARGON"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>사르곤</b></span>, <span class="pop b25c" data-pop="BOSS_BMN_BOSS_CONGREGATION"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>신도단</b></span>, <span class="pop b25c" data-pop="BOSS_BMN_BOSS_BAALTHASAR"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>바알</b></span> 처치하기.', '붉은 달 장원에서 바알타사르 처치하기.': '붉은 달 장원에서 <span class="pop b25c" data-pop="BOSS_BMN_BOSS_BAALTHASAR"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>바알타사르</b></span> 처치하기.'}   # 12/26 제이: 블러드문 17·19 · 보스 이름 → 💀 보스 카드
def chipify(h,g='b'):
    """h = 이미 esc 된 글 (태그 안은 안 건드림) · 낱말 중간은 건너뜀"""
    if h in _BOSSTXT:return _BOSSTXT[h]   # 12/26 제이: 문장 속 보스 = 보스 카드
    return skillify(_chipify0(h,g),g)
def _chipify0(h,g='b'):
    m,rx=_chipmap(g)
    if not rx:return h
    def f(mm):
        if mm.group(1):return mm.group(1)
        st=mm.start();prev=h[st-1] if st else ''
        nx=h[mm.end():mm.end()+2]
        if ' ' not in mm.group(2) and nx[:1]==' ' and '가'<=nx[1:2]<='힣':return mm.group(0)   # 짧은 이름 + 띄고 낱말 = 다른 이름의 일부 (윈드 채찍 ≠ 캐릭터 윈드)
        if '가'<=nx[:1]<='힣' and nx[:1] not in '을를이가은는와과로으의에도만랑께':return mm.group(0)   # 12/26 제이: 이름 뒤에 낱말이 붙음 = 다른 낱말 (자만 자토+스 · 아르카+나 · 가면+무도회)
        af=h[mm.end():mm.end()+4];bf=h[max(0,st-5):st]
        if re.match(r' \d',af) or af.startswith('의 탑') or bf.endswith('꼭두각시 '):return mm.group(0)   # 1/2 검수: 스페이스 54 · 갈로의 탑 · 꼭두각시 마스터 = 캐릭터 아님
        return mm.group(0) if '가'<=prev<='힣' else chip(m[mm.group(2)],mm.group(2))
    return rx.sub(f,h)
_POPCH=re.compile(r'<span class="pop" data-pop="(CH_[A-Z0-9_]+|DC_[A-Z0-9_]+)">([^<]*)</span>')
def popchips(h):return _POPCH.sub(lambda mm:chip(mm.group(1)) if mm.group(1) in items and items[mm.group(1)].get('i') else mm.group(0),h)
# 12/9 제이: 오역 = 게임 원문 그대로 + 바로 아래 칸에 "오역: 원문 이름 → 컬렉션 이름"
OYEOK_N={('sec','tp_cavetroll'):[('3,000,000명의 조커','동굴 트롤 6,000마리')],('base','Survive20MinutesInSpace54'):[('스페이스 24로','스페이스 54에서')],('base','CastForbiddenBox'):[('fobiddenbox','forbiddenbox')],('base','EvolveOfGaea'):[('가에야의 시선을 진화','협동 농장에서 20분 동안 생존 (진화 아님)')],('sec','tp_draculamega'):[('전능을 증명하세요','드라큘라로 한 판에 적 10만 처치 (한글 문구가 올록스 메가 비밀과 똑같이 들어가 있음)')],('base','DefeatBatDragons'):[('박쥐 드래곤 1마리','광기의 숲의 박쥐 드래곤 (1.17부터 · 한글 문구가 옛날 그대로)')],('base','FindAntipyretic'):[('안티파이레틱','해열제')],('base','Dark_07Cannone'):[('캐노네 라도나','칸노네 라돈나')],('base','Dark_15Challenge'):[('문고라이트','달빛')],('sec','FeedTheCrows'):[('까마귀','검은 비둘기')],('sec','TrioChallenge'):[('시코바를 처치','시코바는 장애물 코스 경주로 이기기 (영어 원문: Beat Cicova at the obstacle course)')],('sec','tp_keremet'):[('2분','2명')],('sec','tp_malphas'):[('벨몬드','모리스')],('cv',55):[('트레버 벨몬드','랄프 C 벨몬드')],('cv',90):[('알버스','네이선 그레이브스')],('og',4):[('란스 빈','렌스 빈')],('og',8):[('루치아','루시아')],('og',27):[('콜로넬 바하멋','바하무트')],('bm',2):[('말리스 블러드문','맬리스 블러드문')],('base','ReachLV99WithGiovanna'):[('지오바나','지오반나')],('base','ReachLV100WithOsole'):[("오' 솔레미오","오'솔레 미오")],('cv',5):[('수룡 채찍','드래곤 워터 채찍')],('cv',17):[('재블린','투창')],('cv',63):[('조블린','투창')],('cv',20):[('수호자의 방패','수호 방패')],('cv',65):[('디스커스','원반')],('cv',92):[('시네스트로 쿠스토스','시니스트로 쿠스토스')],('og',16):[('칼날 석궁','블레이드 석궁')],('og',28):[('메탈 크로우','메탈 클로')],('og',12):[('불의 무기','총기')],('ac',9):[('리치 로켓','천체 부스터')],('ac',10):[('리치 로켓','천체 부스터')]}
def oyeok(g,n,L=None,txt=None,ch=None):
    # 1/1 제이: 오역 표기 통일 = 원문은 그대로 + 아랫줄 "↳ 🔤 바른 이름: 고친 문장" (아이콘 · ADV와 같은 모양)
    L=L or OYEOK_N.get((g,n))
    if not L:return ''
    import html as _h
    txt=_h.unescape(txt) if txt else txt
    if txt and all(a in txt for a,_ in L) and not any('(' in b or len(b)>18 for _,b in L):   # 설명형(괄호 · 긴 말)은 짧게 "원문 → 바른 말"
        fx=txt
        for a,b in L:
            jb=(ord(b[-1])-0xAC00)%28 if '가'<=b[-1]<='힣' else 0
            i=fx.find(a);fx=fx[:i]+'\x01'+fx[i+len(a):]
            fx=re.sub('\x01(을|를|이|가|은|는|과|와|으로|로)',lambda m:'\x01'+(('으로' if jb and jb!=8 else '로') if m.group(1) in('으로','로') else {'을':'을를','를':'을를','이':'이가','가':'이가','은':'은는','는':'은는','과':'과와','와':'과와'}[m.group(1)][0 if jb else 1]),fx)
            fx=fx.replace('\x01',b,1)
        return '<small class="oyk">↳ 🔤 바른 이름: '+(ch(fx) if ch else esc(fx))+'</small>'
    return '<small class="oyk">↳ 🔤 '+('바른 뜻' if any('(' in b or len(b)>18 for _,b in L) else '바른 이름')+': '+' · '.join(f'{esc(a)} → <b>{esc(b)}</b>' for a,b in L)+'</small>'
def dlc_rw(x,g):
    """12/8 럭키: DLC 보상은 그 DLC 이름 전체로 먼저 (연금술 채찍 ≠ 본편 채찍) · 아이콘은 이름 앞"""
    p_,_,nm=x.partition(' ');k=_DLCN.get((g,nm))
    if not k:return link_names(x)
    ic=items[k].get('i');return esc(p_)+' '+f'<span class="pop" data-pop="{k}">'+(f'<img class="ic" src="{ic}" alt="">' if ic else '')+esc(nm)+'</span>'
def link_names(text):
    """긴 이름부터 한 번에 찾기 · 이미 링크된 글자는 다시 안 건드림 (11/30 유리 가면 → 가면 쪼개짐 고침)"""
    global _LNRX
    if _LNRX is None:
        ns=sorted((n for n in name2id if len(n)>=2),key=len,reverse=True)
        _LNRX=re.compile('|'.join(map(re.escape,sorted(SKIPW+ns,key=len,reverse=True))))
    out=[];i=0;seen=set()
    for m in _LNRX.finditer(text):
        out.append(esc(text[i:m.start()]));n=m.group(0)
        mid=m.start()>0 and '가'<=text[m.start()-1]<='힣'   # 12/4: 낱말 중간(다가가면 → 가면) = 이름 아님
        out.append(esc(n) if (mid or n in seen or n in SKIPW) else pop(n));seen.add(n) if not mid else None;i=m.end()
    out.append(esc(text[i:]));return ''.join(out)

# ---------- 디오라마 해금 ----------
U=json.loads((D/'ed/unlocks.json').read_text(encoding='utf-8'))

# 먼저 필요한 해금 (게임처럼 숨기기) · need = [[OR 키들], ...] (AND)
def _needinfo():
    m={}
    for i,u in enumerate(json.load(open(R/'data/vs/base_unlocks.json')),1):m['b-'+u['id']]=(i,u['reward'] if isinstance(u['reward'],list) else [u['reward']])
    for u in json.load(open(R/'data/vs/ed/unlocks.json'))['unlocks']:m['ed-%d'%u['n']]=(('💎%d'%u['n']),[u['reward']])
    return m
DLCU=json.loads((D/'dlc/unlocks.json').read_text(encoding='utf-8'))   # 11/27 · tools/proto/dlcall.py
for _g in DLCU.values():   # 12/23 제이: 원문에 '지도'가 빠진 지도 줄 = 원문 그대로 + 🗺 지도 따로 (포스카리 22)
    for _r in _g['rows']:
        if any('지도' in _x for _x in _r.get('rw',[])) and '지도' not in _r['text']:_r['text']+=' · 🗺 지도'
for _g in DLCU.values():   # 12/25 제이: 빡빡한 하이웨이 스테이지는 9번(C-U-레이저 진화)이 염 (stageToUnlock FB_HIGHWAY) → 10번 관은 9번 다음
    for _r in _g['rows']:
        if _r['k']=='og-FB_10_Find__Coffin' and ['og-FB_09_EvolveLaser'] not in _r.setdefault('need',[]):_r['need'].append(['og-FB_09_EvolveLaser'])
for _r in DLCU['cv']['rows']:   # 1/2: 흑단석과 진홍석 = 레기온이 떨굼 · 비밀 유물보다 먼저 얻어짐 (세이브) → 블랙 디스크만 먼저
    if _r['k']=='cv-TP_Relic_EbonyCrimsonStone':_r['need']=[['cv-TP_Relic_BlackDisk']]
    if _r['k']=='cv-TP_Relic_LibrarianCard':_r['need']=[['cv-TP_Relic_PileOfSecrets']]
NEEDI=_needinfo()
# 💡 본편 공략 한 줄 (확인된 것만 · 11/27)
_BATD='📍 박쥐 드래곤 나오는 곳: <a href="/vs/map.html#m-forest"><b>광기의 숲</b></a> 위쪽 가운데 · <b>일 몰리제</b> 위쪽 · 일시정지 지도에 <b>?</b> 표시가 있어서 찾기 쉬움'   # 12/7
BTIP={'BuyGlassMask':['🛒 <a href="/vs/map.html#m-sinking"><b>달빛</b></a> 시작에서 <b>9시(왼쪽)로 한참</b> 달리면 상인 크산티아 (1분 반쯤 · 럭키 확인) · <b>10,000골드</b> · 달빛은 <a href="#b-Unlock4Hypers">#77</a>(하이퍼 4개)로 열림<a class="ucrop wide" href="/assets/vs/u/moon_merchant.jpg"><img src="/assets/vs/u/moon_merchant.jpg" alt="달빛 상인 크산티아" loading="lazy"></a>','⚠ 상인 창을 닫으면 그 판에선 상인이 사라집니다 → 살 건 한 번에 · 사면 모든 스테이지에 상인이 나옵니다'],
      'FindYellowSign':['📍 <b>달빛</b>에서 15분 → 트리나크리아 보스 → <b>Holy Forbidden</b>으로 이동 → 거기서 획득','⚠ 시간 제한 켜고 · 비밀 캐릭터 말고 · 노란색 신호를 얻을 때까지 15분마다 다시 보내집니다','🏃 추천: <b>이동 속도 빠르고 잘 안 죽는 캐릭터</b>로 달리기 · 예: <span class="pop" data-pop="CH_CROCI">크로치 프리토</span> (이속 +30% · 부활 +1) · 럭키 추천','🔁 가다 죽어도 괜찮음 · 한 번 들어간 뒤엔 스테이지 선택에 <b>Hidden Ground</b>(Holy Forbidden)로 떠서 바로 다시 들어감 (럭키 확인)']}
for _t,_d in DLCU.items():
    for _u in _d['rows']:NEEDI[_u['k']]=(f"{_d['name'].split(' ')[0]}{_u['n']}",_u['rw'])
def need_attr(u):
    return ' data-need="'+';'.join('|'.join(g) for g in u.get('need',[]))+'"' if u.get('need') else ''
def need_note(u,here):
    if not u.get('need'):return ''
    def one(k):
        n,rw=NEEDI[k];pre='/vs/unlocks.html'
        href=('#' if pre==here else pre+'#')+k
        return f'<a href="{href}">#{n}</a> {esc(" · ".join(rw))}'
    return '<p class="need">🔒 먼저: '+' 그리고 '.join(' 또는 '.join(one(k) for k in g) for g in u['need'])+'</p>'


# 🦇 12/8 럭키: 캐슬 보스 처치 해금 공략 = 구역 · 출발 포탈 · 길 지도 조각 (tools/proto/cvzonemap.py → assets/vs/cv/u/zN_bNN.jpg)
_CVM2=json.loads((R/'data/vs/cv/map.json').read_text(encoding='utf-8'));_CVZ2=json.loads((R/'data/vs/cv/zones.json').read_text(encoding='utf-8'))['zones']
_CVZ7=json.loads((R/'data/vs/cv/zones7.json').read_text(encoding='utf-8'))['zones'];_ZM7=json.loads((R/'data/vs/cv/zmap.json').read_text(encoding='utf-8'))['zones']
_BUL={3:4,4:5,6:6,12:12,13:8,21:3,22:7,23:9,24:12,25:20,26:16,27:14,29:30,30:18,31:25}   # 해금 번호 → 보스 번호 · 1/2 유물 3개 = 보스가 떨굼 (위키 · 세이브 순서와 맞음)
CVBDROP={'TP_EARTH1':2,'TP_ICE1':13,'TP_WIND1':11,'TP_ELEC1':19,'TP_ACID1':17,'TP_EVIL1':23,'TP_HOLY1':15}   # 12/9 보스 드랍 무기 (위키 · 게임 데이터엔 없음) · 뼈는 모름
_GKN={'T1':'종마 게이트','T2':'스콜피온 게이트','T3':'카프라 게이트','T4':'킹스 게이트','T5':'거대 뱀 게이트','T6':'비스트 게이트','BD':'블랙 디스크','PS':'켜켜이 쌓인 비밀'}
_GST=['T1','T2','T3','T4','BD','T6','T5','PS']   # 12/10 제이: 진행 순 (블랙 디스크 → 거대 뱀·비스트 → 비밀)
def _z7need(z,ph=0):   # 12/10 제이: 구역 조건 = 7구역 하나 (data/vs/cv/zones7.json need) + 단계(ph)
    zz=next((x for x in _CVZ7 if x['z']==z),{'need':[]});return sorted(set(zz['need']+(['BD'] if ph==1 else ['PS'] if ph==2 else [])),key=_GST.index)
def _z7txt(z,ph=0):n=_z7need(z,ph);return _GKN[n[-1]]+' 이후' if n else '처음부터'
_CB7={b['no']:b for b in _CVM2['bosses']};_Z7={n:z['z'] for z in _CVZ7 for n in z['bosses']}
def _bdtip(u):   # 12/9 제이: 해금 문구에 보스 드랍 무기 → 드랍하는 보스 · 구역 지도
    out=[]
    for w,n in CVBDROP.items():
        it=items.get('DW_'+w) or items.get(w)
        if it and it['n'] in u['text']:
            z=_Z7[n];f=f'assets/vs/cv/u/z{z}_b{n:02d}.jpg'
            out.append(f'🎁 <span class="pop" data-pop="{"DW_"+w if "DW_"+w in items else w}"><img class="ic" src="{it.get("i","")}" alt="">{esc(it["n"])}</span> 드랍 ← <b>{n}번 {esc(_CB7[n]["n"])}</b><br>📍 <a href="/vs/map.html#cz{z}"><b>{z-1}구역</b></a> · 🌀 <b>{esc(_ZM7[z-1]["from"])}</b>에서 출발 → <b>{n}번 {esc(_CB7[n]["n"])}</b>'
                +(f'<a class="ucrop wide" href="/vs/map.html#cz{z}"><img src="/{f}" alt="{esc(_CB7[n]["n"])} 위치" loading="lazy"></a>' if (R/f).exists() else ''))   # 12/9 로드맵 그림
    return out
for _b in _CVM2['bosses']:   # 12/9 제이: 지도 보스 누르면 우화집 대신 드랍템 · 해금
    _k=_b['t']
    if _k not in items:continue
    _ul=[u for u in DLCU['cv']['rows'] if _BUL.get(u['n'])==_b['no'] or (_b['n'] in u['text'] and '처치' in u['text'])]
    _dr=[x for x in [_b.get('drop')]+[w for w,n in CVBDROP.items() if n==_b['no']] if x]
    items[_k]['cbx']={'dr':[x if x in items else 'DW_'+x for x in _dr if x in items or 'DW_'+x in items],
      'ul':[[f"🦇{u['n']} "+' · '.join(u['rw']),'/vs/unlocks.html#'+u['k']] for u in _ul]}
for _k,_v in {'Survive20MinutesWithCurse':['⬆️ 메인 메뉴 → 파워업 → <b>저주</b>를 1단계 올리고 출발 (+10%)'],
 'ObtainAllRelics':['📜 이 유물 10개를 다 모으면 됨 → <a href="#b-FindGrimoire">그림 그리모어</a> · <a href="#b-FindMagicBanger">매직 뱅어</a> · <a href="#b-FindMilkyWayMap">은하수 지도</a> · <a href="#b-FindGouda">괴물 도감</a> · <a href="#b-FindSorceressTears">마녀의 눈물</a> · <a href="#b-FindRandomazzo">란도마조</a> · <a href="#b-BuyGlassMask">유리 가면</a> · <a href="#b-FindYellowSign">노란색 신호</a> · <a href="#b-FindForbiddenScroll">모르베인의 금지된 두루마리</a> · <a href="#b-FindGGospel">위대한 복음</a>'],
 'EvolveAll':['✨ <a href="/vs/evo.html"><b>진화 페이지</b></a>에서 아직 안 만든 진화 확인 → 기본 진화 · 합체 진화 전부 · 여러 판 나눠서 해도 됨'],
 'CompleteCollection':['📦 게임 컬렉션 화면에서 ? 칸 확인 → 대부분 아직 안 만든 <a href="/vs/evo.html"><b>진화</b></a>','🎆 마지막 칸은 보통 <b>위대한 기념제</b> → 얻은 판에서 직접 집어야 칸이 참'],
 'See50Items':['📦 새 스킬 · 패시브 · 유물 · 진화를 얻을 때마다 한 칸 → 따로 안 해도 하다 보면 됨'],
 'Recover1000HP':['🍗 치킨 · 붉은 심장으로 회복 → 여러 판 합쳐서'],'Earn5000CoinsInASingleRun':['💰 돌가면(탐욕)을 들고 금화 · 상자 챙기기']}.items():BTIP.setdefault(_k,[]).extend(_v)
DTIP={}
DTIP['ms-MOON17_EvolveBubbles']=['<span class="pop" data-pop="DW_BUBBLES"><img class="ic" src="/assets/vs/dlc/ms/w_bubbles.png" alt="">밀레 볼레 블루</span> 얻기 · 🛒 상인 1000골드 · 🍬 사탕 상자에서도 나옴']   # 12/22 제이: 상인이 팖 · 미앙 판 사탕 상자에서도
_LUN='👤 스피리토소 → 📍 바닥 드롭'
for _k in ['fs-FOSC03_GetStreamToLevel6','fs-FOSC04_GetStrikeToLevel6','fs-FOSC05_UniteSpells']:DTIP[_k]=['👤 엘리노어 → Lv10 <span class="pop" data-pop="DW_SPELL_STREAM"><img class="ic" src="/assets/vs/dlc/fs/w_spell_stream.png" alt="">유창본</span> · Lv20 <span class="pop" data-pop="DW_SPELL_STRIKE"><img class="ic" src="/assets/vs/dlc/fs/w_spell_strike.png" alt="">전능본</span>']   # 12/23 제이: 엘리노어 고유 능력 = 레벨 보상
DTIP['ms-MOON24_FindPearlMagatama']=['👤 게코진 → 시작부터 들고 있음']   # 12/22 제이
for _k in ['ms-MOON19_GetLunarMightToLevel6','ms-MOON20_GetLunarBightToLevel6','ms-MOON21_GetLunarSightToLevel6','ms-MOON22_UniteLunarWeapons']:DTIP[_k]=[_LUN]
DTIP['fs-FOSC10_BreakSeal1']=['👤 케이타 → 🔵 호수의 봉인 (요정의 호수)','<a class="mmap" href="/vs/map.html#m-foscari" title="지도"><img src="/assets/vs/map/d/fs1.png" alt="Foscari 호수 지도" loading="lazy"><span class="mp hit" style="left:85.9%;top:16.2%">🔵</span><i>📍 Foscari 호수</i></a>']   # 12/23 제이: 봉인 지도
DTIP['fs-FOSC11_BreakSeal2']=['👤 마루토 → 🔵 심연의 봉인','<a class="mmap" href="/vs/map.html#m-foscari2" title="지도"><img src="/assets/vs/map/d/fs2.png" alt="Foscari 심연 지도" loading="lazy"><span class="mp hit" style="left:51.4%;top:73.6%">🔵</span><i>📍 Foscari 심연</i></a>']
DTIP['fs-FOSC12_BreakSeal3']=['👤 엘리노어 → 🔵 추방자의 봉인','<a class="mmap" href="/vs/map.html#m-foscari2" title="지도"><img src="/assets/vs/map/d/fs2.png" alt="Foscari 심연 지도" loading="lazy"><span class="mp hit" style="left:35.2%;top:12.3%">🔵</span><i>📍 Foscari 심연</i></a>']
DTIP['fs-FOSC19_Defeat6kHorror']=['📍 Foscari 심연 → ⏱ 일정 시간마다 떼로 나옴 → <a href="/vs/bestiary.html#fs"><img class="ic" src="/assets/vs/fs/e/fs_rotghoul.png" alt="">부패 구울</a>']   # 12/24 제이: 봉인 상관없이 주기적으로 떼로 · 12/23: 게임 소스 웨이브 (0·1·5·6·9·10·13·23분)
DTIP['fs-FOSC21_DefeatBossAbyss']=['📍 Foscari 심연 → 🔵 봉인 깨면 <a href="/vs/bestiary.html#fs">제네비</a> 등장 → 처치 · ❤️ 부활 챙겨 가기',DTIP['fs-FOSC11_BreakSeal2'][1].replace('>🔵</span>','><img class=\"ic\" src=\"/assets/vs/cv/boss_skull.png\" alt=\"\"></span>')]   # 12/24 제이: 봉인석 깨지면서 제네비 나옴 → 이벤트 중 처치
DTIP['em-CHAL17_Defeat6000Cute']=['💀 <b>호옥시나</b> = 쓰레기통 · 장난감 블록 · 치킨 너겟 · 눈덩이로 위장한 적 · 폴루스 맵 곳곳에 깔림 · <b>가까이 가야 공격됨</b> · 🟡 여러 판 합쳐서 6000','핀핫 & 콜드리니 · 우주 유령은 안 셈']   # 1/1 제이: 인터넷 공략은 반만 맞음 → 게임 데이터(CHAL_SUS) 기준
DTIP['em-CHAL19_DefeatBoss25']=['⏱ 25분 스테이지 보스 · ❤️ 체력 = 내 레벨 비례 · ❄️ 빙결 · 묵주 안 통함 → 화력 갖추고 일찍 잡기']   # 12/24 제이: 40분 버텨도 못 잡음 · 25분 🟡 (줄 이름 DefeatBoss25)
DTIP['og-FB_29_DefeatBoss']=['⏱ 25분 스테이지 보스']   # 12/25 소스 stageData FB_GALUGA 25분 BOSS_FB_TAKA
_DISK=['🛒 <a href="/vs/map.html#m-sinking"><b>달빛</b></a> → 시작에서 9시(왼쪽)로 한참(1분 반쯤) → 상인 <b>크산티아</b> → 디스크 구매 · 💰 <b>50,000골드</b> 모아서 가기 · 달빛 = <a href="/vs/unlocks.html#b-Unlock4Hypers">본편 #77</a>(하이퍼 4개)<a class="ucrop wide" href="/assets/vs/u/moon_merchant.jpg"><img src="/assets/vs/u/moon_merchant.jpg" alt="달빛 상인 크산티아" loading="lazy"></a>','⚠ 상인 창을 닫으면 그 판에선 사라짐 → 살 건 한 번에']   # 12/25 제이: DLC 디스크 (조커 · 에메랄드)
DTIP['ac-LEM_FindJokerDisc']=list(_DISK)
_SAB='🔧 <span class="pop in" data-pop="DW_LEM_ACC_SABOTEUR"><img class="ic" src="/assets/vs/dlc/ac/w_lem_acc_saboteur.png" alt="">외부 방해자</span> <b>만렙</b> 필요 (메탈리오·반지처럼) → 무기에 흡수되며 진화 · 다른 무기도 하려면 다시 뽑아서 만렙'   # 12/26 제이 확인
for _k in ['ac-LEM_EvolveInfernolatro','ac-LEM_EvolveFibonacci','ac-LEM_EvolveGrosMichel','ac-LEM_EvolveRichRocket']:DTIP[_k]=[_SAB]
DTIP['ac-LEM_DefeatBoss']=['⏱ 25분 스테이지 보스 · 크림슨 하트']   # 12/25 제이
DTIP['og-FB_10_Find__Coffin']=['🗺 지도로 관 위치 보면서 가기 → 가까워지면 천천히 · 지나치면 다시 시작','🧲 뒤로 못 가니까 자석 필수 · 진화한 펜신 파차 있으면 상인 빼고 다 끌어옴']   # 12/25 제이: 하이웨이 팁
DTIP['og-FB_26_DefeatSpecial']=['⏱ 27분 경고 → 📍 네오 시티 북동쪽 건물 → 🔴 붉은 발판 밟기 → 💀 빅 퍼즈','<a class="mmap" href="/vs/map.html#m-fb_galuga" title="지도"><img src="/assets/vs/map/d/og1.png" alt="네오 갈루가 지도" loading="lazy"><span class="mp hit" style="left:61.1%;top:15.3%"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""></span><i>🔴 붉은 발판</i></a>']   # 12/25 제이: 빅 퍼즈 가는 길 · 발판 = 맵 데이터 BossPlateSpawn
DTIP['fs-FOSC20_DefeatBossLake']=['⏱ 25분 스테이지 보스 → <img class="ic" src="/assets/vs/cv/boss_skull.png" alt="">가에야의 아바타 처치']   # 12/23 제이
DTIP['fs-FOSC22_FindMap_Foscari']=['📍 숨겨진 입구 안']   # 12/23 제이: 지도는 숨겨진 입구에
DTIP['fs-FOSC18_Defeat6kFairy']=['📍 요정의 호수 아래 숨겨진 입구 → <a href="/vs/bestiary.html#fs"><img class="ic" src="/assets/vs/fs/e/fs_cake.png" alt="">애벌레 새미</a>',
 '<a class="mmap" href="/vs/map.html#m-foscari" title="지도"><img src="/assets/vs/map/d/fs1.png" alt="Foscari 호수 지도" loading="lazy"><span class="mp hit" style="left:87.4%;top:32.1%"><img class="ic" src="/assets/vs/fs/e/fs_cake.png" alt=""></span><i>📍 Foscari 호수</i></a>']   # 12/23 제이 블로그 지도 보고 자리 찍음
DTIP['ms-MOON16_DefeatBossRuins']=['⏱ 25분 스테이지 보스 → <img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><a href="/vs/bestiary.html#ms"><img class="ic" src="/assets/vs/ms/e/ms_orochimario.png" alt="">오로치마리오</a> 처치']   # 12/22 제이: 위키 확인 · 25분 보스 · 1판 그대로

# ⏱ 12/25 제이: 25분 보스 카드 (DLC 공통) · 줄의 "⏱ 25분 스테이지 보스"를 누르면 팝업 · 소스 stageData minute 25 bosses
DTIP['bm-BMN21_DefeatBaal']=['📍 시작에서 9시 방향 → 🌀 순간이동 타기 → 복도처럼 생긴 맨 위층 → 바알타사르']   # 12/26 제이 확인 (정확한 자리는 일시정지 지도 캡처 받으면 해골)
DTIP['bm-BMN19_DefeatAllBosses']=['💀 한 판에 보스 4마리 다 처치','<a class="mmap" href="/vs/map.html#m-bmn_bloodmoon" title="지도"><img src="/assets/vs/map/d/bm.png" alt="붉은 달 장원 지도" loading="lazy"><span class="mp hit" style="left:66.1%;top:42.7%"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>애쉬타르</b></span><span class="mp hit" style="left:59.2%;top:9.3%"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>사르곤</b></span><span class="mp hit" style="left:20.5%;top:30.9%"><img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><b>신도단</b></span></a>']   # 12/26 제이: 보스마다 위치 (게임 BossSpawn)
_B25=[('ms-MOON16_DefeatBossRuins','ms','MS_OROCHIMARIO','문스펠산',''),('fs-FOSC20_DefeatBossLake','fs','FS_BOSS_AGAEA','Foscari 호수',''),
      ('em-CHAL19_DefeatBoss25','em','CHAL_ANIMEXXL','Polus 레플리카','🔥 화력 갖추고 일찍 잡기 · 🃏 아르카나 게임 킬러로 레벨 낮게 유지하면 체력도 낮아짐 🟡'),('og-FB_29_DefeatBoss','og','BOSS_FB_TAKA','갈루가 정글',''),
      ('ac-LEM_DefeatBoss','ac','LEM_BOSS_CRIMSONHEART','안테 챔버',''),('bm-BMN24_25MinuteBoss','bm','BMN_LAMASHTU','붉은 달 장원','')]
_B25G={'ms':'🌙 문스펠','fs':'🌊 포스카리','em':'🚀 긴급회의','og':'🔫 작전 총기','ac':'🏛️ 안테 챔버','bm':'🌕 블러드문'}
_DBE0=json.loads((D/'dlc/bestiary.json').read_text(encoding='utf-8'))

items['MOB_BMN_JAMAN_JATO']={'n':'자만 자토','t':'👾 몹 · 🌕 블러드문','d':'','i':'/assets/vs/bm/e/bmn_jaman_jato.png','b25':{'tm':'','st':'붉은 달 장원 · 맵 전체에 떼로','hp':'','im':[],'tip':'순찰 · 떼 형태도 같이 셈','l':'/vs/bestiary.html#bm'}}   # 12/26 제이: 16번 자만 자토스 = 몹
for _e,_st in [('BMN_BOSS_ASHTART','붉은 달 장원'),('BMN_BOSS_SARGON','붉은 달 장원'),('BMN_BOSS_CONGREGATION','붉은 달 장원'),('BMN_BOSS_BAALTHASAR','붉은 달 장원')]:   # 12/26 제이: 블러드문 보스 카드
    _b=next((b for G in _DBE0.values() for b in G if b['id']==_e),None)
    if not _b:continue
    _r=_b.get('res',{});_im=[]
    if _r.get('Freeze',0)>=1:_im.append('❄️ 빙결')
    if _r.get('Rosary'):_im.append('📿 묵주')
    if _r.get('Debuffs'):_im.append('🌀 디버프')
    if _r.get('Defang'):_im.append('🟡 무력화(Defang)')
    items['BOSS_'+_e]={'n':_b['n'],'t':'💀 보스 · 🌕 블러드문','d':'','i':_b['i'],'b25':{'tm':'','st':_st,'hp':('내 레벨 × '+str(_b['hp'])) if _b.get('hpxlv') else '','im':_im,'tip':'','l':'/vs/bestiary.html#bm'}}
for _k,_g,_e,_st,_tip in _B25:
    _b=next((b for G in _DBE0.values() for b in G if b['id']==_e),None)
    if not _b:continue
    _r=_b.get('res',{});_im=[]
    if _r.get('Freeze',0)>=1:_im.append('❄️ 빙결')
    if _r.get('Rosary'):_im.append('📿 묵주')
    if _r.get('Debuffs'):_im.append('🌀 디버프')
    if _r.get('Defang'):_im.append('🟡 무력화(Defang)')
    items['B25_'+_e]={'n':_b['n'],'t':'⏱ 25분 보스 · '+_B25G[_g],'d':'','i':_b['i'],'b25':{'st':_st,'hp':('내 레벨 × '+str(_b['hp'])) if _b.get('hpxlv') else '','im':_im,'tip':_tip,'l':'/vs/bestiary.html#'+_g}}
    _old=[x for x in (DTIP.get(_k) or []) if '25분' not in x] if isinstance(DTIP.get(_k),list) else []
    DTIP[_k]=['<span class="pop b25c" data-pop="B25_'+_e+'"><img class="ic" src="'+_b['i']+'" alt="">⏱ 25분 보스 · <b>'+_b['n']+'</b></span>']+_old
# 12/16 제이: 캐슬 98~102 "라인 전부 진화" = 누적 · 라인별 재료 → 진화 + 체크 목록 (세이브 = CollectedWeapons · 키 ev:진화무기)
_LNM=json.loads((D/'dlc/dx_meta.json').read_text(encoding='utf-8'))['line']
_LNB={'cv-TP_Selector_CoatOfArms':['WHIP','AXE','CROSS','KNIFE','HOLYWATER','HOLYBOOK','DIAMOND','LIGHTNING']}   # 16 = 본편 8 + 캐슬 8 (영문 "all 16 vampire killing tool lines")
_LNK=('cv-TP_Selector_MorningStar','cv-TP_Selector_SpectralSword','cv-TP_Selector_Spellbook','cv-TP_Selector_Diabologue','cv-TP_Selector_CoatOfArms')
def _ik(w):return 'DW_'+w if 'DW_'+w in items else w
def _lnbox(k):
    if k not in _LNK:return ''
    ws=[_ik(w) for w in _LNB.get(k,[])+_LNM.get(k,[])];rows,seen=[],set()
    for w in ws:
        r=next(((p,t) for p,t in _EVREC if w in p and t in items),None)
        if not r or r[1] in seen:continue
        seen.add(r[1]);p,t=r
        ic=lambda x:f'<span class="pop" data-pop="{x}">'+(f'<img class="ic" src="{items[x]["i"]}" alt="">' if items[x].get('i') else '')+f'{esc(items[x]["n"])}</span>'
        raw=t[3:] if t.startswith('DW_') else t
        rows.append(f'<li><label><input type="checkbox" class="swk" data-k="ev:{raw}"> '+' + '.join(ic(x) for x in p if x in items)+f' → <b>{ic(t)}</b></label></li>')
    if not rows:return ''
    return f'<div class="swl" data-n="{len(rows)}"><p class="rw">✨ 진화할 라인 <b class="swc">0 / {len(rows)}</b> · 여러 판 나눠서 해도 됩니다</p><ul>{"".join(rows)}</ul></div>'
_FTW=['DW_TP_SAVROG_WEAPON2','DW_TP_NEUTRON_WEAPON2','DW_TP_HYDROSTORM2','DW_TP_GRANDCROSS2','DW_TP_DARKRIFT2']   # 12/20 제이: 페이크 트리오 = 사서 무기 연합 진화 체크 목록 (세이브 ev: 자동 체크)
def _ftbox():
    rows=[]
    ic=lambda x:f'<span class="pop" data-pop="{x}">'+(f'<img class="ic" src="{items[x]["i"]}" alt="">' if items[x].get('i') else '')+f'{esc(items[x]["n"])}</span>'
    for t in _FTW:
        r=next((p for p,tt in _EVREC if tt==t),None)
        if not r:continue
        rows.append(f'<li><label><input type="checkbox" class="swk" data-k="ev:{t[3:]}"> '+' + '.join(ic(x) for x in r if x in items)+f' → <b>{ic(t)}</b></label></li>')
    return f'<div class="swl" data-n="{len(rows)}"><p class="rw">✨ 연합 진화 <b class="swc">0 / {len(rows)}</b> · 여러 판 나눠서 해도 됩니다</p><ul>{"".join(rows)}</ul></div>'
# 12/12 제이 스샷 공략 (해금 목록 줄 펼치면 · 추천 창엔 안 넣음 = 무거움) · assets/vs/cv/g
DGAL={'cv-TP_Relic_BlackDisk':('📖 페이지 1 마지막 · 데스 결투',[
  ('death_01','리히터로 4구역 왕좌의 방에 들어가면 드라큘라가 생존자 무리에 합류합니다.'),
  ('death_02','데스가 나타납니다.'),
  ('death_03','1단계 · 거대한 데스가 화면 위를 차지합니다. 아래쪽에 나무가 있습니다.'),
  ('death_04','큰 낫에 한 번은 쓰러지지만 한 번 되살아납니다. 낫이 다시 올 때 아래 나무로 가면 나무와 낫이 부딪혀 함께 사라집니다.'),
  ('death_05','2단계 · 우주 공간으로 바뀌고 능력을 모두 잃습니다.'),
  ('death_06','시간이 지나면서 디렉터의 조각 7개를 하나씩 다시 얻습니다. 동료들도 하나씩 참전합니다.'),
  ('death_07','모두 함께 데스를 처치하면 엔딩입니다.'),
  ('death_08','블랙 디스크를 얻고, 캐릭터 선택 화면에 다음 캐릭터들이 실루엣으로 추가됩니다.')])}
def dgal(k):
    g=DGAL.get(k)
    if not g:return ''
    return f'<div class="gshot"><p class="gst">{g[0]}</p>'+''.join(f'<figure><img loading="lazy" src="/assets/vs/cv/g/{f}.jpg" alt="{esc(c)}"><figcaption>{i}. {esc(c)}</figcaption></figure>' for i,(f,c) in enumerate(g[1],1))+'</div>'
# 12/12 제이 플레이로 확인한 해금 팁 (짧게 · 습니다체)
for _k,_t in {'cv-TP_Maria_unlock':'💡 무한 모드를 끄고 샤노아 · 쥬스트로 각각 30분 (사신에게 죽으면 완료)',
              'cv-TP_Richter_EvoBeasts':'💡 아이언 실드 + 파마산 보호구 → 수호 방패 · 리히터가 해금되면 다음은 <a href="#cv-TP_Relic_BlackDisk">27 데스 결투</a>',
              'cv-TP_Selector_FamiliarForge':'💡 블랙 디스크 전: 헥터로 레벨 10 (고유 능력 = 10레벨마다 사역마)'}.items():DTIP.setdefault(_k,[]).append(_t)
_LT='🎁 촛대 · 화로 같은 <b>빛나는 물건</b>을 부수면 가끔 나옴 · 🍀 <b>행운</b>이 높을수록 잘 나옴 · 여러 판 합쳐서'
# 1/2 06:31 제이: 작전 총기 소모품 = 하늘을 지나가는 캡슐을 잡으면 떨어짐 (원본 FB_CAPSULE_EVENT · 갈루가 14번 · 하이웨이 1분마다) · 맵 파일의 자리는 판마다 바뀌어서 지도에 안 찍음 (11/18 게임 확인)
items['FB_CAPSULE']={'n':'캡슐','t':'하늘을 나는 물건 · 🔫 작전 총기','d':'하늘을 날아다님 · 맞히면 장벽 · 래피드파이어 · 수류탄 같은 소모품이 떨어짐 · 넓게 때리는 무기가 좋음','i':'/assets/vs/dlc/og/fb_capsule.png','g':'og'}   # 1/2 제이 스샷 · 그림 = resources.assets -04-fb_capsule1
_LTG='<span class="pop" data-pop="FB_CAPSULE"><img class="ic" src="/assets/vs/dlc/og/fb_capsule.png" alt=""><b>캡슐</b></span>이 하늘을 날아다님 → 맞히면 소모품이 떨어짐 · <b>넓게 때리는 무기</b>가 좋음'
_LTG2='🛣️ <b>빡빡한 하이웨이</b>는 1분마다 지나감 (네오 갈루가는 띄엄띄엄) · 바닥에도 가끔 있는데 자리는 판마다 바뀜 · 여러 판 합쳐서'
for _k,_g in [('cv-TP_Sonia_HeartRefresh','TP_RELIC_TELEPORT1'),('cv-TP_Hector_KarmaCoins','TP_RELIC_TELEPORT2'),('cv-TP_Charlotte_Mirrors','TP_RELIC_TELEPORT3')]:
    DTIP.setdefault(_k,[]).extend([f'🚪 <span class="pop" data-pop="{_g}"><img class="ic" src="{items[_g]["i"]}" alt=""><b>{items[_g]["n"]}</b></span>를 열면 그때부터 나옴',_LT])   # 원본 유물 설명
for _k in ['og-FB_17_Find__Barrier','og-FB_20_Find__Rapid','og-FB_23_Find__Grenade']:DTIP.setdefault(_k,[]).extend([_LTG,_LTG2])
DTIP['og-FB_17_Find__Barrier'].append('✏️ 게임 글에는 7개로 나오지만 실제로는 <b>14개</b>를 모아야 열림')
DTIP['og-FB_20_Find__Rapid'].append('✏️ 게임 글에는 14개로 나오지만 실제로는 <b>21개</b>를 모아야 열림')
DTIP.setdefault('ms-MOON13_Defeat6kWater',[]).append('📍 <b>11시 얼어붙은 호수</b>에 떼로 나옴 · 6시 늪에도 조금 · 여러 판 합쳐서')   # 11/11 제이 플레이 확인
DTIP.setdefault('bm-BMN18_Defeat6000Witches',[]).append('📍 <b>황토 미로 맨 위쪽 줄</b>(눈 구역 바로 아래)에서 떼로 나옴 · 여러 판 합쳐서')   # 11/21 제이 플레이 확인
DTIP.setdefault('cv-TP_Hyper_Castle',[]).append('⏱ <b>25분</b>에 나오는 보스')
DTIP['cv-TP_Relic_LibrarianCard']=['💀 <b>트렌트</b>가 떨굼 · 얻으면 마스터 사서가 모든 스테이지에 나옴']
DTIP['cv-TP_Relic_PileOfSecrets']=['💀 <b>벨제레제벌브</b>가 떨굼 · 드라큘라를 얻고 <b>게이트를 전부 연 뒤</b>에 방이 열림']
DTIP['cv-TP_Relic_EbonyCrimsonStone']=['💀 <b>레기온 군단</b>이 떨굼']
for _u in DLCU['cv']['rows']:
    for _x in _bdtip(_u):DTIP.setdefault(_u['k'],[]).append(_x)
for _n,_b in _BUL.items():
    _u=next((u for u in DLCU['cv']['rows'] if u['n']==_n),None);_bo=next(x for x in _CVM2['bosses'] if x['no']==_b);_rt=next(x for x in _CVM2['routes'] if x['to']==_b)
    _z=next(z for z in _CVZ7 if _b in z['bosses']);_cd=_z7txt(_z['z'],_bo['ph'])   # 12/10 제이: 7구역 하나로 통일
    _rt={'fromn':_ZM7[_z['z']-1]['from']}   # 12/9 제이 7구역
    if _b==16:_rt={'fromn':'거대 뱀 게이트 포탈'}   # 12/20 제이: 엘리고르 = 비스트 게이트 주는 보스 → 🌀5 에서 초록 미로로 걸어서
    if _b==30:_rt={'fromn':'시작 자리 (아래쪽 숲)'}   # 1/2 트렌트 = 시작 자리 남쪽 숲
    _f=f'assets/vs/cv/u/z{_z["z"]}_b{_b:02d}.jpg'   # 12/8 럭키: 구역 지도 + 대상 하늘색 박스
    if not _u or not (R/_f).exists():continue
    DTIP.setdefault(_u['k'],[]).append(f'📍 <a href="/vs/map.html#cz{_z["z"]}"><b>{_z["z"]-1}구역</b></a> ({esc(_cd)}) · 🌀 <b>{esc(_rt["fromn"])}</b>에서 출발 → <b>{_b}번 {esc(_bo["n"])}</b>'
        +f'<a class="ucrop wide" href="/vs/map.html#cz{_z["z"]}"><img src="/{_f}" alt="{esc(_bo["n"])} 위치" loading="lazy"></a>')
# 📚 12/8 럭키: DLC 7개 진화 · 컬렉션 · 캐릭터 · 비밀 탭 (data/vs/dlc/pages.json ← tools/proto/dlcpages.py · 본편·디오라마와 같은 틀)
DLCP=json.loads((D/'dlc/pages.json').read_text(encoding='utf-8'))
_DUN={u['k']:(_d['name'].split(' ')[0],u['n']) for _d in DLCU.values() for u in _d['rows']}
def _dul(ks):return ' '.join(f'<a class="dul" href="/vs/unlocks.html#{k}">🔓{_DUN[k][0]}{_DUN[k][1]}</a>' for k in ks if k in _DUN)
def _dct(k,big=False):
    it=items[k];im=f'<img src="{it["i"]}" alt="" loading="lazy">' if it.get('i') else ''
    return f'<span class="ct" data-col="{k[3:] if k.startswith("DW_") else k}" data-pop="{k}">{im}<b>{esc(it["n"])}</b></span>'
_EVREC=json.loads((D/'evo_recipes.json').read_text(encoding='utf-8'))
_EVSHOWN={(tuple(sorted(e['parts'])),e['to']) for _g in DLCP for e in DLCP[_g]['evo']}
_EVBASE={e['to'] for e in json.loads((D/'evo_rows.json').read_text(encoding='utf-8'))}|{'TRIASSO3'}
def _devo(g):   # 12/14 제이: 카드에만 있던 진화(본편 진화 무기 + DLC 무기 · 합체 등)도 진화 페이지에
    def _uq(L):   # 12/16 제이: 재료 순서만 다른 같은 진화는 한 장만
        o,sn=[],set()
        for e in L:
            k=(tuple(sorted(e['parts'])),e['to'])
            if k not in sn:sn.add(k);o.append(e)
        return o
    ev=_uq(DLCP[g]['evo']);_r=lambda e:f'<div class="evr" data-evo="{e["to"]}" data-parts="{",".join(e["parts"])}">{"<i class=pl>+</i>".join(_dct(x) for x in e["parts"])}<i class="ar">→</i>{_dct(e["to"])}</div>'
    xs=[{'parts':p,'to':t} for p,t in _EVREC if t in items and items[t].get('g')==g and (tuple(sorted(p)),t) not in _EVSHOWN and all(x in items for x in p)];xs=_uq(xs)
    x2=[e for e in xs if any(x in _EVBASE for x in e['parts'])];xo=[e for e in xs if e not in x2]
    h=(f'<p class="sub">{DLCU[g]["name"]} 진화 {len(ev)} · 기본 스킬 최고 레벨 + 재료를 가진 채 보물상자</p><div class="evl">{"".join(_r(e) for e in ev)}</div>' if ev else (f'<p class="sub">{DLCU[g]["name"]}는 기본 진화 조합이 없습니다 (스킬마다 진화 방식이 달라 컬렉션 탭에서 확인)</p>' if not xs else ''))
    if x2:h+=f'<h3>2단계 진화 {len(x2)}</h3><p class="note">본편 진화 무기를 재료로 한 번 더 진화합니다</p><div class="evl">{"".join(_r(e) for e in x2)}</div>'
    if xo:h+=f'<h3>그 밖의 진화 {len(xo)}</h3><div class="evl">{"".join(_r(e) for e in xo)}</div>'
    return h
HIDW=set(json.loads((D/'hidden_w.json').read_text(encoding='utf-8')))   # 12/8 럭키: 게임 컬렉션에 없는 무기 (카드 alwaysHidden) → 맨 아래 🤫 히든
EVP=json.loads((D/'evo_parent.json').read_text(encoding='utf-8'))   # 12/8 진화 부모 (카드 evolvesFrom · evoInto · tools: dlcpages 옆에서 뽑음)
def _fams(ks):   # 12/8 럭키: 게임 순서 그대로 · 앞 박스에 부모가 있으면 같은 박스 (기본 → 진화 → 2단 진화)
    out=[]
    for k in ks:
        p=set(EVP.get(k,[]));i=len(out)
        while i>0 and p&set(out[i-1]):i-=1   # 합체 진화: 바로 앞에 붙은 재료 박스들까지 한 박스로
        if i<len(out):out[i:]=[sum(out[i:],[])+[k]]
        else:out.append([k])
    return out
def _dcol(g):
    c=DLCP[g]['col'];evt={e['to'] for e in DLCP[g]['evo']}
    _nm=lambda x:items[x['k']]['n'];_seen=[_nm(x) for x in c if x['k'][3:] not in HIDW]
    hid=[x for x in c if x['k'][3:] in HIDW and _nm(x)!=x['k'][3:] and _nm(x) not in _seen]   # 이름 없는 내부 무기 · 같은 이름 중복은 뺌
    c=[x for x in c if x['k'][3:] not in HIDW]
    grp=[('🗡️ 스킬',[x for x in c if x['t']=='스킬']),('🏺 아이템 · 유물',[x for x in c if x['t']!='스킬']),]   # 12/20 제이: 🤫 히든 칸 숨김   # 12/8 순서 = 게임 컬렉션 그대로 (진화는 원래 스킬 바로 뒤)
    li=lambda x:f'<div class="dcrow">{_dct(x["k"])}<small>{_dul(x["ul"]) or ("✨ 진화" if x["k"] in EVP else "🎁 기본")}</small></div>'
    cm={x['k']:x for x in c}
    box=lambda t,v:''.join(f'<div class="dfam" style="grid-column:span {len(f)};grid-template-columns:repeat({len(f)},1fr)">{"".join(li(cm[k]) for k in f)}</div>' for f in _fams([x['k'] for x in v])) if t.endswith('스킬') else ''.join(li(x) for x in v)
    hl=lambda x:f'<div class="dcrow">{_dct(x["k"]).replace(" data-col="," data-hcol=")}</div>'
    box2=lambda t,v:''.join(hl(x) for x in v) if t=='🤫 히든' else box(t,v)
    return f'<p class="sub">{DLCU[g]["name"]} {len(c)}개 · 게임 데이터 순서 · 한 박스 = 한 스킬의 진화 줄기 · 🔓 = 여는 해금 (누르면 해금 줄)</p>'+''.join(f'<h2>{t}{"" if t=="🤫 히든" else " "+str(len(v))}</h2><div class="dcol">{box2(t,v)}</div>' for t,v in grp if v)
_CHHIDE=re.compile(r'^DC_TP_(FOLLOWER_|FW_|FISHMAN$)')   # 12/20 제이: 게임에서 못 고르는 사역마·페이크 셋·피시맨은 숨김 (숨겨 둔 건 숨겨 두기)
def _dch(g):
    out=[]
    for x in DLCP[g]['chars']:
        if _CHHIDE.match(x['k']):continue
        it=items[x['k']];si=f'<img class="ic" src="{it["si"]}" alt="">' if it.get('si') else ''
        out.append(f'<div class="tile ctile dtile" data-ch="{x["k"][3:]}" data-popc="{x["k"]}"><span>'+(f'<img class="sp" src="{it["i"]}" alt="" loading="lazy">' if it.get('i') else '')+f'<b>{esc(it["n"])}</b></span><span>{si}{esc(it.get("s") or "-")}</span><small>{_dul(x["ul"])}</small></div>')
    return f'<p class="sub">{DLCU[g]["name"]} {len(out)}명 · 이름 아래는 시작 스킬 · 누르면 고유 능력 · 능력치 · 🔓 = 여는 해금</p><div class="tiles">{"".join(out)}</div>'
DEVT={g:_devo(g) for g in DLCP};DCOLT={g:_dcol(g) for g in DLCP};DCHT={g:_dch(g) for g in DLCP}
# 이름 강조: 보스(빨강) · 캐릭터(파랑) · 관(금색)
BOSSN=['신성한 나무의 정령','사악한 문의 정령','이와나가 히메의 유령','스피릿 비스트','어스 드래곤','최종 황제의 악마 형태','최종 황제','아이언 메이든','이와나가히메의 유령','살아있는 고뇌','숨은 오우거','모든 보스']
CHARN=sorted(['츠나노리 미도','보니 블레어','포미나 프랭클린','디바 5번','아메야 아이슬링','시그나스','츠나노리','보니','포미나','아메야','디바'],key=len,reverse=True)
_hlre=re.compile('('+'|'.join(map(re.escape,BOSSN+CHARN))+r'|(?<=번째 )관)')
HLPOP={'신성한 나무의 정령':'EB_EME_GATEBOSS_SPIRITBEAST','사악한 문의 정령':'EB_EME_GATEBOSS_FINALEMPEROR','이와나가 히메의 유령':'EB_EME_GATEBOSS_SPECTER','스피릿 비스트':'EB_EME_GATEBOSS_SPIRITBEAST','어스 드래곤':'EB_EME_GATEBOSS_DRAGON','최종 황제의 악마 형태':'EB_EME_GATEBOSS_FINALEMPEROR','최종 황제':'EB_EME_GATEBOSS_FINALEMPEROR','아이언 메이든':'EB_EME_GATEBOSS_IRONMAIDEN','이와나가히메의 유령':'EB_EME_GATEBOSS_SPECTER','살아있는 고뇌':'EB_EME_GATEBOSS_LIVINGANGUISH','숨은 오우거':'EB_EME_BOSS_OGRE'}
for _k,_v in items.items():
    if _k.startswith('CH_EME_'):HLPOP[_v['n']]=_k
for _s,_f in {'츠나노리':'츠나노리 미도','보니':'보니 블레어','포미나':'포미나 프랭클린','아메야':'아메야 아이슬링','디바':'디바 5번'}.items():
    if _f in HLPOP:HLPOP[_s]=HLPOP[_f]
def hl(t):
    def f(m):
        w=m.group(0);c='hb' if w in BOSSN else 'hf' if w=='관' else 'hc'
        k=HLPOP.get(w)
        return f'<b class="{c} pop" data-pop="{k}">{w}</b>' if k else f'<b class="{c}">{w}</b>'
    return _hlre.sub(f,t)


# 💡 디오라마 해금 자동 공략 (데이터로): 시작 스킬 캐릭/스킨 · 진화 단계 · 위치 · 보스
RC=json.loads((D/'ed/reco.json').read_text(encoding='utf-8'))
_MP=json.loads((D/'ed/map.json').read_text(encoding='utf-8'));_BS=json.loads((D/'ed/bosses.json').read_text(encoding='utf-8'))
for _p in _MP['pins']:   # 12/21 제이: 보스 이름 = 도감 공식 이름 (사악한 문의 정령 · 이와나가 히메의 유령 · 신성한 나무의 정령)
    if _p['kind']=='boss' and (_BS.get(_p['id']) or {}).get('ko'):_p['label']=_BS[_p['id']]['ko']
_ZN={int(k):v for k,v in _MP['zones'].items()}
_EW={k[3:]:v for k,v in items.items() if k.startswith('ED_')}
EDROP={'EME_GATEBOSS_SPECTER':'불로바','EME_GATEBOSS_SPIRITBEAST':'붉은 심장','EME_GATEBOSS_DRAGON':'글레이브','EME_GATEBOSS_IRONMAIDEN':'쿠쿠리','EME_GATEBOSS_LIVINGANGUISH':'미치광이의 두개골','EME_GATEBOSS_FINALEMPEROR':'플랑베르주','EME_BOSS_OGRE':'에메랄드 휴거'}   # 11/26 럭키 플레이 표 (ed_playnotes)
def _j(w,a,b):
    c=w[-1] if w else 'a';return w+(a if '가'<=c<='힣' and (ord(c)-0xAC00)%28 else b)   # 받침 있으면 a
def _side(n):return '포탈 도착 화면' if n==0 else (f'오른쪽으로 {n}칸' if n>0 else f'왼쪽으로 {-n}칸')
def _arr(n):return f'{"→" if n>0 else "←"}{abs(n)}'
def dual(a,b):return a if a==b else f'<span class="nv">{a}</span><span class="iv">{b}</span>'   # 지도 🔄 토글: 일반/인버스 글자 (인버스 = 180° 회전, 11/26 럭키 스샷)
INVM=lambda u:str(u.get('map','')).startswith('인버스')
_SKI='<img class="ic" src="/assets/vs/cv/boss_skull.png" alt="">'
def guide(u):
    # 12/21 제이: 간단하게 · 스킬 줄 = 글 X (아이콘 누르면 스킬 카드에 시작 캐릭터·진화·해금 다 있음) · 보스 줄 = 정션 지도(인버스면 반전) + 게이트 + 한 줄 · 관 = 구역 지도
    r=RC['rows'].get('ed-%d'%u['n']);out=[];iv=INVM(u)
    if u['n'] in (36,37):     # 12/21 제이: 섬광 = 시작 무기 + 보스 드랍 무기 진화 · 드랍 보스 + 진화 단계까지
        def ck(k):v=items['ED_'+k];return f'<span class="pop" data-pop="ED_{k}"><img class="ic" src="{v["i"]}" alt="">{esc(v["n"])}</span>'
        def ln(ks,nt):return ' → '.join(ck(k) for k in ks)+f' <span class="k">✨{nt}</span>'
        def bs(b,n,z):return f'{_SKI}<span class="pop in" data-pop="EB_EME_GATEBOSS_{b}">{n}</span> <span class="k">🌀{z}</span> '
        o=[f"👤 디바 5번 ({'레트로 포드' if u['n']==36 else '버지니아'}) → ✨ 기술 {7 if u['n']==36 else 11}가지에 섬광 · 시작 무기 + {_SKI}보스 {2 if u['n']==36 else 4}마리 드랍 무기",
           '🚀 시작 '+ln(['EME_MECH1','EME_MECH2','EME_MECH3'],3),
           bs('FINALEMPEROR','사악한 문의 정령',3)+ln(['EME_GREATSWORD1','EME_GREATSWORD2','EME_GREATSWORD3'],3),
           bs('DRAGON','어스 드래곤',2)+ln(['EME_SPEAR1','EME_SPEAR2','EME_SPEAR3'],2),
           bs('IRONMAIDEN','아이언 메이든',4)+ln(['EME_KNIFE1','EME_KNIFE2'],2),
           bs('SPECTER','이와나가 히메의 유령',5)+ln(['EME_AXE1','EME_AXE2'],2),
           '🔼 진화 = 앞 단계 기술 배우기 (쿠쿠리 · 불로바는 패시브도 필요 · 아이콘 카드 참고) · 🟡 기술 수는 진화 단계별로 쌓인다고 보고 계산']
        return ''.join(f'<p class="guide">{x}</p>' for x in o)
    if not r:return ''
    if r['k']=='coffin':
        pc=[x for x in _MP['pins'] if x['kind']=='coffin' and x['zone']==r['z']]
        if pc:out.append(f"🌀 포탈 {r['z']} <a href=\"/vs/map.html#z{r['z']}\">{esc(_ZN[r['z']])}</a> → {'➡' if pc[0]['xm']>0 else '⬅' if pc[0]['xm']<0 else '📍'} ⚰️ 관")
    if r['k']=='boss':
        pb=[x for x in _MP['pins'] if x['kind']=='boss' and x['zone']==r['z']]
        bn=esc(pb[0]['label']) if pb else '보스'
        out.append(('🔄 <b class="hinv">인버스</b> · ' if iv else '')+f"🌀 포탈 {r['z']} <a href=\"/vs/map.html#z{r['z']}\">{esc(_ZN[r['z']])}</a> → <img class=\"ic\" src=\"/assets/vs/cv/boss_skull.png\" alt=\"\"><span class=\"pop\" data-pop=\"EB_{pb[0]['id'] if pb else ''}\">{bn}</span>")
    if r['k']=='allboss':out.append('🌀 정션 → 6구역 보스를 한 판에 전부 · 디바 5번')
    if r['k']=='ogre':out.append('🌀 정션 → ⬇ 남쪽으로 날아가기 (게이트 X) → 같은 정션이 또 나옴 → 남쪽 게이트 자리 보스 소환존 → <img class="ic" src="/assets/vs/cv/boss_skull.png" alt="">숨은 오우거'+(' · 인버스는 북쪽' if iv else ''))
    if r['k']=='disk':out+=_DISK   # 12/25 제이: 안테 챔버 조커 디스크랑 같은 문구
    mm=''
    if r['k']=='coffin':
        z=r['z'];mm=f'<a class="mmap" href="/vs/map.html#z{z}" title="크게 보기"><img src="/assets/vs/ed/map/z{z}.png" alt="{esc(_ZN[z])} 지도" loading="lazy">'+''.join(f'<span class="mp hit" style="left:{x["x"]/256*100:.1f}%;top:{x["y"]/280*100:.1f}%">⚰️<b>{"➡" if x["xm"]>0 else "⬅" if x["xm"]<0 else ""}</b></span>' for x in _MP['pins'] if x['zone']==z and x['kind']=='coffin')+f'<i>🔍 {esc(_ZN[z])} 지도</i></a>'
    if r['k']=='boss':   # 정션 지도 + 들어갈 게이트만 금색 · 인버스 = 180° 돌린 정션
        z=r['z'];g=[x for x in _MP['pins'] if x['zone']==7 and x['kind']=='portal' and re.search(r'biome(\d)',x['id']) and int(re.search(r'biome(\d)',x['id']).group(1))==z]
        gs=''.join(f'<span class="mp hit gt" style="left:{(256-x["x"] if iv else x["x"])/256*100:.1f}%;top:{(280-x["y"] if iv else x["y"])/280*100:.1f}%">🌀<b>{z}</b></span>' for x in g)
        mm=f'<a class="mmap{" inv" if iv else ""}" href="/vs/map.html#z7" title="정션 지도"><img src="/assets/vs/ed/map/z7.png" alt="정션 지도" loading="lazy"{" style=\"transform:rotate(180deg)\"" if iv else ""}>{gs}<i>🌀 정션{" (반전)" if iv else ""} · 포탈 {z}</i></a>'
    return ''.join(f'<p class="guide">{x}</p>' for x in out)+mm

FIXT={'시우그나스':'시그나스','디바 5호':'디바 5번'}
CH=U['chars']
FULL={'츠나노리':'츠나노리 미도','보니':'보니 블레어','포미나':'포미나 프랭클린','디바 5번':'디바 5번','아메야':'아메야 아이슬링','시그나스':'시그나스'}
ZONE={1:'1 미야코시',2:'2 마녀 왕국 풀크라',3:'3 그렐론',4:'4 아발론',5:'5 요미',6:'6 프로비던스','hub':'숨은 구역 (오우거)','전부':'모든 구역'}
ICON={'성장·진화':'📈','성장':'📈','진화':'✨','찾아서진화':'🔍','사냥':'⚔️','발견':'⚰️','특수':'🎯','기타':'📦'}
cnt={}
for u in U['unlocks']: cnt[u['type']]=cnt.get(u['type'],0)+1
# 플레이 패턴 카테고리 (11/26 럭키: 한 판에 같이 하는 것끼리) · 본편 cat = tools/proto/basecat.py
CATL={'skill':'스킬','survive':'버티기','find':'찾기','kill':'잡기','special':'특수','secret':'비밀'}
CATI={'스킬':'🗡️','버티기':'⏱','찾기':'⚰️','잡기':'👹','특수':'🎯','비밀':'🔒'}
EDMAP={'성장':'스킬','진화':'스킬','찾아서진화':'스킬','사냥':'잡기','발견':'찾기'}
def kfix(t,tx):   # 1/2 검수: 진화 = 스킬 · 레벨/생존 = 버티기인데 ⚰️ 찾기로 나오던 것
    if t!='찾기':return t
    if re.search('진화|연합|융합|통합|합체',tx):return '스킬'
    if re.search(r'생존|살아남|레벨 ?\d+(?:에|을)? ?(?:도달|달성)|\d+ ?레벨에 도달',tx) and not re.search('찾|열기|발견',tx):return '버티기'
    return t
def ty(t): return EDMAP.get(t,'특수')
rows=[]
for u in U['unlocks']:
    t=kfix(ty(u['type']),u['text']);scope='전용' if u['char'] else '공통'
    raw=u['text'];fixed=raw
    for a,b in FIXT.items(): fixed=fixed.replace(a,b)
    chars=u['char'].split('|') if u['char'] else []
    cbadge=' · '.join(f"{pop(FULL.get(c,c)) if FULL.get(c,c) in name2id else esc(c)} 🗡️{pop(CH.get(c,'?'))}" for c in chars)
    badge=f'<span class="bd bd-own">전용 · {cbadge}</span>' if chars else '<span class="bd">공통</span>'
    mp=u.get('map','');mp=mp.replace('둘다','일반·인버스').replace('❓','')
    z=u.get('zone');zt=ZONE.get(z,'') if z not in (None,'❓') else ''
    loc=' · '.join(x for x in [mp,zt] if x)
    q='';title=raw;_oyl=[(a,b) for a,b in FIXT.items() if a in raw]   # 12/13 basic §2: 원문 그대로 + 오역 줄
    _eo=json.loads((D/'dlc/reco.json').read_text(encoding='utf-8')).get('ed',{}).get('ed-%d'%u['n'])
    rows.append(f'''<details class="ul" data-id="ed-{u['n']}" data-type="{t}" data-scope="{scope}" data-gi="{u['n']}"{(' data-ord="%s"'%_eo[0]) if _eo else ''}{need_attr(u)}>
<summary><input type="checkbox" aria-label="해금 체크"><span class="n">💎{u['n']}</span>{uicons('ed-%d'%u['n'],chipify(hl(esc(title))))}<span class="tt">{'<span class="binv">🔄 인버스</span> ' if INVM(u) else ''}{chipify(hl(esc(title)))}{oyeok('ed',u['n'],_oyl)}</span>{'<span class="gi" title="공략 있음">💡</span>' if guide(u) else ''}<span class="k">{CATI.get(t,'')} {t}</span></summary>
<div class="bdy"><p class="rw">🎁 보상 → {link_names(u['reward'])}</p>{q}<p>{badge}{(' · 📍 '+esc(loc)) if loc else ''}</p>{guide(u)}<!--RC:ed-{u['n']}--><div class="advpre clpre" data-c="ed-{u['n']}" hidden></div></div></details>''')
types=sorted({ty(u['type']) for u in U['unlocks']},key=lambda t:(t=='기타',-sum(1 for u in U['unlocks'] if ty(u['type'])==t)))
fb=''.join(f'<button type="button" data-f="{t}">{ICON.get(t,"")} {t} {sum(1 for u in U["unlocks"] if ty(u["type"])==t)}</button>' for t in types)
(R/'_src/vs/ed').mkdir(parents=True,exist_ok=True)
(R/'_src/vs/ed/index.html').write_text(f'''title: 에메랄드 디오라마
desc: 뱀파이어 서바이벌 무료 DLC 에메랄드 디오라마 공략 · 해금 {len(U['unlocks'])}개 · 지도 · 캐릭터 · 비밀.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 에메랄드 디오라마</div>
<h1>💎 에메랄드 디오라마</h1>
<p class="sub">무료 DLC · 해금 {len(U['unlocks'])}개 · 게임 데이터 기준</p>
<div class="tiles">
<a class="tile" href="/vs/unlocks.html#sec-ed"><b>🔓 해금</b><span>{len(U['unlocks'])}개 · 다음 판 추천</span></a>
<a class="tile" href="/vs/map.html#ed"><b>🗺️ 지도</b><span>관 · 보스 · 패시브 위치</span></a>
<a class="tile" href="/vs/chars.html#ed"><b>🧛 캐릭터</b><span>스킨별 시작 스킬</span></a>

<a class="tile" href="/vs/collection.html#ed"><b>📦 컬렉션</b><span>스킬 진화 단계별</span></a>
<a class="tile" href="/vs/bestiary.html#ed"><b>📖 우화집</b><span>몹 그림 · 능력치 · 이야기</span></a>
<a class="tile" href="/vs/evo.html#ed"><b>✨ 진화</b><span>진화 단계 · 요구 사항</span></a>
</div>
<script>if(/^#ed-/.test(location.hash))location.replace('/vs/unlocks.html'+location.hash)</script>
''',encoding='utf-8')

print('gen ok',len(rows))

# ---------- 디오라마 캐릭터 페이지 ----------
EC=json.loads((D/'ed/chars.json').read_text(encoding='utf-8'))
SHORT={v:k for k,v in FULL.items()}
MULT={'moveSpeed':'이동 속도','power':'피해량','area':'공격 범위','speed':'투사체 속도','duration':'지속시간','luck':'행운','growth':'성장','greed':'탐욕','curse':'저주','magnet':'자석','cooldown':'쿨타임'}
FLAT={'maxHp':'최대 체력','armor':'방어력','regen':'회복','amount':'투사체 수','revivals':'부활','rerolls':'새로고침','skips':'건너뛰기','banish':'지우기'}
def slug(i): return i.replace('EME_','').lower()
def stat_rows(st):
    out=[]
    for k,lab in list(FLAT.items())+list(MULT.items()):
        if k not in st: continue
        v=st[k]
        if k in MULT:
            if k=='magnet':   # 자석은 더하는 값 (0 = 그대로)
                if not v: continue
                p=round(v*100)
            else:
                if v==1: continue
                p=round((v-1)*100)
            txt=f"{p:+d}%";w=max(6,min(100,50+p))
        else:
            if not v and k!='maxHp':continue
            txt=str(v) if k=='maxHp' else f"+{v}";w=max(6,min(100,(v/2 if k=='maxHp' else v*12)))
        out.append(f'<div class="stat"><span>{lab}</span><div class="pb"><i style="width:{w}%"></i></div><em>{txt}</em></div>')
    return ''.join(out)
(R/'_src/vs/ed/c').mkdir(parents=True,exist_ok=True)
def _edsw(c):   # 12/17 제이: 디오라마 타일 시작 스킬 (items CH_.sw)
    w=items.get(items.get('CH_'+c['id'],{}).get('sw') or '',{})
    return ((f'<img class="ic" src="{w["i"]}" alt="">' if w.get('i') else '')+esc(w['n'])) if w.get('n') else '🗡️ -'
tiles=[]
for c in EC:
    sl=slug(c['id']);short=SHORT.get(c['ko'],c['ko'])
    need=[u for u in U['unlocks'] if u['char'] and short in u['char'].split('|')]
    how=[u for u in U['unlocks'] if c['ko'] in u['reward']]
    rws=[r for r in rows if any(f'data-id="ed-{u["n"]}"' in r for u in need)]
    seq=IMG['order'].get(c['id'],[])
    def _sim(i):
        p=seq[i] if i<len(seq) else None
        return f'<img class="sp" src="{p}" alt="" loading="lazy">' if p else ''
    def _sic(n):
        p=_byname.get(n);return f'<img class="ic" src="{p}" alt="">' if p else '🗡️ '
    sk=''.join(f'<div class="skin">{_sim(i)}<b>{esc(s["ko"])}</b><span>{_sic(s.get("start"))}{pop(s["start"]) if s.get("start") else "-"}</span></div>' for i,s in enumerate(c['skins']))
    hero=next((x for x in seq if x),None)
    howt=''.join(f'<li><a href="/vs/unlocks.html#ed-{u["n"]}">💎{u["n"]}번</a> · {esc(u["text"])}</li>' for u in how) or '<li>처음부터 또는 확인 중</li>'
    tiles.append(f'<a class="tile ctile" data-ch="{c['id']}" data-popc="CH_{c['id']}" href="/vs/ed/c/{sl}.html">{f'<img class="sp" src="{hero}" alt="" loading="lazy">' if hero else ''}<b>{esc(c["ko"])}</b><span>{_edsw(c)}</span></a>')
    (R/f'_src/vs/ed/c/{sl}.html').write_text(f'''title: {c["ko"]} · 에메랄드 디오라마
desc: 뱀파이어 서바이벌 에메랄드 디오라마 캐릭터 {c["ko"]} · 시작 스킬 {c["start"]} · 스킨별 시작 스킬 · 해금 방법 · 이 캐릭터가 필요한 해금
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/ed/">에메랄드 디오라마</a> › <a href="/vs/chars.html">캐릭터</a></div><a class="cback" href="/vs/chars.html#ed" onclick="if(document.referrer.indexOf('/vs/chars.html')>=0){{history.back();return false}}">← 캐릭터 목록으로</a>
<div class="chead">{f'<img class="sp big" src="{hero}" alt="{esc(c["ko"])}">' if hero else ''}<div><h1>{esc(c["ko"])}</h1>
<p class="sub">{_sic(c.get("start"))}시작 스킬 {pop(c["start"]) if c.get("start") else "-"}</p></div></div>
<div class="quote">{link_names((c["desc"] or "").replace(chr(92)+"n"," "))}</div>
<h2>능력치</h2>{stat_rows(c.get("stats",{}))}
<h2>스킨 {len(c["skins"])}</h2><div class="skins">{sk}</div>
<p class="note">스킨마다 시작 스킬이 다릅니다. 스킨 이름 일부는 게임 번역 파일에 한글이 없어 영어로 적었습니다.</p>
<h2>해금 방법</h2><ul class="how">{howt}</ul>
<h2>{esc(c["ko"])}가 필요한 해금 {len(need)}</h2>
{('<div class="prog"><div class="pb"><i id="pbar"></i></div><span id="ptxt"></span></div><div id="ulist" data-group="ed">'+chr(10).join(rws)+'</div>') if rws else '<p class="note">이 캐릭터 전용 해금은 없습니다.</p>'}
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
    k='CH_'+c['id']
    if k in items: items[k]['l']=f'/vs/ed/c/{sl}.html'
# ── 🧛 본편 캐릭터 (11/27 · data/vs/base_chars.json ← tools/proto/basechar.py) ──
BCH=json.loads((D/'base_chars.json').read_text(encoding='utf-8'))
_chprov={}
for u in json.loads((D/'base_unlocks.json').read_text(encoding='utf-8')):
    for r in u['reward']:
        if r.startswith('캐릭터 '):_chprov.setdefault(r[4:],[]).append(u)
(R/'_src/vs/base/c').mkdir(parents=True,exist_ok=True)
btiles={'base':[],'extra':[]}
SKKO={'DEFAULT':'기본','LEGACY':'레거시','SKIN_IMELDA_UNBLINDED':'블라인드 해제','SKIN_POE_RETIRED':'은퇴함','SKIN_SHEMOON_REBORN':'재탄생'}
for c in BCH:
    sl=c['id'].lower();ck='CH_'+c['id'];it=items.get(ck,{});w=items.get(c['start'] or '',{})
    sw=((f'<img class="ic" src="{w["i"]}" alt="">' if w.get('i') else '')+esc(w['n'])) if w.get('n') else '🗡️ -'   # 12/17 제이: 타일 스킬은 팝업 없이 (카드에 다 있음)
    ms=c['stats'].get('moveSpeed',1);spd=f' <em class="spd">👟 {round((ms-1)*100):+d}%</em>' if ms!=1 else ''
    prov=_chprov.get(it.get('n',''),[])
    howl=''.join(f'<li><a href="/vs/unlocks.html#b-{u["id"]}">#{u["gi"]}</a> · {esc(u["text_fix"])}</li>' for u in prov) or f'<li>{esc(c["un"])}</li>'
    tip=re.sub(r'\s*[^\s]+ ▶$','',c['tip'])
    btiles[c['grp']].append(f'<a class="tile ctile" data-ch="{c["id"]}" data-popc="CH_{c["id"]}" href="/vs/base/c/{sl}.html">{f"<img class=sp src={c[chr(105)+chr(109)+chr(103)]} alt= loading=lazy>" if c["img"] else ""}<b>{esc(c["ko"])}{" 🤫" if c["secret"] else ""}</b><span>{sw}</span></a>')
    (R/f'_src/vs/base/c/{sl}.html').write_text(f'''title: {c["ko"]} · 뱀파이어 서바이벌 캐릭터
desc: 뱀파이어 서바이벌 캐릭터 {c["ko"]} · 시작 스킬 {w.get("n","")} · 능력치 · 해금 방법 ({esc(c["un"])})
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/chars.html#{c["grp"]}">캐릭터</a></div><a class="cback" href="/vs/chars.html#{c["grp"]}" onclick="if(document.referrer.indexOf('/vs/chars.html')>=0){{history.back();return false}}">← 캐릭터 목록으로</a>
<div class="chead">{f'<img class="sp big" src="{c["img"]}" alt="{esc(c["ko"])}">' if c["img"] else ''}<div><h1>{esc(c["ko"])}</h1>{('<p class="fn">'+esc(c["fn"])+'</p>') if c.get("fn") else ''}
<p class="sub">{sw}{spd}{(' · 💰 '+format(c["price"],",")+'골드') if c.get("price") else ''}</p></div></div>
<div class="quote">{link_names((c["desc"] or "").replace(chr(92)+"n"," "))}</div>
<h2>해금 방법</h2><ul class="how">{howl}</ul>{('<p class="guide">💡 '+esc(tip)+'</p>') if tip else ''}
<h2>능력치</h2>{stat_rows(c["stats"]) or '<p class="note">기본 능력치</p>'}
{('<h2>스킨 '+str(len(c.get("skimg",[])))+'</h2><div class="skins">'+''.join(f'<div class="skin"><img class="sp" src="{k["img"]}" alt="" loading="lazy"><b>{esc(SKKO.get(k["t"],k["n"] or k["t"]))}</b></div>' for k in c["skimg"])+'</div>') if len(c.get("skimg",[]))>1 else ''}
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
    if ck in items:
        items[ck]['l']=f'/vs/base/c/{sl}.html'
        if c['img'] and not items[ck].get('i'):items[ck]['i']=c['img']
BCHT={k:f'<p class="sub">{"1.0 · 비밀" if k=="base" else "추가"} 캐릭터 {len(v)}명 · 이름 아래는 시작 스킬 · 🤫 = 비밀로 여는 캐릭터 · 누르면 능력치 · 고유 능력 (자세히 → 해금 방법 · 스킨)</p><div class="tiles">{"".join(v)}</div>' for k,v in btiles.items()}
(R/'_src/vs/chars.html').write_text(f'''title: 캐릭터 (본편 + DLC)
desc: 뱀파이어 서바이벌 캐릭터 · DLC별 탭 · 에메랄드 디오라마 {len(EC)}명 시작 스킬 · 스킨 · PC 세이브로 해금 표시.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 캐릭터</div>
{cpage('🧛','캐릭터',{**BCHT,**DCHT,'ed':f'<p class="sub">디오라마 {len(EC)}명 · 이름 아래는 기본 시작 스킬 · 들어가면 스킨별 시작 스킬과 해금 방법</p><div class="tiles">{"".join(tiles)}</div>'},top='<p class="sub">PC는 💾 세이브를 넣으면 아직 해금 안 된 캐릭터가 회색으로 보여요</p>')}
''',encoding='utf-8')
redir('vs/ed/chars.html','/vs/chars.html','#ed')
(D/'items.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
# 해금 페이지 위에 캐릭터 링크
p=R/'_src/vs/ed/index.html';t=p.read_text(encoding='utf-8')
if False:
    t=t.replace('<div class="prog">','<a class="btn-line" href="/vs/chars.html">🧛 디오라마 캐릭터 보기</a> <a class="btn-line" href="/vs/map.html">🗺️ 디오라마 지도 보기</a>\n<div class="prog">',1);p.write_text(t,encoding='utf-8')
print('chars pages',len(EC))

# ---------- 본편 해금 ----------
BU=json.loads((D/'base_unlocks.json').read_text(encoding='utf-8'))
# 📍 유물 위치 = 지도 데이터 (11/27 · base_map.json) → 해금 줄 안내 + 추천 스테이지
_BMP=json.loads((D/'base_map.json').read_text(encoding='utf-8'))
import math as _math
def _clock(xm,ym):
    if not xm and not ym:return '시작 근처'
    h=round(_math.degrees(_math.atan2(xm,ym))/30)%12
    return f'{h or 12}시 방향'
def _mdir(xm,ym):return _clock(xm,ym)
_CROP=json.loads((D/'base_crops.json').read_text(encoding='utf-8')) if (D/'base_crops.json').exists() else {}
def _crop(uid,k):
    c=_CROP.get(uid)
    return f'<a class="ucrop" href="/vs/map.html#m-{k.lower()}"><img src="{c["img"]}" alt="위치 확대" loading="lazy"></a>' if c and c['st']==k else ''
_COFTXT={1:'출발하자마자 대각선으로 북동쪽 끝까지 · 관을 둘러싼 적을 다 잡아야 열림',2:'옆으로 긴 맵 · 출발점에서 동쪽으로 직진',3:'남동쪽 · 같은 맵 남쪽의 은하수 지도를 먼저 주우면 다른 맵에서도 관이 지도에 잘 보임',4:'⚠ 지도 물음표를 따라가면 헤맴 · 복도 왼쪽 벽을 따라 북쪽으로 → 반짝이는 거울로 들어가면 비밀방에 관',5:'남쪽으로 계속 · 줄지어 있는 묵주 3개를 지나 더 아래 · 5분쯤 강한 보스가 관 주변을 휩쓸어서 시작하자마자 내려가기'}   # 럭키 블로그 맵 ① (11/29)
for _k in ('DefeatBatDragons','Dark_00Troubler'):BTIP.setdefault(_k,[]).insert(0,_BATD)
# 12/17 제이: 1.17 비거스 디스커스 💡 (게임 데이터 + 공식 패치 노트 · 🟡 = 럭키 확인 전)
_P=lambda k:f'<span class="pop" data-pop="{k}">'+(f'<img class="ic" src="{items[k]["i"]}" alt="" loading="lazy">' if items.get(k,{}).get('i') else '')+esc(items.get(k,{}).get('n',k))+'</span>'
for _k,_v in {
 'FindManyGildedClovers':['🍀 <b>황금 피버 40번</b> 하면 완료 · 피버는 '+_P('GILDED')+'를 주우면 시작 (그 판 <b>레벨 30 이후</b> 촛대·화로 같은 광원을 부수면 드물게 나옴 · '+_P('LUCK')+' 올리면 잘 나옴) · 여러 판 누적 (럭키 확인)','🗺️ 40개 → 새 스테이지 <b>비거스 디스커스</b> + 하이퍼 · <a href="/vs/update-1-17.html">1.17 정리</a>'],
 'FindMPShout':['🛒 비거스 디스커스 <b>시작 지점</b> 근처 천막 상점에서 '+_P('RELIC_MPSHOUT')+' 구매 (1000골드) · ⚠️ 천막 아래 <b>발판 위에 1초쯤 서 있어야</b> 구매됨 (지나가기만 하면 안 됨) · 다음 판부터 옵션에 아나운서 생김 (럭키 확인)'],
 'GetMartHelloToLevel7':['🔨 비거스 디스커스에서 '+_P('EX_HAMMER1')+' 줍기 → 7레벨 · '+_P('LUCK')+' 올리면 좋음','💬 20분 버티면 '+_P('CH_AMBERBORNE')+'까지 한 판에'],
 'EvolveMartHello':['🎒 '+_P('PARMA')+'는 들고만 있으면 됨 (레벨 안 올려도 됨)'],
 'Survive20minutesInScutum':['⏱️ 비거스 디스커스 20분 · 처음 깨기 전에는 캐릭터가 계속 <b>통통 튑니다</b> (스테이지 설명)'],
 'FindAmimic':['🎁 비거스 디스커스 탐욕의 벽 <b>오른쪽 데인저 존</b>(성문 앞 발판으로 열기)의 문지기 <b>체스텔로</b>를 처치하면 '+_P('EX_AMIMIC1')+' (럭키 확인)','🔀 아미믹 3레벨 이후 레벨업 선택지에 아폴로 · 오메가 · 발키리 · 헤파이스토스 아미믹이 나옴 (방패 4종)'],
 'FindAntipyretic':['💥 비거스 디스커스의 <b>탐욕의 벽</b>(벽 앞 발판을 밟으면 등장 · 체력바 한 줄 1,000만, 색이 바뀔 때마다 다시 1,000만 · 치명타 안 터짐)에 <b>피해 100만 이상</b> (영어 원문) → '+_P('RELIC_ANTIPYRETIC'),'✏️ 게임 문구 "안티파이레틱" = 유물 이름은 <b>해열제</b>'],
 'Defeat1000SelfDestructEnemies':['💣 <b>화려한 도서관</b> 시뇨라 로시 (빨간 그림자) · <b>갈로의 탑 · 마그나 예배당</b> 폴터가이스트 · <b>협동 농장</b> 폴로 로소 · <b>비거스 디스커스</b> 시뇨라 지알로 · 하다 보면 끝남'],
 'EvolveGarneton':['🎒 '+_P('POWER')+'는 들고만 있으면 됨 (레벨 안 올려도 됨)'],
 'Dark_14Amberborne':['🛡️ '+_P('CH_AMBERBORNE')+'로 <b>30초 연속 무적</b> · 앰버본은 맞아서 생긴 무적이 끝날 때 행운에 따라 다시 발동 → '+_P('LUCK')+' 높이고 일부러 맞기 (럭키 확인)'],
 'Dark_07Cannone':['💥 '+_P('CH_CANNONE')+'는 무적일 때 폭발을 모았다가 <b>매분 정각</b>에 터뜨림 · 그 폭발 피해 <b>누적 100만</b>','🐍 비거스 디스커스 <b>탐욕의 벽</b>(벽 앞 발판으로 등장 · 치명타 안 터짐)을 때리면 한 판에 완료 (럭키 확인)'],
 'Dark_15Challenge':['📍 <b>달빛</b> 시작 지점에서 <b>오른쪽으로 2화면</b> · '+_P('DOMINION')+' 자리 바로 아래 분홍 마법진 (<a href="/vs/map.html#m-sinking">달빛 지도</a>) 위에서 버티면 <b>유령 들린 보물창고</b>로 이동 · 시간 상관없음 · 반전 필요 없음','🏚️ 보물창고: 제한 5분 · 골드 12배 · 이동 속도 고정 · 💀 사신은 닿으면 즉시 종료 (부활·넉백·시간 정지 안 먹힘) · 뒤에서 쫓아옴','🌀 멈추지 말고 방 바깥쪽을 따라 계속 빙글빙글 돌기 → 2분 만에 182만 (럭키 확인)'],
 'DefeatBatDragons':['🦇 1.17부터 <b>광기의 숲</b> 박쥐 드래곤만 인정 · '+_P('RELIC_GREENEYES')+' 필요 · 일 몰리제 박쥐 드래곤은 비밀 쪽'],
}.items():BTIP.setdefault(_k,[]).extend(_v)
for _k,_st in (('FindAmimic','EX_SCUTUM'),('FindAntipyretic','EX_SCUTUM'),('Dark_15Challenge','SINKING')):   # 🗺️ 12/19 제이: 1.17 해금 확대 그림 (crops117.py)
    if BTIP.get(_k):BTIP[_k][0]+=_crop(_k,_st)
BTIP.setdefault('Dark_01SpaceDude',[]).extend(['🌙 <a href="/vs/map.html#m-sinking"><b>달빛</b></a>에서 하면 빠름 · 시작 주변에 패시브가 깔려 있어서 바로 주워서 쿨타임 올리기<a class="ucrop wide" href="/assets/vs/u/spacedude_cd.jpg"><img src="/assets/vs/u/spacedude_cd.jpg" alt="달빛 시작 주변 패시브 · 쿨타임 -90%" loading="lazy"></a>','⏱️ 아르카나 <span class="pop" data-pop="ARCANA_20">XX - 고요한 옛 성역</span> = 빈 무기 슬롯마다 쿨타임 -8% → <b>무기는 한 칸만</b> 쓰고 <span class="pop" data-pop="COOLDOWN">빈 책</span> + <span class="pop" data-pop="SV_DRAFT1">서바로트</span>'])   # 12/7
BTIP.setdefault('Dark_05Appunta',[]).append('💬 <span class="pop" data-pop="TREASURE"><img class="ic" src="/assets/vs/i/BoxGold.png" alt="" loading="lazy"><b>노란색</b> 보물상자</span>만 10개로 셉니다.');BTIP.setdefault('Dark_05Appunta',[]).append('✏️ 게임 문구엔 "지아순타"로 나오지만 조건 캐릭터는 <b>지아푼타</b> (게임 데이터 기준 · 지아순타와 다른 캐릭터)')   # 12/7 럭키
BTIP.setdefault('Dark_03Gazebo',[]).append('🍗 <b>협동 농장</b>에서 하면 <span class="pop" data-pop="ROAST"><img class="ic" src="/assets/vs/i/Roast.png" alt="" loading="lazy">치킨</span>이 잘 떨어집니다.')   # 12/8 럭키
BTIP.setdefault('Dark_08ParaKooleo',[]).append('✨ <span class="pop" data-pop="EX_PENSHIN"><img class="ic" src="/assets/vs/i/penshin_selector.png" alt="" loading="lazy">펜신 파차</span> 만렙 → 자동 진화 후 <span class="pop" data-pop="VACUUM"><img class="ic" src="/assets/vs/i/Vacuum1.png" alt="" loading="lazy">흡입기</span>를 먹으면 라바트릭스 마키나가 발동합니다.')   # 12/8 럭키
BTIP.setdefault('Dark_13Chula',[]).append('🍀 <b>웨스트우드</b>에서 시작 무기 + <span class="pop" data-pop="LUCK"><img class="ic" src="/assets/vs/i/Clover.png" alt="" loading="lazy">클로버</span>만 들어도 초반만 버티면 행운이 넘칩니다.')   # 12/8 럭키
BTIP.setdefault('Dark_18Challenge',[]).append('🛡️ <span class="pop" data-pop="CH_PAVONE"><img class="ic" src="/assets/vs/c/pavone.png" alt="" loading="lazy">코스모 파보네</span> + <span class="pop" data-pop="ARCANA_7"><img class="ic" src="/assets/vs/i/arc_07.png" alt="" loading="lazy">VII - 푸른 강철의 의지</span> + <span class="pop" data-pop="ARMOR"><img class="ic" src="/assets/vs/i/ArmorIron.png" alt="" loading="lazy">방어력</span>으로 버티면 됩니다.')   # 12/8 럭키
BTIP.setdefault('Dark_19Challenge',[]).append('👑 <span class="pop" data-pop="CH_SIGMA"><img class="ic" src="/assets/vs/c/sigma.png" alt="" loading="lazy">시그마</span>로 세워만 둬도 됩니다.')   # 12/8 럭키
BTIP.setdefault('Dark_21Robert',[]).append('🦇 #207과 같은 방식으로 버티면 되고, <b>협동 농장</b>에서 하면 더 수월합니다.')   # 12/8 럭키
BTIP.setdefault('Dark_12Shemoon',[]).append('✨ <span class="pop" data-pop="ICELANCE"><img class="ic" src="/assets/vs/i/SpearIce.png" alt="" loading="lazy">유리 판당고</span> + <span class="pop" data-pop="MOVESPEED"><img class="ic" src="/assets/vs/i/Wing.png" alt="" loading="lazy">날개</span> → <span class="pop" data-pop="ICELANCE2"><img class="ic" src="/assets/vs/i/SpearIce2.png" alt="" loading="lazy">천상의 장창</span> 진화 후 <span class="pop" data-pop="OROLOGION"><img class="ic" src="/assets/vs/i/PocketWatch1.png" alt="" loading="lazy">회중시계</span>를 먹으면 별빛 천국이 발동합니다.')   # 12/7 럭키
BTIP.setdefault('Dark_10Santa',[]).append('✨ <span class="pop" data-pop="SANTAJAVELIN"><img class="ic" src="/assets/vs/i/sjavelin.png" alt="" loading="lazy">산타 재블린</span> + <span class="pop" data-pop="LUCK"><img class="ic" src="/assets/vs/i/Clover.png" alt="" loading="lazy">클로버</span> → <span class="pop" data-pop="SANTAJAVELIN2"><img class="ic" src="/assets/vs/i/sjavelin2.png" alt="" loading="lazy">세라픽 크라이</span> 진화 후 <span class="pop" data-pop="ROSARY"><img class="ic" src="/assets/vs/i/Rosary1.png" alt="" loading="lazy">묵주</span>를 먹으면 이상한 영혼 정화기가 발동합니다.')   # 12/7 럭키
BTIP.setdefault('CastForbiddenBox',[]).append('✏️ 게임 문구엔 "fobiddenbox"로 오타 · 실제 주문은 <b>forbiddenbox</b> (비밀 메뉴에 입력)')   # 12/7 럭키
for _i,_st in enumerate(['FOREST','LIBRARY','WAREHOUSE','TOWER','CHAPEL'],1):   # 관 해금 (11/29)
    _m=next((m for m in _BMP if m['k']==_st),None);_c=next((o for o in _m['o'] if o['t']=='CFF'),None) if _m else None
    if _c:BTIP.setdefault('FindCoffinStage%d'%_i,[]).insert(0,f'🟡 <a href="/vs/map.html#m-{_st.lower()}"><b>{esc(_m["n"])}</b></a> · 관은 시작에서 {_clock(_c["xm"],_c["ym"])}<br>{_COFTXT[_i]}'+_crop('FindCoffinStage%d'%_i,_st))
RELLOC={}
for _m in _BMP:
    for _o in _m['o']+_m['far']:
        if _o['t'].startswith('RELIC_'):RELLOC.setdefault(_o['t'],[]).append((_m['k'],_m['n'],_mdir(_o['xm'],_o['ym']) if _m['tiled'] or _o in _m['far'] else '아래 그림 자리'))
_BCO0=json.loads((D/'base_cond.json').read_text(encoding='utf-8'))['cond']
# 지도에 자리가 없는 유물 = 스테이지 데이터(relics · yellowRelics)로 스테이지만 (11/29)
_SREL=json.loads((D/'stage_relics.json').read_text(encoding='utf-8'))
_RELST={}
for _st,_v in _SREL.items():
    for _r in _v['r']:_RELST.setdefault(_r,(_st,0))
    for _r in _v['y']:_RELST.setdefault(_r,(_st,1))
_RELHINT={'RELIC_BANGER':'시작하면 뜨는 초록 화살표 방향','RELIC_ATLAS':'보스를 잡다 보면 떨어짐'}   # 럭키 블로그 RUN 17 · RUN 20
_RELHTML={'RELIC_DARKASSO':'<a href="#b-CastForbiddenBox">#196</a> <b>forbiddenbox</b> 주문으로 1665호실에 들어가서 방을 따라 <b>맨 아래(남쪽) 끝 방</b>까지 내려가면 다르카소를 얻을 수 있습니다.'}   # 12/7 럭키 · 지도 데이터 위치
BSN0=json.loads((D/'base_cond.json').read_text(encoding='utf-8'))['stn']

for _u in BU:
    if not _u['id'].startswith(('Find','Obtain')):continue
    for _i in _BCO0.get(_u['id'],{}).get('items',[]):
        if not _i.startswith('RELIC_'):continue
        if not RELLOC.get(_i) and _i in _RELST:
            _st,_yl=_RELST[_i];_sn=BSN0.get(_st,_st)
            BTIP.setdefault(_u['id'],[]).insert(0,f'🟢 <a href="/vs/map.html#m-{_st.lower()}"><b>{esc(_sn)}</b></a> · '+(_RELHTML[_i] if _i in _RELHTML else esc(_RELHINT[_i]) if _i in _RELHINT else '⏱ 그 시간까지 버티면 나옴' if _i in('RELIC_CHARM','RELIC_MALACHITE','RELIC_BRAVESTORY') else '자리는 확인 중'+(' · 노란색 신호를 얻은 뒤 나타나는 유물로 보임 ❓' if _yl else '')))
        for _k,_n,_d in RELLOC.get(_i,[]):
            BTIP.setdefault(_u['id'],[]).insert(0,f'🟢 <a href="/vs/map.html#m-{_k.lower()}"><b>{esc(_n)}</b></a> · {esc(("시작에서 "+_d) if "방향" in _d else _d)}'+_crop(_u['id'],_k))
# 📍 12/1 블로그(RUN 글) + 게임 맵 데이터로 위치 한 줄 · 사진 = 블로그 캡처(luckeys-img) · 위치 확대 = 맵 데이터
def _uimg(f,alt):return f'<a class="ucrop wide" href="/assets/vs/u/{f}"><img src="/assets/vs/u/{f}" alt="{esc(alt)}" loading="lazy"></a>'
def _floor(uid,st,t,nm):
    m=next(m for m in _BMP if m['k']==st);o=next(o for o in m['o'] if o['t']==t)
    d=('시작 칸 안' if not(o['xm'] or o['ym']) else '시작에서 '+_clock(o['xm'],o['ym']))
    return f'🟢 <a href="/vs/map.html#m-{st.lower()}"><b>{esc(m["n"])}</b></a> 바닥 · {d}'+_crop(uid,st)
_UX={
 'FindAParmAegis':[_floor('FindAParmAegis','COOP','PARMA','협동 농장')],
 'FindKaromasMana':[_floor('FindKaromasMana','EX_WESTWOODS','DOMINION','웨스트우드')],
 'FindAnArmaDio':[_floor('FindAnArmaDio','EX_MAZERELLA','ARMADIO','마제렐라')],
 'BuyGreenEyesVizard':['🛒 <a href="/vs/map.html#m-ex_lycaeum"><b>라이케움</b></a> <b>맨 위 끝 상인</b> · 물음표(?)를 따라 올라가기 (블로그 RUN 35)'],
 'BuySurvarocchi':['🛒 <a href="/vs/map.html#m-ex_lycaeum"><b>라이케움</b></a> <b>맨 위 끝 상인</b> · 녹색 눈의 가면과 같은 상인 (블로그 RUN 35)'],
 'FindMagicBanger':['🟢 <b>푸른 초원</b> 맵 안 · 초록 화살표(유물 이정표)를 따라가기 (블로그 RUN 17)'],
 'FindForbiddenScroll':['🟢 <b>노란색 신호</b>가 있으면 <b>뼈의 대지 남쪽</b>에 <b>스케타마리</b>(덩어리 스켈레톤)가 굴러다님 → 잡으면 나옴 (블로그 RUN 27)','💬 펜신 파차로 끌어오면 편함'+_uimg('bone_sketamari.jpg','스케타마리')],
 'FindGGospel':['🟢 <a href="/vs/map.html#m-chapel"><b>마그나 예배당</b></a> <b>30분</b>에 나오는 <b>디 엔더</b>(사신들이 합쳐진 보스)를 잡으면 떨어짐 (블로그 RUN 28)'+_uimg('chapel_ender.jpg','디 엔더')],
 'ObtainGraciasMirror':['🟢 <b>에우다이모니아 M.</b> 디렉터에게 <b>"너무 쉬워"</b> → 그라시아의 거울(반전 모드) · 처음엔 하나만 · 일반 맵 한 판 하고 다시 오면 나머지 (블로그 RUN 30)'+_uimg('eud_director.jpg','디렉터')],
 'ObtainSeventhTrumpet':['🟢 <b>에우다이모니아 M.</b> 디렉터에게 <b>"너무 어려워"</b> → 일곱 번째 나팔(무한 모드) · 처음엔 하나만 · 일반 맵 한 판 하고 다시 오면 나머지 (블로그 RUN 30)'],
 'FindAtlas':['🟢 <a href="/vs/map.html#m-rash"><b>보스 래쉬</b></a> <b>7분쯤</b> 보스를 잡다 보면 떨어짐 · 넓은 곳에서 계속 움직이기 (블로그 RUN 20)'],
}
for _k,_v in _UX.items():
    _old=[x for x in BTIP.get(_k,[]) if not x.startswith('🟢')]   # 자리 확인 중 줄 → 새 줄로 바꿈
    BTIP[_k]=_v+_old
# 🔗 12/2 럭키: 지도 링크는 그 자리가 보이는 확대 그림이 있을 때만 · 없으면 맵 이름만 글자로 (눌렀다가 실망 방지)
_MLNK=re.compile(r'<a href="/vs/map\.html#m-[^"]*">(.*?)</a>')
def _unlink(t):return t if '<a class="ucrop" href="/vs/map.html' in t else _MLNK.sub(r'\1',t)
# 💬 1/2 제이 경험 + 게임 원본 (claude/audit_source.md)
for _k,_v in {'Defeat0EnemiesInCoop':['🐥 시작하고 <b>1분쯤 아무것도 안 죽이면</b> 끝','🎒 무기는 시작할 때 고르는 창에서 취소 · 랜덤 이벤트 끄기'],
 'HitManyEnemiesWithTrain':['🚂 시작 자리에서 아래로 → 선로 바로 아래에 <b>레버가 옆으로 한 줄</b> → 그 줄을 따라 한쪽으로 쭉 달리기 · 지겨우면 반대로 · 여러 판 합쳐서'+_uimg('lab_lever.png','실험실 레버 줄 (파란 점 = 시작 · 노란 동그라미 = 레버)')],
 'EvolvePenshin':['🎣 여섯 모습을 모두 거치기 (톤네 · 톤네이도 · 톤노모토 · 톤노디오 · 초월 불가 · 톤노 수비토) → 마지막에 <b>곱셈의 기적</b>'],
 'GreatestJubilee':['🎆 <a href="/vs/map.html#m-machine"><b>에우다이모니아 M.</b></a>에서 나팔 · 거울을 둘 다 받은 뒤 다시 들어가 <b>디렉터</b> 처치 → 불꽃놀이','💪 화면을 넓게 쓸어버리는 무기 + 회복 챙기기'],
 'DefeatBossChapel2':['💀 30분에 나오는 <b>디 엔더</b> · 체력 높은 캐릭터로: '+pop('가면')+' · '+pop('교룬톤')+' · 아직 없으면 '+pop('클레리씨')+' · '+pop('라마 라돈나')],
 'Have6DifferentWeapons':['🗡️ 무기 칸 6개를 서로 다른 스킬로 채우기'],'Destroy20Candles':['🕯️ 촛대 · 화로 같은 빛나는 물건 부수기'],
 'Have6Evolutions':['✨ 무기 칸 6개를 전부 진화 → <a href="/vs/evo.html">진화 재료 보기</a>']}.items():BTIP.setdefault(_k,[]).extend(_v)
# 12/5 럭키: 처치 해금 → 그 몹이 나오는 스테이지·시간 (tools/proto/killspawn.py → kill_spawns.json)
def _mins(rs):return '·'.join(f'{a}' if a==b else f'{a}~{b}' for a,b in rs[:4])+'분'
for _k,_v in json.loads((D/'kill_spawns.json').read_text(encoding='utf-8')).items():
    if not _v['where']:continue
    _boss=all(w['b'] for w in _v['where'])
    _ic=(f'<img class="ic" src="{_v["e"]["i"]}" alt="" loading="lazy">'+('' if _boss else esc(_v["e"]["n"])+' · ')) if _v['e'] else ''
    _w=' · '.join(f'<a href="/vs/map.html#m-{w["k"].lower()}"><b>{esc(w["s"])}</b></a> {_mins(w["r"])}'+(' (보스)' if w['b'] and not _boss else '') for w in _v['where'])
    _t=('📍 나오는 곳: ' if _boss else '📍 많이 나오는 곳: ')+_ic+_w+(f' 외 {_v["more"]}곳' if _v['more'] else '')+(' · 박쥐 종류 전부 기준 ❓' if _k=='DefeatManyBats' else ' · 총알 쏘는 몹 기준' if _k=='DefeatShootingEnemies' else '')
    BTIP.setdefault(_k,[]).insert(0,_t)
for _k in list(BTIP):BTIP[_k]=[_unlink(x) for x in BTIP[_k]]
ICON2={'성장·진화':'📈','발견':'⚰️','특수':'🎯','레벨':'🆙','생존':'⏱','성장':'📈','처치 수':'💀','비밀':'🔒','진화':'✨','기타':'📦'}
bc={}
for u in BU: bc[u['type']]=bc.get(u['type'],0)+1
bty=lambda t:t
BCO0=json.loads((D/'base_cond.json').read_text(encoding='utf-8'))['cond']
brows=[]
NMAIN=sum(1 for u in BU if u['group']!='추가')
# ── 해금 줄 공통 틀 (11/30 럭키: 아이콘으로 친절하게 · DLC·OTC 대비 칸) ──
# 🎁 보상 · 🎯 대상 · ✨ 조합 · 📍 위치 · 🧛 추천 · 👣 순서 · ⚠ 주의 · 🔗 한 판에 같이 · 🔗 먼저 · 빈 칸은 안 보임
# 손으로 채우는 칸 = data/vs/unlock_guides.json {해금키: {who:[], steps:[], warn:[]}}
_WLV={k:v.get('levels') for k,v in json.load(open('/tmp/cards/cards/base/weapon.json',encoding='utf-8')).items()} if os.path.exists('/tmp/cards/cards/base/weapon.json') else {}
_WLVF=D/'weapon_levels.json'
if _WLV:_WLVF.write_text(json.dumps(_WLV),encoding='utf-8')
elif _WLVF.exists():_WLV=json.loads(_WLVF.read_text(encoding='utf-8'))
_RCP={}
for _k,_v in items.items():
    _e=_v.get('e')
    if not _e or '→' not in _e:continue
    for _part in _e.split(' · ') if ' · ' in _e else [_e]:
        _l,_,_r=_part.partition('→');_rk=name2id.get(_r.strip())
        if _rk and _rk not in _RCP:_RCP[_rk]=[x.strip() for x in _l.split('+')]
for _k,_v in items.items():
    if _k not in _RCP and _v.get('f'):_RCP[_k]=[x.strip() for x in _v['f'][0].split('+')]
_RCP['VENTO2']=['성스러운 바람','피눈물']   # 1/2 원본 글에 '피눈물 →'만 적힌 줄이 먼저 잡혀 성스러운 바람이 빠지던 것
def recipe(rk):   # [무기 아이콘] 무기 Lv 최대 + [패시브 아이콘] 패시브 → [결과 아이콘] 결과
    ps=_RCP.get(rk)
    if not ps:return ''
    def one(nm):
        k=name2id.get(nm);lv=_WLV.get(k) if k else None
        return pop(nm)+(f' <b>Lv {lv}</b>' if lv and items.get(k,{}).get('t') in('스킬','진화 스킬') else '')
    ps=sorted(ps,key=lambda nm:0 if items.get(name2id.get(nm),{}).get('t') in('스킬','진화 스킬') else 1)   # 무기 먼저
    return '✨ '+' + '.join(one(x) for x in ps)+' → '+pop(items[rk]['n'])
UG=json.loads((D/'unlock_guides.json').read_text(encoding='utf-8'))
def gslots(key):   # 손으로 채우는 칸
    g=UG.get(key,{});out=''
    if g.get('who'):out+='<p class="guide">🧛 '+' · '.join(g['who'])+'</p>'
    if g.get('steps'):out+='<p class="guide">👣 '+'<br>'.join(g['steps'])+'</p>'
    if g.get('warn'):out+='<p class="guide">⚠ '+' · '.join(g['warn'])+'</p>'
    return out
for i,u in enumerate(BU,1):
    t=kfix(CATL[u['cat']],u['text']);scope='전용' if u['char'] else '공통'
    gl=''
    mates=[x for x in BU if u.get('grp') and x.get('grp')==u['grp']]
    if len(mates)>1:   # 자기 혼자면 '한 판에 같이' 안 붙임 (11/29)
        ev=items.get(u['grp'],{}).get('e') or ''
        _ek=(name2id.get(ev.split('→')[-1].strip()) if ev and '→' in ev else None)
        gl='<div class="gmate"><b>🔗 한 판에 같이</b>'+''.join(f'<div>{"▸ <b>이 줄</b> · " if x is u else f'<a href="#b-{x["id"]}" aria-label="그 줄로 가기">▸ 보기</a> '}{link_names(x["text_fix"])}</div>' for x in sorted(mates,key=lambda x:x['ord']))+(f'<div>{recipe(_ek)}</div>' if _ek and recipe(_ek) else (f'<div>✨ {link_names(ev)}</div>' if ev else ''))+'</div>'
    gl+=''.join(f'<p class="guide">{x}</p>' for x in BTIP.get(u['id'],[]))
    q=(f'<div class="fix">게임 원문: {esc(u["text"])}</div>' if u['text_fix']!=u['text'] else '')
    rw=' · '.join(link_names(r) for r in u['reward'])
    _tl=link_names(u['text_fix']);_c=_BCO0.get(u['id'],{})
    def _chain(k,seen=None):   # 앞 단계 진화도 (예: 팔찌 → 이중 팔찌 → 삼중 팔찌)
        seen=[] if seen is None else seen
        for nm in _RCP.get(k,[]):
            pk=name2id.get(nm)
            if pk in _RCP and pk not in seen:_chain(pk,seen)
        if k not in seen:seen.append(k)
        return seen
    _ev=[x for k in list(_c.get('items',[]))+list(_c.get('evo',[])) if k in _RCP for x in _chain(k)]
    _rc=''.join(f'<p class="guide">{recipe(k)}</p>' for k in dict.fromkeys(_ev))
    gl=(f'<p class="guide">🎯 {_tl}</p>' if 'data-pop' in _tl else '')+(_rc if _rc and 'gmate' not in gl else '')+gl+gslots('b-'+u['id'])   # 11/30 공통 틀
    badge=('<span class="bd bd-own">전용 · '+' · '.join(pop(c) for c in u['char'])+'</span>') if u['char'] else '<span class="bd">공통</span>'
    mode='<span class="bd">누적</span> ' if u['mode']=='누적' else ''
    title=u['text'] if u['id'] in('DefeatBatDragons','EvolveOfGaea','Survive20MinutesInSpace54','CastForbiddenBox') else u['text_fix']   # 1/2 검수: 제목 = 게임 글자 그대로 · 바른 뜻은 아랫줄
    extra=''
    brows.append((u['group']!='추가',u['ord'],f'''<details class="ul" data-id="b-{u['id']}" data-grp="{'main' if u['group']!='추가' else 'extra'}" data-type="{t}" data-scope="{scope}" data-gi="{i}" data-ord="{u['ord']}"{need_attr(u)}>
<summary><input type="checkbox" aria-label="해금 체크"><span class="n">{i}</span>{uicons('b-'+u['id'],chipify(esc(title)))}<span class="tt">{chipify(esc(title))}{oyeok('base',u['id'],txt=title,ch=lambda z:chipify(esc(z)))}{extra}</span><span class="k">{CATI.get(t,'')} {t}</span></summary>
<div class="bdy"><p class="rw">🎁 보상 → {rw}</p>{q}<p>{mode}{badge}</p>{gl}<div class="advpre clpre" data-c="b-{u['id']}" hidden></div></div></details>'''))   # 1/2 제이: 🔒 먼저 줄 → ☑️ 먼저 할 것 카드 (본편 먼저)
_bm=[h for m,o,h in sorted([x for x in brows if x[0]],key=lambda x:x[1])];_be=[h for m,o,h in sorted([x for x in brows if not x[0]],key=lambda x:x[1])];brows=_bm+_be
btypes=sorted({bty(u['type']) for u in BU},key=lambda t:(t=='기타',-sum(1 for u in BU if bty(u['type'])==t)))
bfb=''.join(f'<button type="button" data-f="{t}">{ICON2.get(t,"")} {t} {sum(1 for u in BU if bty(u["type"])==t)}</button>' for t in btypes)
(R/'_src/vs/base').mkdir(parents=True,exist_ok=True)
# 📌 상단 추천 띠용 데이터: data/vs/ed/rbar.json
ZONEN=['마녀 왕국 풀크라','미야코시','풀크라','그렐론','아발론','요미','프로비던스','정션']
_hlre2=re.compile('('+'|'.join(map(re.escape,sorted(ZONEN+BOSSN,key=len,reverse=True)))+')')
_rb={}
for u in U['unlocks']:
    t=u['text']
    for a,b in FIXT.items():t=t.replace(a,b)
    _th=_hlre2.sub(lambda m:f'<span class="{"hz" if m.group(0) in ZONEN else "hbx"}">{m.group(0)}</span>',esc(t))   # 추천 창: 구역 노랑 · 보스 빨강 · 링크 없음 (11/26 럭키)
    if INVM(u):_th='<span class="binv">🔄 인버스</span> '+_th
    _rb['ed-%d'%u['n']]={'n':u['n'],'t':t,'th':skillify(_chipify0(_th),'ED'),'rw':u['reward'],'rwh':link_names(u['reward']),'need':u.get('need',[]),'g':guide(u)}
(D/'ed/rbar.json').write_text(json.dumps(_rb,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
# ── 통합 해금 페이지 /vs/unlocks.html (게임처럼 칸: 1.0 버전 · 추가 · DLC) ──
ALLT={}
for r in brows+rows:
    t=re.search(r'data-type="([^"]+)"',r).group(1);ALLT[t]=ALLT.get(t,0)+1
ICA=CATI
afb=''.join(f'<button type="button" data-f="{t}">{ICA.get(t,"")} {t} {n}</button>' for t,n in sorted(ALLT.items(),key=lambda x:(x[0]=='기타',-x[1])))
def dlc_rc(k):   # 1/2 검수: DLC 진화 줄 = 재료 이름까지 (그림만 있던 것) · 자료 = row_icons
    o=[]
    for g in _RIC.get(k,[]):
        if '→' not in g or len([x for x in g if x not in('+','→')])<2:continue
        o.append('<p class="guide">✨ '+' '.join(f' {x} ' if x in('+','→') else f'<span class="pop" data-pop="{x}">'+(f'<img class="ic" src="{items[x]["i"]}" alt="">' if items[x].get('i') else '')+esc(items[x]['n'].rstrip('.'))+'</span>' for x in g if x in('+','→') or x in items)+'</p>')
    return ''.join(o)
def clbox(k):return f'<div class="advpre clpre" data-c="{k}" hidden></div>'
DROWS={};DRECO=json.loads((D/'dlc/reco.json').read_text(encoding='utf-8'))   # 12/6 추천 순서 공통 룰 (tools/reco_rule.py · tools/proto/dlcreco.py)
for _t,_d in DLCU.items():
    ic=_d['name'].split(' ')[0];rr=[]
    for u in _d['rows']:
        t=kfix(CATL[u['cat']],u['text']);cb=' · '.join(esc(c) for c in u['char'])
        _o=DRECO.get(_t,{}).get(u['k']);_oa=f' data-gi="{u["n"]}" data-ord="{_o[0]}"' if _o else ''
        rr.append(f'''<details class="ul" data-id="{u['k']}" data-type="{t}" data-scope="{'전용' if u['char'] else '공통'}"{_oa}{need_attr(u)}>
<summary><input type="checkbox" aria-label="해금 체크"><span class="n">{ic}{u['n']}</span>{uicons(u['k'],chipify(esc(u['text']),_t))}<span class="tt">{chipify(esc(u['text']),_t)}{oyeok(_t,u['n'],txt=u['text'],ch=lambda z:chipify(esc(z),_t))}</span><span class="k">{CATI.get(t,'')} {t}</span></summary>
<div class="bdy"><p class="rw">🎁 보상 → {' · '.join(dlc_rw(x,_t) for x in u['rw'])}</p><p>{('<span class="bd bd-own">전용 · '+cb+'</span>') if cb else '<span class="bd">공통</span>'}</p>{dlc_rc(u['k'])}{''.join(f'<p class="guide">{x}</p>' for x in DTIP.get(u['k'],[]))}{_lnbox(u['k'])}{dgal(u['k'])}{clbox(u['k'])}</div></details>''')
    _od='<span class="lord"><button type="button" data-o="game">🎮 게임 순서</button><button type="button" data-o="rec">🧭 추천 순서</button></span>' if _t in DRECO else ''
    _lb=_d['name']
    DROWS[_t]=(f'<a class="vidban rsbg" style="--rsbg:url(https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/{RSAPP["bm"]}/header.jpg)" href="/vs/videos.html"><b>🎬 블러드문 영상 공략</b><span>▶ {len(_VID["list"])}편 · 해금 순서대로</span><i>›</i></a>' if _t=='bm' else '')+RSW(_t,_lb)+GBAR(_lb,len(rr),_DRD(_t))+chr(10).join(rr)+_DSB(_t)   # 12/6 럭키: DLC도 본편과 같은 틀 (색만 다름) · 12/9 🤫 비밀 = 게임 수수께끼
    if _t=='cv':CVROW={re.search(r'data-id="([^"]+)"',x).group(1):x for x in rr}   # 12/7 지도 구역별 해금
    for r in rr:
        t=re.search(r'data-type="([^"]+)"',r).group(1);ALLT[t]=ALLT.get(t,0)+1
afb=''.join(f'<button type="button" data-f="{t}">{ICA.get(t,"")} {t} {n}</button>' for t,n in sorted(ALLT.items(),key=lambda x:(x[0]=='기타',-x[1])))
NDLC=sum(len(d['rows']) for d in DLCU.values())
_INTRO={'base':'게임 해금 화면처럼 칸으로 나눴습니다 · 기본은 <b>열리는 순서(추천 순서)</b> · 같은 스킬의 레벨·진화는 붙여 놨습니다(🔗 한 판에 같이) · 번호는 게임 순서',
 'ed':f'💎 디오라마 해금 {len(U["unlocks"])}개 · 공략 · 지도 · 추천까지 · 먼저 필요한 해금을 체크하면 다음 줄이 열립니다'}
_INTRO.update({_t:f'{_d["name"]} 해금 {len(_d["rows"])}개 · 🧭 추천 순서는 본편과 같은 룰로 계산 (럭키 검수 중 ❓) · 먼저 필요한 해금을 체크하면 다음 줄이 열립니다' for _t,_d in DLCU.items()})   # 12/6 럭키: 칸마다 소개
(R/'_src/vs/unlocks.html').write_text(f'''title: 해금 {len(BU)+len(U["unlocks"])+NDLC}개 (본편 + DLC 전부)
desc: 뱀파이어 서바이벌 해금 조건 전체 · 본편 · 추가 · 에메랄드 디오라마 · 문스펠 · 포스카리 · 긴급회의 · 작전 총기 · 캐슬바니아 · 안테 챔버 · 블러드문 DLC 탭으로 나눔 · 먼저 필요한 해금을 체크해야 다음 해금이 보임 · 게임 데이터 기준.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 해금</div>
{cpage('🔓','해금',{'base':RSW('base','🧛 본편 + 추가')+f'''<div class="fbar" id="fGrp"><button type="button" class="on" data-g="">전체</button><button type="button" data-g="main">🧛 본편 {NMAIN}</button><button type="button" data-g="extra">➕ 추가 {len(BU)-NMAIN}</button><button type="button" data-g="secret">🤫 비밀 <!--SECN--></button><label class="only"><input type="checkbox" id="onlyLeft"> 미해금만 보기</label></div>'''+chr(10).join(brows[:NMAIN])+f'<div class="lhd" data-gi="{NMAIN}.5" data-ord="1e9">➕ 추가 (게임 해금 화면 {NMAIN+1}번부터)</div>'+chr(10).join(brows[NMAIN:])+'<!--SECROWS-->','ed':RSW('ed','💎 디오라마')+GBAR('💎 디오라마',len(U['unlocks']),_DRD('ed'))+'<p class="secnav"><a href="/vs/map.html#ed">🗺️ 지도</a> · <a href="/vs/chars.html#ed">🧛 캐릭터</a></p>'+chr(10).join(rows)+_DSB('ed'),**DROWS},hide={'extra'},intro=_INTRO,xtab='<a class="cpt-b cpt-x" href="/vs/secret/spells.html" style="--tc:#C8A0FF"><i>🔑</i><b>비밀 주문</b><small>143개</small></a>',top=f'''<p class="sub cpsub">게임 해금 화면처럼 칸으로 나눴습니다 · 기본은 <b>열리는 순서(추천 순서)</b> · 같은 스킬의 레벨·진화는 붙여 놨습니다(🔗 한 판에 같이) · 번호는 게임 순서</p>
<div class="prog"><div class="pb"><i id="pbar"></i></div><span id="ptxt"></span></div>
''',wrap='id="ulist" data-group="all" data-lock="1"')}
<p class="note">☑ 체크는 이 기기(브라우저)에만 저장됩니다. PC는 ☰ 메뉴 → 💾 세이브 파일 로드로 한 번에 채울 수 있습니다.</p>
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
# 예전 주소 → 통합 페이지로 (검색·링크 보존)
REDIR='''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>이동 중 · LucKey's Lab</title><link rel="canonical" href="https://luckeys-lab.github.io/vs/unlocks.html{h}">
<meta name="robots" content="noindex"><script>location.replace('/vs/unlocks.html'+(location.hash||'{h}'))</script><meta http-equiv="refresh" content="0;url=/vs/unlocks.html{h}"></head><body><a href="/vs/unlocks.html{h}">해금 페이지로 이동</a></body></html>'''
(R/'vs/base').mkdir(parents=True,exist_ok=True);(R/'vs/base/unlocks.html').write_text(REDIR.replace('{h}',''),encoding='utf-8')
for f in [R/'_src/vs/base/unlocks.html']:
    if f.exists():f.unlink()
print('base unlocks',len(BU))

# ── 디오라마 지도 (/vs/map.html) · 핀 = data/vs/ed/map.json (게임 맵 오브젝트 · tools/proto/edmap.py) · 보스 = data/vs/ed/bosses.json ──
MP=json.load(open(R/'data/vs/ed/map.json'))
BS=json.load(open(R/'data/vs/ed/bosses.json'))
ZNAME={int(k):v for k,v in MP['zones'].items()}
rowby={re.search(r'data-id="(ed-\d+)"',r).group(1):r for r in rows}
UN={u['n']:u for u in U['unlocks']}
def side(n):return dual(_side(n),_side(-n))
def ufix(t):
    for a,b in FIXT.items():t=t.replace(a,b)
    return t
def ulines(ns):return [[f'#{n} {ufix(UN[n]["text"])} → 🎁 {UN[n]["reward"]}','/vs/map.html#ed-%d'%n] for n in ns]
# 보스 · 관 미리보기 카드 (items.json에 EB_ · EC_ 로 넣음)
for p in MP['pins']:
    z=p['zone'];zn=ZNAME.get(z,'숨은 구역')
    if p['kind']=='boss':
        b=BS.get(p['id'],{});nm=p['label']
        ns=[u['n'] for u in U['unlocks'] if nm.split(' ')[0] in u['text'] and u['zone']!='전부']
        st=f"❤️ {b.get('hp')}{'×레벨' if b.get('hpxlv') else ''} · ⚔️ {b.get('power')} · 👟 {b.get('speed')}"
        bd=re.sub(r'\s+',' ',(b.get('d') or '').replace('\\n',' ')).strip()
        items['EB_'+p['id']]={'n':nm,'t':f'보스 · {zn}','d':(f"🎁 잡으면 {EDROP[p['id']]} 드랍 (럭키 플레이 확인)" if p['id'] in EDROP else ''),'p':st,'ul':ulines(sorted(set(ns))),'bn':b.get('ko') or nm,'bd':bd}
    if p['kind']=='coffin':
        ch=items.get('CH_'+p['id'],{});cn={'EME_RAPIERDUAL':2,'EME_SWORDBITE':25}.get(p['id'])
        items['EC_'+p['id']]={'i':ch.get('i'),'n':'⚰️ '+p['label'],'t':f'관 · {zn} · {_side(p["xm"])}','d':ch.get('d',''),'s':ch.get('s'),'si':ch.get('si'),'ul':ulines([cn]) if cn else [],'l':ch.get('l')}
_b=BS['EME_BOSS_OGRE']
items['EB_EME_BOSS_OGRE']={'n':'숨은 오우거','t':'보스 · 정션 남쪽 멀리','d':'게이트(포탈)에 들어가지 말고 정션에서 남쪽으로 날아가요 (이속이 빠르면 빈 공간도 지나가요) · 인버스는 북쪽 · 🎁 잡으면 에메랄드 휴거 드랍','p':f"❤️ {_b['hp']}{'×레벨' if _b['hpxlv'] else ''} · ⚔️ {_b['power']} · 👟 {_b['speed']}",'ul':ulines([41]),'bn':'숨은 오우거','bd':''}
(D/'items.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def pin_html(p,hub=False):
    st=f'--x:{p["x"]/256*100:.2f}%;--y:{p["y"]/280*100:.2f}%'
    xm=(f'<b>{dual(_arr(p["xm"]),_arr(-p["xm"]))}</b>' if p['xm'] else '')
    if p['kind']=='portal':
        z=int(re.search(r'biome(\d)',p['id']).group(1))
        if hub:
            side='l' if p['x']<100 else 'r' if p['x']>156 else ('t' if p['y']<140 else 'b')
            bn=next((x['label'] for x in MP['pins'] if x['zone']==z and x['kind']=='boss'),'')
            return f'<a class="pin k-portal" style="{st}" href="#z{z}" title="{esc(ZNAME[z])}">{z}<i class="zl zl-{side}">{esc(ZNAME[z])}<small>👹 {esc(bn)}{(' · 🎁 '+esc(EDROP[_bid])) if (_bid:=next((x['id'] for x in MP['pins'] if x['zone']==z and x['kind']=='boss'),None)) in EDROP else ''}</small></i></a>'
        return f'<a class="pin k-portal" style="{st}" href="#z7" title="정션으로">🌀</a>'
    if p['kind']=='item':
        it=items.get(p['id'],{});ic=f'<img src="{it["i"]}" alt="">' if it.get('i') else '💍'
        return f'<span class="pin k-item" style="{st}" data-pop="{p["pk"]}">{ic}{xm}</span>'
    if p['kind']=='coffin':return f'<span class="pin k-coffin" style="{st}" data-pop="{p["pk"]}">⚰️{xm}<i class="lbl">{esc(p["label"])}</i></span>'
    return f'<span class="pin k-boss" style="{st}" data-pop="{p["pk"]}">👹{xm}<i class="lbl">{esc(p["label"])}</i></span>'
def pin_li(p):
    if p['kind']=='portal':return f'<li>🌀 정션으로 가는 포탈 · {side(p["xm"])}</li>'
    if p['kind']=='item':return f'<li>{pop(items[p["id"]]["n"]) if p["id"] in items else esc(p["id"])} · {side(p["xm"])}</li>'
    if p['kind']=='coffin':return f'<li>⚰️ <b class="hf">관</b> · <span class="pop" data-pop="EC_{p["id"]}"><b class="hc">{esc(p["label"])}</b></span> · {side(p["xm"])}</li>'
    return f'<li>👹 보스 · <span class="pop" data-pop="EB_{p["id"]}"><b class="hb">{esc(p["label"])}</b></span> · {side(p["xm"])}</li>'
KO=['coffin','boss','portal','item']
def popkey(p):return {'item':p['id'],'coffin':'EC_'+p['id'],'boss':'EB_'+p['id']}.get(p['kind'])
NEAR=10   # 지도 그림 픽셀(256 기준) · 이보다 가까우면 한 묶음
for z in set(p['zone'] for p in MP['pins']):
    ps=[p for p in MP['pins'] if p['zone']==z and popkey(p)]
    for p in ps:
        grp=[q for q in ps if abs(q['x']-p['x'])<NEAR and abs(q['y']-p['y'])<NEAR]
        grp.sort(key=lambda q:KO.index(q['kind']))
        p['pk']=','.join(popkey(q) for q in grp)
OGPIN='<span class="pin k-ogre" style="--x:54.69%;--y:96%" data-pop="EB_EME_BOSS_OGRE">💀<i class="lbl">숨은 오우거 {}<small>정션에서 날아서</small></i></span>'.format(dual('⬇','⬆'))
def mapbox(z,ps,hub=False):
    return f'''<div class="map" data-z="{z}"><div class="mi"><img src="/assets/vs/ed/map/z{z}.png" alt="{esc(ZNAME[z])} 지도" loading="lazy">{''.join(pin_html(p,hub) for p in ps)}{OGPIN if hub else ''}</div><button type="button" class="mfull" aria-label="크게 보기">⛶</button><button type="button" class="bminv">🔄 반전</button></div>'''
zs=[]
for z in range(1,7):
    ps=[p for p in MP['pins'] if p['zone']==z];ps.sort(key=lambda p:KO.index(p['kind']))
    ur=[rowby[f'ed-{u["n"]}'] for u in U['unlocks'] if u.get('zone')==z]
    zs.append(f'''<section class="zone" id="z{z}"><h2>{z} · {esc(ZNAME[z])}</h2>
{mapbox(z,ps)}
<ul class="pins">{''.join(pin_li(p) for p in ps)}</ul>
{('<h3>이 구역 해금</h3>'+chr(10).join(ur)) if ur else ''}
<p class="back"><a href="#z7">↑ 정션 지도로</a></p></section>''')
hubp=[p for p in MP['pins'] if p['zone']==7]
allr=[rowby[f'ed-{u["n"]}'] for u in U['unlocks'] if u.get('zone')=='전부']
ogr=[rowby[f'ed-{u["n"]}'] for u in U['unlocks'] if u.get('zone')=='hub']
cof=[p for p in MP['pins'] if p['kind']=='coffin']
cofbox=''.join(f'<li><b class="hf">⚰️ {i}번 관</b> · <span class="pop" data-pop="EC_{p["id"]}"><b class="hc">{esc(p["label"])}</b></span> → <a href="#z{p["zone"]}">{p["zone"]} {esc(ZNAME[p["zone"]])}</a> · {side(p["xm"])}{" (시작 화면 기준)" if p["zone"]==1 else ""}</li>' for i,p in enumerate(sorted(cof,key=lambda p:p['zone']),1))
MAPED=f'''<div class="coffins"><h2>⚰️ 관 위치</h2><ul>{cofbox}</ul></div>
<p class="sub">게임 데이터 기준 · 정션에서 포탈 번호를 누르면 그 구역으로 · 아이콘·이름을 누르면 설명 · ⛶ 누르면 크게</p>
<div class="howto"><b>칸</b> = 지도 그림 한 장. 구역은 옆으로 같은 무늬가 계속 반복됩니다. <b>→2</b> 표시는 포탈로 도착한 화면에서 <b>오른쪽으로 2장</b> 더 가면 있다는 뜻입니다.</div>
<p class="note">지도마다 🔄 반전 = 인버스 모드 지도 (맵 전체 180도 회전)</p>
<div id="ulist" data-group="ed">
<section class="zone" id="z7"><h2>🌀 정션 (허브)</h2>
{mapbox(7,hubp,True)}
<h3>모든 구역 해금</h3>
{chr(10).join(allr)}
</section>
{chr(10).join(zs)}
<section class="zone" id="z9"><h2>💀 <b class="hb">숨은 오우거</b> · 정션 남쪽 멀리</h2>
<p>해금 조건은 <b class="hb pop" data-pop="EB_EME_BOSS_OGRE">숨은 오우거</b> 1마리 처치입니다. <b>게이트(포탈)에 들어가지 말고, 정션에서 남쪽으로 날아가세요.</b> 이동 속도가 빠르면 빈 공간도 지나갈 수 있습니다.</p>
<p>일시정지 지도에 <b>💀 해골 표시</b>가 방향을 알려줍니다. 일반은 <b>남쪽(6시)</b> · <b>인버스는 맵이 돌아가서 북쪽(12시)</b> · 위 🔄 버튼으로 바꿔 보세요. 잡으면 <b>🎁 에메랄드 휴거</b>를 떨궈요 (→ 💎40).</p>
<p class="note">게임 데이터에도 정션 훨씬 아래에 <span class="pop" data-pop="EB_EME_SUSPICIOUS_OGRE">수상한 오우거</span> 자리가 있습니다.</p>
{chr(10).join(ogr)}
</section>
</div>
'''
# 💎 12/20 제이: 디오라마 지도 = 캐슬 틀 (시안 페이지 /vs/edmap2.html · tools/proto/edstrip.py → assets/vs/ed/strip/zN.png + data/vs/ed/strip.json)
#  구역 = 도착 화면부터 옆으로 이어 붙인 띠 · 노란 길 · 보스 = 빨간 해골 · 템 = 아이콘 · 관 = 캐릭터 · 반전 = 그림 180° (글자는 바로)
EST=json.loads((D/'ed/strip.json').read_text(encoding='utf-8'))
EZC={1:'#e0a040',2:'#6fd0e0',3:'#7ad25a',4:'#b0b0b0',5:'#b07cff',6:'#3aa0ff'}
def _epin(q):
    st=f'--x:{q["x"]}%;--y:{q["y"]}%'
    if q['kind']=='boss':return f'<span class="pin ep epb" style="{st}" data-pop="EB_{q["id"]}" title="{esc(q["label"])}"><img src="/assets/vs/cv/boss_skull.png" alt=""></span>'
    if q['kind']=='item':
        it=items.get(q['id'],{});return f'<span class="pin ep" style="{st}" data-pop="{q["id"]}" title="{esc(it.get("n",q["id"]))}"><img src="{it.get("i","")}" alt=""></span>'
    if q['kind']=='coffin':
        ci=items.get('CH_'+q['id'],{}).get('i');return f'<span class="pin ep epc" style="{st}" data-pop="EC_{q["id"]}" title="관 · {esc(q["label"])}">'+(f'<img src="{ci}" alt="">' if ci else '⚰️')+'</span>'
    if q['kind']=='arrive':return f'<span class="pin ep epa" style="{st}" title="도착"><i></i><em>도착</em></span>'
    if q['kind']=='back':return f'<span class="pin ep epk" style="{st}" title="정션으로 돌아가는 포탈"><i></i><em>정션으로</em></span>'
    return ''
def _etl(t):
    k=t['k'];a='도착 화면' if k==0 else (f'→ {k}칸' if k>0 else f'← {-k}칸');b='도착 화면' if k==0 else (f'← {k}칸' if k>0 else f'→ {-k}칸')
    return f'<i class="etl" style="--x:{t["x"]}%">{dual(a,b)}</i>'
def _echip(q):
    if q['kind']=='boss':return f'<img class="ic" src="/assets/vs/cv/boss_skull.png" alt=""><span class="pop" data-pop="EB_{q["id"]}">{esc(q["label"])}</span>'+(f' · 🎁 {esc(EDROP[q["id"]])}' if q['id'] in EDROP else '')
    if q['kind']=='item':
        it=items.get(q['id'],{});return f'<span class="pop" data-pop="{q["id"]}"><img class="ic" src="{it.get("i","")}" alt="">{esc(it.get("n",q["id"]))}</span>'
    return f'⚰️ 관 · <span class="pop" data-pop="EC_{q["id"]}">{esc(q["label"])}</span>'
def _ezone(z):
    S=EST[str(z)];ps=[q for q in S['pins'] if q['kind'] in('boss','item','coffin')]
    bs=[q for q in ps if q['kind']=='boss'];ur=[rowby[f'ed-{u["n"]}'] for u in U['unlocks'] if u.get('zone')==z]
    xm=lambda q:next(p['xm'] for p in MP['pins'] if p['zone']==z and p.get('id')==q['id'])
    lst=''.join(f'<li>{_echip(q)} · {side(xm(q))}</li>' for q in ps)
    tl=''.join(_etl(t) for t in S['tiles']);pn=''.join(_epin(q) for q in S['pins'])
    head=f'<h3><b class="czn">{z}</b> {esc(ZNAME[z])} <small>🌀 정션 포탈 {z}에서 · 보스 {len(bs)}</small> <a class="czback" href="#ez7">◀ 전체</a></h3>'
    mp=f'<div class="map estrip"><div class="mi"><img src="/assets/vs/ed/strip/z{z}.png" alt="{esc(ZNAME[z])} 지도" loading="lazy" width="{S["w"]}" height="{S["h"]}">{tl}{pn}</div><button type="button" class="bminv">🔄 반전</button></div>'
    leg=f'<details class="czleg"><summary>📋 범례 · 보스 {len(bs)} · 템 {len(ps)-len(bs)}'+(f' · 해금 {len(ur)}' if ur else '')+f'</summary><ol class="mlist">{lst}</ol>'+(('<p class="czh">🔓 이 구역 해금</p>'+chr(10).join(ur)) if ur else '')+'</details>'
    return f'<section class="cvz ezn zone" id="ez{z}" style="--zc:{EZC[z]}">{head}\n{mp}\n{leg}</section>'
def _ehubpin(p):
    z=int(re.search(r'biome(\d)',p['id']).group(1));st=f'--x:{p["x"]/256*100:.2f}%;--y:{p["y"]/560*100:.2f}%'
    return f'<a class="pin czb" style="{st};--zc:{EZC[z]}" href="#ez{z}" title="{esc(ZNAME[z])}">{z}</a>'
def _ezrow(z):
    nm=lambda q:('💀 ' if q['kind']=='boss' else '⚰️ ' if q['kind']=='coffin' else '')+esc(q['label'] if q['kind']!='item' else items.get(q['id'],{}).get('n',q['id']))
    return f'<li style="--zc:{EZC[z]}"><a href="#ez{z}"><b class="czn">{z}</b> {esc(ZNAME[z])} · '+' · '.join(nm(q) for q in EST[str(z)]['pins'] if q['kind'] in('boss','item','coffin'))+'</a></li>'
# 12/20 제이: 정션은 위아래로 반복 · 남쪽으로 날아가면 같은 정션이 또 나오고 그 남쪽 게이트 자리 = 보스 소환존 (숨은 오우거)
_ehub=('<div class="map ehub"><div class="mi"><img src="/assets/vs/ed/strip/hub.png" alt="정션 지도 · 아래로 한 장 더" loading="lazy" width="768" height="1680">'+''.join(_ehubpin(p) for p in hubp)
  +'<i class="etl" style="--x:50%;top:51%">'+dual('⬇ 남쪽으로 날아가기 · 같은 정션이 또 나옴','⬆ 북쪽으로 날아가기 · 같은 정션이 또 나옴')+'</i>'
  +'<span class="pin ep epb" style="--x:54.69%;--y:87.86%" data-pop="EB_EME_BOSS_OGRE" title="숨은 오우거"><img src="/assets/vs/cv/boss_skull.png" alt=""><em class="epl">숨은 오우거 · 보스 소환존</em></span></div><button type="button" class="bminv">🔄 반전</button></div>')
EDMAP2=('<section class="cvz ezn zone ezhub" id="ez7" style="--zc:#ffd84d"><h3>🌀 정션 <small>구역 번호를 누르면 그 구역 지도</small></h3>\n'+_ehub
  +'\n<ol class="czlist">'+''.join(_ezrow(z) for z in range(1,7))+'</ol>\n'
  +f'<details class="czleg"><summary>📋 모든 구역 해금 {len(allr)} · 숨은 오우거 {len(ogr)}</summary>'+chr(10).join(allr)+chr(10).join(ogr)+'</details></section>\n'
  +'\n'.join(_ezone(z) for z in range(1,7)))
(R/'_src/vs/edmap2.html').write_text('title: 디오라마 지도 (시안)\ndesc: 에메랄드 디오라마 지도 시안 · 캐슬 틀\n'
  +'<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/map.html">지도</a> › 디오라마 (시안)</div>\n'
  +'<h1>💎 디오라마 지도 <small>시안 · 비교용</small></h1>\n'
  +'<p class="note">캐슬 지도 틀로 새로 만든 시안입니다 · 구역 지도 = 포탈로 도착한 화면부터 옆으로 이어 붙인 띠 · 🔄 반전 = 인버스 (그림 180° 회전)</p>\n'
  +'<div id="ulist" data-group="ed">'+EDMAP2+'</div>\n',encoding='utf-8')
# 본편 🗺️ (11/27 · data/vs/base_map.json ← tools/proto/map/ · 위치 = 게임 맵 데이터 · ↑↓는 Tiled y 뒤집음)
BMAP=json.loads((D/'base_map.json').read_text(encoding='utf-8'))
_MSKIP=('PIZZA','Pizza','ASTRALSTAIR_PIZZA','StartLeft','StartRight','Coffin')   # Coffin = 시작 자리 오브젝트 · 진짜 관 아님 (11/29 럭키: 시작 위치엔 관 절대 없음)
def _dir(xm,ym):return _clock(xm,ym)
def _mrow(o,tiled):
    ic=f'<img class="ic" src="{o["i"]}" alt="">' if o.get('i') else (f'<b class="bno">{o["_no"]}</b> ' if o.get('_no') else '⚰️ ' if o['t'] in('CFF','Coffin','COFFIN_LYCA') else '📍 ')
    nm=f'<span class="pop" data-pop="{o["t"]}">{esc(o["n"])}</span>' if o['t'] in items else esc(o['n'])
    ch=''
    cf=' class="mcof"' if o['t'] in('CFF','Coffin','COFFIN_LYCA') else ''
    zz=f' · {o["z"]}구역' if o.get('z') and not o.get('cd') else ''
    return f'<li{cf}>{ic}{nm}{zz}{(" · <b>"+(o.get("cd") or _dir(o["xm"],o["ym"]))+"</b>") if tiled else ""}{ch}</li>'
_INVM={'FOREST','LIBRARY','WAREHOUSE','TOWER','RASH'}   # 반전 해금·비밀이 있는 맵 (11/29)
def _mins(m):   # 시작 주변 확대 (11/29 · 달빛처럼 시작 칸에 장비가 몰린 맵)
    i=m.get('ins')
    if not i:return ''
    pins=''.join(f'<span class="bpin"{(" data-pop=%s" % chr(34)+o["t"]+chr(34)) if o["t"] in items else ""} title="{esc(o["n"])}" style="left:{o["pos"][0]}%;top:{o["pos"][1]}%">'+(f'<img src="{o["i"]}" alt="">' if o.get('i') else '<i>📍</i>')+'</span>' for o in i['o'])
    pins+=f'<span class="bpin bst" style="left:{i["st"][0]}%;top:{i["st"][1]}%">⭐</span>'
    return f'<h3 class="bins">🔍 시작 주변 확대 <small>{len(i["o"])}</small></h3><div class="bmw"><div class="bmin"><img class="bmbg" src="{i["img"]}?v={hashlib.md5((R/i["img"][1:]).read_bytes()).hexdigest()[:8]}" alt="{esc(m["n"])} 시작 주변" loading="lazy" width="{i["w"]}" height="{i["h"]}">{pins}</div></div>'
# 🔓 지도 맨 위 해금 한 줄 (12/1 럭키: "해금 : 내용" 정도로)
_SUNL={}
for _i,_u in enumerate(json.loads((D/'base_unlocks.json').read_text(encoding='utf-8')),1):
    for _r in (_u['reward'] if isinstance(_u['reward'],list) else [_u['reward']]):
        if _r.startswith('스테이지 '):_SUNL.setdefault(_r[5:],(_i,_u['id'],_u.get('text_fix') or _u['text']))
_MUNLX={'Foscari 심연':'케이타로 호수의 봉인 파괴','Holy Forbidden':'달빛에서 15분 버티면 들어감 · 한 번 간 뒤엔 스테이지 선택의 Hidden Ground'}
def _munl(n):
    if n in _MUNLX:return f'<p class="munl">🔓 해금 : {esc(_MUNLX[n])}</p>'
    u=_SUNL.get(n)
    if not u:return '<p class="munl">🔓 해금 : 기본 해금</p>'
    return f'<p class="munl">🔓 해금 : <a href="/vs/unlocks.html#b-{u[1]}">{esc(u[2])}</a></p>'
_MTIP={'WHITEOUT':'💬 무기는 룬 트레이서 하나면 끝. 방어력 + 복제 반지 같이 올리고, 아르카나는 진주의 왈츠 · 근원 추천. 동굴 안에서 버티다가 회중시계 먹고, 적이 얼어 있을 때 다음 동굴로 달리기',
 'MACHINE':'⚠ 들어가면 아르카나 · 유물 · 황금알을 뺏김 → 기본 무기가 센 캐릭터(레다 · 분 마라비오) 추천 · 디렉터는 알아서 거리를 두니 그냥 계속 때리기 · 가면이 다 깨지면 해골 → 해골까지 다 깨면 끝 · 중간에 강제로 죽어도 디렉터가 살려줌'}   # 12/3 럭키 플레이 팁 · 12/4 에우다이모니아(럭키가 준 공략 글)
# 1/2 제이: 홀리 포비든 로드맵 (바닥 실선 · 안 보이는 길 점선 · 캐슬 에피8과 같은 복도)
_X=[10,543,640,735,830,925,1020,1115,1210,1305,1400,1495,1592,1700];_Y=[168,97,168,97,168,97,168,238,168,97,26,97,168]
_RTX='<svg class="mrt" viewBox="0 0 2000 252" preserveAspectRatio="none"><polyline points="'+' '.join(f'{_X[i]},{y} {_X[i+1]},{y}' for i,y in enumerate(_Y))+'"/><polyline class="air" points="1700,168 1855,175"/></svg>'
def _mcard(m):
    ob=[o for o in m['o'] if o['t'] not in _MSKIP and not o['t'].startswith('PIZZA') and o['n']!='❓' and items.get(o['t'],{}).get('t')!='소모품' and o['t']!='ROSARYX']   # 11/29 럭키: 장비(스킬·패시브)·관·유물 전부 · 소모품만 뺌   # 규칙: 소모품·드랍은 지도에 안 넣음 (dlc_rules)
    _by={}
    for o in ob:_by.setdefault(o['t'],[]).append(o)
    ob=[o for L in _by.values() for o in ([x for x in L if x.get('ch') is None or x['ch']>=1] or [max(L,key=lambda x:x['ch'])])]   # 12/12 제이: 확률 자리 = 확정 하나만
    ob.sort(key=lambda o:(0 if o['t'].startswith('RELIC') else 1 if o['t'] in('CFF','Coffin','COFFIN_LYCA') else 2,o['n']))
    far=''.join(f'<li>📍 {esc(f["n"])} · <b>{_dir(f["xm"],f["ym"])}</b> (아주 멀리)</li>' for f in m['far'])
    if m['k']=='FB_HIGHWAY':how='오른쪽으로만 자동 진행하는 고속도로 맵 · 뒤로 못 감 · 관은 오른쪽으로 2분쯤 달리면 나오고, 지나치면 다시 시작해야 합니다';ob=[o for o in ob if o['t']=='CFF'];m=dict(m,o=ob)
    elif m.get('road'):how='오른쪽으로만 자동 진행하는 고속도로 맵 · 고정 아이템 없음 · ⭐ = 시작';ob=[]
    else:how=('반복 맵 · ⭐ = 시작 · ⚰️ 관 · 🟢 유물 · 방향은 시계 기준(12시 = 위)'+(' · 🔄 반전 = 반전 모드 지도(180도 회전 · 방향 +6시)' if m['k'] in _INVM else '') if m['tiled'] else '⭐ = 시작 · ⚰️ 관 · 🟢 유물 · 아이콘 = 실제 자리')
    if m['k']=='STAGEX':how+=' · 달빛 15분으로 처음 들어감 · 한 번 간 뒤엔 스테이지 선택의 Hidden Ground로 바로 · 이속 빠르고 잘 안 죽는 캐릭터 추천 · 🧭 복도 오른쪽 끝에서 멈추지 말고 점선(안 보이는 길)을 따라 계속 오른쪽 → 노란색 신호'
    # 12/25 제이: 윗줄 범례 뺌 (아래 아이콘 목록이 범례) · 맵 고유 안내만 남김
    _mspec=how if (m['k']=='FB_HIGHWAY' or m.get('road')) else (how.split(' · 달빛 15분',1)[1].join(['달빛 15분','']) if m['k']=='STAGEX' else '')
    _NO='①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳';_k=0   # 12/25 제이: 아이콘 없는 핀 = 번호 (뭐가 뭔지 구분) · 관 = 하이라이트만
    if m['k']=='BMN_BLOODMOON':ob=ob+[{'t':'BOSS_'+e,'n':n,'i':'/assets/vs/cv/boss_skull.png','xm':0,'ym':0,'ch':None,'pos':[round(x,1),round(y,1)]} for e,n,(x,y) in [('BMN_BOSS_ASHTART','애쉬타트',(66.07638888888889, 42.65548890221956)),('BMN_BOSS_SARGON','사르곤',(59.229166666666664, 9.330293941211758)),('BMN_BOSS_CONGREGATION','신도단',(20.540208333333332, 30.922375524895024))]]   # 12/26 제이: 지도 보스 = 해골
    for o in ob:
        if o['t']=='ARCANACHEST' and not o.get('i'):o['i']='/assets/vs/i/BoxArcana.png'
        if o['t']=='BossPlateSpawn' and not o.get('i'):o['i']='/assets/vs/cv/boss_skull.png'   # 12/26 제이: 지도 보스 = 해골   # 12/25 제이: 번호 말고 보라 상자 아이콘 (게임 BoxArcana)
    _nn=[o for o in ob if not o.get('i') and o['t'] not in('CFF','Coffin','COFFIN_LYCA')]
    _ord=[];[_ord.append(o.get('n','')) for o in _nn if o.get('n','') not in _ord]
    for o in ob:o.pop('_no',None)
    _leg=[]
    for _n in _ord:   # 같은 이름끼리 번호 이어서 (발판 ①~⑤)
        _a=_k
        for o in _nn:
            if o.get('n','')==_n:o['_no']=_NO[_k%20];_k+=1
        _leg.append(f'{_NO[_a%20]}{"~"+_NO[(_k-1)%20] if _k-1>_a else ""} {esc(_n)}')
    if _leg:how+=' · '+' · '.join(_leg)
    grp={}
    for o in ob:
        if m.get('ins') and o['xm']==0 and o['ym']==0:continue   # 시작 칸 = 아래 확대 지도
        if o.get('pos'):grp.setdefault(tuple(o['pos']),[]).append(o)
    pins=[];rts=[]
    for (x,y),os_ in grp.items():
        n=len(os_)
        for i,o in enumerate(os_):
            dx=(i-(n-1)/2)*22
            img=f'<img src="{o["i"]}" alt="">' if o.get('i') else ('<i class="bcofi">⚰️</i>' if o['t'] in('CFF','Coffin','COFFIN_LYCA') else f'<i class="bno">{o["_no"]}</i>')
            ch=''
            pop=f' data-pop="{o["t"]}"' if o['t'] in items else ''
            cof=' bcof' if o['t'] in('CFF','Coffin') else ' brel' if o['t'].startswith('RELIC_') else ''
            rid=f' data-r="{m["k"].lower()}-{len(pins)}"' if o.get('r') else ''
            if o.get('r'):rts.append(f'<polyline id="r-{m["k"].lower()}-{len(pins)}" points="{" ".join(f"{a},{b}" for a,b in o["r"])}"/>')
            if m.get('zones') and o['ym']:ch=f'<b class="bym">{"↑" if o["ym"]>0 else "↓"}{abs(o["ym"])}</b>'   # 12/3 웨스트우드: 위아래 반복 칸
            pins.append(f'<span class="bpin{cof}"{pop}{rid} title="{esc(o["n"])}" style="left:calc({x}% + {dx:.0f}px);top:{y}%">{img}{ch}</span>')
    for x,y in m.get('st',[]):pins.append(f'<span class="bpin bst" style="left:{x}%;top:{y}%">⭐</span>')
    for z in m.get('zones',[]):pins.append(f'<span class="bzon" style="left:{z["pos"][0]}%;top:{z["pos"][1]}%">{z["n"]}</span>')   # 12/3 구역 번호
    for k in m.get('locks',[]):pins.append(f'<span class="wlock" title="{esc(k["d"])}" style="left:{k["pos"][0]}%;top:{k["pos"][1]}%">{esc(k["n"])}</span>')
    if m.get('zones'):how='⭐ = 시작 · ①②③ = 구역 · 🔒 룰렛 N승 = 상인 룰렛에 N번 당첨되면 열리는 다리 · 맵이 위아래로 반복됨 · 가장자리 ↑↓숫자 = 그 기둥에서 맵이 그만큼 위/아래로 반복된 곳에 있음 (일시정지 지도와 같음)'
    return f'''<section class="bmap" id="m-{m["k"].lower()}"><h2>{esc(m["n"])} <small>{len(ob)}</small></h2>{_munl(m["n"])}{('<p class="munl mzon">'+esc(m['zinfo'])+'</p>') if m.get('zinfo') else ''}{('<p class="mtip">'+link_names(_MTIP[m['k']])+'</p>') if m['k'] in _MTIP else ''}
<div class="bmw"><div class="bmin">{('<svg class="brt" viewBox="0 0 100 100" preserveAspectRatio="none">'+''.join(rts)+'</svg>') if rts else ''}<img class="bmbg{' tall' if m['h']>m['w']*1.2 else ''}" src="{m["img"]}?v={hashlib.md5((R/m["img"][1:]).read_bytes()).hexdigest()[:8]}" alt="{esc(m["n"])} 지도" loading="lazy" width="{m["w"]}" height="{m["h"]}">{_RTX if m["k"]=="STAGEX" else ""}{"".join(pins)}</div><button type="button" class="bmfull" aria-label="크게 보기">⛶</button>{'<button type="button" class="bminv">🔄 반전</button>' if m['k'] in _INVM else ''}</div>
{_mins(m)}{(f'<p class="note">{_mspec}</p>') if _mspec else ""}<ul class="mlist"><li class="mst">⭐ 시작</li>{_mlist(ob,m["tiled"])}{far}</ul></section>'''
def _mtab(ms,lb):
    nav=' '.join(f'<a href="#m-{m["k"].lower()}">{esc(m["n"])}</a>' for m in ms)
    return f'<p class="sub">{lb} 지도 {len(ms)}곳 · 게임 맵 데이터로 그림 · 아이콘을 누르면 설명</p><p class="secnav">{nav}</p>'+''.join(_mcard(m) for m in ms)
# 🦇 캐슬바니아 지도 (11/30 · data/vs/cv/map.json ← tools/proto/cvmap.py · 위치 = 게임 맵 데이터(tp_castledraculanew) · 보스 번호 = 위키 지도 순서 · 단계 = 게임 데이터 requiresItem)
CVM=json.loads((D/'cv/map.json').read_text(encoding='utf-8'))
CVDOOR=json.loads((D/'cv/doors.json').read_text(encoding='utf-8'))   # 12/14 제이: 무늬 벽(통과) · 공략 확대 지도 (tools/proto/cvguide.py)
_GATENO=json.loads((D/'cv/gates.json').read_text(encoding='utf-8'))['gates']   # 12/15 제이: 🌀N = N번 타면 도착 · 0 = 시작 포탈
def _gno(pos):return min(_GATENO,key=lambda q:(q['pos'][0]-pos[0])**2+(q['pos'][1]-pos[1])**2)['no']
CVM['pins']+=[{'k':'door','n':d['n'],'pos':d['pos'],'ph':0,'ic':d.get('ic','🚪')} for d in CVDOOR['doors']]
_PHN=['📖 본편','🌙 에필로그 · 블랙 디스크 후','🔷 에필로그 · 켜켜히 쌓인 비밀 후']
def _cvpin(o):
    k=o['k'];ph=o.get('ph',0);t=o.get('t');pop=f' data-pop="{t}"' if t and t in items else ''
    if k=='st':return f'<span class="bpin bst" data-ph="0" style="left:{o["pos"][0]}%;top:{o["pos"][1]}%">⭐</span>'
    if k=='door':return f'<span class="bpin cdoor" data-ph="0" title="{esc(o.get("n","무늬 벽 (통과)"))}" style="left:{o["pos"][0]}%;top:{o["pos"][1]}%"><i>{o.get("ic","🚪")}</i></span>'
    if k=='gate':_n=_gno(o['pos']);return f'<span class="bpin cgate" data-ph="0" title="{"시작 포탈" if not _n else f"🌀{_n} 포탈 · {_n}번 타면 도착"}" style="left:{o["pos"][0]}%;top:{o["pos"][1]}%"><i>🌀</i>'+(f'<em class="cgn">{_n}</em>' if _n else '')+'</span>'
    ic=o.get('i') or items.get(t,{}).get('i')
    img=f'<img src="{ic}" alt="">' if ic else '<i>📍</i>'
    cls={'cof':' bcof','rel':' brel','yel':' byel'}.get(k,'')
    lb=f'<em class="cbl">{esc({"CVC_TP_DRACULA":"드라큘라"}.get(t,o["n"].split(" ")[0]))}</em>' if k=='cof' else ''
    return f'<span class="bpin{cls}"{pop} data-ph="{ph}" title="{esc(o["n"])}" style="left:{o["pos"][0]}%;top:{o["pos"][1]}%">{img}{lb}</span>'
def _cvboss(b):
    img='<img src="/assets/vs/cv/boss_skull.png" alt="">'   # 12/20 제이: 보스 핀 = 게임 보스 표시 해골 하나로 (원본은 나중에 rip에서 · 지금은 캡처)
    return f'<span class="bpin cboss ph{b["ph"]}" data-pop="{b["t"]}" data-ph="{b["ph"]}" title="#{b["no"]} {esc(b["n"])}" style="left:{b["pos"][0]}%;top:{b["pos"][1]}%">{img}<b>{b["no"]}</b><em class="cbl">{esc(b["n"])}</em></span>'
def _cvrow(b):
    img=f'<img class="ic" src="{b["i"]}" alt="">' if b['i'] else '💀 '
    dr=items.get(b['drop']) if b['drop'] else None
    drh=f' · 🎁 <span class="pop" data-pop="{b["drop"]}">'+(f'<img class="ic" src="{dr["i"]}" alt="">' if dr.get('i') else '')+f'{esc(dr["n"])}</span>' if dr else ''
    sp=' · 🧛 리히터로만 · 왕좌의 방 · 이기면 엔딩 + 블랙 디스크' if b['k']=='DEATH' else ''
    _bc=CVZ['bcls'].get(str(b['no']),{});sp=(' · <b class="bcl ev">🎭 이벤트</b>' if _bc.get('c')=='event' else ' · <b class="bcl">🏰 일반</b>')+sp
    return f'<li class="ph{b["ph"]}" data-ph="{b["ph"]}"'+(f' data-rt="{b["no"]}"' if any(r["ok"] and r["to"]==b["no"] for r in CVM.get("routes",[])) else '')+f'><em class="cbn">{b["no"]}</em>{img}<span class="pop" data-pop="{b["t"]}">{esc(b["n"])}</span>{sp}{drh}</li>'
_cvw=[o for o in CVM['pins'] if o['k']=='w'];_cvc=[o for o in CVM['pins'] if o['k']=='cof']
# 🗺️ 12/7 럭키: 구역 = 게이트 → 다음 게이트 (보스 번호 순 = 로드맵) · 보스 분류 🏰 일반 · ⏱️ 필드 · 🎭 이벤트 (data/vs/cv/zones.json ← tools/proto/cvzones.py)
CVZ=json.loads((D/'cv/zones.json').read_text(encoding='utf-8'));_CB={b['no']:b for b in CVM['bosses']}
CVZ['zones']=json.loads((D/'cv/zones7.json').read_text(encoding='utf-8'))['zones']   # 12/9 제이: 지도 구역 = 7개 (포탈 하나씩) · bcls · field 는 그대로
def _cvchip(t):
    it=items.get(t) or items.get('DW_'+t) or {};k=t if t in items else 'DW_'+t
    return f'<span class="pop cvch" data-pop="{k}">'+(f'<img class="ic" src="{it["i"]}" alt="">' if it.get('i') else '')+esc(it.get('n',t))+'</span>' if it else ''
def _cvzone(z):
    bs=''.join(f'<li><em class="cbn">{n}</em>'+(f'<img class="ic" src="{_CB[n]["i"]}" alt="">' if _CB[n]['i'] else '💀 ')+f'<span class="pop" data-pop="{_CB[n]["t"]}">{esc(_CB[n]["n"])}</span>'+(' · <b class="bcl ev">🎭 이벤트</b>' if CVZ['bcls'][str(n)]['c']=='event' else '')+(f' · 🎁 {_cvchip(_CB[n]["drop"])}' if _CB[n].get('drop') else '')+'</li>' for n in z['bosses'])
    ex=' · '.join(x for x in [_cvchip(t) for t in z['cof']+z['items']] if x)
    ul=[CVROW[k] for k in z['ul'] if k in CVROW]

    zm=ZM[z['z']-1]
    return f'''<section class="cvz" id="cz{z["z"]}" data-ph="{z["ph"]}" style="--zc:{zm["col"]}"><h3><b class="czn">{z["z"]-1}</b> 구역 <small>🌀 {esc(zm["from"])}에서 출발 · 보스 {len(z["bosses"])}</small> <a class="czback" href="#cvmap">◀ 전체</a></h3>
{_czview(z)}
<details class="czleg"><summary>📋 범례 · 이 구역 보스 {len(z["bosses"])}{(' · 템 '+str(len(z["cof"])+len(z["items"]))) if ex else ''}{(' · 해금 '+str(len(ul))) if ul else ''}</summary>
<p class="czh">💀 보스</p><ol class="mlist cvb">{bs}</ol>{('<p class="czh">⚰️ 관 · 🗡️ 템</p><p class="cvx">'+ex+'</p>') if ex else ''}{('<p class="czh">🔓 이 구역 해금</p>'+chr(10).join(ul)) if ul else ''}</details></section>'''
# 🗺️ 12/8 럭키: 구역 지도 (data/vs/cv/zmap.json ← tools/proto/cvzonemap.py) · 전체 = 색 구역 + 번호 · 누르면 그 구역 지도(한 바퀴 로드맵 + 아이콘) · 📋 범례
ZM=json.loads((D/'cv/zmap.json').read_text(encoding='utf-8'))['zones']
for _z in ZM:   # 무늬 벽 → 구역 지도에도 (구역 box = 성 지도 px)
    _bx=_z['box']
    for _d in CVDOOR['doors']:
        if _d['z']==_z['z']:
            _x=_d['pos'][0]/100*CVM['w'];_y=_d['pos'][1]/100*CVM['h']
            _z['pins'].append({'k':'door','ic':_d.get('ic','🚪'),'n':_d['n'],'pos':[round((_x-_bx[0])/(_bx[2]-_bx[0])*100,2),round((_y-_bx[1])/(_bx[3]-_bx[1])*100,2)],'ph':0})
def _czpin(p):
    if p.get('k')=='door':return _cvpin(p)
    t=p.get('t');ic=p.get('i') or items.get(t,{}).get('i');pop=f' data-pop="{t}"' if t in items else ''
    return f'<span class="bpin"{pop} title="{esc(p["n"])}" style="left:{p["pos"][0]}%;top:{p["pos"][1]}%">'+(f'<img src="{ic}" alt="">' if ic else '<i>📍</i>')+'</span>'
def _czview(z):
    zm=ZM[z['z']-1];bs=''.join(f'<span class="bpin cboss" data-pop="{_CB[b["no"]]["t"]}" title="#{b["no"]} {esc(_CB[b["no"]]["n"])}" style="left:{b["pos"][0]}%;top:{b["pos"][1]}%">'+'<img src="/assets/vs/cv/boss_skull.png" alt="">'+f'<b>{b["no"]}</b></span>' for b in zm['bosses'])
    gs=''.join(f'<span class="bpin cgate" title="{esc(g["n"])}" style="left:{g["pos"][0]}%;top:{g["pos"][1]}%"><i>🌀</i>'+(f'<em class="cgn">{zm["z"]-1}</em>' if zm["z"]>1 else '')+(f'<em class="cgl">출발</em>' if g['n']==zm['from'] else '')+'</span>' for g in zm['gates'])
    return f'<div class="czw"><img src="{zm["img"]}" alt="{z["z"]-1}구역 지도" loading="lazy" width="{zm["w"]}" height="{zm["h"]}">{gs}{"".join(_czpin(p) for p in zm["pins"])}{bs}</div>'
def _fmin(wh):
    bi=[w for w in wh if w[0]!='모든 구역'];al=sorted(set(m for _,ms in wh for m in ms));cm=sorted(set.intersection(*[set(ms) for _,ms in bi])) if bi else []
    return ('어느 구역이든 '+'·'.join(map(str,cm))+'분' if cm else '')+((' · 구역 따라 '+'·'.join(map(str,[m for m in al if m not in cm]))+'분') if [m for m in al if m not in cm] else '')
_cvf=''.join(f'<li><b>{esc(f["n"])}</b> · ⏱️ {_fmin(f["where"])}'+(' · 🔓 '+' · '.join(f'<a href="/vs/unlocks.html#{next(u["k"] for u in DLCU["cv"]["rows"] if u["n"]==n)}">🦇{n}</a>' for n in f['ul']) if f['ul'] else '')+'</li>' for f in CVZ['field'])
_czrow=lambda z:f'<li style="--zc:{ZM[z["z"]-1]["col"]}"><a href="#cz{z["z"]}"><b class="czn">{z["z"]-1}</b> 🌀 {esc(ZM[z["z"]-1]["from"])} · '+' · '.join(esc(_CB[n]["n"]) for n in z["bosses"])+'</a></li>'
CVOV=f'''<div class="cvov" id="cvmap"><img src="/assets/vs/cv/zones.jpg?v={hashlib.md5((R/'assets/vs/cv/zones.jpg').read_bytes()).hexdigest()[:8]}" alt="드라큘라 성 구역 지도" width="2264" height="1144">{"".join(f'<a class="czb" href="#cz{z["z"]}" style="left:{z["c"][0]}%;top:{z["c"][1]}%;--zc:{z["col"]}">{z["z"]-1}</a>' for z in ZM)}</div>
<p class="note">구역 번호를 누르면 그 구역 지도 · 길(금색 선)은 🌀 포탈에서 출발해 템·보스를 한 바퀴 도는 길 · 벽처럼 보여도 길이 지나가면 들어갈 수 있는 곳</p>
<ol class="czlist">{"".join(_czrow(z) for z in CVZ["zones"])}</ol>'''
CVZONES=f'''<h3>🗺️ 구역 · 로드맵 <small>구역마다 🌀 포탈 하나</small></h3>
<p class="note">🏰 일반 = 지도 자리에 고정 · 🎭 이벤트 = 조건이 있어야 나옴 · ⏱️ 필드 = 시간표대로 웨이브에 나옴 (지도 자리 없음)</p>
{"".join(_cvzone(z) for z in CVZ["zones"])}
<h3>⏱️ 필드 보스 {len(CVZ["field"])} <small>시간 되면 웨이브로 나옴 · 지도 자리 없음</small></h3>
<ul class="mlist cvfb">{_cvf}</ul>'''
MAPCV=f'''<p class="sub">캐슬바니아(Ode to Castlevania) 성 전체 지도 · 게임 맵 데이터로 표시 · 아이콘을 누르면 설명</p>
<div class="cvflow"><b>진행 순서</b><ol><li>🔴 빨간 서클을 밟으면 보스 등장 · 게이트 보스를 잡으면 🌀 순간이동 포탈이 열림</li><li>🧛 <b>리히터 벨몬드</b>로 탑 꼭대기 왕좌의 방 → 드라큘라 관 → <b>데스</b>와 싸움 → 이기면 <b>엔딩</b> + 블랙 디스크</li><li>🌙 엔딩 후 = 에필로그 · 블랙 디스크로 새 보스·구역이 열리고, 켜켜히 쌓인 비밀을 얻으면 마지막 보스들까지</li></ol></div>
{CVOV}
{CVZONES}
<details class="cvold"><summary>🔍 성 전체 상세 지도 · 보스·관·장비 목록 <small>PC 추천</small></summary>
<section class="bmap cvm" id="m-castle" data-f="a"><h2>드라큘라 성 <small>보스 {len(CVM["bosses"])} · 관 {len(_cvc)} · 장비 {len(_cvw)}</small></h2><p class="munl">🔓 해금 : 캐슬바니아(Ode to Castlevania) DLC가 있으면 바로 열림</p>
<p class="cvfs"><button type="button" class="cvf on" data-f="a">전체</button><button type="button" class="cvf" data-f="0">📖 본편</button><button type="button" class="cvf" data-f="1">🌙 에필로그</button></p>
<div class="bmw"><div class="bmin"><img class="bmbg" src="{CVM["img"]}?v={hashlib.md5((R/CVM["img"][1:]).read_bytes()).hexdigest()[:8]}" alt="드라큘라 성 지도" loading="lazy" width="{CVM["w"]}" height="{CVM["h"]}"><svg class="brt" viewBox="0 0 100 100" preserveAspectRatio="none">{"".join(f'<polyline id="r-cv-{r["to"]}" data-from="{esc(r.get("fromn",""))}" points="{" ".join(f"{a},{b}" for a,b in r["pts"])}"/>' for r in CVM.get("routes",[]) if r["ok"])}</svg>{"".join(_cvpin(o) for o in CVM["pins"])}{"".join(_cvboss(b) for b in CVM["bosses"])}</div><button type="button" class="bmfull" aria-label="크게 보기">⛶</button></div>
<div class="cvr" data-n="0"><button type="button" class="cvrp" aria-label="이전">◀</button><span class="cvrl">🧭 길 안내 · ▶를 누르면 #1부터</span><button type="button" class="cvrn" aria-label="다음">▶</button></div>
<p class="note">🧭 길 = 그 보스 차례에 열려 있는 🌀 포탈 중 가장 가까운 곳에서 걷는 길 (게임 벽 데이터 · 포탈 번호 ↔ 게이트 짝 ❓ 확인 중 · 잠긴 문은 아직 반영 안 됨) · ⭐ 시작 · 🟡 관 · 🟢 유물 · 💛 노란색 신호가 있으면 나오는 숨은 아이템 · 숫자 = 보스 순서 (노랑 = 언제든 · 하늘 = 블랙 디스크 후 · 파랑 = 켜켜히 쌓인 비밀 후) · 🌀 순간이동 포탈 · 소모품은 표시 안 함 · ⛶ 크게 보기 · 말파스는 25분에 어디서든 등장(하이퍼 해금)</p>
<h3>💀 보스 {len(CVM["bosses"])} <small>번호 순서대로 잡으면 편함 · 번호를 누르면 🧭 길</small></h3>
<ul class="mlist cvb">{"".join(_cvrow(b) for b in CVM["bosses"])}</ul>
<h3>⚰️ 관 {len(_cvc)}</h3><ul class="mlist">{"".join(f'<li class="mcof"><img class="ic" src="{o["i"]}" alt=""><span class="pop" data-pop="{o["t"]}">{esc(o["n"])}</span> · {_PHN[o["ph"]]}</li>' for o in _cvc)}</ul>
<h3>🗡️ 장비 {len(_cvw)}</h3><ul class="mlist">{"".join(f'<li><img class="ic" src="{items[o["t"]]["i"]}" alt=""><span class="pop" data-pop="{o["t"]}">{esc(o["n"])}</span>'+(' · 🔒 블랙 디스크 후' if o["ph"]==1 else '')+'</li>' for o in sorted(_cvw,key=lambda o:(o["ph"],o["n"])))}</ul>
</section></details>'''
_mb=[m for m in BMAP if not m['k'].startswith('EX_')];_mx=[m for m in BMAP if m['k'].startswith('EX_')]
DMAP=json.loads((D/'dlc/maps.json').read_text(encoding='utf-8'))   # 12/12 DLC 지도 (tools/proto/map/dlcr.py → dlcmapdata.py)
_DGN={'ms':'문스펠','fs':'포스카리','em':'긴급회의','og':'작전 총기','ac':'안테 챔버','bm':'블러드문'}
MAPD={g:_mtab([m for m in DMAP if m['g']==g],n)+'<p class="note">봉인 · 발판 · 텔레포트 = 📍 · 같은 장비가 여러 자리에 확률로 나오면 확정 자리 하나만 표시</p>' for g,n in _DGN.items()}
MAPB=_mtab(_mb,'본편')+'<p class="note">일 몰리제 · 뼈의 대지 · 푸른 초원은 게임에 맵 타일이 없어서 준비 중</p>';MAPX=_mtab(_mx,'추가')
(R/'_src/vs/map.html').write_text(f'''title: 지도 (본편 + DLC)
desc: 뱀파이어 서바이벌 지도 · 본편 {len(_mb)}곳 · 추가 {len(_mx)}곳 유물·관·아이템 위치 · 에메랄드 디오라마 지도. 관 2개 위치와 정션(허브) · 구역 6곳의 보스 · 패시브 위치를 게임 데이터로 표시.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 지도</div>
{cpage('🗺️','지도',dict({'base':MAPB,'extra':MAPX,'cv':MAPCV,'ed':MAPED},**MAPD))}
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
redir('vs/ed/map.html','/vs/map.html','#ed')
print('ed map',len(MP['pins']))

# ── 🤫 비밀 페이지 /vs/secrets.html (칸: 본편 · DLC) · data/vs/secrets.json (tools/proto/secrets.py) ──
SEC=json.load(open(R/'data/vs/secrets.json'))
# 비밀 위치 안내 (11/29 · 반전 = 180도 회전 → 방향 +6시)
_pi=next((o for m in _BMP if m['k']=='LIBRARY' for o in m['o'] if o['t']=='Piano'),None)
def _inv(c):
    if '시 방향' not in c:return c
    h=int(c.split('시')[0]);return f'{(h+6-1)%12+1}시 방향'
STIP={}
_SG=json.loads((D/'secret_guides.json').read_text(encoding='utf-8'))   # 럭키 블로그 비밀 01~23 (11/29 · 내일 럭키 검수)
_MAPK={m['k'] for m in _BMP}
_SNM={'MOLISE':'일 몰리제','BONEZONE':'뼈의 대지','GREENACRES':'푸른 초원'}
for _sid,_g in _SG.items():
    _mk=_g.get('m');_mn=next((m['n'] for m in _BMP if m['k']==_mk),_SNM.get(_mk,'')) if _mk else ''
    _hd=(f'🟣 <a href="/vs/map.html#m-{_mk.lower()}"><b>{esc(_mn)}</b></a>' if (_mk in _MAPK and _sid in _CROP) else (f'🟣 <b>{esc(_mn)}</b>' if _mn else ''))   # 12/2: 확대 그림 있는 비밀만 지도 링크
    STIP[_sid]=(_hd+'<br>' if _hd else '')+'<br>'.join(popchips(link_names(x)) for x in _g['g'])   # 12/4 럭키: 공략 줄에도 아이콘·설명 팝업
# 🟣 12/1 비밀 자리 확대 (맵 물체 이름표: 17번째 조각상 · 박쥐 드래곤 · 갈로의 탑 하단 · 예배당 티라미수 위 발코니 · 럭키 확인)
for _sid,_mk,_cap in [('BreakMazerellaWall','EX_MAZERELLA','17번째 거대 조각상이 묻힌 자리 (맵 위쪽)'),('BatDragonsCount2','FOREST','광기의 숲 1마리째 자리'),('BringMeBackThere','TOWER','탑 맨 아래 (레다)'),('PureHeart','CHAPEL','티라미수 자리 · 여기서 발코니로')]:
    _c=_CROP.get(_sid)
    if _c and _sid in STIP:STIP[_sid]+=f'<br>🟣 {esc(_cap)}<a class="ucrop" href="/vs/map.html#m-{_mk.lower()}"><img src="{_c["img"]}" alt="{esc(_cap)}" loading="lazy"></a>'
# 🗺️ 12/19 제이: 1.17 비밀 확대 그림 (tools/proto/map/crops117.py)
for _sid,_mk,_cap in [('TrioChallenge','EX_SCUTUM','① 트리스테베레 경 · ② 체스텔로 자리 · 왼쪽 장애물 코스 출발·도착 깃발 (오른쪽 끝도 같은 모양)'),('KillBatDragonScutum','EX_SCUTUM','배틀 아레나 가운데 (리얼 트리오 뒤에 등장)')]:
    _c=_CROP.get(_sid)
    if _c and _sid in STIP:STIP[_sid]+=f'<br>🟣 {esc(_cap)}<a class="ucrop" href="/vs/map.html#m-{_mk.lower()}"><img src="{_c["img"]}" alt="{esc(_cap)}" loading="lazy"></a>'
# 🔒 12/1 럭키: 노란색 신호 = 전제조건 → 맨 위로 (공략 글 + 다른 블로그에서 같은 말 나오는 것만 · 나머지는 확인 중)
_YS='<span class="ysn">🔒 먼저: <a href="/vs/unlocks.html#b-FindYellowSign">#50 노란색 신호</a> · 없으면 숨은 아이템·? 자리가 안 나옴</span><br>'
for _sid in ('KissMe','SlumsFlowers','EdgeOfTheWorld','KillThaReapa','CheeseAccident','PureHeart'):
    if _sid in STIP:STIP[_sid]=_YS+STIP[_sid]
if 'FeedTheCrows' in STIP:STIP['FeedTheCrows']+='<br>🟣 협동 농장 왼쪽 끝 · 흙길 옆 옥수수 밭 (게임 화면 · 럭키)<span class="ucrop"><img src="/assets/vs/u/coop_corn.png" alt="협동 농장 옥수수 자리" loading="lazy"></span>'   # 12/19 제이 스샷
if 'KissMe' in STIP:STIP['KissMe']+='<br>🟣 이렇게 생긴 그림자가 나옵니다 (게임 그림 · 네스프리토를 검게)<img class="shd" src="/assets/vs/u/shadow_nesuferit.png" alt="그림자 네스프리토" loading="lazy">'   # 12/6 럭키
if 'CheeseAccident' in STIP:STIP['CheeseAccident']+='<br>💬 다니다 보면 나옴 · 펜신 파차나 광기의 구르브로 끌어와도 됨'
if _pi:STIP['MaFaiPianooo']=STIP.get('MaFaiPianooo','')+'<br>'+f'🟣 <a href="/vs/map.html#m-library"><b>화려한 도서관</b></a> <b>반전 모드</b> · 피아노는 시작에서 {_inv(_clock(_pi["xm"],_pi["ym"]))} (일반 지도와 180도 반대)'+(f'<a class="ucrop" href="/vs/map.html#m-library"><img src="{_CROP["MaFaiPianooo"]["img"]}" alt="반전 도서관 피아노 위치" loading="lazy"></a>' if 'MaFaiPianooo' in _CROP else '')
_SPG=set()   # 공략 페이지 있는 비밀 (아래에서 채움)
def _sline(r):   # 12/6 럭키: 목록은 한 줄 설명
    if r['kind']=='mod':return r['d'].split(' (게임 데이터엔')[0].split(' · ')[0]
    return ' · '.join(r['rw'])+' 해금'
def srow(r):   # 12/6 럭키: 수수께끼 = 한 줄 → 공략 페이지 · 주문은 /vs/secret/spells.html
    if r['kind']=='riddle':
        rw=' · '.join(link_names(x) for x in r['rw']);i=r['id']
        gal=''.join(f'<figure class="sshot"><img src="/assets/vs/s/{f}" alt="{esc(c)}" loading="lazy"><figcaption>{esc(c)}</figcaption></figure>' for f,c in SHOT.get(i,[]))
        return f'''<details class="ul" data-id="s-{esc(i)}" data-type="수수께끼" data-scope="공통">
<summary><input type="checkbox" aria-label="비밀 체크"><span class="tt">{esc(r['d'])}{oyeok('sec',i,txt=r['d'])}</span><span class="k">🧩 수수께끼</span></summary>
<div class="bdy">{('<p class="rw">🎁 보상 → '+rw+'</p>') if rw else ''}{hintp(i)}{('<p class="guide">'+STIP[i].replace(_YS,'')+'</p>') if i in STIP else ''}<div class="advpre clpre" data-c="s-{esc(i)}" hidden></div>{('<div class="sgal">'+gal+'</div>') if gal else ''}<p class="sback"><a href="/vs/secret/{i.lower()}.html">📖 이 비밀만 따로 보기</a></p></div></details>'''   # 1/2 제이: 본편 비밀도 DLC처럼 상자로 펼침 (페이지는 검색용)
    t={'spell':'주문','mod':'모드'}[r['kind']]
    rw=' · '.join(link_names(x) for x in r['rw'] if x!='게임 효과(모드)')
    ds=r['d'].replace(' (게임 데이터엔 설명 없음 · 위키 참고)','') if r['d'] else ''
    return f'''<details class="ul" data-id="s-{esc(r['id'])}" data-type="{t}" data-scope="공통">
<summary><input type="checkbox" aria-label="비밀 체크"><span class="tt">{esc(_sline(r))}</span><span class="k">{'🔑' if r['kind']=='spell' else '🎛️'} {t}</span></summary>
<div class="bdy">{('<p class="rw">🎁 보상 → '+rw+'</p>') if rw else ''}{('<p class="fix">'+esc(ds)+(' <small>(게임 데이터엔 설명 없음 · 위키 참고)</small>' if '위키 참고' in r['d'] else '')+'</p>') if ds and ds!=_sline(r) else ''}<p class="spl">🔑 주문: <code>{esc(r['spell'])}</code> <small>비밀 메뉴 → 주문 칸에 입력</small></p></div></details>'''
# 📖 12/6 럭키: 비밀마다 공략 페이지 /vs/secret/<id>.html · 캡처 = assets/vs/s (럭키 플레이 · 합성은 표시)
SHOT={'KissMe':[('kissme_1.jpg','일시정지 지도 · ? 자리에 미치광이의 두개골 · 붉은 심장 (노란색 신호 효과)'),('kissme_2.jpg','바닥의 붉은 심장 · 먼저 줍기'),('kissme_3.jpg','둘 다 들면 바닥에 파이가 생김'),('kissme_4.jpg','파이를 먹으며 계속 따라가기')],
 'CheeseAccident':[('cheese_1.jpg','일시정지 지도 · 치킨 모양 = 치즈 자리'),('cheese_2.jpg','바닥의 거대한 치즈'),('cheese_wolves.png','⚠ 합성 그림 · 늑대인간 7마리가 이렇게 몰려옴 (게임 그림으로 만듦 · 럭키 판에선 안 나옴)')],
 'PureHeart':[('pureheart_1.jpg','발코니 끝 · 은두자 프리타를 들고 비둘기 두 마리와 함께 · 아래에 코스모'),('pureheart_2.jpg','캐릭터 선택 화면에 코스모 파보네 해금 🎉')],
 'BeAGoodBoy':[('molise_1.jpg','시작 · 시든 식물 (적을 하나도 죽이지 않기)'),('molise_2.jpg','식물을 치료하면 꽃이 핌'),('molise_3.jpg','캐릭터 선택 화면에 페피노 해금 🎉')],
 'Master16':[('master16_1.jpg','장신구 칸을 채워가는 중 (왼쪽 위 아이콘들)'),('master16_2.jpg','죽지 않고 종료 → 캐릭터 선택 화면에 빅 트라우저 해금 🎉')],
 'EdgeOfTheWorld':[('edge_1.jpg','날개 달린 눈알이 떼로 몰려옴'),('edge_2.jpg','초록 격자 = 세계의 가장자리'),('edge_3.jpg','캐릭터 선택 화면에 MissingN▯ 해금 🎉')],
 'SlumsFlowers':[('slums_1.jpg','일시정지 지도 · 꽃밭 자리'),('slums_2.jpg','초록빛 꽃밭 안에 서 있기'),('slums_3.jpg','사신 무리가 몰려옴'),('slums_4.jpg','캐릭터 선택 화면에 가인스 보로스 해금 🎉')],
 'BossRashBoss':[('rash_1.jpg','캐릭터 설정 · 최대 무기 1개'),('rash_2.jpg','아르카나 고르기'),('rash_3.jpg','무기 하나로 보스 래쉬 버티기'),('rash_4.jpg','캐릭터 선택 화면에 교룬톤 해금 🎉')],
 'CastThiefSpell':[('thief_1.jpg','비밀 메뉴 → 주문 시전 칸에 x-x1viiq 입력'),('thief_2.jpg','획득 창 · Exdash 잠금 해제 🎉')],
 'UnderTheCoffin':[('coffin_1.jpg','예전에 열었던 관 자리 (광기의 숲)'),('coffin_2.jpg','캐릭터 선택 화면에 무작위 해금 🎉')],
 'GetRingOfRings':[('bat_1.jpg','유물 2개 얻은 뒤 다시 들어가면 지도에 ? 표시'),('bat_2.jpg','맵 곳곳의 금반지 (반지 중의 반지)'),('bat_3.jpg','9개 모으면 배트 배트 배트 해금 🎉')],
 'PrincessShadow':[('rose_1.jpg','46번째 순간이동 → 노란 네모 방 · 관 위치 (게임 맵 소스)')],
 'BreakMazerellaWall':[('maz_1.jpg','맵 위쪽에 거대 조각상 등장 · 빨간 빛 피하기'),('maz_2.jpg','거인이 남쪽으로 이동 → 멀찍이 따라가기'),('maz_3.jpg','계속 남쪽으로'),('maz_4.jpg','맵 아래 벽까지 내려온 거인'),('maz_5.jpg','토리노 해금 🎉')],
 'HearTheThunder':[('bridge_1.jpg','다리 위에 나타난 파란 오니'),('bridge_2.jpg','일시정지 지도로 위치 확인'),('bridge_3.jpg','파란 오니 처치 → 스코레지 오니 합류 🎉'),('bridge_4.jpg','캐릭터 선택 화면에 스코레지 오니')],
 'WinCarloCart':[('cart_1.jpg','시작하자마자 왼쪽으로 → 관을 지키는 교룬톤 5마리'),('cart_2.jpg','교룬톤 처치 → 관만 남음'),('cart_3.jpg','관 열기 → 교룬틴 합류 🎉')],
 'WestwoodsPreorder':[('preorder_1.jpg','출라레로 상점 열기 → 사전 주문하세요! 49,999골드'),('preorder_2.jpg','캐릭터 선택 화면에 세크레티노 닥슨 (구입 200,000골드)')],
 'BreakSpaceBounds':[('space_1.jpg','기본 맵 시작 위치 → 아래쪽으로'),('space_2.jpg','아래에 솟은 기둥들'),('space_3.jpg','3번째 기둥 타고 우주 쪽으로'),('space_4.jpg','우주에 혼자 있는 기둥 발견'),('space_5.jpg','기둥 위에 올라서면 해금 (하트는 안 보임) 🎉')],
 'BatDragonsCount2':[('dragon_1.jpg','광기의 숲 · 지도 위쪽 가운데 ? 자리'),('dragon_2.jpg','? 자리에 나타난 배트 드래곤 실루엣'),('dragon_3.jpg','배트 드래곤 1마리째와 싸우기'),('dragon_4.jpg','일 몰리제 · 지도 위쪽 ? 자리'),('dragon_5.jpg','일 몰리제에도 배트 드래곤 실루엣'),('dragon_6.jpg','배트 드래곤 2마리째와 싸우기'),('dragon_7.jpg','2마리째 처치 🎉')],
 'BringMeBackThere':[('tower_1.jpg','일시정지 지도 · 탑 아래쪽으로'),('tower_2.jpg','계속 아래로 내려가기'),('tower_3.jpg','주변이 깜깜해지기 시작'),('tower_4.jpg','시야가 좁아진 끝에 거대한 구체(레다)'),('tower_5.jpg','계속 진행')]}
_SPG.update(r['id'] for g in SEC if g['key']=='base' for r in g['rows'] if r['kind']=='riddle')
(R/'_src/vs/secret').mkdir(parents=True,exist_ok=True)
for _r in [r for g in SEC if g['key']=='base' for r in g['rows'] if r['kind']=='riddle']:
    _sid=_r['id'];_rw=' · '.join(link_names(x) for x in _r['rw'])
    _gal=''.join(f'<figure class="sshot"><img src="/assets/vs/s/{f}" alt="{esc(c)}" loading="lazy"><figcaption>{esc(c)}</figcaption></figure>' for f,c in SHOT.get(_sid,[]))
    (R/f'_src/vs/secret/{_sid.lower()}.html').write_text(f'''title: 비밀 · {_r['d'][:40]} ({' · '.join(_r['rw'])})
desc: 뱀파이어 서바이벌 비밀 공략 · {_r['d']} · 보상 {' · '.join(_r['rw'])} · 준비물 · 순서 · 플레이 캡처.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/unlocks.html">해금</a> › 비밀 공략</div>
<div class="spage" id="ulist" data-group="secret">
<h1>🧩 {esc(_r['d'])}</h1>{oyeok('sec',_sid,txt=_r['d'])}
<details class="ul" data-id="s-{esc(_sid)}" open><summary><input type="checkbox" aria-label="비밀 체크"><span class="tt">☑ 풀었으면 체크</span><span class="k">🧩 수수께끼</span></summary>
<div class="bdy">{('<p class="rw">🎁 보상 → '+_rw+'</p>') if _rw else ''}{hintp(_sid)}{('<p class="guide">'+STIP[_sid]+'</p>') if _sid in STIP else '<p class="guide">공략 준비 중 ❓</p>'}</div></details>
{('<h2>📷 럭키 플레이 캡처</h2><div class="sgal">'+_gal+'</div>') if _gal else ''}
<p class="sback"><a href="/vs/unlocks.html#s-{esc(_sid)}">← 해금 목록으로</a></p>
</div>
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
secs=[];_spsec={}
for g in SEC:
    rd=[r for r in g['rows'] if r['kind']=='riddle'];spl=[r for r in g['rows'] if r['kind']!='riddle']
    _spsec[g['key']]=spl
    secs.append((g['key'],f'''<p class="smore spgo"><a href="/vs/secret/spells.html#{g['key']}">🔑 주문 · 모드 {len(spl)}개 · 스포일러 페이지 →</a></p>'''+(f'''<h3>🧩 수수께끼 {len(rd)} · 눌러서 공략 보기</h3>
{chr(10).join(srow(r) for r in rd)}''' if rd else '')))
_CVSEC={   # 12/12 제이: 성 비밀 공략 (claude/cv_secrets.md) · ch=그 캐릭터로 · q=1 확인 중 · nd=추가 조건
 'tp_clocktower':([],'엔도 기어 + 페리 진자 + 마이오 리프트 + 에피 헤드 → 시계탑 합체 진화',0,[],[]),   # 12/14 제이: 그냥 진화
 'tp_arsenal':([],'마스터 사서의 책을 전부 구매 (사서 · 책 전부 비밀이 같이 풀림)',0,[],[]),   # 12/14 제이: 하나만 하면 둘 다
 'tp_mariab':(['TP_MARIAA'],'쌍둥이자리 아르카나 → 하얀 비둘기 · 검은 비둘기 최대 → 파괴자 합체 진화',0,[],['SILF','SILF2']),   # 12/14 제이 · gamejay
 'tp_familiar':(['TP_JULIA'],'🎲 바닥 사역마 대장간 1개 + 주사위로 1개 → 한 판에 사역마 2마리 (사역마 · 이노선트 데빌 비밀이 같이 풀림)',0,[],['TP_FAMILIARFORGE']),   # 12/14 제이
 'tp_bluecornell':(['TP_CORNELL'],'덱스트로 쿠스토스 → 시니스트로 쿠스토스 → 센트럴리스 쿠스토스 진화 → 변신 상태로 적 10만 처치',0,[],['TP_CUSTOS1', 'TP_CUSTOS2', 'TP_CUSTOS3']),
 'tp_ferryman':([],'소닉 질주 + 날개 → 라피두스 피오 진화 → 🌊 성문 앞 다리 아래 물길로 대시 (진화하자마자 해금 · 강 근처에서 진화)',0,[],['TP_RAPIDUS1', 'MOVESPEED']),   # 12/14 제이 확인 (두 번 다 여기)
 'tp_hammer':([],'한 판에 문장 무기 8종 (곡선 단검 · 수리검 · 투창 · 아이언 볼 · 원반 · 은색 리볼버 · 손 수류탄 · 와인 잔) 중 6개 진화 → 슬롯 6칸 채운 채 30분 생존 · 무한 모드도 가능 · 광기의 그루브 아르카나가 있으면 무기 모으기 쉬움',0,[],[]),   # 12/14 제이: 문장 무기 풀어 씀 · 문장(선택 무기) 해금은 필요 없음
 'tp_wind':(['TP_ERIC'],'체력이 아주 낮아지면 특성 발동 (20초 무적 + 주변 적 피해) → 3번 발동하면 해금',0,[],[]),   # 12/15 제이
 'tp_stella':([],'레펙시오 + 클로버 진화 → 로레타 · 스텔라 보스 처치',0,[],['TP_HOLY1', 'LUCK']),
 'tp_brauner':([],'블러드 아스트로노미아 아르카나 → 대상 무기 (마늘 · 오망성 · 마나의 노래 · 시곗바늘 · 월계수 · 소닉 질주) + 매혹구 · 복제 반지 키우기 (아르카나 피해 구역 = 자석 범위 · 투사체 수 영향) → 한 판에 미술관 일대(#26 서큐버스 방 + 위쪽 주황색 건물)에서 피 묻은 그림 2000마리 처치 · 출현 24~25분 · 26~29분',0,[['b-ReachLV99WithPoe']],[]),   # 12/15 제이 확인 · 아르카나 원문 대조   # 12/13 제이: 아르카나가 먼저
 'tp_soleil':([],'레펙시오 + 클로버 진화 → 솔레이유 보스 처치',0,[],['TP_HOLY1', 'LUCK']),
 'tp_dario':(['TP_CHARLOTTE','TP_CHARLOTTE_AND_JONATHAN'],'화염 계열 시작 무기 캐릭터 (아바타 인페르나스 등도 가능) → 랜덤 이벤트 끄기 (하이퍼 켜면 더 빠름) → 일 몰리제 입장 (15분 · 먼저 공격하는 적 없음) → 아무것도 안 하고 끝까지 방치',0,[],[]),   # 12/15 제이 확인
 'tp_dmitri':(['TP_CELIA'],'메나스(거대 좀비) 보스 처치',0,[['s-tp_celia']],[]),
 'tp_celia':([],'볼 루미나시오 + 볼 움브라 최대 → 대학 진화',0,[],['TP_LIGHT1', 'TP_DARK1']),
 'tp_graham':([],'성 초반 보스 14마리 한 번씩 처치 (여러 판 누적 · 시작 지점에서 가까운 순): ① 스톤 로즈 (#1) · ② 빅 배트 (#3) · ③ 베히모스 (#2) · ④ 자이언트 메두사 헤드 (#4) · ⑤ 슬로그라 & 가이본 (#5) · ⑥ 브라큐우라 (#13) · ⑦ 크리처 (#19) · ⑧ 게고스 (#8) · ⑨ 도플갱어 (#6) · ⑩ 파라노이아 (#9) · ⑪ 제피르 (#11) · ⑫ 블랙모어 (#10) · ⑬ 아바돈 (#12) · ⑭ 꼭두각시의 달인 (#7) → 📚 켜켜이 쌓인 비밀 유물을 얻은 뒤 그중 하나를 다시 처치 → 해금',0,[],[]),   # 12/15 제이 · gamejay (초반 보스 14) · 세이브엔 보스별 총 처치 수만 남음
 'tp_joachim':(['TP_SARA'],'요아힘 보스 처치',0,[],[]),
 'tp_walter':(['TP_RINALDO'],'🌀3 포탈 → 🚪 건물 왼쪽 무늬 벽 통과 → 다리 따라 이동 → 발터 보스 처치',0,[],[]),   # 12/15 제이: 비밀 길 안내
 'tp_carmilla':([],'헥스 + 미치광이의 두개골 → 악몽 진화 → 카밀라 보스 처치',0,[],['TP_EVIL1', 'CURSE']),
 'tp_olrox':([],'마스터 사서에게 다크 리프트 구매 → 올록스 보스 처치',0,[],['TP_DARKRIFT']),
 'tp_cavetroll':([],'동굴 트롤 누적 6,000마리 처치 (럭키 확인)',0,[],[]),
 'tp_fleaman':([],'벼룩맨 처치 · 럭키는 벼룩맨 약 1,800마리에서 해금됨 (정확한 조건은 확인 중 · 힌트의 3000·6000까지 안 잡아도 됨)',1,[],[]),
 'tp_axearmor':([],'원반 + 파마산 보호구 → 스텔라 블레이드 진화 → 액스 아머만 나오는 방 입장 → 스텔라 블레이드를 벽 따라 굴려 한 판에 액스 아머 100마리 처치 (보스 아님)',0,[],['TP_DISCUS1', 'PARMA']),   # 12/15 제이: 올록스 보스로 잘못 안내했던 것 고침
 'tp_frozenshade':([],'은색 리볼버 + 카로마의 마나 → 주얼 건 진화 + 록 라이엇 + 돌가면 → 젬마 토르포 진화 (둘 다 들기) → 🌀5 포탈 (거대 뱀 게이트) → 동쪽으로 이동 → 해골 마크(#29 요아힘) 위쪽 입구에서 아래로 입장 → 그 방에서 프로즌 셰이드 처치',0,[],[]),   # 12/15 제이
 'tp_succubus':([],'악몽(헥스 진화) → 서큐버스 보스 처치',0,[],['TP_EVIL1', 'CURSE']),
 'tp_keremet':(['TP_CHARLOTTE_AND_JONATHAN','TP_JONATHAN_AND_CHARLOTTE'],'조나단 · 샬롯 둘이 함께 가마솥을 비움 → 케레멧 보스 처치 · 두 캐릭터가 없으면 스텔라 & 로레타 해금하면 같이 풀림',0,[],[]),   # 12/15 제이 · gamejay
 'tp_sniper':([],'아마라릭 스나이퍼가 많이 나오는 곳 = 탑 구역 6 · 8 · 12 · 13 · 15 · 17 · 22분 · 어떤 무기로 몇 마리인지는 아직 모름',1,[],[]),
 'tp_blackmore':(['TP_BARLOWE'],'🌀3 포탈 → 로드맵 따라 이동 → 🚪 무늬 벽 통과 → 블랙모어 처치',0,[],[]),
 'tp_malphas':(['TP_QUINCY'],'25분에 나오는 말파스 처치',0,[],[]),
 'tp_death':(['TP_RICHTER'],'시계탑(합체)을 들고 데스 결투 진입',0,[],[]),
 'tp_galamoth':([],'도미누스의 분노 · 도미누스의 증오 · 도미누스의 고뇌 최대 진화 → 갈라모스 보스 처치',0,[],['TP_DOMINUS1', 'TP_DOMINUS2', 'TP_DOMINUS3']),
 'tp_elizabethmega':(['TP_ELIZABETH'],'변신 상태로 적 10만 처치',0,[['cv-TP_Relic_EbonyCrimsonStone']],[]),
 'tp_olroxmega':([],'올록스로 적 10만 처치',0,[['cv-TP_Relic_EbonyCrimsonStone'],['s-tp_olrox']],[]),
 'tp_deathmega':([],'⚠️ 스테이지는 꼭 캐슬 (해금 문구에 "성에서" · 15분·20분 맵은 시간이 끝나면 데스가 죽어서 10만을 못 채움) · 데스로 한 판에 적 10만 처치 (영혼을 훔치는 돌을 들고) · 핵심: 저주(적 수)와 광역 스킬(화력)을 같이 올리기 · 광기의 그루브로 금 반지·우 메탈리오를 초반에 끌어오고 + 미치광이의 두개골 · 카로마의 마나 · 하이퍼·반전은 적 체력이 커져서 오히려 느려짐 (럭키: 22분 9만 → 10만)',0,[['cv-TP_Relic_EbonyCrimsonStone'],['s-tp_death']],[]),
 'tp_draculamega':(['TP_DRACULA'],'영혼을 훔치는 돌을 들고 드라큘라로 한 판에 적 10만 처치 · 시간 제한 없음 (럭키: 30분 12초에 100,615)',0,[['cv-TP_Relic_EbonyCrimsonStone']],[]),
 'bloodisthicker':(['TP_NATHAN'],'그랜드 크로스 + 천상의 검(십자가 진화) 둘 다 들고 보물상자 → 아치 앵글 합체 진화 → 해금 (디시 글 · 보상 모리스 볼드윈은 시작 무기 2개) (럭키 확인)',0,[],['TP_GRANDCROSS','HEAVENSWORD']),   # 12/19 제이: 디시 뱀서 갤 39166 · 럭키 확인 전
# 12/19 제이: 1.14 성 비밀 15개 한꺼번에 (claude/cv_secrets_114.md · 스팀 가이드 3595493286 + treyex + 위키 힌트 · 전부 🟡 럭키 검수 대기)
 'enviousblade':([],'유제품 공장에서 기본 검 6개를 들고 판 끝내기 (죽어도 됨) · 기본 검: 튀르핑 · 알루카트 스워브 · 콘포데레 · 발만웨이 · 빙검 · 소드 브라더스 · 승리의 검 · 포켓 나이프 · 6개 다 모을 때까지 진화 X (럭키 확인)',0,[],[]),   # 12/20 제이 해금 확인
 'vaccuumproserpina':(['TP_SIMON'],'스피릿 토네이도 팁(윈드 채찍 진화) + 비너스 초승달(스피릿 토네이도 소환 + 매혹의 달 연합) 둘 다 만들기 · 아무 맵이나 됨 (보스 래쉬가 빠름) (럭키 확인)',0,[],[]),
 'nomancandefy':(['TP_JONATHAN'],'투창 말고 문장 등으로 시작하는 스킨 · 랜덤 이벤트 · 랜덤 레벨업 끄기 · 일 몰리제 시작할 때 뜨는 무기 선택에서 건너뛰기 (무기 없이 시작 → 공격 안 함) · 적 0으로 5분 버티면 해금 (럭키 확인)',0,[],[]),   # 12/20 제이 확인
 'skelenun':([],'스칼렛톤(죽음을 부정하는 붉은 적) 누적 10,000마리 처치 · 무한 모드 + 저주 올리면 빠름 (럭키 확인)',0,[],[]),
 'aljibarian':([],'갈로의 탑에서 시계탑 합체 진화 (엔도 기어 + 페리 진자 + 마이오 리프트 + 에피 헤드) (럭키 확인)',0,[],[]),
 'odakira':(['TP_MINA'],'기만의 사신(보라색 사신) 처치 · 보스 래쉬에서 만나기 쉬움 (럭키 확인)',0,[],[]),
 'hophophophophophophophophophophophophop':([],'⚠️ 광기의 숲에서만 셈 (다른 맵 X) · 아누라 최대 + 마늘 → 영혼 포식자 진화 → 둘이 합쳐 다크 프로가모포시스 → 가운데 혀 공격으로 먹은 적만 셈 · 투사체 수 올리면 빨라짐 · 랜덤 레벨업 + 퀵 트레저 켜고 방치해도 됨 · 완성 후 30분쯤 방치하면 해금 (럭키 확인)',0,[],[]),   # 12/20 제이 확인
 'rulersword':([],'비밀 메뉴에 주문 rulersword 넣기 (힌트가 곧 주문 · 럭키 확인)',0,[],[]),   # 12/20 제이 확인
 'inadvertentresurrector':(['TP_ELIZABETH'],'마그나 예배당에서 7번 부활 · 부활 넉넉히 (티라미수 · IV - 각성 · 서바로트로 부활 늘리면 편함) · 너무 세서 안 죽으면 30분까지 버티다가 사신한테 죽기 (럭키 확인)',0,[],[]),   # 12/20 제이 확인
 'dampmage':([],'달빛에서 하이드로 스톰 → 하이드로 펌프 클라이맥스 진화 (럭키 확인)',0,[],[]),
 'gemstonelegacy':(['TP_CARRIE'],'반전 화려한 도서관에서 노파 보스 처치 (럭키 확인)',0,[],[]),
 'abouttimeyoushowedup':(['TP_SOMA'],'캐슬에서 30:00 넘긴 뒤 나오는 제피르(크로노맨서) 처치 (럭키 확인)',0,[],[]),
 'ismycontrollerbroken':(['TP_SHANOA'],'반전 뼈의 대지에서 덩어리 스켈레톤 처치 (럭키 확인)',0,[],[]),
 'theysmelldifferent':([],'마스터 사서가 파는 무기 5개를 전부 연합(합체) 진화 · 둘 다 최고 레벨로 보물상자 (럭키 확인)',0,[],[]),   # 12/20 제이: 버그 없이 잘 열림 · 아래 체크 목록
 'platonicpartners':(['TP_FLEAMAN'],'캐슬에서 슬로그라 & 가이본 처치 (럭키 확인)',0,[],[]),
 'tp_chaos':([],'나머지 비밀 전부 해금',0,[],[]),
}
_CVSR=json.loads((D/'cv/secret_raw.json').read_text(encoding='utf-8'))   # 비밀 보상 키 (12/13 · 보상을 다 가지면 추천 X)
_CVLOC={'tp_stella':21,'tp_soleil':31,'tp_dmitri':20,'tp_joachim':29,'tp_walter':28,'tp_carmilla':22,'tp_olrox':27,'tp_succubus':26,'tp_keremet':17,'tp_blackmore':10,'tp_galamoth':24,'tp_death':14,'tp_axearmor':('img',5),'tp_frozenshade':('img',6),'tp_brauner':('z',7,'TP_BRAUNERSPAINTING'),'tp_ferryman':('img',1),'abouttimeyoushowedup':11,'platonicpartners':5}   # 12/13 제이: 보스 잡는 비밀 = 보스 위치 · 브라우너 = 2구역 피 묻은 그림
_CVGIMG={g['to']:g['out'] for g in json.loads((D/'cv/doors.json').read_text(encoding='utf-8'))['guides'] if 'to' in g}
_CVGIMG.update({int(k):v for k,v in json.loads((D/'cv/gauto.json').read_text(encoding='utf-8')).items()})   # 12/15 제이: 보스 비밀 전부 확대 지도 (가장 가까운 포탈에서)
_CVGSEC={g['sec']:g['out'] for g in json.loads((D/'cv/doors.json').read_text(encoding='utf-8'))['guides'] if 'sec' in g}   # 12/14 자리로 가는 공략 그림 (페리맨)
_CVZB={n:z['z'] for z in json.loads((D/'cv/zones7.json').read_text(encoding='utf-8'))['zones'] for n in z['bosses']}
def _cvloc(k):
    v=_CVLOC.get(k)
    if v is None:return ''
    if isinstance(v,tuple) and v[0]=='img':   # 12/14 자리 공략 = 📍 구역 + 확대 그림
        return f' · <a class="sloc" href="/vs/map.html#cz{v[1]}">📍 {v[1]-1}구역</a>'+(f'<img class="gshot" src="{_CVGSEC[k]}" alt="가는 길" loading="lazy">' if k in _CVGSEC else '')
    if isinstance(v,tuple):
        e=next((b for b in json.loads((D/'dlc/bestiary.json').read_text(encoding='utf-8'))['cv'] if b['id']==v[2]),None)
        return f' · <a class="sloc" href="/vs/map.html#cz{v[1]}">📍 {v[1]-1}구역</a>'+(f' · <a class="sen" href="/vs/bestiary.html#cv">👾 {esc(e["n"])} <small>❤️ {e["hp"]} · ⚔️ {e["pw"]} · 👟 {e["sp"]}</small></a>' if e else '')+(f'<img class="gshot" src="{_CVGSEC[k]}" alt="가는 길" loading="lazy">' if k in _CVGSEC else '')   # 12/15 몹 사냥 자리도 확대 지도
    b=next(b for b in CVM['bosses'] if b['no']==v)
    _gi=f'<img class="gshot" src="{_CVGIMG[v]}" alt="{esc(b["n"])} 가는 길" loading="lazy">' if v in _CVGIMG else ''
    return _gi and (_cvloc_main(v,b)+_gi) or _cvloc_main(v,b)
def _cvloc_main(v,b):
    return f' · <a class="sloc" href="/vs/map.html#cz{_CVZB.get(v,1)}">📍 {_CVZB.get(v,1)-1}구역</a> · <span class="pop" data-pop="{b["t"]}">'+(f'<img class="ic" src="{b["i"]}" alt="">' if b.get('i') else '💀 ')+f'#{v} {esc(b["n"])}</span>'
_CVDUP={'tp_innocent':'tp_familiar','tp_loretta':'tp_stella','tp_librarian':'tp_arsenal'}   # 같은 문장 = 같은 조건 → 한 줄
# 💎 12/21 제이: 디오라마 비밀 4 공략 (프리마게임즈 · 디스트럭토이드 정리 · 전부 🟡 럭키 확인 전) · (캐릭터, 한 줄, 확인중, 무기)
_SK='<img class="ic" src="/assets/vs/cv/boss_skull.png" alt="">'
_EDSEC={'EME_CATS':(['EME_MAGICALL'],'👤 아메야 아이슬링 → 고양이 30마리 이상 소환 (여러 판 누적 · 투사체 수 ↑) → 마녀의 고양이 진화',0,['GATTI']),
 'EME_KINA':([],'에메랄드 디오라마를 한 번 클리어 → 다시 시작하자마자 바로 나가기',0,[]),
 'EME_IMAKOO':(['EME_MECHKATANA'],'👤 디바 5번 · 마나의 노래 진화 (마력의 결정체) → 🌀 포탈 6 프로비던스 → '+_SK+'살아있는 고뇌 처치',0,['SONG']),
 'EME_DEMON':(['EME_EXGREATSWORD'],'👤 마지막 황제 + 🃏 <span class="pop" data-pop="ARCANA_12"><img class="ic" src="/assets/vs/i/arc_12.png" alt="">XII - 한도 초과</span> → 🌀 포탈 3 그렐론 → '+_SK+'사악한 문의 정령 처치',0,['ARCANA_12'])}
def _edjm(z):   # 12/21 제이: 비밀 보스 줄도 보스 사냥 줄처럼 정션 지도 + 게이트
    g=[x for x in _MP['pins'] if x['zone']==7 and x['kind']=='portal' and re.search(r'biome(\d)',x['id']) and int(re.search(r'biome(\d)',x['id']).group(1))==z]
    gs=''.join(f'<span class="mp hit gt" style="left:{x["x"]/256*100:.1f}%;top:{x["y"]/280*100:.1f}%">🌀<b>{z}</b></span>' for x in g)
    return f'<a class="mmap" href="/vs/map.html#z7" title="정션 지도"><img src="/assets/vs/ed/map/z7.png" alt="정션 지도" loading="lazy">{gs}<i>🌀 정션 · 포탈 {z}</i></a>'
_EDSECZ={'EME_IMAKOO':6,'EME_DEMON':3}
def _edsg(r):
    v=_EDSEC.get(r['id'])
    if not v:return ''
    return _edsg0(v)+(_edjm(_EDSECZ[r['id']]) if r['id'] in _EDSECZ else '')
def _edsg0(v):
    return '<p class="guide">'+skillify(_chipify0(v[1]),'ED').replace('회중시계','<img class="ic" src="/assets/vs/i/PocketWatch1.png" alt="">회중시계')+(' · 🟡 확인 중' if v[2] else '')+'</p>'
def _cvsg(r):   # 12/13 성 비밀 공략 한 줄 (캐릭터 · 공략 · 위치)
    k=_CVDUP.get(r['id'],r['id']);v=_CVSEC.get(k)
    if not v:return ''
    ch=' / '.join((f'<span class="pop" data-pop="DC_{c}"><img class="ic" src="{items["DC_"+c]["i"]}" alt="">{esc(items["DC_"+c]["n"])}</span>' if items['DC_'+c].get('i') else link_names(items['DC_'+c]['n'])) if 'DC_'+c in items else c for c in v[0])   # 12/14 캐릭터도 아이콘
    tx=_cvic(v[1])
    if k=='tp_graham':   # 12/19 제이: 보스 14마리 번호 → 지도 구역 링크
        _bt={b['no']:b['t'] for b in CVM['bosses']}   # 12/19 제이: 지도 페이지로 넘기지 말고 누르면 팝업(보스 카드 + 가는 길 그림)
        tx=re.sub(r'\(#(\d+)\)',lambda m:f'(<span class="pop" data-pop="{_bt.get(int(m.group(1)),"")}">#{m.group(1)} · 📍 {_CVZB.get(int(m.group(1)),1)-1}구역</span>)',tx)
    return f'<p class="tip">💡 {(ch+" · ") if ch else ""}{tx}{_cvloc(k)}{" · 🟡 확인 중" if v[2] else ""}</p>'+(_ftbox() if k=='theysmelldifferent' else '')
_CVICM=None
def _cvic(t):   # 12/14 제이: 성 비밀 공략 한 줄 = 캐릭터 · 아르카나 · 스킬 이름 앞 아이콘 (글만 있으면 심심)
    global _CVICM
    if _CVICM is None:
        m={}
        for k,v in items.items():
            if k.startswith(('DW_TP_','DC_TP_')) and v.get('i') and not k.endswith(('_MEGA','_BCM')):m.setdefault(v['n'],k)
            if k.startswith('ARCANA_') and v.get('i'):m.setdefault(v['n'].split(' - ')[-1],k)
        for n,k in name2id.items():
            if len(n)>=2 and items[k].get('i'):m.setdefault(n,k)
        ns=sorted(m,key=len,reverse=True);_CVICM=(m,re.compile('|'.join(map(re.escape,ns))))
    m,rx=_CVICM;out=[];i=0
    for mm in rx.finditer(t):
        a,b=mm.start(),mm.end();pv=t[a-1] if a else '';nx=t[b:b+1]
        if '가'<=pv<='힣' or ('가'<=nx<='힣' and nx not in '을를이가은는로으와과의에도만'):continue
        k=m[mm.group(0)];out.append(esc(t[i:a])+f'<span class="pop" data-pop="{k}"><img class="ic" src="{items[k]["i"]}" alt="">{esc(mm.group(0))}</span>');i=b
    return ''.join(out)+esc(t[i:])
_SWCUM={'tp_arsenal'}   # 12/14 제이: 체크 목록 = 여러 판 누적 비밀만 (책 전부) · 합체형(시계탑)은 아이콘 나열만
def _swl(sid):   # 12/14 제이: 보상 무기가 여러 개인 비밀 = 아이콘 + 체크 목록 (세이브 = 해금된 무기 · 모바일 = 직접 체크 · 키 sw:무기)
    v=_CVSR.get(sid,{});ws=[w for w in (v.get('weaponListToUnlock') or []) if 'DW_'+w in items]
    if len(ws)<2 or sid not in _SWCUM:   # 12/14 제이: 보상도 아이콘 (캐릭터 · 스킬)
        cs=[c for c in ([v['characterToUnlock']] if isinstance(v.get('characterToUnlock'),str) else (v.get('characterToUnlock') or [])) if 'DC_'+c in items]
        ks=['DC_'+c for c in cs]+['DW_'+w for w in ws]
        if not ks:return ''
        return '<p class="rw">🎁 보상 → '+' · '.join(f'<span class="pop" data-pop="{k}">'+(f'<img class="ic" src="{items[k]["i"]}" alt="">' if items[k].get('i') else '')+f'{esc(items[k]["n"])}</span>' for k in ks)+'</p>'
    li=''.join(f'<li><label><input type="checkbox" class="swk" data-k="sw:{w}"> <span class="pop" data-pop="DW_{w}">'+(f'<img class="ic" src="{items["DW_"+w]["i"]}" alt="">' if items['DW_'+w].get('i') else '')+f'{esc(items["DW_"+w]["n"])}</span></label></li>' for w in ws)
    return f'<div class="swl" data-n="{len(ws)}"><p class="rw">🎁 보상 <b class="swc">0 / {len(ws)}</b></p><ul>{li}</ul></div>'
def _dsrow(r,g):   # DLC 수수께끼: 공략 페이지 없이 한 줄 + 보상
    rw=' · '.join(link_names(x) for x in r['rw'] if x!='게임 효과(모드)')
    return f'''<details class="ul" data-id="s-{esc(r['id'])}" data-type="수수께끼" data-scope="공통"><summary><input type="checkbox" aria-label="비밀 체크"><span class="tt">{esc(r['d'])}</span><span class="k">🧩{' · 📚' if r.get('pile') else ''}</span></summary><div class="bdy">{(_swl(r['id']) if g=='cv' else '') or (('<p class="rw">🎁 보상 → '+rw+'</p>') if rw else '')}{_cvsg(r) if g=='cv' else _edsg(r) if g=='ed' else ''}{'<p class="note">📚 켜켜히 쌓인 비밀 유물이 있어야 나오는 수수께끼</p>' if r.get('pile') else ''}</div></details>'''
for g,_dp in DLCP.items():
    rd=[r for r in _dp['sec'] if r['kind']=='riddle'];spl=[r for r in _dp['sec'] if r['kind']!='riddle']
    if not rd and not spl:continue
    _spsec[g]=spl
    secs.append((g,(f'<p class="smore spgo"><a href="/vs/secret/spells.html#{g}">🔑 주문 · 모드 {len(spl)}개 · 스포일러 페이지 →</a></p>' if spl else '')+(f'<h3>🧩 수수께끼 {len(rd)}</h3>'+chr(10).join(_dsrow(r,g) for r in rd) if rd else '<p class="note">이 DLC 비밀은 주문으로만 열립니다</p>')))
_SPN={'base':'🧛 본편','ed':'💎 디오라마',**{g:DLCU[g]['name'] for g in DLCP}}
(R/'_src/vs/secret/spells.html').write_text(f'''title: 비밀 주문 · 모드 목록 (스포일러)
desc: 뱀파이어 서바이벌 비밀 주문 전체 · 주문 입력으로 열리는 캐릭터 · 스테이지 · 스킬 · 게임 효과(모드) · 게임 데이터 기준.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/unlocks.html">해금</a> › 비밀 주문</div>
<div class="spage" id="ulist" data-group="secret">
<h1>🔑 비밀 주문 · 모드 <small>⚠ 스포일러</small></h1>
<p class="sub">줄을 누르면 보상 · 설명 · 주문이 나옵니다 · 주문은 비밀 메뉴(메인 화면)에서 입력</p>
<div class="prog"><div class="pb"><i id="pbar"></i></div><span id="ptxt"></span></div>
<div class="fbar"><label class="only"><input type="checkbox" id="onlyLeft"> 못 푼 것만 보기</label></div>
{chr(10).join(f'<section class="sec" id="sp-{k}"><h2>{_SPN.get(k,k)} · {len(v)}개</h2><input class="lfind" type="search" placeholder="🔍 이름·주문으로 찾기" autocomplete="off">'+chr(10).join(srow(r) for r in v)+'</section>' for k,v in _spsec.items() if v)}
<p class="sback"><a href="/vs/unlocks.html">← 해금 목록으로</a></p>
</div>
<p class="note">☑ 체크는 이 기기(브라우저)에만 저장됩니다. PC는 ☰ 메뉴 → 💾 세이브 파일 로드로 한 번에 채울 수 있습니다.</p>
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
(R/'_src/vs/secrets.html').write_text('''title: 비밀 → 해금 목록으로 옮김
desc: 뱀파이어 서바이벌 비밀은 해금 목록에서 함께 봅니다.
<p class="sub">비밀은 <a href="/vs/unlocks.html">🔓 해금 목록</a>으로 옮겼습니다.</p>
<script>location.replace('/vs/unlocks.html'+location.hash)</script>
''',encoding='utf-8')   # 12/14 제이: 비밀 페이지 없앰 · 해금 목록 하나로 (예전 주소 = 같은 탭 · 같은 줄로)
_SK=[r['id'] for g in SEC for r in g['rows']]
for _g in ['ms','fs','em','og','cv','ac','bm']:   # 12/14 제이: DLC 수수께끼(성 tp_ 등)도 세이브 → 체크 (빠져 있었음)
    try:_SK+=[r['id'] for r in _DRL(_g) if r['id'] not in _SK]
    except Exception:pass
json.dump(_SK,open(R/'data/vs/secret_keys.json','w'),ensure_ascii=False)
# 12/14 제이: 게임처럼 "보상을 이미 가지면 푼 비밀" · 성 비밀 보상 = data/vs/cv/secret_raw.json (본편은 tools/proto/secret_reward.py)
_SRW=json.loads((D/'secret_reward.json').read_text(encoding='utf-8'))
for _k,_v in json.loads((D/'cv/secret_raw.json').read_text(encoding='utf-8')).items():
    _l=[['UnlockedWeapons',w] for w in (_v.get('weaponListToUnlock') or [])]+([['UnlockedCharacters',_v['characterToUnlock']]] if _v.get('characterToUnlock') else [])
    if _l:_SRW[_k]=_l
(D/'secret_reward.json').write_text(json.dumps(_SRW,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
# 12/5 럭키: 해금 페이지 탭 = 전체 · 본편 · 추가 · 비밀 → 본편 칸 맨 끝에 본편 비밀 (같은 체크 s-ID)
_g0=next(g for g in SEC if g['key']=='base');_rd=[r for r in _g0['rows'] if r['kind']=='riddle'];_sp=[r for r in _g0['rows'] if r['kind']!='riddle']
_sg=lambda h:h.replace('<details class="ul" ','<details class="ul" data-grp="secret" ',1)
_blk=f'''<div class="secblk" data-grp="secret"><div class="lhd sh">🤫 비밀 · 🧩 수수께끼 {len(_rd)} · 눌러서 공략 보기</div><!--SPL:base-->
{chr(10).join(_sg(srow(r)) for r in _rd)}</div>'''
_up=R/'_src/vs/unlocks.html';_ut=_up.read_text(encoding='utf-8').replace('<!--SECROWS-->',_blk).replace('<!--SECN-->',str(len(_rd)))
for _r in _DRL('cv'):   # 12/14 제이: 해금 목록 성 비밀도 보상 체크 목록 + 공략 한 줄
    _rw=' · '.join(link_names(x) for x in _r['rw'] if x!='게임 효과(모드)')
    _ut=_ut.replace(f"<!--CVB:{_r['id']}-->",(_swl(_r['id']) or (('<p class="rw">🎁 보상 → '+_rw+'</p>') if _rw else ''))+hintp(_r['id'])+_cvsg(_r))
for _r in _DRL('ed'):_ut=_ut.replace(f"<!--EDB:{_r['id']}-->",_edsg(_r))   # 12/21 디오라마 비밀 공략 한 줄
def _splp(g):n=len(_spsec.get(g) or []);return f'<p class="smore spgo"><a href="/vs/secret/spells.html#{g}">🔑 주문 · 모드 {n}개 · 스포일러 페이지 →</a></p>' if n else ''
for _g in list(_spsec)+list(DLCP)+['base','ed']:
    _ut=_ut.replace(f'<!--SPL:{_g}-->',_splp(_g))
    _ut=_ut.replace(f'<!--SPLX:{_g}-->',(f'<div class="secblk" data-grp="secret"><div class="lhd sh">🤫 비밀</div>{_splp(_g)}<p class="note">이 DLC 비밀은 주문으로만 열립니다</p></div>') if _splp(_g) else '')
# 12/22 제이: 관 줄은 전부 지도 (관 자리에 ⚰️) · 해금 목록 + 추천 창
_CFM0={m['k']:m for m in json.loads((D/'base_map.json').read_text(encoding='utf-8'))}
_CFM0.update({m['k']:m for m in json.loads((D/'dlc/maps.json').read_text(encoding='utf-8'))})
_CFZ={z['z']:z for z in json.loads((D/'cv/zmap.json').read_text(encoding='utf-8'))['zones']}
_CFK={'b-FindCoffinStage1':'FOREST','b-FindCoffinStage2':'LIBRARY','b-FindCoffinStage3':'WAREHOUSE','b-FindCoffinStage4':'TOWER','b-FindCoffinStage5':'CHAPEL',
 'ms-MOON01_FindCoffin':'MOONSPELL','fs-FOSC01_FindCoffin':'FOSCARI','em-CHAL01_FindCoffin':'POLUS','og-FB_01_Find__Coffin':'FB_GALUGA','og-FB_10_Find__Coffin':'FB_HIGHWAY',
 'ac-LEM_FindCoffin1':'LEM_CHAMBER','bm-BMN01_FindCoffinMalice':'BMN_BLOODMOON',
 'cv-TP_Leon_FindCoffin1':('cz',1,'CVC_TP_LEON'),'cv-TP_Julius_FindCoffin2':('cz',4,'CVC_TP_JULIUS'),'cv-TP_Dracula_FindCoffin3':('cz',5,'CVC_TP_DRACULA'),'cv-TP_Reinhardt_FindCoffin4':('cz',6,'CVC_TP_REINHARDT')}
def _cfmap(k):
    v=_CFK.get(k)
    if not v:return ''
    if isinstance(v,tuple):
        z=_CFZ[v[1]];ps=[q['pos'] for q in z['pins'] if q.get('t')==v[2]]
        img,href,lb=z['img'],f'/vs/map.html#cz{v[1]}',f'{v[1]-1}구역'
    else:
        m=_CFM0[v];ps=[o['pos'] for o in m['o'] if o['t']=='CFF']
        img,href,lb=m['img'],'/vs/map.html#m-'+v.lower(),m['n']
    if not ps:return ''
    mk=''.join(f'<span class="mp hit" style="left:{x:.1f}%;top:{y:.1f}%">⚰️</span>' for x,y in ps)
    return f'<a class="mmap" href="{href}" title="지도"><img src="{img}" alt="{esc(lb)} 지도" loading="lazy">{mk}<i>⚰️ {esc(lb)}</i></a>'
for _k in _CFK:
    _i=_ut.find(f'data-id="{_k}"')
    if _i<0:continue
    _j=_ut.find('</details>',_i);_j=_ut.rfind('</div>',_i,_j)
    if _j>0 and 'class="mmap"' not in _ut[_i:_j]:_ut=_ut[:_j]+_cfmap(_k)+_ut[_j:]
_up.write_text(_ut,encoding='utf-8')
print('secrets',sum(len(g['rows']) for g in SEC))


# ── 디오라마 📦 컬렉션 · 📖 우화집 (11/26 · 세이브 연동: data-col / data-kill · site.js ll_extra) ──
SUBS={'EME_RING_FIRE','EME_RING_WATER','EME_RING_WOOD','EME_RING_EARTH','EME_RING_METAL','EME_RING_CHAOS','EME_MECH_RAVE','EME_MECH_BALLMISS','EME_AXE_HELLFURY','EME_BLOOD_BLOODRAGE','EME_SWORD_SWALLOW','EME_SWORD_GALE'}
cw=[k[3:] for k in items if k.startswith('ED_') and k[3:] not in SUBS]
fams={}
for k in cw:fams.setdefault(re.sub(r'\d+$','',k),[]).append(k)
tiles=[]
for f,ks in fams.items():
    ks.sort();cells=''.join(f'<span class="ct" data-col="{k}" data-pop="ED_{k}">{"<img src=%s alt=>"%items["ED_"+k]["i"] if items["ED_"+k].get("i") else ""}<b>{esc(items["ED_"+k]["n"])}</b></span>' for k in ks)
    tiles.append(f'<div class="cline">{cells}</div>')
# 본편 📦 (11/27 · 게임 데이터 순서: 스킬(진화 옆) → 패시브 → 아르카나 → 유물·줍는 것 · 아이콘 = 게임 resources.assets)
_CD='/tmp/cards/cards/base/'
def _cj(n):
    try:return json.load(open(_CD+n+'.json',encoding='utf-8'))
    except Exception:return {}
_wo=list(_cj('weapon'));_io=list(_cj('item'));_ao=['ARCANA_'+k for k in _cj('arcana')]
_TX='/mnt/user-data/uploads/C:--vs_rip/AssetRipper_export_20261127_110646/ExportedProject/Assets/TextAsset/'
def _grp(fn,pre=''):   # 게임 원본 contentGroup (카드엔 없음 · 11/27)
    try:
        import json5;J=json5.load(open(_TX+fn,encoding='utf-8'))
        return {pre+k:((v[0] if isinstance(v,list) else v).get('contentGroup') or 'BASE') for k,v in J.items()}
    except Exception:return None
_gw=_grp('WEAPON_DATA.json');_ga=_grp('ARCANA_DATA.txt','ARCANA_')
if not _wo or _gw is None:
    _bc=json.loads((D/'base_col.json').read_text(encoding='utf-8'))
else:
    _gi={k:v.get('raw',{}).get('contentGroup') for k,v in _cj('item').items()}
    _G={**_gw,**_ga,**_gi}
    _WR=_cj('weapon');_nod=lambda k:(not (_WR.get(k,{}).get('raw',{}).get('description') or '').strip('- ')) and not (k=='EX_PENSHIN' or k.startswith('EX_PENSHIN_EVO') or k=='EX_PENSHIN_UNION')   # 설명 없는 내부 무기(아르카나·소모품 효과) = 컬렉션 아님
    _skip=lambda k:k.endswith('_COUNTER') or k.startswith('FOLLOWER_KNIFE') or k not in items or _nod(k) or k in ('BUBBLE_SUPPORT','TETRAFORCE')   # 12/7 게임 컬렉션에 없는 숨은 무기·패시브
    _all={'sk':[k for k in _wo if not _skip(k) and items[k]['t'] in('스킬','진화 스킬')],'pa':[k for k in _wo if not _skip(k) and items[k]['t']=='패시브'],
         'ar':[k for k in _ao if k in items],'re':[k for k in _io if k.startswith('RELIC_') and k in items and items[k].get('i') and _gi.get(k) in('BASE','EXTRA')],'co':[k for k in _io if k in items and items[k].get('t')=='소모품']}
    _bc={g:{c:[k for k in ks if (_G.get(k) or 'BASE')==G] for c,ks in _all.items()} for g,G in (('base','BASE'),('extra','EXTRA'))}
    (D/'base_col.json').write_text(json.dumps(_bc,ensure_ascii=False),encoding='utf-8')
_LMF=json.loads((D/'lockmap.json').read_text(encoding='utf-8'))
from PIL import Image as _PI
_ISZ={}
def _isz(p):   # 작은 그림은 정수배(2배)로만 키움 · 큰 건 42 안에
    if p not in _ISZ:
        try:w,h=_PI.open(R/p[1:]).size;k=max(1,min(2,42//max(w,h))) if max(w,h)<=21 else 0;_ISZ[p]=(w*k,h*k) if k else None
        except Exception:_ISZ[p]=None
    return _ISZ[p]
def _ct(k):
    it=items[k];lkk=f' data-lk="{k}"' if k in _LMF else '';sz=_isz(it['i']) if it.get('i') else None
    im=(f'<img src="{it["i"]}" alt=""'+(f' style="width:{sz[0]}px;height:{sz[1]}px"' if sz else '')+'>') if it.get('i') else ''
    return f'<span class="ct" data-col="{k}"{lkk} data-pop="{k}">{im}<b>{esc(it["n"])}</b></span>'
_BCN=[('sk','🗡️ 스킬'),('pa','💍 패시브'),('ar','🃏 아르카나'),('re','🏺 유물'),('co','🍗 소모품')]
_H80={'BONE2':'CH_MORTACCIO','CHERRY2':'CH_CAVALLO','CART2EVO':'CH_MARIA','FLOWER2':'CH_TATANKA'}   # 캐릭터 80레벨 진화 (제이)
for _g in _bc:
    _bc[_g]['hi']=[k for k in _bc[_g]['sk'] if k in HIDW];_bc[_g]['sk']=[k for k in _bc[_g]['sk'] if k not in HIDW]
#_BCN.append(('hi','🤫 히든'))   # 12/20 제이: 히든은 숨김 (판도라 X)
EVR=json.loads((D/'evo_recipes.json').read_text(encoding='utf-8'))   # 12/8 럭키: 설명 창 진화 한 줄 (tools/proto/evorec.py) · 다음 진화 우선, 없으면 만드는 줄
for _k in items:
    _nx=[[([_k]+[x for x in a if x!=_k]) if '스킬' in items[_k].get('t','') else a,b] for a,b in EVR if _k in a]
    _mk=[[a,b] for a,b in EVR if b==_k]
    _base=lambda r:not any(x.startswith('DW_') for x in r[0]+[r[1]])
    if not items[_k].get('g'):   # 12/8 본편 템: DLC 조합 줄은 맨 뒤 + 표시 (그 DLC 해금이 세이브에 있을 때만 · 12/8 제이)
        _dg=lambda r:next(items[x].get('g') for x in r[0]+[r[1]] if x.startswith('DW_'))
        _nx=[r for r in _nx if _base(r)]+[r+[_dg(r)] for r in _nx if not _base(r)]
        if not any(len(r)==2 for r in _nx):_nx=[r for r in _mk if _base(r)]+[r for r in _nx]
    if _nx or _mk:items[_k]['ev']=_nx or _mk
def _bcol(g,lb):
    c=_bc[g];n=sum(len(c[k]) for k,_ in _BCN if k!='hi')
    box=lambda k:''.join(f'<span class="cfam">{"".join(_ct(x) for x in f)}</span>' for f in _fams(c[k])) if k=='sk' else ''.join((_ct(x).replace(' data-col=',' data-hcol=') if k=='hi' else _ct(x)) for x in c[k])
    return f'<p class="sub">{lb} {n}개 · 게임 데이터 순서 · 한 박스 = 한 스킬의 진화 줄기 · 아이콘을 누르면 설명</p>'+''.join(f'<h2>{t}{"" if k=="hi" else " "+str(len(c[k]))}</h2><div class="cline">{box(k)}</div>' for k,t in _BCN if c[k])
BCOL=_bcol('base','본편(1.0)');BCOLX=_bcol('extra','추가')
(R/'_src/vs/collection.html').write_text(f'''title: 컬렉션 (본편 + DLC)
desc: 뱀파이어 서바이벌 컬렉션 · DLC별 탭 · 에메랄드 디오라마 {len(cw)}개 스킬 진화 단계별 · PC 세이브 파일로 모은 것 표시.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 컬렉션</div>
{cpage('📦','컬렉션',{'base':BCOL,'extra':BCOLX,**DCOLT,'ed':f'<p class="sub">디오라마 {len(cw)}개 · 한 줄 = 한 스킬의 진화 단계 · 아이콘을 누르면 설명</p><div class="cgrid">{"".join(tiles)}</div>'},top='<p class="sub">PC는 💾 세이브를 넣으면 아직 못 모은 것이 회색으로 보입니다</p>')}
''',encoding='utf-8')
redir('vs/ed/collection.html','/vs/collection.html','#ed')
BE=json.loads((D/'ed/bestiary.json').read_text(encoding='utf-8'))
BBE=json.loads((D/'base_bestiary.json').read_text(encoding='utf-8'))
BLOC={   # 12/19 제이: 우화집에 1.17 보스 나오는 곳 (럭키 플레이 확인)
 'EX_BOSS_MIDASMEDUSAS':'비거스 디스커스 경기장 구역 위 가운데(WALL OF GREED) · 벽 앞 발판을 밟으면 등장 · 체력바 한 줄 1,000만, 색이 바뀔 때마다 다시 1,000만 · 치명타 안 터짐',
 'EX_BOSS_TRISTEVERE':'비거스 디스커스 탐욕의 벽 왼쪽 데인저 존 (성문 앞 발판으로 열기) · 리얼 트리오 비밀',
 'EX_BOSS_CHESTELLO':'비거스 디스커스 탐욕의 벽 오른쪽 데인저 존 (성문 앞 발판으로 열기) · 리얼 트리오 비밀 · 처치하면 아미믹',
 'EX_BOSS_CICOVA':'비거스 디스커스 장애물 코스 경주 상대 (빨간 깃발 출발 → 같은 쪽 아래 깃발) · 비밀 문구엔 "시코바"',
 'EX_SHADEYELLOW':'비거스 디스커스에 많이 나옴 · 자폭 몹',
}
def bcard(i,b):
    st=f"❤️ {b['hp']}{'×Lv' if b['hpxlv'] else ''} · ⚔️ {b['pw']} · 👟 {b['sp']}"+(f" · ✨ XP {b['xp']}" if b.get('xp') is not None else '')
    res=''.join(f'<span class="rz">{ {"Freeze":"❄️ 빙결","Rosary":"📿 묵주","Debuffs":"🌀 약화","Defang":"🦷 무력화"}.get(k,k)} 저항</span>' for k in b['res'])
    return f'''<article class="bcard{' boss' if b['boss'] else ''}" data-kill="{b['id']}">
<div class="bimg"><span class="bno">No.{i:02d}</span>{'<span class="bboss">👑 보스</span>' if b['boss'] else ''}{(f'<img src="'+b['i']+'" alt="'+esc(b['n'])+'" loading="lazy">') if b.get('i') else '<i class="bnoimg">👾</i>'}<span class="bkill"></span></div>
<div class="binfo"><h3>{esc(b['n'])}<small>{esc(b['en'])}</small></h3><p class="bst">{st}</p>{('<p class="brs">'+res+'</p>') if res else ''}{('<p class="bloc">📍 '+esc(BLOC[b['id']])+'</p>') if b['id'] in BLOC else ''}
{('<details class="blore"><summary>📖 이야기</summary><p>'+esc(b['d'])+'</p></details>') if b['d'] else ''}</div></article>'''
DBE=json.loads((D/'dlc/bestiary.json').read_text(encoding='utf-8'))   # 12/8 럭키: DLC 우화집 (tools/proto/dlcbest.py · 그림은 캐슬바니아만 · 나머지는 뽑는 중)
DBET={g:f'<p class="sub">{DLCU[g]["name"]} {len(v)}마리 · 게임 우화집 순서 · '+'그림 = 게임 원본'+f'</p><div class="bgrid">{"".join(bcard(i,b) for i,b in enumerate(v,1))}</div>' for g,v in DBE.items()}
(R/'_src/vs/bestiary.html').write_text(f'''title: 우화집 (본편 + DLC)
desc: 뱀파이어 서바이벌 우화집 · DLC별 탭 · 본편 {len(BBE)}마리 · 에메랄드 디오라마 {len(BE)}마리 몹 그림 · 능력치 · 저항 · 이야기 · PC 세이브로 처치 수 표시.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 우화집</div>
{cpage('📖','우화집',{**DBET,'base':f'<p class="sub">본편 {len(BBE)}마리 · 게임 우화집 순서 · 그림 = 게임 원본</p><div class="bgrid">{"".join(bcard(i,b) for i,b in enumerate(BBE,1))}</div>','ed':f'<p class="sub">디오라마 {len(BE)}마리 · 게임 우화집 순서</p><div class="bgrid">{"".join(bcard(i,b) for i,b in enumerate(BE,1))}</div>'},hide=tuple(t[0] for t in TABS if t[0] not in {*DBET,'base','ed'}),top='<p class="sub">모든 몹을 다 보여 줍니다 · 그림으로 생김새 확인</p>')}
''',encoding='utf-8')
redir('vs/ed/bestiary.html','/vs/bestiary.html','#ed')
print('ed collection',len(cw),'bestiary',len(BE))


# ── ✨ 진화 /vs/evo.html (11/26 · 탭: 본편 · 추가 · 💎 디오라마 · 세이브: data-evo 줄 got/miss/locked) ──
evo=json.loads((D/'evo_rows.json').read_text(encoding='utf-8'))
EVSKIP={'FOLLOWER_KNIFE2'}   # 혼돈의 룬 → 사악한 통치자: 해금 보상·그림 없음 · 럭키도 처음 봄 → 안 쓰는 데이터로 보고 뺌 (11/26)
evo=[e for e in evo if e['to'] not in EVSKIP]
def evchip(k,cls=''):
    it=items.get(k,{});ic=f'<img src="{it["i"]}" alt="" loading="lazy">' if it.get('i') else ''
    return f'<span class="ec{cls}" data-pop="{k}" data-ek="{k}">{ic}<b>{esc(it.get("n",k))}</b></span>'
def evrow(parts,to):
    return f'<div class="evr" data-evo="{to}" data-parts="{",".join(parts)}">{"<i class=pl>+</i>".join(evchip(p) for p in parts)}<i class="ar">→</i>{evchip(to," to")}</div>'
def evchain(ks,eid):
    req=[]
    for k in ks[1:]:
        tp=(items.get(eid(k),{}).get('p') or '').strip()
        if tp and tp not in ('-','.'):req.append(f'<b>{esc(items[eid(k)]["n"])}</b> {esc(tp)}')
    return f'<div class="evr ch" data-evo="{eid(ks[-1])}" data-parts="{eid(ks[0])}">'+'<i class="ar">→</i>'.join(evchip(eid(k),' to' if k==ks[-1] else '') for k in ks)+(f'<p class="ereq">{" · ".join(req)}</p>' if req else '')+'</div>'
_n=lambda nm:name2id.get(nm)
UNI=[([_n('은 반지'),_n('시곗바늘'),_n('금 반지')],'CORRIDOR'),([_n('좌 메탈리오'),_n('월계수'),_n('우 메탈리오')],'SHROUD')]
UNI=[(p,t) for p,t in UNI if all(p) and t in items]
eb=[evrow(e['parts'],e['to']) for e in evo if e['g']=='BASE'];ex=[evrow(e['parts'],e['to']) for e in evo if e['g']!='BASE']
tri=[k for k in ('TRIASSO1','TRIASSO2','TRIASSO3') if k in items]
efam={}
for k in [k[3:] for k in items if k.startswith('ED_') and k[3:] not in SUBS]:efam.setdefault(re.sub(r'\d+$','',k),[]).append(k)
edl=[evchain(sorted(v),lambda k:'ED_'+k) for v in efam.values() if len(v)>1]
EVT={'base':f'<h3>기본 진화 {len(eb)}</h3><div class="evl">{"".join(eb)}</div>'+(f'<h3>합체 진화 {len(UNI)}</h3><p class="note">패시브 둘 + 하나를 모두 최고 레벨로 · 보물상자에서 합쳐집니다</p><div class="evl">{"".join(evrow(p,t) for p,t in UNI)}</div>' if UNI else ''),
     'extra':f'<h3>추가 진화 {len(ex)}</h3><div class="evl">{"".join(ex)}</div>'+(f'<h3>팔찌</h3><div class="evl">{evchain(tri,lambda k:k)}</div>' if len(tri)>1 else ''),
     'ed':f'<p class="sub">디오라마 {len(edl)}줄 · 디오라마는 패시브 대신 <b>요구 사항</b>(아이템 · "기술")을 갖추면 진화</p><div class="evl">{"".join(edl)}</div>'}
EVT.update(DEVT)
(R/'_src/vs/evo.html').write_text(f'''title: 진화 (본편 + DLC)
desc: 뱀파이어 서바이벌 진화 조합 전체 · 본편 기본 · 합체 · 추가 · 에메랄드 디오라마 진화 단계 · PC 세이브로 진화한 것 표시 · 게임 데이터 기준.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 진화</div>
{cpage('✨','진화',EVT,top='<p class="sub">게임 데이터 기준 · 아이콘을 누르면 설명 · 스킬을 최고 레벨로 올리고 재료를 가진 채 보물상자를 열면 진화 · PC는 💾 세이브를 넣으면 아직 안 한 진화가 회색, 재료부터 없는 건 🔒</p>')}
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
print('evo',len(eb),len(ex),len(UNI),len(edl))

# ── 🎁 이번주 무료게임 /review/free.html (11/26 · data/free.json · 예약 작업이 매주 금요일 갱신 · 분류는 페이지 JS가 지금 시각으로) ──
FR=json.loads((R/'data/free.json').read_text(encoding='utf-8'))
STORE={'epic':('에픽','#2a2a2a'),'gog':('GOG','#86328a'),'stove':('스토브','#ff5a1f'),'steam':('스팀','#1b2838'),'ea':('EA 앱','#ff4747'),'ubisoft':('유비소프트','#0070ff'),'prime':('프라임 게이밍','#00a8e1')}
def fcard(g):
    sn,sc=STORE.get(g['store'],(g['store'],'#555'))
    return f'''<article class="fg" data-start="{g['start']}" data-end="{g['end']}">
<a class="fgimg" href="{g['url']}" target="_blank" rel="noopener"><img src="{g['img']}" alt="{esc(g['title'])}" loading="lazy" referrerpolicy="no-referrer"><span class="fgst" style="background:{sc}">{sn}</span><span class="fgt"></span></a>
<div class="fgb"><h3>{esc(g['title'])}</h3><p class="fgg">{esc(g.get('genre',''))}</p><p>{esc(g['desc'])}</p>{('<p class="fgfit">👍 <b>이런 사람에게</b> · '+esc(g['fit'])+'</p>') if g.get('fit') else ''}
<p class="fgd"></p><a class="fgbtn" href="{g['url']}" target="_blank" rel="noopener">스토어에서 받기 ›</a></div></article>'''
SALE=json.loads((R/'data/sale.json').read_text(encoding='utf-8'))   # 12/20 제이: 무료게임 아래 = 유명 게임 90% 이상 할인 (한국 스팀 가격)
def scard(s):
    u=f"https://store.steampowered.com/app/{s['id']}/"
    return f'''<a class="sg" href="{u}" target="_blank" rel="noopener"><img src="https://cdn.cloudflare.steamstatic.com/steam/apps/{s['id']}/header.jpg" alt="{esc(s['n'])}" loading="lazy" referrerpolicy="no-referrer"><span class="sgd">-{s['d']}%</span><div class="sgb"><b>{esc(s['n'])}</b><small>{esc(s['g'])}</small><p>{esc(s['desc'])}</p><p class="sgp"><s>₩{s['p0']}</s> <b>₩{s['p1']}</b></p></div></a>'''
SALEH=f'''<section id="salebox" data-end="{SALE['end']}"><h2 class="fh">🔥 {esc(SALE['name'])} · 90% 이상 할인</h2>
<p class="sub">유명 게임만 골랐습니다 · 가격은 <b>한국 스팀 상점</b> 기준 · 세일 끝 <b>2027년 1월 5일 새벽 3시</b> (한국 시간) · 사기 전에 상점에서 한 번 더 확인해 주세요</p>
<div class="sgl">{"".join(scard(s) for s in SALE['games'])}</div>
<script>(function(){{var b=document.getElementById('salebox');if(b&&Date.now()>Date.parse(b.dataset.end))b.style.display='none'}})()</script></section>''' if SALE.get('games') else ''
(R/'_src/review').mkdir(parents=True,exist_ok=True)
(R/'_src/review/free.html').write_text(f'''title: 게임 소식 · 이번주 무료게임 · 세일 할인
desc: 이번주 에픽게임즈 무료게임 · 남은 시간 · 다음 주 무료게임 미리보기 · 스팀 세일 90% 할인 유명 게임 · 매주 금요일 갱신.
<div class="crumb"><a href="/">홈</a> › <a href="/review/">리뷰</a> › 게임 소식</div>
<h1>🎮 게임 소식</h1>
<p class="sub">기간 안에 받으면 <b>계속 내 것</b> · 시간은 한국 시간 · 에픽은 매주 <b>금요일 새벽 1시</b>에 바뀝니다 · 매주 금요일 아침 갱신</p>
<div id="freebox">
<h2 class="fh" data-k="now">🟢 지금 무료</h2><div class="fgl" data-k="now"></div>
<h2 class="fh" data-k="next">⏳ 곧 무료</h2><div class="fgl" data-k="next"></div>
<details class="fpast"><summary>📜 지난 무료게임</summary><div class="fgl" data-k="past"></div></details>
<div class="fgl" data-k="all">{''.join(fcard(g) for g in sorted(FR['games'],key=lambda g:g['start'],reverse=True))}</div>
</div>
{SALEH}
<p class="note">GOG · 스토브 같은 다른 스토어는 무료 배포가 있을 때만 올라와요 · 무료 여부는 각 스토어 공식 정보 기준이고, 받기 전에 스토어에서 한 번 더 확인해 주세요 · 마지막 확인 <span class="fupd" data-t="{FR['updated']}"></span></p>
<div class="ad" data-slot="end"></div>
''',encoding='utf-8')
(R/'_src/review/index.html').write_text('''title: 리뷰
desc: LucKey's Lab 게임 리뷰 · 게임 소식.
<div class="crumb"><a href="/">홈</a> › 리뷰</div>
<h1>🎬 리뷰</h1>
<div class="tiles"><a class="tile on" href="/review/free.html"><b>🎮 게임 소식</b><span>이번주 무료게임 · 세일 할인 · 매주 금요일 갱신</span></a><div class="tile off"><b>게임 리뷰</b><span>준비 중</span></div></div>
''',encoding='utf-8')
print('free',len(FR['games']))

# ── 🔒 ☑ 체크 → 해금/미해금 (11/26 · 모바일 유저용) · data/vs/lockmap.json = {아이템키: [이걸 주는 해금 체크키…]} ──
# 해금 보상에 있는 스킬·패시브·캐릭터·무기 = 그 해금을 체크해야 "해금됨" · 맵에 없는 건 처음부터 있는 것
LMAP={}
_n2=lambda nm,pre:next((k for k,v in items.items() if v.get('n')==nm and any(k.startswith(p) for p in pre)),None)
for u in BU:
    for r in u['reward']:
        p,_,nm=r.partition(' ')
        if p in ('스킬','패시브','캐릭터'):
            k=_n2(nm,('CH_',) if p=='캐릭터' else ('',)) if p=='캐릭터' else name2id.get(nm)
            if k and not k.startswith(('ED_','EB_','EC_')):LMAP.setdefault(k,[]).append('b-'+u['id'])
for u in U['unlocks']:
    p,_,nm=u['reward'].partition(' ')
    if p in ('무기','캐릭터'):
        k=_n2(nm,('CH_EME_',) if p=='캐릭터' else ('ED_',))
        if k:LMAP.setdefault(k,[]).append('ed-%d'%u['n'])
(D/'lockmap.json').write_text(json.dumps(LMAP,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
# 📦 컬렉션 설명창 🔓 해금 줄 (11/29 · 해금 문구에 링크) · 처음부터 있는 건 u0
_colk=[k for g in _bc.values() for c in g.values() for k in c]
_cn={}
for k in _colk:_cn.setdefault(items[k]['n'].rstrip('.').replace(' ',''),k)
_UL={}
for u in BU:
    for r in u['reward']:
        _p,_,nm=r.partition(' ')
        k=_cn.get(nm.rstrip('.').replace(' ',''))
        if k:_UL.setdefault(k,[]).append([f"#{u['gi']} {u['text_fix']}",f"/vs/unlocks.html#b-{u['id']}"])
for g in json.loads((D/'secrets.json').read_text(encoding='utf-8')):
    if g.get('key')!='base':continue
    for r in g['rows']:
        for rw in r.get('rw',[]):
            _p,_,nm=rw.partition(' ');k=_cn.get(nm.rstrip('.').replace(' ',''))
            if k:_UL.setdefault(k,[]).append([(f"🤫 비밀 · {r['d'][:40]}{'…' if len(r['d'])>40 else ''}" if r['d'] else '🤫 비밀 주문'),(f"/vs/secret/{r['id'].lower()}.html" if r['kind']=='riddle' else f"/vs/secret/spells.html#s-{r['id']}")])
_onmap={o['t']:m['k'] for m in BMAP for o in m['o']}
for k in _colk:
    for f in ('ul','u0','ux'):items[k].pop(f,None)
    t=items[k]['t']
    if _UL.get(k):items[k]['ul']=_UL[k]
    elif t=='진화 스킬' or k.startswith('EX_PENSHIN_EVO'):items[k]['ux']=['✨ 진화하면 해금','']
    elif t=='소모품':items[k]['ux']=['🍗 주우면 해금','']
    elif t=='유물' or k in('SILVER','GOLD','LEFT','RIGHT'):items[k]['ux']=(['📍 지도에서 찾으면 해금',f'/vs/map.html#m-{_onmap[k].lower()}'] if k in _onmap else ['📍 맵에서 찾으면 해금',''])
    else:items[k]['u0']=1
for _g in DLCP:   # 12/8 럭키: DLC 템 설명 창 해금 방법 (컬렉션 🔓 줄 그대로 · 진화 · 기본)
    for _x in DLCP[_g]['col']:
        _it=items.get(_x['k'])
        if not _it:continue
        _ul=[[str(_DUN[u][0])+str(_DUN[u][1])+' '+next((r['text'] for r in DLCU[_g]['rows'] if r['k']==u),''),'/vs/unlocks.html#'+u] for u in _x['ul'] if u in _DUN]
        if _ul:_it['ul']=_ul
        elif _x['k'] in EVP:_it['ux']=['진화','']
        else:_it['u0']=1
        _it['hx']=1
def _ici(k):
    v=items[k];return f'<span class="pop in" data-pop="{k}">'+(f'<img class="ic" src="{v["i"]}" alt="">' if v.get('i') else '')+f'{esc(v["n"])}</span>'
if 'DW_TP_ALUCARDSHIELD' in items:   # 12/9 제이 플레이 확인: 알루카드 검 2단계 진화 (데이터엔 조건 없음)
    _a1,_a2,_a3='DW_TP_ALUCARDSWORD1','DW_TP_ALUCARDSWORD2','DW_TP_ALUCARDSHIELD'
    _ex=[f'{_ici(_a1)} (최대 레벨) = {_ici(_a2)}',f'{_ici(_a2)} (8레벨) + 진화 무기 6개 + 패시브 6개 최대 레벨 → 상자 = {_ici(_a3)}','⚠ 들고 있던 진화 무기는 사라지고 쉴드가 대신 발동 (진화 없는 무기는 남음)']
    for _k in (_a1,_a2,_a3):items[_k]['evx']=_ex;items[_k]['hx']=1
    items[_a2]['ux']=items[_a3]['ux']=['진화',''];items[_a2].pop('u0',None);items[_a3].pop('u0',None)
if 'DW_TP_UNIVERSITAS' in items:items['DW_TP_UNIVERSITAS']['ux']=[items['DW_TP_LIGHT2']['n']+' + '+items['DW_TP_DARK2']['n']+' 들고 레벨 업',''];items['DW_TP_UNIVERSITAS'].pop('ev',None);items['DW_TP_UNIVERSITAS']['hx']=1   # 12/8 제이 (진화 줄 없이 해금 방법만)
for _k,_c in _H80.items():
    if _k in items and _c in items:items[_k]['ux']=[items[_c]['n']+' 80레벨',''];items[_k]['hx']=1
# 12/12 제이: 통합 카드 (스킬 · 시작 캐릭터 · 진화 한 장) · 스킬 ↔ 시작 캐릭터 잇기 (아이콘 그림으로 짝)
_WI={}
for _k,_v in items.items():
    _v.pop('scs',None)
    if _v.get('i') and (_k.startswith('DW_') or str(_v.get('t','')).startswith('스킬')):_WI.setdefault(_v['i'],_k)
for _k,_v in items.items():
    if _v.get('si') and (_k.startswith('DC_') or _k.startswith('CH_')):
        _w=_WI.get(_v['si'])
        if _w:
            _v['sw']=_w;_sc=items[_w].setdefault('scs',[])
            if _k not in _sc:_sc.append(_k)
# 12/19 제이: 캐슬 보스 팝업에 가는 길 확대 지도 (그라함 존스 14마리 등)
for _b in CVM['bosses']:
    if _b['t'] in items and _b['no'] in _CVGIMG:items[_b['t']]['mi']=_CVGIMG[_b['no']];items[_b['t']]['mz']=_CVZB.get(_b['no'],1)-1
# 12/18 제이: 아르카나 적용 스킬 아이콘 줄 (tools/proto/arcw.py → arcana_w.json · 게임 순서 그대로)
try:
    _AW=json.loads((D/'arcana_w.json').read_text(encoding='utf-8'))
    for _k,_v in _AW.items():
        if _k not in items:continue
        _o=[]
        for _w in _v['w']+_v['it']:
            _m=next((c for c in (_w,'DW_'+_w,'ED_'+_w) if c in items and items[c].get('t')!='아르카나'),None)
            if _m and _m not in _o:_o.append(_m)
        if _o:items[_k]['aw']=_o
except FileNotFoundError:pass
# 💎 12/21 제이: 디오라마 스킬 카드 = 캐슬 카드 표 (진화 · 시작 캐릭터 · 얻는 법 · 해금 방법) · 진화형도 같은 표
def _edcard():
    import re as _re
    nm2k={}
    for _k,_v in items.items():
        if _k.startswith(('DW_','DC_','CH_','EB_','EC_')) or not _v.get('n'):continue
        nm2k.setdefault(_v['n'],_k)
    def chip(k,txt=None):
        v=items.get(k,{});return f'<span class="pop in" data-pop="{k}">'+(f'<img class="ic" src="{v["i"]}" alt="">' if v.get('i') else '')+esc(txt or v.get('n',k))+'</span>'
    def req(p):
        p=(p or '').strip().rstrip('.')
        m=_re.match(r'(.+?)[을를] 학습해야 합니다',p)
        if m:return [f'✨"{esc(m.group(1))}" 기술']
        p=_re.sub(r'^(요구\s*사항|최대치 필요)\s*:\s*','',p)
        out=[]
        for t in _re.split(r',\s*',p):
            t=t.strip().strip('.')
            if not t:continue
            q=_re.match(r'["“](.+?)["”]\s*기술',t)
            if q:out.append(f'✨"{esc(q.group(1))}" 기술');continue
            out.append(chip(nm2k[t]) if t in nm2k else esc(t))
        return out
    fam={}
    for _k in items:
        m=_re.match(r'ED_EME_([A-Z]+?)(\d?)$',_k)
        if m and _k not in('ED_EME_RING_METAL','ED_EME_RING_WOOD','ED_EME_SELECTOR'):fam.setdefault(m.group(1),[]).append(_k)
    CH=json.loads((D/'ed/chars.json').read_text(encoding='utf-8'))
    drop={v:k for k,v in EDROP.items()}
    bz={p['id']:p['zone'] for p in MP['pins'] if p['kind']=='boss'}
    for f,ks in fam.items():
        ks=sorted(ks,key=lambda k:(len(k),k));base=ks[0];bn=items[base]['n']
        evx=[chip(a)+' + '+' + '.join(req(items[b].get('p')))+' = '+chip(b) for a,b in zip(ks,ks[1:])]
        sc=[]
        for c in CH:
            for s in [{'ko':'기본','start':c['start']}]+c.get('skins',[]):
                if s['start']!=bn or '솔로' in s['ko']:continue
                if s.get('ko')!='기본' and s['start']==c['start']:continue   # 기본과 같은 무기 스킨은 한 번만
                t=c['ko']+('' if s['ko'] in('기본','Default') else f' ({s["ko"].lstrip(": ")})')
                h=chip('CH_'+c['id'],t) if 'CH_'+c['id'] in items else esc(t)
                if h not in sc:sc.append(h)
        dro=[]
        if bn in drop:
            b=drop[bn];z=bz.get(b);dro.append(chip('EB_'+b)+' 드랍'+(f' · 📍 {esc(ZNAME[z])}' if z else '')+' → 아무 캐릭터로 잡고 줍기')
        _al={'MAGIC':'정령 반지','WAVE':'에메랄드 휴거'}.get(f,bn)   # 12/21 제이: 해금 방법 = 보상이 그 스킬인 줄만
        ul=[[f'💎{u["n"]} {u["text"]}',f'/vs/unlocks.html#ed-{u["n"]}'] for u in U['unlocks'] if any(r in('무기 '+bn,'무기 '+_al) for r in [x.strip() for x in str(u.get('reward') or '').split('·')])]
        for k in ks:
            it=items[k];it['evx']=evx;it['ul']=ul
            if sc:it['scx']=' '.join(sc)
            if dro:it['dro']=dro
            it.pop('e',None);it.pop('f',None)
_edcard()
# 💎 12/21 제이: 캐릭터 카드 시작 스킬 = 스킨 그림 → 스킬 아이콘 (스킬이 다른 스킨만) · 👥 같이 다님(짝꿍 + 짝꿍 스킬) · 🧍 솔로 가능 꼬리표
def _edcharcard():
    SKF={'Dual Swords':'skin_dualswordsman','KickKick':'skin_eme_b_kick','Vector Ray':'skin_eme_f_pistol','레트로 포드':'skin_eme_d_retro','배틀 탱크':'skin_eme_d_tank','무버':'skin_eme_d_move','생크스':'skin_eme_d_shan','패러독스':'skin_eme_d_para','버지니아':'skin_eme_d_katana','Default':'skin_eme_select','Blood':'skin_eme_s_blood',': 무사시':'skin_eme_mus',': 코마치':'skin_eme_kom',': 보':'skin_eme_boh',': 수쿠네':'skin_eme_suk'}
    W={v.get('n'):k for k,v in items.items() if k.startswith('ED_EME')}
    CH=json.loads((D/'ed/chars.json').read_text(encoding='utf-8'));byko={c['ko'].split()[0]:c for c in CH}
    for c in CH:
        k='CH_'+c['id'];it=items.get(k)
        if not it:continue
        rows=[];seen=set()
        for sk in c.get('skins') or [{'ko':'기본','start':c['start']}]:
            if '솔로' in sk['ko'] or sk['start'] in seen or sk['start'] not in W:continue
            seen.add(sk['start']);f=SKF.get(sk['ko'],'default');img=f"/assets/vs/ed/c/{c['id'].lower()}_{f}.png"
            if not (R/img.lstrip('/')).exists():img=it.get('i')
            rows.append([img,sk['ko'].lstrip(': ').strip('()'),W[sk['start']]])
        if rows:it['skx']=rows
        m=re.search(r'(\S+?)(?:와|과) 팀을 구성',c.get('desc',''))
        if m and m.group(1) in byko:
            p=byko[m.group(1)];it['tmx']=['CH_'+p['id'],W.get(p['start'])]
        if any('솔로' in sk['ko'] for sk in c.get('skins',[])):it['solo']=1
_edcharcard()
(D/'items.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('collection unlock lines',sum(1 for k in _colk if _UL.get(k)),'/',len(_colk))
print('lockmap',len(LMAP),sum(1 for k in LMAP if k.startswith('CH_')),'chars')

# ── 📲 폰으로 보내기 (QR) · data/vs/sync_keys.json = 비트 순서 (⚠ 뒤에 붙이기만 · 순서 바꾸면 예전 코드가 깨짐) ──
SKF=D/'sync_keys.json'
SKL=json.loads(SKF.read_text(encoding='utf-8')) if SKF.exists() else []
_have=set(SKL)
_new=[k for k in list(json.loads((D/'ach_keys.json').read_text(encoding='utf-8')).values())+['ed-%d'%u['n'] for u in U['unlocks']]+['s-'+x for x in json.loads((D/'secret_keys.json').read_text(encoding='utf-8'))]
      +['cw:'+k for k in sorted(items) if not k.startswith(('CH_','EB_','EC_','TP_','MER_'))]
      +['sw:'+w for _v in _CVSR.values() for w in (_v.get('weaponListToUnlock') or []) if len(_v.get('weaponListToUnlock') or [])>=2]
      +['uc:'+k[3:] for k in sorted(items) if k.startswith('CH_')]+['bc:'+k[3:] for k in sorted(items) if k.startswith('CH_')]
      +['kc:'+b['id'] for b in BE]+['rg:base','rg:extra','rg:ed']+['kc:'+b['id'] for b in BBE]
      +['uc:'+k[3:] for k in sorted(items) if k.startswith('DC_')]+['bc:'+k[3:] for k in sorted(items) if k.startswith('DC_')]+['s-'+r['id'] for _g in _DPJ.values() for r in _g.get('sec',[])]+['kc:'+b['id'] for _v in DBE.values() for b in _v] if k not in _have]   # 12/17 DLC 우화집 처치도 폰으로   # 12/17 제이: DLC 캐릭터 해금·구매도 폰 코드로 (맨 뒤에만)
SKL+=list(dict.fromkeys(_new))
SKF.write_text(json.dumps(SKL,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('sync keys',len(SKL))


# ── 📌 공통 팁 /vs/tips.html (11/30 럭키: 사용법 앞 · 블로그 공통 팁 + 럭키 추천) ──
_BUI={u['id']:u for u in BU}
def _ul(uid,txt=None):
    u=_BUI.get(uid);return f'<a href="/vs/unlocks.html#b-{uid}">#{u["gi"]}</a> {link_names(txt or u["text_fix"])}' if u else esc(txt or '')
def _rw(uid):u=_BUI.get(uid);return ' · '.join(link_names(r) for r in u['reward']) if u else ''
def _tbl(head,rows):return '<table class="ttb"><tr>'+''.join(f'<th>{h}</th>' for h in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
_ST5=[('FOREST','DefeatBossMadForest'),('LIBRARY','DefeatBossLibrary'),('WAREHOUSE','DefeatBossPlant'),('TOWER','DefeatBossTower'),('CHAPEL','DefeatBossChapel')]
_stn=lambda k:next((m['n'] for m in _BMP if m['k']==k),k)
t1=_tbl(['맵','25분 보스 처치 → 하이퍼'],[[f'<a href="/vs/map.html#m-{k.lower()}">{esc(_stn(k))}</a>',_ul(u)] for k,u in _ST5])
t2=_tbl(['하이퍼 개수','열리는 특수 맵'],[[f'<b>{n}개</b>',_rw(u)+f' <small>(<a href="/vs/unlocks.html#b-{u}">#{_BUI[u]["gi"]}</a>)</small>'] for n,u in [(1,'Unlock3Hypers'),(2,'Unlock2Hypers'),(3,'Unlock3Hypers_Correct'),(4,'Unlock4Hypers'),(5,'Unlock5Hypers')] if u in _BUI])
t3=_tbl(['조건','열리는 것'],[[_ul(u),_rw(u)] for u in ['ReachLV5','ReachLV10','ReachLV20InMadForest','ReachLV40InLibrary','ReachLV60InDairyPlant'] if u in _BUI])
_colu=[u for u in BU if u['text_fix'].startswith('컬렉션')]
t4=_tbl(['컬렉션','열리는 것'],[[_ul(u['id']),_rw(u['id'])] for u in _colu])
t5=_tbl(['상품','가격','설명'],[[pop('유리 가면'),'10,000골드','모든 스테이지에 상인 · 한 번만 삼'],['💿 에메랄드 디스크','50,000골드','에메랄드 디오라마 입장'],['💿 조커 디스크','50,000골드','안테 챔버 입장']])
_FAV={'ARCANA_8':'숨어 있는 템 끌어오기','ARCANA_0':'기본 장비를 착용한 뒤 적용','ARCANA_9':'방어력','ARCANA_7':'원거리 무기 특화 · X 근원과 시너지','ARCANA_11':'원거리 무기 특화 · X 근원과 시너지','ARCANA_10':'VII 푸른 강철의 의지 · XI 진주의 왈츠와 시너지','ARCANA_13':'빠른 성장','ARCANA_15':'골드','ARCANA_20':'장비 슬롯 4개 이하일 때 필수','ARCANA_6':'마늘 · 붉은 심장 · 매혹구와 시너지','ARCANA_21':'마늘 · 붉은 심장 · 매혹구와 시너지'}
def _arow(k):
    it=items[k];ul=(it.get('ul') or [['','']])[0]
    return [('⭐ ' if k in _FAV else '')+pop(it['n']),(f'<a href="{ul[1]}">{esc(ul[0])}</a>' if ul[1] else esc(ul[0]) or '-'),('💬 '+esc(_FAV[k])) if k in _FAV else '']
t6=_tbl(['아르카나','해금','💬 럭키 한 줄'],[_arow(k) for k in _bc['base']['ar']])
_ORD=[('ARCANA_32','첫 아르카나 · 레벨업마다 아이템 → 불·얼음 광역 소비템이 자주 나와서 스킬 없이도 초중반 정리'),('ARCANA_28','두 번째 · 매분 보물 보스 → 아르카나·패시브 상자'),('ARCANA_34','쓰는 스킬에 따라 XIX와 순서만 바뀜 · 능력치가 올라 안 죽고 딜도 오름'),('ARCANA_41','XII와 둘 다 얻으면 좋음'),('ARCANA_35','그다음 (또는 III 숨겨진 혐오감)')]
t7='<ol class="tord">'+''.join(f'<li>{pop(items[k]["n"])} · {esc(d)}<br><small>🔓 '+(f'<a href="{items[k]["ul"][0][1]}">{esc(items[k]["ul"][0][0])}</a>' if items[k].get('ul') else '-')+'</small></li>' for k,d in _ORD if k in items)+'</ol><p class="note">→ 30분 전에 패시브 칸이 거의 다 차고 대부분 만렙 (럭키 영상 확인)</p>'
t8='<ol class="tord">'+''.join(f'<li>{pop(n)} · {esc(d)}</li>' for n,d in [('은하수 지도','지도에 아이템 위치 표시 · 유제품 공장 남쪽'),('그림 그리모어','일시정지에서 진화표 · 화려한 도서관 서쪽'),('란도마조','아르카나 열기 · 갈로의 탑 북쪽'),('노란색 신호','숨은 아이템(반지 · 메탈리오) 표시 · 달빛 15분 → Holy Forbidden'),('모르베인의 금지된 두루마리','메인 메뉴 비밀 · 뼈의 대지 남쪽 스케타마리')])+'</ol><p class="note">⚠ 유물은 판을 끝까지(결과 창) 마쳐야 저장됨</p>'
TIPS=f"""<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 공통 팁</div>
<h1>📌 공통 팁</h1><p class="sub">알아 두면 해금이 빨라지는 것만 모음 · 게임 데이터 기준 · 💬 = 럭키 추천</p>
<section class="tsec"><h2>🏆 25분 보스 → 하이퍼</h2>{t1}<p class="note">하이퍼 = 적이 빨라지는 대신 골드를 더 줌 · 하이퍼 개수만큼 특수 맵이 열림</p></section>
<section class="tsec"><h2>🗺️ 하이퍼 개수 → 특수 맵</h2>{t2}</section>
<section class="tsec"><h2>⬆️ 레벨로 열리는 것</h2>{t3}</section>
<section class="tsec"><h2>📦 컬렉션 개수로 열리는 것</h2>{t4}<p class="note">🕶️ 코주부 안경 = 게임 시작 전 <b>최대 무기 수</b> 설정 → 해금에 필요한 무기만 들고 가기</p></section>
<section class="tsec"><h2>🛒 달빛 상인 크산티아</h2>{t5}<p class="note">달빛 = <a href="/vs/unlocks.html#b-Unlock4Hypers">하이퍼 4개</a> · 시작에서 9시(왼쪽)로 한참(1분 반쯤) · 상인 창을 닫으면 그 판에선 사라짐 → 살 건 한 번에 · 💬 이미 산 물건은 목록에서 빠짐</p><p><img class="tshot" src="/assets/vs/u/moon_merchant.jpg" alt="달빛 상인 크산티아" loading="lazy"> <img class="tshot" src="/assets/vs/u/moon_shop.jpg" alt="크산티아 상점 · 유리 가면을 산 뒤" loading="lazy"></p></section>
<section class="tsec"><h2>🔑 먼저 챙기면 편한 유물</h2>{t8}</section>
<section class="tsec"><h2>🃏 아르카나 (본편)</h2><p class="sub">💬 <b>아르카나만 다 열어도 게임이 완전 꿀</b> · ⭐ = 럭키가 주로 쓰는 것</p>{t6}</section>
<section class="tsec"><h2>💬 추가 아르카나 · 럭키 추천 순서</h2>{t7}</section>
<section class="tsec"><h2>💬 해금용 달빛 빌드</h2><p>👑 {pop('왕관')} · 🧲 {pop('매혹구')} · 💀 {pop('미치광이의 두개골')} 먼저 → 시작 주변 패시브 바로 줍기 → 15분 안에 해금 3개 · <a href="/vs/map.html#m-sinking">🗺️ 달빛 지도</a></p></section>
<div class="ad" data-slot="end"></div>
"""
(R/'_src/vs/tips.html').write_text('title: 공통 팁 · 하이퍼 · 아르카나 · 컬렉션 해금\ndesc: 뱀파이어 서바이벌 공통 팁 · 25분 보스 하이퍼 · 하이퍼 개수별 특수 맵 · 컬렉션 개수 해금(코주부 안경 무기 수) · 달빛 크산티아 디스크 · 아르카나 레벨 50 목록과 럭키 추천\n'+TIPS,encoding='utf-8')
print('tips ok')
# ── 🧭 사용법 /vs/howto.html (11/26 · 혜택 먼저 → 따라 하기 · 진짜 화면 조각으로 "전/후") ──
def _demo(h):return re.sub(r' data-(evo|parts|ek|ch|col|kill)="[^"]*"','',h)
_ec=[c for c in EC][:3]
def _dt(c,cls=''):
    hero=next((x for x in IMG['order'].get(c['id'],[]) if x),None)
    return f'<span class="tile ctile{cls}">{f"<img class=sp src={hero} alt=>" if hero else ""}<b>{esc(c["ko"])}</b></span>'
_e1=[e for e in evo if e['g']=='BASE'][4]
_ev=lambda cls:_demo(evrow(_e1['parts'],_e1['to'])).replace('class="evr"',f'class="evr {cls}"')
HOW=f'''title: 🧭 사용법 · 체크하면 뭐가 좋나요?
desc: LucKey's Lab 뱀파이어 서바이벌 공략 사용법 · 해금 체크 하나로 추천 해금 · 캐릭터 · 진화 · 컬렉션이 내 진행에 맞춰 바뀝니다 · 모바일은 직접 체크 · PC 스팀판은 세이브 파일로 자동.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 사용법</div>
<h1>🧭 사용법</h1>
<p class="sub">해금을 <b>☑ 체크</b>하면 사이트 전체가 <b>내 진행 상황</b>에 맞춰 바뀝니다 · 체크는 이 기기 브라우저에만 저장됩니다 (로그인 없음)</p>

<a class="freehome" href="/vs/videos.html"><b>📺 사용법 영상으로 보기</b><span>해금 → DLC 선택 → 추천 스위치 ON → 위쪽 🧭 추천</span><i>›</i></a>

<h2>✨ 체크하면 이렇게 됩니다</h2>
<div class="howgrid">
<section class="howc"><h3>🧭 다음 판에 뭘 할지 골라 줍니다</h3>
<div class="hdemo"><div class="hrc"><b>보니 블레어 · 기본 · 🌍 일반</b><span>🗡️ 시작 스킬 펀치</span><ul><li>💎7 펀치 레벨을 6에 맞추세요 <em class="st">🗡️ 시작 스킬</em></li><li>💎8 펀치를 완전히 진화시키세요 <em class="st">🗡️ 시작 스킬</em></li><li>💎33 <span class="binv">🔄 인버스</span> 아발론에서 아이언 메이든 처치</li></ul></div></div>
<p>체크한 걸 보고 <b>한 판에 같이 노릴 수 있는 해금</b>을 캐릭터 + 스킨으로 묶어 줍니다. 위쪽 <b>🧭 추천</b> 버튼.</p></section>
<section class="howc"><h3>🔓 게임처럼 다음 해금이 열립니다</h3>
<div class="hdemo two"><div><small>체크 전</small><ul class="hul"><li>☐ 💎2 첫 번째 관을 찾아서 여세요</li><li class="hlk">🔒 아직 숨은 해금 12개</li></ul></div><div><small>체크 후</small><ul class="hul"><li class="hok">☑ 💎2 첫 번째 관을 찾아서 여세요</li><li>☐ 💎3 플뢰레 레벨을 6에 맞추세요</li><li>☐ 💎5 스플래셔 레벨을 6에…</li></ul></div></div>
<p>먼저 필요한 해금을 체크해야 다음 줄이 보여요. 스포일러 걱정 없이 게임 화면이랑 똑같이.</p></section>
<section class="howc"><h3>🧛 캐릭터 · ✨ 진화 · 📦 컬렉션이 회색으로 나뉩니다</h3>
<div class="hdemo two"><div><small>체크 전 (아직 미해금)</small><div class="htiles">{_dt(_ec[0])}{_dt(_ec[1],' locked')}{_dt(_ec[2],' locked')}</div></div><div><small>체크 후</small><div class="htiles">{_dt(_ec[0])}{_dt(_ec[1])}{_dt(_ec[2],' locked')}</div></div></div>
<div class="hdemo"><small>✨ 진화 줄</small>{_ev('locked')}{_ev('')}</div>
<p>해금 안 된 캐릭터 · 재료가 아직인 진화는 <b>회색 + 🔒</b>. 뭘 먼저 풀어야 하는지 한눈에 보여요. 체크를 하나도 안 했으면 전부 원래 색입니다.</p></section>
<section class="howc"><h3>💾 PC 스팀판은 세이브로 한 번에</h3>
<div class="hdemo"><small>세이브를 넣으면 실제로 진화한 것까지 금테</small>{_ev('got')}{_ev('miss')}</div>
<p>세이브 파일을 넣으면 해금 체크가 자동으로 채워지고, <b>진화한 것 · 모은 것 · 잡은 몹</b>까지 표시됩니다.</p></section>
</div>

<h2>👣 따라 하기</h2>
<div class="howgrid">
<section class="howc"><h3>📱 모바일 게임으로 할 때</h3><p class="note">모바일 게임은 세이브 파일을 꺼낼 수 없어서 직접 체크합니다</p><ol>
<li><a href="/vs/unlocks.html">🔓 해금</a>에서 게임 해금 화면을 보면서 끝낸 걸 <b>☑ 체크</b> (DLC는 왼쪽 탭에서)</li>
<li>위쪽 <b>🧭 추천</b> → 🟢 쉬움 · 🟡 보통 · 🔥 지옥 중 고르기</li>
<li>추천 카드의 <b>캐릭터 + 스킨</b>으로 게임 시작 · 줄을 누르면 공략 · 미니 지도</li>
<li>판이 끝나면 해낸 걸 <b>☑</b> → 추천이 다음 판으로 바뀜</li>
<li>가끔 <b>🔖 저장</b> → 링크를 카톡 나에게 보내 두면 체크가 날아갈 걱정 없음</li></ol></section>
<section class="howc"><h3>🖥️ PC 스팀판으로 할 때</h3><ol>
<li>위쪽 <b>☰ 메뉴</b> → <b>💾 세이브 파일 로드</b> → 세이브 파일 고르기 (처음엔 위치 안내가 뜹니다) · 화면 아무 데나 끌어다 놓아도 됩니다</li>
<li>해금 체크 + 금테 표시가 한 번에 채워짐</li>
<li>폰으로 공략을 보고 싶으면 <b>🔖</b> → PC 화면의 QR을 폰 기본 카메라로 찍기 <span class="note">(사이트 체크만 옮겨요 · 게임 진행이 옮겨지는 건 아닙니다)</span></li>
<li>게임을 하고 나면 💾 다시 → 최신으로</li></ol>
</section>
</div>

<h2>🔖 체크 저장 · 불러오기</h2>
<p class="sub">체크는 이 브라우저에만 있어서 <b>기록을 지우거나 폰을 바꾸면 사라집니다</b> · 위쪽 <b>☰ 메뉴</b> → <b>🔖</b>에서 <b>코드를 복사</b>해 두세요 · 숫자 배지(+5)가 뜨면 저장한 뒤로 체크가 늘었다는 뜻</p>
<div class="howgrid">
<section class="howc"><h3>💾 저장</h3><ol>
<li>위쪽 <b>☰ 메뉴</b> → <b>🔖</b> 누르기</li><li><b>📋 코드 복사</b></li><li><b>메모장</b>이나 카톡 <b>나와의 채팅</b>에 붙여 두기</li></ol><p class="note">PC ↔ 폰으로 옮길 땐 아래 <b>📱 QR · 링크</b>를 펼치기</p></section>
<section class="howc"><h3>📥 불러오기</h3><ol>
<li>🔖 → <b>📥 불러오기</b></li><li>저장해 둔 <b>코드 붙여넣기</b> → <b>📥 불러오기</b></li><li>QR 이미지 · 링크로 저장했으면 아래 <b>📱</b> 칸을 펼치기 · <b>PC → 폰</b>은 폰 카메라로 PC 화면 QR 찍기</li></ol>
<p class="note">불러오면 지금 체크는 불러온 걸로 바뀝니다</p></section>
</div>

<h2>🔍 표시 뜻</h2>
<table class="howt"><tr><td>🟢 🟡 🔥</td><td>추천 난이도 · 쉬움 / 보통 / 지옥 (한 판에 노리는 개수와 어려움)</td></tr>
<tr><td>🗡️ 시작 스킬</td><td>그 캐릭터 · 스킨이 처음부터 들고 있는 스킬이라 확실합니다</td></tr>
<tr><td>🎲 상자 운</td><td>레벨업 · 상자에서 그 스킬이 나와 줘야 합니다</td></tr>
<tr><td><span class="binv">🔄 인버스</span></td><td>인버스(반전) 모드에서만 해금 · 맵이 180° 돌아가 있습니다</td></tr>
<tr><td>🔒 회색</td><td>아직 해금 안 됨 (☑ 체크 또는 💾 세이브 기준)</td></tr>
<tr><td>금테</td><td>💾 세이브 기준 진화함 · 모음 · 잡음</td></tr>
<tr><td>🔖 +5</td><td>저장한 뒤로 체크가 5개 늘었습니다 · 🔖 눌러 다시 저장</td></tr>
<tr><td>💎7</td><td>에메랄드 디오라마 해금 7번 (게임 순서)</td></tr></table>

<h2>❔ 자주 묻는 것</h2>
<details class="faq"><summary>체크가 사라졌어요</summary><p>체크는 이 기기 브라우저에만 저장됩니다. 브라우저 기록 · 사이트 데이터를 지우거나 다른 브라우저로 열면 비어 보여요. 🔖로 복사해 둔 코드(또는 링크·QR)가 있으면 그걸로 되살릴 수 있습니다.</p></details>
<details class="faq"><summary>PC 체크를 폰에서도 보고 싶어요</summary><p>PC에서 🔖 → 폰 기본 카메라로 PC 화면의 QR을 찍으면 돼요. 링크를 카톡으로 보내서 폰에서 눌러도 됩니다.</p></details>
<details class="faq"><summary>처음부터 다시 하고 싶어요 (초기화)</summary><p>위쪽 <b>☰ 메뉴</b> → <b>🔖</b> → <b>📥 불러오기</b> 탭 맨 아래 <b>🗑️ 내 체크 초기화</b>를 두 번 누르면 돼요. 지우기 전에 💾 저장 탭에서 링크를 보내 두면 되살릴 수 있습니다. 잠깐 처음 상태만 보고 싶으면 브라우저 <b>시크릿 탭</b>으로 열어도 됩니다.</p></details>
<details class="faq"><summary>모바일 게임 세이브는 못 넣나요?</summary><p>모바일 게임은 세이브 파일을 밖으로 꺼낼 수 없어서 ☑ 직접 체크합니다. 체크만 해도 추천 · 🔒 표시는 똑같이 됩니다.</p></details>
<details class="faq"><summary>DLC를 안 샀어요</summary><p>왼쪽 탭에서 본편 · 산 DLC만 보면 돼요. 추천은 체크한 것 기준이라 안 산 DLC는 신경 안 써도 됩니다.</p></details>
<p class="made">만든 곳: LucKey's Lab · 럭키 &amp; 유화</p>
<div class="ad" data-slot="end"></div>
'''
(R/'_src/vs/howto.html').write_text(HOW,encoding='utf-8')

print('howto ok')

# ── 🧛 본편 추천 v1 (11/27 · 럭키가 극초반부터 플레이하며 다듬기) · data/vs/breco.json + rbar.json에 b- 줄 추가 ──
BC=json.loads((D/'base_cond.json').read_text(encoding='utf-8'));BCO=BC['cond'];BST=BC['start'];BSN=BC['stn']
_sn2id={v:k for k,v in BSN.items() if not k.startswith(('ADV_','OTC_'))}
_stneed={}
for u in BU:
    for r in u['reward']:
        p,_,nm=r.partition(' ')
        if p=='스테이지' and nm in _sn2id:_stneed.setdefault(_sn2id[nm],[]).append('b-'+u['id'])
MAINST=['FOREST','LIBRARY','WAREHOUSE','TOWER','CHAPEL','GREENACRES','MOLISE','BONEZONE','SINKING','RASH','MACHINE','BATCOUNTRY','ASTRALSTAIR','TOWERBRIDGE','EX_MAZERELLA','WHITEOUT','EX_LYCAEUM','LABORRATORY','COOP','EX_WESTWOODS','SPAZIE','CARLOCART','DEVILROOM','EX_WESTWOODS','EX_SCUTUM']
DEFCH=['ANTONIO','IMELDA','PASQUALINA','GENNARO']   # 처음부터 있는 4명 (나머지는 해금 보상)
def _bsc(c):
    s=0;sec=c.get('sec',0);s+=0 if sec<=60 else 1 if sec<=600 else 2 if sec<=900 else 3 if sec<=1200 else 4
    l=c.get('lvl',0);s+=0 if not l else 1 if l<=40 else 2 if l<=60 else 3 if l<=80 else 4
    s+=2*len(c.get('mods',[]))+2*len(c.get('evo',[]))+len(c.get('items',[]))+(1 if c.get('kill') else 0)
    return max(s,1)
_MS=json.loads((D/'base_speed.json').read_text(encoding='utf-8'))   # 캐릭터 이동 속도 (vs_cards base/character.json moveSpeed)
BOVR={'FindYellowSign':{'st':['SINKING'],'sec':900,'nl':0},'FindAStoneMask':{'st':['LIBRARY','SINKING']},'FindAnArmaDio':{'st':['EX_MAZERELLA']},'HitManyEnemiesWithTrain':{}}   # 1/2 제이: 맵 바닥에만 있는 것 = 그 맵이 열려야 (돌가면 · 아르마 디오)
_=None   # 달빛 15분 → Holy Forbidden (11/27)
# ⭐ 12/2 럭키 애용 아르카나 우선순위 (추천 순서): 5 초반(마늘·체력) → 4 우박·볼레로 → 3 나머지 ⭐ → 2 추가 다음 → 1 그 밖 · 그루브는 맨 뒤(펜신 파차가 더 빨리 열림)
_AKT=[(5,('푸른 강철의 의지','블러드 아스트로노미아','치유의 사라반드')),(4,('미래에서 온 우박','달빛 볼레로')),(3,('게임 킬러','신성한 혈통','진주의 왈츠','근원','사악한 계절','황금 디스코','고요한 옛 성역')),(2,('크리스탈의 곡소리','운명의 계승자','미친 달의 부름')),(0,('광기의 그루브',))]
def _akw(u):
    rs=[r for r in (u['reward'] if isinstance(u['reward'],list) else [u['reward']]) if r.startswith('아르카나')]
    if not rs:return 0
    for w,ns in _AKT:
        if any(n in r for r in rs for n in ns):return w
    return 1
BRC={'rows':{},'chars':[],'stages':[],'invk':'b-ObtainGraciasMirror','lock':{k:v for k,v in LMAP.items() if not k.startswith(('CH_','ED_'))},'cum':[]}
BRC['cst']={};_KSP={k:[w['k'] for w in v['where']] for k,v in json.loads((D/'kill_spawns.json').read_text(encoding='utf-8')).items() if v['where']}
_KSP['Defeat1000SelfDestructEnemies']=['LIBRARY','TOWER','CHAPEL','COOP','EX_SCUTUM']   # 1/2 제이: 자폭 몹 = 도서관부터
BRC['selfch']=['LEM_INFERNO1','LEM_FIBONACCI1','LEM_BANANA1','LEM_PLANETS1','BMN006_SCREAM1']   # 12/25 제이: 안테 챔버 무기 = 그 캐릭터(짐보→카니오→치코트→페르케오) 시작 무기 · 필드 아님
for u in BU:   # 유물도 "이걸 주는 해금"을 체크해야 있는 것 (예: 레벨 50 조건의 란도마조)
    for r in u['reward']:
        p,_,nm=r.partition(' ')
        rk=next((k for k,v in items.items() if k.startswith('RELIC_') and v.get('n','').rstrip('.')==nm.rstrip('.')),None) if p=='유물' else None
        if rk:BRC['lock'].setdefault(rk,[]).append('b-'+u['id'])
_stbyname=sorted(((v,k) for k,v in BSN.items() if not k.startswith(('ADV_','OTC_')) and v),key=lambda x:-len(x[0]))
for u in BU:
    c=BCO.get(u['id'],{});k='b-'+u['id']
    # 1/2 제이: 못 가는 맵 보스까지 추천에 나옴 → 맵이 정해진 것(보스 · 관)은 그 맵 칸에, 맵이 열려야 나오게
    _fst=c.get('stage',[])[:1] if c.get('kind')=='누적' else {'FindCoffinStage1':['FOREST'],'FindCoffinStage2':['LIBRARY'],'FindCoffinStage3':['WAREHOUSE'],'FindCoffinStage4':['TOWER'],'FindCoffinStage5':['CHAPEL']}.get(u['id'])
    if _fst:
        BRC['rows'][k]={'g':'base','ak':_akw(u),'ch':[],'st':_fst,'nl':0,'w':[],'it':[],'inv':False,'rk':0,'sc':3,'sec':0};continue
    if c.get('kind')=='누적':BRC['cum'].append(k)
    if c.get('kind')=='누적' and u['id'] in _KSP:BRC['cst'][k]=_KSP[u['id']]   # 그 몹이 나오는 맵이 열려야
    if c.get('kind')!='한판':continue
    st=list(c.get('stage',[]))
    if not st:st=[sid for nm,sid in _stbyname if nm in u['text_fix']][:1]   # 문구에 스테이지 이름이 있으면 그 스테이지 (예: 라이케움에서 …)
    if not st and u['id'].startswith('Buy'):st=['SINKING']
    if not st and u['id'].startswith(('Find','Obtain')):st=list(dict.fromkeys(k for i in c.get('items',[]) if i.startswith('RELIC_') for k,_,_ in RELLOC.get(i,[])))[:2]
    if not st and u['id'].startswith(('Find','Obtain')):st=[_RELST[i][0] for i in c.get('items',[]) if i in _RELST][:1]   # 스테이지 데이터 (11/29)   # 유물 찾기 → 지도 데이터 스테이지 (11/27)   # 상인 구매 = 달빛 (유리 가면 · 11/27 럭키)
    nl=1 if not st and any(i.startswith('RELIC_') and 'b-'+u['id'] in BRC['lock'].get(i,[]) for i in c.get('items',[])) else 0   # 유물 찾기인데 위치 모름 → 추천 조합에서 빼고 따로 안내
    o=BOVR.get(u['id'],{});st=o.get('st',st);nl=o.get('nl',nl)
    BRC['rows'][k]={'g':'base','ak':_akw(u),'ch':c.get('chars',[]),'st':st,'nl':nl,'w':[w[0] for w in c.get('weap',[])],'it':c.get('items',[]),'inv':'Inverse' in c.get('mods',[]),'rk':1 if any(r.split(' ')[0] in('스킬','패시브') for r in u['reward']) else 0,'sc':_bsc(dict(c,sec=o.get('sec',c.get('sec',0)))),'sec':o.get('sec',c.get('sec',0))}
# 🃏 12/7 럭키: 특수(조건 칸 없음)도 문구대로 조건을 채워서 추천 카드에 묶기 (다크 아르카나 · 다르카소 선행은 해금 데이터 need 그대로)
#   solo = 혼자 하는 판(무기 없이 등) · add = 어느 판에서나 같이 (카드마다 ➕ 같이 하기 · 묶음 수에 안 셈 · 지우기)
BSPC={'Dark_00Troubler':{'ch':['EX_BIGTROUBLER'],'st':['FOREST'],'sec':1080,'it':['RELIC_RANDOMAZZO']},
 'Dark_01SpaceDude':{'ch':['SPACEDUDE']},'Dark_03Gazebo':{'ch':['YOLO']},'Dark_05Appunta':{'ch':['EX_ZIAPPUNTA']},
 'Dark_08ParaKooleo':{'ch':['EX_PARACOOLIO'],'sec':1560},'Dark_10Santa':{'ch':['SANTA']},'Dark_12Shemoon':{'ch':['SHEMOONITA'],'sec':1800},
 'Dark_13Chula':{'ch':['EX_CHULAREH']},'Dark_21Robert':{'ch':['TUPU']},
 'Dark_18Challenge':{'st':['GREENACRES'],'inv':True,'sec':1800,'solo':1},
 'Dark_19Challenge':{'st':['RASH'],'inv':True,'sec':900,'it':['RELIC_TRISECTION','RELIC_BRAVESTORY']},
 'Dark_14Amberborne':{'ch':['AMBERBORNE']},'Dark_07Cannone':{'ch':['CANNONE']},'Dark_15Challenge':{'st':['SINKING']},   # 12/17 1.17
 # 1/2 제이 ㄱㄱ: 추천에 한 번도 안 나오던 특수 해금
 'Survive20MinutesWithCurse':{'sec':1200},'Have6DifferentWeapons':{'sc':1},'Have6Evolutions':{'sc':5},'Earn5000CoinsInASingleRun':{'sc':4},'Destroy20Candles':{'sc':1},
 'GalloDivano':{'ch':['PINO','FEBBRA'],'sec':1800},'HitManyEnemiesWithTrain':{'st':['LABORRATORY']},'Defeat0EnemiesInCoop':{'st':['COOP'],'sc':1},'DefeatBatDragons':{'st':['FOREST']},'EvolvePenshin':{'st':['EX_LYCAEUM']},
 'Banish10Items':{'add':1},'Banish20Items':{'add':1},'Banish40Items':{'add':1},'Banish80Items':{'add':1}}
for u in BU:
    o=BSPC.get(u['id'])
    if not o or BCO.get(u['id'],{}).get('kind')!='특수':continue
    BRC['rows']['b-'+u['id']]={'g':'base','ak':_akw(u),'ch':o.get('ch',[]),'st':o.get('st',[]),'nl':0,'w':[],'it':o.get('it',[]),'inv':o.get('inv',False),'rk':0,
        'sc':o['sc'] if 'sc' in o else _bsc({'sec':o.get('sec',0),'mods':['Inverse'] if o.get('inv') else []})+2,'sec':o.get('sec',0),**({'solo':1} if o.get('solo') else {}),**({'add':1} if o.get('add') else {})}
BRC['rows']['b-Have6Evolutions']['nd']=[k for k in BRC['rows'] if k.startswith('b-Evolve')]   # 진화를 하나라도 해 본 뒤
BRC['rows']['b-GreatestJubilee']={'g':'base','ak':0,'ch':[],'st':['MACHINE'],'nl':0,'w':[],'it':['RELIC_TRUMPET','RELIC_MIRROR'],'inv':False,'rk':0,'sc':6,'sec':0}
# 하다 보면 되는 것 (접는 칸) · cnd = 이게 있어야 보임 (끝판 것이 처음부터 안 뜨게)
BRC['cnd']={}
for _k,_n in {'Recover1000HP':[],'DefeatManyBats':[],'DefeatShootingEnemies':[],'Unlock3Hypers':[],'Unlock2Hypers':[],'Unlock3Hypers_Correct':[],'Unlock4Hypers':[],'Unlock5Hypers':[],'ObtainAllRelics':['FindYellowSign'],'EvolveAll':['See100Items'],'CompleteCollection':['See100Items']}.items():
    BRC['cum'].append('b-'+_k)
    if _n:BRC['cnd']['b-'+_k]=['b-'+x for x in _n]
    if _k in _KSP:BRC['cst']['b-'+_k]=_KSP[_k]
# 🤫 12/7 럭키: 선행이 비밀(주문 등)에 막힌 해금 → 카드 위에 "비밀만 풀면 열림" (비밀 b- 줄 목록)
# 📍🎁 12/8 럭키: 캐슬 = 해금 전 무기도 필드·보스 드랍으로 얻음 → 🟡 보통부터 필드 · 🔥 지옥은 보스 드랍까지 (위키 Stage items · 지도 데이터)
_CVM=json.loads((R/'data/vs/cv/map.json').read_text(encoding='utf-8'))
# 📍🎁 12/8 럭키: 캐슬 = 해금 전 무기도 필드·보스 드랍으로 얻음 → 🟡 보통부터 필드 · 🔥 지옥은 보스 드랍까지
#   필드 무기 = 지도 핀 · 그 구역 가는 게이트 유물 + 게임 맵 데이터 requiresItem(시계탑 재료 = 거대 뱀 게이트 · 도미누스/쿠스토스 등 에필로그 = 블랙 디스크) 해금이 체크돼야 추천
#   보스 드랍 = 위키 Stage items (게임 데이터엔 보스별 무기 드랍 칸 없음)
_RK={'T1':'cv-TP_Teleport1','T2':'cv-TP_Teleport2','T3':'cv-TP_Teleport3','T4':'cv-TP_Teleport4','T5':'cv-TP_Teleport5','T6':'cv-TP_Teleport6','BD':'cv-TP_Relic_BlackDisk','PS':'cv-TP_Relic_PileOfSecrets'}
_XN={'TP_HEADS_WEAPON':['T5'],'TP_GEARS_WEAPON':['T5'],'TP_PENDULUM_WEAPON':['T5'],'TP_ELEVATOR_WEAPON':['T5'],'TP_GRANDCROSS':['T6'],'TP_VALMANWAY':['T6'],'TP_AURABLAST_WEAPON':['PS'],'TP_SPIRITTORNADO':['PS']}
_CVF={}
for _p in _CVM['pins']:
    if _p['k']!='w':continue
    _z=next((z['z'] for z in _CVZ7 if _p['t'] in (z.get('items') or [])),1)   # 12/10 제이: 7구역 하나로 통일
    _nd=sorted(set(_z7need(_z,_p.get('ph',0))+_XN.get(_p['t'],[])))
    _v=[_RK[x] for x in _nd]
    if _p['t'] not in _CVF or len(_v)<len(_CVF[_p['t']]):_CVF[_p['t']]=_v   # 같은 템 여러 자리면 제일 쉬운 곳
BRC['drop']={'cv':{'f':_CVF,'b':['TP_EARTH1','TP_ICE1','TP_WIND1','TP_ELEC1','TP_ACID1','TP_EVIL1','TP_HOLY1','BONE']}}
BRC['drop']['cv']['bn']={w:[_RK[x] for x in _z7need(_Z7[n],_CB7[n]['ph'])] for w,n in CVBDROP.items()}   # 12/10 제이: 보스 드랍도 그 보스를 잡을 수 있어야 (구역 게이트 · ⚫/📜 단계) · 풀구르 = 19 크리처 = 블랙 디스크
BRC['drop']['cv']['bb']={w:f"{n}번 {_CB7[n]['n']} ({_Z7[n]-1}구역)" for w,n in CVBDROP.items()}   # 12/9 제이: 드랍하는 보스 · 구역
for _k in ('10','20','40','80'):BRC['rows']['b-Banish'+_k+'Items']['nd']=['b-See60Items']   # 1/2: 무기 지우기 = 파워업 '지우기'(#112 컬렉션 60개 보상)가 있어야
BRC['bsec']=['b-'+u['id'] for u in BU if BCO.get(u['id'],{}).get('kind')=='비밀' and 'b-'+u['id'] not in BRC['rows'] and 'b-'+u['id'] not in BRC['cum']]
# 12/2 럭키: 진화 해금에 재료 무기가 비어 있어서 잠긴 재료(예: 팔찌 = #35 갈로·디바노)를 못 거름 → 진화 레시피에서 재료 채우기
def _mats(k,seen=None):
    seen=set() if seen is None else seen
    if k in seen:return [],[]
    seen.add(k);f=(items.get(k,{}).get('f') or [''])[0]
    ws,ps=[],[]
    for nm in [x.strip() for x in f.split('+') if x.strip()]:
        m=name2id.get(nm)
        if not m:continue
        if items[m].get('f'):a,b=_mats(m,seen);ws+=a;ps+=b
        elif items[m].get('t')=='스킬':ws.append(m)
        else:ps.append(m)
    return ws,ps
for _k,_w in {'b-EvolveWind':['VENTO','WHIP'],'b-ObtainTheInfiniteCorridor':['LANCET'],'b-ObtainTheCrimsonShroud':['LAUREL']}.items():BRC['rows'][_k]['w']=_w;BRC['rows'][_k]['it']+=['MAXHEALTH'] if _k=='b-EvolveWind' else []   # 1/2 원본: 재료 스킬이 열려야
for _k,_r in BRC['rows'].items():
    if _r['w'] or not _k.startswith(('b-Evolve','b-Unite')):continue
    for _it in list(_r['it']):
        if not items.get(_it,{}).get('f'):continue
        _w,_p=_mats(_it);_r['w']+=[x for x in dict.fromkeys(_w) if x not in _r['w']];_r['it']+=[x for x in dict.fromkeys(_p) if x not in _r['it']]
for ck in [k for k in items if k.startswith('CH_') and not k.startswith('CH_EME')]:
    cid=ck[3:];nd=LMAP.get(ck,[])
    if not nd and cid not in DEFCH:continue
    w=BST.get(cid,[]);w0=w[0] if w else None;it=items[ck]
    BRC['chars'].append({'c':cid,'ms':_MS.get(cid,1),'cn':it['n'],'ci':it.get('i'),'w':w,'wn':items.get(w0,{}).get('n',''),'wi':items.get(w0,{}).get('i'),'need':nd})
for st in dict.fromkeys(MAINST):
    if st in BSN:BRC['stages'].append({'s':st,'sn':BSN[st],'need':_stneed.get(st,[])})
# 🟣 12/2 럭키: 지금 할 수 있는 비밀을 (need = 먼저 끝나야 하는 해금 · 12/4 반지·지아순타·우주 친구 추가) 추천 카드에 보라색 덤으로 (같은 스테이지 카드에 · 6칸에 안 셈)
_YSK=['b-FindYellowSign']
_SREC={'KissMe':('FOREST',[_YSK]),'CheeseAccident':('WAREHOUSE',[_YSK]),'BringMeBackThere':('TOWER',[]),'PureHeart':('CHAPEL',[_YSK]),
 'BeAGoodBoy':('MOLISE',[]),'Master16':('SINKING',[]),'EdgeOfTheWorld':('GREENACRES',[_YSK]),'SlumsFlowers':('BONEZONE',[_YSK]),'BossRashBoss':('RASH',[]),
 'UppercutReaper':('WAREHOUSE',[['s-CastThiefSpell']]),'GetRingOfRings':('BATCOUNTRY',[['b-FindApoplexy'],['b-FindChaosMalachite']]),'PrincessShadow':('ASTRALSTAIR',[]),'BreakMazerellaWall':('EX_MAZERELLA',[]),
 'HearTheThunder':('TOWERBRIDGE',[]),'WinCarloCart':('CARLOCART',[]),'BreakSpaceBounds':('SPAZIE',[['b-Survive20MinutesInSpace54']]),'BatDragonsCount2':('FOREST',[_YSK,['b-BuyGreenEyesVizard']]),
 'MaFaiPianooo':('LIBRARY',[['b-ObtainGraciasMirror']])}
_SRW={r['id']:r for g in json.loads((D/'secrets.json').read_text(encoding='utf-8')) if g['key']=='base' for r in g['rows']}
BRC['secs']=[{'id':'s-'+k,'st':[v[0]],'need':v[1],'t':_SRW[k]['d'],'rw':' · '.join(_SRW[k].get('rw') or [])} for k,v in _SREC.items() if k in _SRW]
BRC['spells']=['s-'+r['id'] for r in _SRW.values() if r['kind']=='spell']
_PILE=next((u['k'] for u in DLCU['cv']['rows'] if any('쌓인' in x for x in u['rw'])),None)
def _dsec(g,r):
    x={'id':'s-'+r['id'],'need':[[_PILE]] if r.get('pile') and _PILE else [],'t':r['d'],'rw':' · '.join(x for x in r['rw'] if x!='게임 효과(모드)')}
    v=_CVSEC.get(r['id']) if g=='cv' else None
    if v:
        _sr=_CVSR.get(r['id'],{});x['rkw']=list(_sr.get('weaponListToUnlock') or []);x['rkc']=[_sr['characterToUnlock']] if _sr.get('characterToUnlock') else []
        x['ch'],x['g'],x['q'],x['w']=v[0],v[1],v[2],v[4];x['swl']=_swl(r['id']);x['gh']=_cvic(v[1])+_cvloc(r['id'])+(' · 🟡 확인 중' if v[2] else '');x['need']+=v[3];x['nl']={k:_SNM.get(k,k) for gg in v[3] for k in gg}
    elif g=='ed' and r['id'] in _EDSEC:   # 12/21 디오라마 비밀 공략
        v=_EDSEC[r['id']];x['ch'],x['q'],x['w']=v[0],v[2],v[3];x['g']=v[1];x['gh']=_edsg0(v)[len('<p class="guide">'):-4]+(_edjm(_EDSECZ[r['id']]) if r['id'] in _EDSECZ else '')   # 12/21 제이: 추천에도 정션 지도
    elif g=='cv':   # 12/19 제이: 공략 없는 성 비밀도 추천에 (남았는데 "추천할 게 없습니다" X) · 보상 캐릭터 + 🟡 공략 준비 중
        if r['id'] in _CVDUP:return None
        _sr=_CVSR.get(r['id'],{});_c=_sr.get('characterToUnlock')
        x['rkw']=list(_sr.get('weaponListToUnlock') or []);x['rkc']=[_c] if _c else []
        x['q']=1;x['g']='🟡 공략 준비 중';x['gh']='🟡 공략 준비 중'
        if _c and 'DC_'+_c in items:x['rw']=x['rw'] or ('캐릭터 '+items['DC_'+_c]['n'])
    return x
_SNM={'b-ReachLV99WithPoe':'아르카나 XXI 블러드 아스트로노미아','s-tp_librarian':'🟣 마스터 사서','s-tp_celia':'🟣 셀리아','s-tp_olrox':'🟣 올록스','s-tp_death':'🟣 데스','cv-TP_Relic_EbonyCrimsonStone':'흑단석 · 진홍석'}
BRC['dsecs']={};BRC['pile']=_PILE
for _g in ['cv','ed']:
    _L=[];_by={}
    for r in _DRL(_g):
        x=_dsec(_g,r)
        if x is None:continue
        if _g=='cv' and r['id'] in _CVDUP and 's-'+_CVDUP[r['id']] in _by:
            y=_by['s-'+_CVDUP[r['id']]];y.setdefault('ids',[y['id']]).append(x['id']);y['rw']+=' · '+x['rw'];continue
        _by[x['id']]=x;_L.append(x)
    if _L:BRC['dsecs'][_g]=_L   # 12/9 제이: DLC 비밀도 추천 · 12/12 공략 · 캐릭터 · 중복 합치기
_CVB=json.loads((D/'dlc/dlc_breco.json').read_text(encoding='utf-8'))   # 🧭 12/6 DLC 전부 추천 카드 (tools/proto/dlcreco.py)
BRC['rows'].update(_CVB['rows']);BRC['chars']+=_CVB['chars'];BRC['stages']+=_CVB['stages']
_own={}
for _c in BRC['chars']:
    for _n in _c['need']:_own.setdefault(_n,set()).add(_c['c'].split('~')[0])
for _k,_v in BRC['rows'].items():   # 12/22 제이: 관 줄 = 그 관에서 나오는 캐릭터를 조건으로 걸면 처음부터 안 뜸 → 조건 X
    if _v.get('ch') and set(_v['ch'])<=_own.get(_k,set()):_v['ch']=[]
# 12/22 제이: 루나 무기 = 스피리토소(시작 루나마이트)로 하다 보면 시간 지나서 바닥에 드롭 (조건 🟡)
# 12/25 제이: 맵 바닥에 놓인 무기 = 📍 필드 (시작 캐릭터 없어도 첫판에 줍고 진화 · 프리즘 라스 · 귀소 실패 · 메탈 클로)
for _m in json.loads((D/'dlc/maps.json').read_text(encoding='utf-8')):
    for _o in _m['o']:
        if _o['t'].startswith('DW_') and _m.get('g'):
            BRC['drop'].setdefault(_m['g'],{}).setdefault('f',{}).setdefault(_o['t'][3:],[])
# 12/25 제이: 조커 디스크는 달빛 상인에서 삼 → 스테이지 = 달빛 (안테 챔버는 디스크 사야 열림)
if 'ac-LEM_FindJokerDisc' in BRC['rows']:BRC['rows']['ac-LEM_FindJokerDisc']['st']=['SINKING']
# 12/24 제이: 긴급회의 진화 = 그 캐릭터 시작 무기 → 캐릭터 판에 같이 (디노로 신고! 진화)
for _k,_c in {'em-CHAL03_EvolveReport':'C1_CREWMATE','em-CHAL05_EvolveTongue':'C1_IMPOSTOR','em-CHAL07_EvolveSwipe':'C1_ENGINEER','em-CHAL09_EvolveSamples':'C1_SCIENTIST','em-CHAL11_EvolveVent':'C1_SHAPESHIFTER','em-CHAL16_EvolveGarbage':'C1_GUARDIAN'}.items():
    if _k in BRC['rows']:BRC['rows'][_k]['ch']=[_c]
BRC['drop']['ms']={'f':{'MS_LUNAR3_BIGHT':['ms-MOON17_EvolveBubbles'],'MS_LUNAR2_SIGHT':['ms-MOON17_EvolveBubbles']}}
for _k in ['ms-MOON20_GetLunarBightToLevel6','ms-MOON21_GetLunarSightToLevel6','ms-MOON22_UniteLunarWeapons']:
    if _k in BRC['rows']:BRC['rows'][_k]['ch']=['SPIRITOSO']
# 12/23 제이: 포스카리 마법주문 = 엘리노어 고유 능력으로 바닥 드롭 → 3 · 4 · 5번 엘리노어로
BRC['drop']['fs']={'f':{'SPELL_STREAM':['fs-FOSC01_FindCoffin'],'SPELL_STRIKE':['fs-FOSC01_FindCoffin']}}
for _k in ['fs-FOSC03_GetStreamToLevel6','fs-FOSC04_GetStrikeToLevel6','fs-FOSC05_UniteSpells']:
    if _k in BRC['rows']:BRC['rows'][_k]['ch']=['ELEANOR']
if 'ms-MOON24_FindPearlMagatama' in BRC['rows']:BRC['rows']['ms-MOON24_FindPearlMagatama']['ch']=['GEKKOJIN']   # 12/22 제이: 펄 마가타마 = 게코진이 처음부터 들고 있음
for _k,_v in _CVB['lock'].items():BRC['lock'].setdefault(_k,[]).extend(x for x in _v if x not in BRC['lock'].get(_k,[]))
# 1/2 제이 DLC 검수: 진화 재료 패시브가 아직 안 열렸으면 추천 X · 그 맵 바닥에 놓여 있으면 OK (맵 번들 원본)
_FLP={'ms':{'REGEN','POWER','AREA','GREED','MAGNET','AMOUNT'},'fs':{'SPEED','CURSE','LUCK','GROWTH','ARMOR','MAGNET','COOLDOWN','GREED','PANDORA'},'em':set(),'og':{'MOVESPEED','ARMADIO'},'ac':set(),'bm':{'AREA','REGEN','MAGNET','AMOUNT','PANDORA'},'cv':{'REVIVAL','DOMINION','PARMA'}}
for _k,_v in json.loads((D/'dlc/evo_pass.json').read_text(encoding='utf-8')).items():
    if _k in BRC['rows']:BRC['rows'][_k]['ps']=[x for x in _v if x not in _FLP.get(_k.split('-')[0],set()) and x in BRC['lock']]
for _k,_s in {'og-FB_01_Find__Coffin':['FB_GALUGA'],'og-FB_30_Find__Map':['FB_GALUGA'],'og-FB_10_Find__Coffin':['FB_HIGHWAY']}.items():BRC['rows'][_k]['st']=_s
BRC['dx']={g:[{'id':u['k'],'n':u['n'],'t':chipify(esc(u['text']),g)+oyeok(g,u['n'],txt=u['text'],ch=lambda z:chipify(esc(z),g)),'rw':' · '.join(dlc_rw(r,g) for r in u['rw'])} for u in DLCU[g]['rows'] if u['k'] not in BRC['rows']] for g in DLCU}   # 12/9 제이: 카드에 안 들어간 DLC 누적·특수 → 🔥 지옥에서 ➕ 버튼으로
_EDU=json.loads((D/'ed/unlocks.json').read_text(encoding='utf-8'))['unlocks']   # 12/20 제이: 새 추천 창에 💎 디오라마 일반 해금도 (없으면 비밀만 혼자 뜸)
for _x in BRC['dx'].get('ms',[]):
    if _x['id']=='ms-MOON25_EvolveFestiveWinds':_x['nd']=['ms-MOON22_UniteLunarWeapons']   # 12/22 제이: 게코진 생기면 22번이랑 같이
BRC['dx']={g:v for g,v in BRC['dx'].items() if v}
_XCND=json.loads((D/'dlc/extra_cond.json').read_text(encoding='utf-8'))
_DXM=json.loads((D/'dlc/dx_meta.json').read_text(encoding='utf-8'))   # 12/9 제이: ➕ 칸 정리 (tools/proto/dlcdx.py)
_EVR={}
for _a,_b in json.loads((D/'evo_recipes.json').read_text(encoding='utf-8')):
    for _x in _a:
        if _x.startswith('DW_') and _b.startswith('DW_') and _x[3:]!=_b[3:]:_EVR.setdefault(_x[3:],_b[3:])
for _g,_v in BRC['dx'].items():
    for _x in _v:
        _u=next(u for u in DLCU[_g]['rows'] if u['k']==_x['id'])
        def _hit(nm,t=_u['text']):   # 이름 뒤가 '띄어쓰기 + 한글'이면 다른 낱말 일부 (알루카드 창 등)
            return len(nm)>=2 and any(not re.match(r' [가-힣]',t[m.end():m.end()+2]) for m in re.finditer(re.escape(nm),t))
        _x['ch']=sorted({c['c'] for c in BRC['chars'] if c.get('cn') and (_hit(c['cn']) or (' ' in c['cn'] and _hit(c['cn'].split()[0]) and len(c['cn'].split()[0])>=3))})
        _cn={c['c']:c['cn'] for c in BRC['chars']};_x['ch']=[k for k in _x['ch'] if not any(k2!=k and _cn[k] in _cn[k2] for k2 in _x['ch'])]   # 메가미앙 ⊃ 미앙
        if _x['id'] in _XCND:_x['ch']=sorted(set(_x['ch'])|set(_XCND[_x['id']].get('chars',[])))   # 12/12: 빠진 캐릭터 = extra_cond.json 하나 (룰 7)
        if _x['id'] in _DXM['wpn']:_x['w']=_DXM['wpn'][_x['id']]
        _rq=_DXM.get('req',{}).get(_x['id'])
        if _rq:
            if _rq[0]:_x['ch']=sorted(set(_x['ch'])|{_rq[0]})
            if _rq[1]:_x['ri']=_rq[1]
        if _x['id'] in _DXM.get('adv',[]):_x['adv']=1   # 12/10 제이: 어드벤처는 추천에서 뺌 (나중에 정함)
        if _g=='cv':   # 12/10 제이: 필드에서 줍는 보상 → 📍 구역 · 단계 · 게이트
            _u0=next(u for u in DLCU['cv']['rows'] if u['k']==_x['id'])
            _wk=_DXM.get('rwd',{}).get(_x['id'])
            _z7=next((z['z'] for z in _CVZ7 if _wk and _wk in z['items']),None)   # 12/10 제이: 7구역 하나로 통일
            if _z7:
                _p=next((p for p in _CVM2['pins'] if p.get('t')==_wk),{})
                _x['hint']=f'📍 <a href="/vs/map.html#cz{_z7}">{_z7-1}구역</a> · '+esc(_z7txt(_z7,_p.get('ph',0)))
                _x['nd']=[_RK[k] for k in _z7need(_z7,_p.get('ph',0))]   # 12/10 제이: 그 자리에 갈 수 있어야 추천 (97 사역마 대장간 = 블랙 디스크)
        _cat=_u.get('cat');_x['k']='cum' if re.search(r'총|[0-9][0-9,]{2,}|[0-9]+개를|[0-9]+회',_u['text']) else ('spc' if _cat=='special' else '')   # 12/12 제이: 🔁 여러 판 · ⭐ 특수 표시만 (추천에 전부 같이)
        if _x['id']=='cv-TP_Maria_unlock':_x['hint']='💡 무한 모드 끄고 각각 30분 (사신까지)'   # 12/12 제이
        if _x['id']=='cv-TP_Selector_FamiliarForge':_x['alt']={'ch':'TP_HECTOR','t':'👤 헥터로 레벨 10 · 고유 능력 사역마'}   # 12/12 제이: 블랙 디스크 전에도 헥터 고유 능력으로 해금
        if _x['id'] in _DXM['line']:_x['ln']=_DXM['line'][_x['id']];_x['ev']={w:_EVR.get(w) for w in _x['ln'] if _EVR.get(w)}
# 12/20 제이: 줄에 나오는 캐릭터가 아직 없으면 X (그 캐릭터 주는 해금 먼저) · 인버스 줄은 두 번째 관(시그나스) 찾은 뒤
_EDCH={'츠나노리':'ed-2','보니':'ed-6','포미나':'ed-10','디바':'ed-14','아메야':'ed-18','시그나스':'ed-25','시우그나스':'ed-25'}
def _ednd(u):
    t=u['text'];nd=[]
    for nm,k in _EDCH.items():
        if nm in t and k not in nd and k!='ed-%d'%u['n']:nd.append(k)
    if '보니 또는 포미나' in t:nd=[k for k in nd if k!='ed-10']
    if INVM(u) or '인버스' in t:nd+=['ed-25','b-ObtainGraciasMirror']   # 1/2 원본: 인버스 = 그라시아의 거울이 있어야
    return sorted(set(nd))
# 12/20 제이: 스킬 줄은 손에 넣을 방법이 있을 때만 (캐슬 기준) · any = 하나라도 있으면 · 레벨 6 줄 = 그 스킬로 시작하는 캐릭터(스킨) · 진화 줄 = 시작 캐릭터 또는 레벨 6(스킬 해금)
_EDSTART={3:['ed-2'],5:['ed-4'],7:['ed-6'],9:['ed-8'],11:['ed-10'],13:['ed-12'],15:['ed-14'],17:['ed-14','ed-30'],19:['ed-18'],26:['ed-25'],28:['ed-27']}
_EDANY=dict(_EDSTART);_EDANY.update({n+1:v+['ed-%d'%n] for n,v in _EDSTART.items() if n not in(26,)});_EDANY[27]=['ed-25','ed-26'];_EDANY[20]=['ed-18','ed-19']
_EDANY[11]=['ed-10','ed-6'];_EDANY[12]=['ed-10','ed-11','ed-6']   # 12/21 유화: 보니 한 판에 포미나가 팀으로 나와서 세이버 기관총(11·12)도 같이 됨
_EDND2={25:['ed-2']}   # 12/20 제이: 관(캐릭터)은 하나씩 · 두 번째 관은 첫 번째 관 다음
def _edx(u):
    d={'id':'ed-%d'%u['n'],'n':u['n'],'t':esc(u['text']),'rw':esc(u.get('reward') or '')}
    if u.get('mode')=='누적':d['k']='cum'
    nd=sorted(set(_ednd(u)+_EDND2.get(u['n'],[])))
    if nd:d['nd']=nd
    if u['n'] in _EDANY:d['any']=_EDANY[u['n']]
    return d
BRC['dx']['ed']=[_edx(u) for u in _EDU]
for _x in BRC['dx'].get('fs',[]):
    if _x['id']=='fs-FOSC21_DefeatBossAbyss':_x['ch']=[]   # 1/2 원본: 제네비를 '잡는' 것 (제네비 캐릭터가 있어야 하는 게 아님)
for _x in BRC['dx'].get('bm',[]):
    if _x['id']=='bm-BMN20_BreakStatue':_x['k']='spc'   # 108 = 무기 이름
# 12/20 제이: 디오라마도 캐슬처럼 👤 추천 캐릭터 (캐릭터 · 스킨마다 시작 무기)
_EDCU={'EME_RAPIERDUAL':'ed-2','EME_PUNCHKICK':'ed-6','EME_CANNONGUN':'ed-10','EME_MECHKATANA':'ed-14','EME_MAGICALL':'ed-18','EME_SWORDBITE':'ed-25','EME_PUPALL':'ed-30','EME_EXSPEAR':'ed-31','EME_EXGREATSWORD':'ed-32','EME_EXKNIFE':'ed-33','EME_EXAXE':'ed-34','EME_MRS':'ed-35'}
_EDSK={'Dual Swords':'ed-4','KickKick':'ed-8','Vector Ray':'ed-12','Blood':'ed-27'}
_EDW={v.get('n'):k for k,v in items.items() if k.startswith('ED_EME')}
for _c in json.loads((D/'ed/chars.json').read_text(encoding='utf-8')):
    if _c['id'] not in _EDCU:continue
    _ws=[]
    for _s in ([{'ko':'기본','start':_c['start']}]+_c['skins']):
        if '솔로' in _s['ko'] or _s['start'] in [w for w,_ in _ws]:continue
        _ws.append((_s['start'],_s['ko']))
    for _w,_sk in _ws:
        _base=_w==_c['start'];_k=_c['id'] if _base else _c['id']+'~'+_sk
        _nd=[_EDCU[_c['id']]]+([_EDSK[_sk]] if _sk in _EDSK else [])
        _it=items.get('CH_'+_c['id'],{})
        _wl=[_EDW.get(_w,_w)]+(['ED_EME_CANNON1'] if _c['id']=='EME_PUNCHKICK' else [])   # 12/21 유화: 보니 = 포미나 팀 → 세이버 기관총 줄도 보니에게
        BRC['chars'].append({'c':_k,'ms':1,'cn':_c['ko']+('' if _base else f" ({_sk.strip('()').lstrip(': ')})"),'ci':_it.get('i'),'w':_wl,**({'tw':['ED_EME_CANNON1'],'tm':'포미나'} if _c['id']=='EME_PUNCHKICK' else {}),'wn':_w,'wi':items.get(_EDW.get(_w,''),{}).get('i'),'need':_nd})
_EDWROW={3:'플뢰레',4:'플뢰레',5:'스플래셔',6:'스플래셔',7:'펀치',8:'펀치',9:'킥',10:'킥',11:'세이버 기관총',12:'세이버 기관총',13:'이글 건',14:'이글 건',15:'슈퍼 미사일',16:'슈퍼 미사일',17:'트윈 드래곤',18:'트윈 드래곤',19:'정령 반지',20:'정령 반지',26:'타운 소드',27:'타운 소드',28:'블러드 스타',29:'블러드 스타'}
_EDWHO={'츠나노리':'EME_RAPIERDUAL','시우그나스':'EME_SWORDBITE','시그나스':'EME_SWORDBITE','아메야':'EME_MAGICALL','디바':'EME_MECHKATANA'}
for _x in BRC['dx']['ed']:
    if _x['n'] in _EDWROW:_x['w']=_EDW[_EDWROW[_x['n']]]
    else:
        if '보니 또는 포미나' in _x['t']:_x['chx']=['EME_PUNCHKICK','EME_CANNONGUN'];continue   # 12/21 제이: 둘 중 하나
        _h=[v for k,v in _EDWHO.items() if k in _x['t']]
        if _h:_x['ch']=[_h[0]]

# 💰 12/21 제이: 사야 하는 캐릭터 (가격 > 0 · 처음부터 산 상태 X) · 본편 = base_chars price · DLC = char_price.json (게임 소스 characterData)
_BUY={c['id']:c['price'] for c in json.loads((D/'base_chars.json').read_text(encoding='utf-8')) if c.get('price')}
for _g,_d in json.loads((D/'char_price.json').read_text(encoding='utf-8')).items():
    for _k,_v in _d.items():
        if _v['p'] and not _v['b']:_BUY[_k]=_v['p']
# 12/21 제이 세이브: 관(+ 비밀)로 얻는 캐릭터는 처음부터 산 상태 (BoughtCharacters 에 없고 OpenedCoffins 에 있음) → 살 필요 X · 무작위(ARENGIJUS) X
_RBT=json.loads((D/'ed/rbar.json').read_text(encoding='utf-8'))
for _c in BRC['chars']:
    _id=_c['c'].split('~')[0]
    if _id in _BUY and any('Coffin' in r or r.startswith('s-') or '관을' in (_RBT.get(r,{}).get('t') or '') or '관을' in (_RBT.get(r,{}).get('t') or '') for r in _c.get('need',[])):_BUY.pop(_id,None)
for _id in ('ARENGIJUS','ROSE','AVATAR','GYORUNTIN','SCOREJ','EX_SEFIROTTO'):_BUY.pop(_id,None)
# 12/21 제이: 해금 줄(보상 = 사야 하는 캐릭터) → 체크할 때 '샀나요?' 창 · r = 줄 → 캐릭터 · n = 이름
_BR={};_BN={}
for _c in BRC['chars']:
    _id=_c['c'].split('~')[0]
    if _id in _BUY and '~' not in _c['c']:
        _BN[_id]=_c.get('cn') or _id
        for r in _c.get('need',[])[:1]:_BR[r]=_id
_BUYJ={'p':_BUY,'r':_BR,'n':_BN}
BRC['buy']=_BUY;(D/'buy.json').write_text(json.dumps(_BUYJ,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
for _g,_xs in BRC['dx'].items():   # 12/23 제이: 누적 줄도 보상 캐릭터를 조건으로 걸면 안 뜸 (포스카리 새미 6000)
    for _x in _xs:
        if _x.get('ch') and set(_x['ch'])<=_own.get(_x['id'],set()):_x['ch']=[]
for _r,_w in [('ac-LEM_EvolveInfernolatro','LEM_INFERNO1'),('ac-LEM_EvolveFibonacci','LEM_FIBONACCI1'),('ac-LEM_EvolveGrosMichel','LEM_BANANA1'),('ac-LEM_EvolveRichRocket','LEM_PLANETS1'),('bm-BMN17_EvolveScreamsOfTheVoi','BMN006_SCREAM1')]:
    if _r in BRC['rows']:BRC['rows'][_r]['w']=[_w]   # 12/25 제이: 진화도 그 캐릭터로
for _x in BRC['dx'].get('bm',[]):   # 12/26 제이: 블러드문 점검
    if _x['id']=='bm-BMN19_DefeatAllBosses':_x['ch']=[];_x['t']=re.sub(r'<span class="pop cchip"[^>]*>.*?<b>([^<]+)</b>.*?</span>',r'<b>\1</b>',_x['t'])   # 보스 이름 = 캐릭터 아님 · 1판부터
    if _x['id']=='bm-BMN20_BreakStatue':_x['nd']=['bm-BMN18_Defeat6000Witches'];_x['ch']=['JAMANJATO']   # 108번의 교독 (16번) 다음 · 12/26 제이: 자만 자토로
for _r in ['bm-BMN11_GetFireBallToLevel6','bm-BMN12_GetFireWallToLevel6']:
    if _r in BRC['rows']:BRC['rows'][_r]['w']=[];BRC['rows'][_r]['ch']=['SARGON']   # 12/26 제이: 처음부터 안 나옴 = 사르곤 전용
(D/'breco.json').write_text(json.dumps(BRC,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
# ── ☑️ 먼저 할 것 (1/2 제이 · 클래식 본편 먼저 → 확인 후 DLC) · 안 깬 선행 중 제일 먼저 할 것 하나만 · 계산 = assets/site.js CLPRE ──
_NOND={'BuyGreenEyesVizard':[['b-FindManyClovers']],'EvolveOfGaea':[['b-Defeat0EnemiesInCoop']],'FindAnArmaDio':[['b-FindManyRosaries']]}   # 1/2 검수: 세이브 순서로 확인 = 없어도 먼저 풀림
def _clpre():
    CH={c['c']:c for c in BRC['chars'] if '~' not in c['c']};ST={x['s']:x for x in BRC['stages']};LK=BRC['lock'];RW=BRC['rows']
    SNM=sorted(((x['sn'],x['s']) for x in BRC['stages']),key=lambda z:-len(z[0]))
    def lab(t):
        t=t.strip().rstrip('.')
        for a_,b_ in [(r'에 도달(?:합니다|하세요)?$|에 도달$',' 달성'),(r'(?<=\d) 도달$',' 달성'),(r' ?(?:동안 )?(?:생존합니다|생존하세요|생존하기|살아남으세요)(?:\. \(.*\))?$',' 생존'),(r'(?<=분)을 생존$',' 생존'),(r'마리룰','마리를'),(r' 처치합니다$',' 처치'),(r'[을를] (?:달성합니다|달성하세요)$',' 달성'),(r'을 레벨 7에 맞추세요$',' 레벨 7까지'),(r'의 레벨을 7까지$| 레벨을 7까지$',' 레벨 7까지'),(r'[을를] \d+개 찾으세요$',lambda m_:' '+re.search(r'\d+',m_.group(0)).group(0)+'개 찾기'),(r' 획득하기$',' 얻기'),(r'[을를] 완료하세요$| 한 번 완료하세요$',' 완료'),(r'[을를] (?:발동하세요|발동시키세요)$',' 발동'),(r'[을를]? ?발견$',' 찾기'),(r'[을를] (?:찾습니다|찾으세요)$',' 찾기'),(r'[을를] 찾아 구매하세요$|[을를] 발견해 구매합니다$',' 사기'),(r'[을를] 획득합니다$| 획득$',' 얻기'),(r'[을를] 찾아서 열기$',' 열기'),(r'[을를] 진화시키세요$',' 진화'),(r'[을를] 쓰러뜨리기$',' 처치'),(r'[을를] (?:처치하세요|처치합니다)$',' 처치'),(r'[을를] 완성합니다$',' 완성'),(r'[을를] (?:지웁니다|지우세요)$',' 지우기'),(r'까지 올리세요$|까지 올리기$','까지'),(r'[을를] 잠금 해제합니다$| 잠금 해제$',' 열기'),(r'[을를] 주우세요$',' 줍기')]:t=re.sub(a_,b_,t)
        return re.sub(r'\s+',' ',t)
    # 🌳 조합식 나무 (1/2 제이 · 롤 아이템 조합식처럼): r = 이 해금 중 하나 · s = 그 스킬로 시작하는 캐릭터 · k = 진화 재료 · h = N개 · f = 처음부터
    from PIL import Image as _TI
    TD=R/'assets/vs/st';TD.mkdir(parents=True,exist_ok=True)
    MP={m['k']:m['img'] for m in json.load(open(D/'base_map.json')) if m.get('img')} if isinstance(json.load(open(D/'base_map.json')),list) else {}
    if not MP:
        def _w(o):
            if isinstance(o,dict):
                if o.get('k') and o.get('img'):MP[o['k']]=o['img']
                for x in o.values():_w(x)
            elif isinstance(o,list):
                for x in o:_w(x)
        _w(json.load(open(D/'base_map.json')))
    for k_,f_ in {'GREENACRES':'/assets/vs/map/a/adv_poe_1_acres.png','MOLISE':'/assets/vs/map/a/adv_poe_6_molise.png'}.items():
        if (R/f_[1:]).exists():MP.setdefault(k_,f_)
    SI={}
    for k_,x_ in ST.items():
        if k_ not in MP:continue
        o_=TD/f'{k_.lower()}.png';src_=R/MP[k_].split('?')[0].lstrip('/')
        if not src_.exists():continue
        if not o_.exists():
            im=_TI.open(src_).convert('RGB');w_,h_=im.size;c_=min(w_,h_,160 if max(w_,h_)>600 else 120);im=im.crop(((w_-c_)//2,(h_-c_)//2,(w_+c_)//2,(h_+c_)//2)).resize((72,72),_TI.LANCZOS)
            m_=sum(sum(p_) for p_ in im.getdata())/72/72/3
            if m_<90:
                f2=min(2.6,95/max(m_,8));im=_TI.eval(im,lambda v:min(255,int(v*f2)))
            im.save(o_,optimize=True)
        SI[x_['sn']]=f'/assets/vs/st/{k_.lower()}.png'
    def ic(nm_):
        k_=name2id.get(nm_);return items.get(k_,{}).get('i') or SI.get(nm_) or ''
    def rwd(u):   # 보상 → (이름, 그림)
        for x in (u['reward'] if isinstance(u['reward'],list) else [u['reward']]):
            cat,_,n_=x.partition(' ')
            if cat in('골드','스킨') or '{' in x:continue
            if cat=='캐릭터':
                k_=next((z for z in items if z.startswith('CH_') and items[z].get('n') and (items[z]['n']==n_ or n_ in items[z]['n'])),None)
                if k_:return items[k_]['n'],items[k_].get('i') or ''
            if cat=='하이퍼':return n_+' 하이퍼',ic(n_)
            return (x if cat=='파워업' else n_.rstrip(',. ')),ic(n_.rstrip(',. ')) or ic(n_)
        return '',''
    def cs_(w,me):
        o=[]
        for c in CH.values():
            if w in c['w'][:1]:
                nd=[z for z in c['need'] if z!=me]
                if nd or not c['need']:o.append([c['cn'],nd])   # 이 해금으로 오는 캐릭터(무한 회랑 → 갈로)는 재료를 주는 사람이 아님
        return o
    def mat(w,me):   # 스킬 · 패시브 하나
        x=items.get(w,{});b={'n':x.get('n',w),'i':x.get('i') or ''}
        if w in('GOLD','SILVER','LEFT','RIGHT'):return {**b,'s':[['',['b-FindYellowSign']]],'tt':'맵에서 줍기'}   # 반지 세트 = 노란색 신호가 있어야 맵에 나옴
        l=[z for z in LK.get(w,[]) if z!=me];cc=cs_(w,me) if x.get('t','').startswith('스킬') else []
        if w not in LK or any(not c[1] for c in cc):
            fr=next((c[0] for c in cc if not c[1]),'') if w in LK else ''
            return {**b,'f':1,'t':(fr.split(' ')[0]+'로 시작') if fr else '처음부터'}
        if not l and not cc:return None
        return {**b,**({'r':l} if l else {}),**({'s':cc} if cc else {})}
    def rec(k,me,d=0):
        x=items.get(k,{});ks=[]
        for nm in _RCP.get(k,[]):
            y=name2id.get(nm)
            if not y:continue
            z=rec(y,me,d+1) if y in _RCP and d<3 else mat(y,me)
            if z:ks.append(z)
        ks.sort(key=lambda z:0 if (items.get(name2id.get(z['n']),{}).get('t','')).startswith(('스킬','진화')) else 1)
        return {'n':x.get('n',k),'i':x.get('i') or '','t':'진화','k':ks}
    it={}
    for i,u in enumerate(BU,1):
        k='b-'+u['id'];r=RW.get(k) or {};c=[];seen=[]
        def add(o,first=False):
            o=[z for z in dict.fromkeys(o) if z!=k and z in ALLB]
            if o and o not in seen:seen.append(o);c.append({'r':o})
        ALLB={'b-'+x['id'] for x in BU}
        ss=list(r.get('st') or [])
        if not r:
            hit=next((s_ for n_,s_ in SNM if n_ in u['text_fix']),None)
            if hit:ss=[hit]
        if ss and all(s_ in ST and ST[s_]['need'] for s_ in ss):add([z for s_ in ss for z in ST[s_]['need']])
        cs=[z for z in (r.get('ch') or []) if z in CH]
        if cs and all(CH[z]['need'] for z in cs):add([y for z in cs for y in CH[z]['need']])
        root=None
        ev=[x for x in (r.get('it') or []) if x in _RCP and LK.get(x) is None or x in _RCP and k in LK.get(x,[])]
        if ev:
            root=ev[-1];c+=rec(root,k)['k']
        else:
            for w in r.get('w') or []:
                m_=mat(w,k)
                if m_:c.append(m_)
        def hasn(z,n_):return z.get('n')==n_ or any(hasn(y,n_) for y in z.get('k',[]))
        for x in r.get('it') or []:
            l=LK.get(x,[])
            if l and k not in l and x not in _RCP and not any(hasn(z,items.get(x,{}).get('n')) for z in c):
                m_=mat(x,k)
                if m_:c.append(m_)
        def cov(z,o):return any(o_ in z.get('r',[]) for o_ in o) or any(o_ in q[1] for q in z.get('s',[]) for o_ in o) or any(cov(y,o) for y in z.get('k',[]))
        for x in u.get('need',[]):
            if x in _NOND.get(u['id'],[]):continue
            if not any(cov(z,x) for z in c):add(x)
        if u['id'] in _NOND:c=[z for z in c if z.get('r') not in _NOND[u['id']]]
        if r.get('inv') and not any(cov(z,[BRC['invk']]) for z in c):add([BRC['invk']])
        if u['id']=='FindRandomazzoT06':c=[z for z in c if 'b-FindRandomazzo' not in z.get('r',[])]
        hy={'Unlock3Hypers':1,'Unlock2Hypers':2,'Unlock3Hypers_Correct':3,'Unlock4Hypers':4,'Unlock5Hypers':5}.get(u['id'])
        if hy:c=[{'n':f'하이퍼 {hy}개','i':'','h':hy,'r':['b-DefeatBossMadForest','b-DefeatBossLibrary','b-DefeatBossPlant','b-DefeatBossTower','b-DefeatBossChapel']}]
        if u['id']=='ObtainAllRelics':c=[{'n':'일반 유물 10개','i':items.get('RELIC_GRIMOIRE',{}).get('i',''),'h':10,'r':['b-'+x['id'] for x in BU if x['gi'] in range(43,53)]}]   # 1/2: 에우다이모니아 = 일반 유물 전부
        n_,i_=rwd(u)
        if root:n_,i_=items[root]['n'],items[root].get('i') or i_
        l_={'EvolveJavelin':'산타 재블린 진화'}.get(u['id']) or lab(lab(u['text_fix']))
        def strip(z):   # 본편 밖 해금 참조 빼기
            if 'r' in z:z['r']=[y for y in z['r'] if y in ALLB]
            if 's' in z:z['s']=[[q[0],[y for y in q[1] if y in ALLB]] for q in z['s']];z['s']=[q for q in z['s'] if q[1]]
            for y in z.get('k',[]):strip(y)
            return z
        c=[strip(z) for z in c];c=[z for z in c if z.get('f') or z.get('k') or z.get('r') or z.get('s')]
        it[k]={'l':l_,'n':n_ or l_,'i':i_,'c':c}
    return it
def _clpre_dlc(it):   # 1/2 제이 ㄱㄱ: DLC 전부 · 본편과 같은 나무 · 재료 = row_icons(조합) · breco(캐릭터 · 잠금 · 바닥 · 보스 드랍) · zones7(성 게이트)
    CH={c['c']:c for c in BRC['chars'] if '~' not in c['c']};ST={x['s']:x for x in BRC['stages']};LK=BRC['lock'];RW=BRC['rows']
    DX={x['id']:x for v in BRC['dx'].values() for x in v};new=[]
    FL={}
    for m in json.loads((D/'dlc/maps.json').read_text(encoding='utf-8')):
        if m['k']=='FOSCARI2':continue   # 봉인 푼 뒤에만 가는 맵
        for o in m['o']:FL.setdefault(m['g'],set()).add(o['t'])
    FL['ed']={q['id'] for q in MP['pins'] if q.get('kind')=='item'}
    EV2={'DW_TP_CONFODERE2':['DW_TP_CONFODERE1'],'HEAVENSWORD':['CROSS','LUCK']}
    def K(w):return 'DW_'+w if 'DW_'+w in items else w
    def raw(w):return w[3:] if w.startswith('DW_') else w
    def nm(k):return items.get(k,{}).get('n',k).rstrip('.')
    def last(g):return sorted(g,key=lambda x:_GST.index(next(a for a,b in _RK.items() if b==x)) if x in _RK.values() else 0)[-1:]
    def mat(k,me,g):
        w=raw(k);x=items.get(k) or items.get(K(w)) or {};b={'n':x.get('n',w).rstrip('.'),'i':x.get('i') or ''}
        if k in EV2:return {**b,'t':'진화','k':[z for z in (mat(y,me,g) for y in EV2[k]) if z]}   # 두 번 진화 (콘포데레)
        dr=BRC['drop'].get(g,{});f=dr.get('f',{})
        # 이 넷은 해금해야 바닥에 놓임 (플레이 확인)
        if w not in('PRAYERS','BMN_DODECAHEDRON','BOCCE','PEARLMAGATAMA') and (k in FL.get(g,()) or w in f and not f[w]):return {**b,'f':1,'t':'맵에서 줍기'}
        if w in dr.get('bn',{}) and not dr['bn'][w]:return {**b,'f':1,'t':dr['bb'][w].split(' ',1)[1].split(' (')[0]+' 드랍'}
        r=[z for z in LK.get(w,[]) if z!=me];q=[]
        if str(x.get('t','')).startswith('스킬') or k.startswith('DW_'):
            for c in CH.values():
                nd=[z for z in c['need'] if z!=me]
                if w in c['w'][:1] and nd:q.append([c['cn'],nd])
        if w in f:
            l=[z for z in last(f[w]) if z!=me]
            if l and not any(l==y[1] for y in q):q.append(['',l,'맵에서 줍기'])
        if w in dr.get('bn',{}):q.append(['',last(dr['bn'][w]),dr['bb'][w].split(' ',1)[1].split(' (')[0]+' 드랍'])
        if w not in LK and not q:return {**b,'f':1,'t':'처음부터'}
        if not r and not q:return None
        return {**b,**({'r':r} if r else {}),**({'s':q} if q else {})}
    def rwd(rw,g):
        for x in rw:
            cat,_,n_=x.partition(' ')
            if cat in('골드','스킨'):continue
            k_=_DLCN.get((g,n_)) or name2id.get(n_)
            return (n_+' 하이퍼' if cat=='하이퍼' else n_),(items.get(k_,{}).get('i') or '')
        return '',''
    L=[(u['k'],g,u['text'],u['rw'],u.get('need',[])) for g,d in DLCU.items() for u in d['rows']]+[('ed-%d'%u['n'],'ed',u['text'],[x.strip().replace('무기 ','스킬 ',1) for x in u['reward'].split(' · ')],u.get('need',[])) for u in U['unlocks']]
    NO={u['k']:u['n'] for u in DLCU['cv']['rows']}
    for k,g,tx,rw,need in L:
        r=RW.get(k) or DX.get(k) or {};c=[];n_,i_=rwd(rw,g)
        def add(o):
            o=[z for z in dict.fromkeys(o) if z!=k]
            if o and not any(z.get('r')==o and 'n' not in z for z in c):c.append({'r':o})
        for z in ([] if k=='fs-FOSC21_DefeatBossAbyss' else r.get('ch') or []):   # 펄 마가타마 = 문스펠산 바닥에도 있음 · 심연의 제네비 = 잡는 보스 (고르는 캐릭터 아님)
            if z in CH and CH[z]['need']:add(CH[z]['need'])
        if r.get('chx'):add([y for z in r['chx'] for y in CH[z]['need']])
        for z in r.get('nd') or []:
            if r.get('alt'):continue
            add([z])
        st=r.get('st') or []
        if st and all(z in ST and ST[z]['need'] for z in st):add([y for z in st for y in ST[z]['need']])
        if k=='ed-1':add([y for y in ST['SINKING']['need']])
        rc=[q for q in _RIC.get(k,[]) if '→' in q]
        if r.get('any'):
            w=next((x for x in rc[0] if x.startswith('ED_')),None) if rc else r.get('w');w=r.get('w') or w
            c.append({'n':nm(w),'i':items[w].get('i') or '','r':[z for z in r['any'] if z!=k]})
        one=len(rc)==1
        for q in rc:
            ps=q[:q.index('→')];to=q[-1];ps=[x for x in ps if x!='+' and x in items]
            ks=[mat(x,k,g) for x in ps if not (g=='ed' and x.startswith('ED_') and r.get('any'))]
            ks=[z for z in ks if z]
            if g=='ed' and not r.get('any'):
                for z,x in zip(ks,ps):
                    if x.startswith('ED_'):z.update({'f':1,'t':'맵에서 찾기'});z.pop('r',None);z.pop('s',None)
            ks.sort(key=lambda z:0 if (items.get(_DLCN.get((g,z['n'])) or name2id.get(z['n']),{}).get('t','')).startswith(('스킬','진화')) else 1)
            if one:c+=ks;n_,i_=nm(to),items.get(to,{}).get('i') or i_
            else:c.append({'n':nm(to),'i':items.get(to,{}).get('i') or '','t':'진화','k':ks})
        if not rc and not r.get('any') and not r.get('ln'):
            for w in ([r['w']] if isinstance(r.get('w'),str) else r.get('w') or []):
                z=mat(K(w),k,g)
                if z:c.append(z)
        for w in list(r.get('it') or [])+(['PEARLMAGATAMA'] if k=='ms-MOON25_EvolveFestiveWinds' else []):   # 들고 있어야 하는 것 (벨벳 십이면체는 해금 전에도 얻어져서 뺌 · 세이브)
            if w=='PEARLMAGATAMA' and k not in LK.get(w,[]):
                z=mat(K(w),k,g)
                if z:c.append(z)
        if k=='cv-TP_Selector_FamiliarForge':c=[{'n':'사역마 대장간','i':i_,'s':[['헥터',CH['TP_HECTOR']['need'],'헥터로 레벨 10'],['',[_RK['BD']],'2구역에서 줍기']]}]
        if r.get('ln') and NO.get(k)==103:c+=[{'r':LK[w]} for w in r['ln'] if w in LK]
        if g=='cv':
            b=_BUL.get(NO[k]);gt=[]
            if b and b in _CB7:gt=_z7need(_Z7[b],_CB7[b]['ph'])
            z=next((z for z in _CVZ7 for x in z['cof'] if x.endswith({1:'LEON',11:'JULIUS',33:'DRACULA',49:'REINHARDT'}.get(NO[k],'?'))),None)
            if z:gt=_z7need(z['z'],1 if NO[k]==49 else 0)
            m=re.match(r'(종마|전갈|카프라) (?:게이트|문)를? ?을? ?연 후',tx)
            if NO[k] in(2,7,15):gt=[{2:'T1',7:'T2',15:'T3'}[NO[k]]]
            if NO[k]==30:add(['cv-TP_Dracula_FindCoffin3']);gt=['T6']
            for x in ([z_ for z_ in gt if z_ in('BD','PS')]+[z_ for z_ in gt if z_ not in('BD','PS')][-1:]):add([_RK[x]])
        for x in need:
            if not any(any(y in z.get('r',[]) for y in x) for z in c):add(x)
        l_=re.sub(r'\s+',' ',lab2(tx))
        it[k]={'l':l_,'n':n_ or l_,'i':i_,'c':c};new.append(k)
    # 🤫 비밀 84개 (1/2 제이 ㄱㄱ)
    C2S={v['characterToUnlock']:'s-'+k for k,v in _CVSR.items() if isinstance(v.get('characterToUnlock'),str)}
    SHOPW={w for v in _CVSR.values() for w in (v.get('weaponListToUnlock') or [])}
    BX={x['id']:x for x in BRC['secs']};DS={i:x for v in BRC['dsecs'].values() for x in v for i in x.get('ids',[x['id']])}
    XT={'Master16':{},'KillThaReapa':{'need':[['b-FindYellowSign']],'w':['LANCET']},'SpamSpamSpam':{'need':[['s-UppercutReaper']]},
        'UnderTheCoffin':{'need':[[f'b-FindCoffinStage{n}' for n in range(1,6)]]},'WestwoodsPreorder':{'need':[['b-Survive20MinutesInWestwoods'],['b-FindMasquerade']]},
        'FeedTheCrows':{'st':['COOP'],'w':['SILF2']},'TrioChallenge':{'st':['EX_SCUTUM']},'KillBatDragonScutum':{'need':[['s-TrioChallenge'],['b-BuyGreenEyesVizard']]},
        'PureHeart':{'w':['SILF','SILF2']},'MaFaiPianooo':{'w':['SILF','SILF2']}}
    for g,rs in (('base',_rd),('cv',_DRL('cv')),('ed',_DRL('ed'))):
        for r in rs:
            k='s-'+r['id'];x=dict(BX.get(k) or DS.get(k) or {});y=XT.get(r['id'],{}) if g=='base' else {};c=[]
            need=list(x.get('need',[]))+y.get('need',[])
            if r['id'] in _CVDUP and not x:x=dict(DS.get('s-'+_CVDUP[r['id']],{}));need=list(x.get('need',[]))
            for z in x.get('st',[])+y.get('st',[]):
                if z in ST and ST[z]['need']:need.append(ST[z]['need'])
            o=[]
            for z in x.get('ch',[]):
                o+=CH[z]['need'] if z in CH else [C2S[z]] if z in C2S else []
            if o:need.append(o)
            if g=='cv' and isinstance(_CVLOC.get(r['id']),int):
                b=_CVLOC[r['id']];gt=[a for a in _z7need(_CVZB.get(b,1),_CB7[b]['ph']) if a not in('BD','PS')][-1:]
                need+=[[_RK[a]] for a in gt]
            for w in x.get('w',[])+y.get('w',[]):
                z={'n':nm(K(w)),'i':items.get(K(w),{}).get('i') or '','f':1,'t':'사서에게 사기'} if w in SHOPW and w not in LK else mat(K(w),k,'ed' if g=='ed' else g)
                if z:c.append(z)
            for z in need:
                z=[a for a in dict.fromkeys(z) if a!=k]
                if z and not any(a.get('r')==z and 'n' not in a for a in c):c.append({'r':z})
            n_,i_='',''
            for w in r.get('rw') or []:
                cat,_,q=w.partition(' ')
                if cat=='캐릭터':
                    cu=_CVSR.get(r['id'],{}).get('characterToUnlock');kk='DC_'+cu if isinstance(cu,str) and 'DC_'+cu in items else next((a for a in items if a.startswith('CH_') and items[a].get('n') and (items[a]['n']==q or q in items[a]['n'])),None)
                    n_,i_=(items[kk]['n'] if kk else q),(items.get(kk,{}).get('i') or '')
                else:n_,i_=q,items.get(_DLCN.get((g,q)) or name2id.get(q),{}).get('i') or ''
                break
            l_=r['d'].rstrip('.');it[k]={'l':'🤫 비밀 · '+(l_ if len(l_)<34 else l_[:32]+'…'),'n':n_ or l_,'i':i_,'c':c};new.append(k)
    # 다른 재료를 따라가면 어차피 거치는 것은 뺌 (디스크 구매 등)
    memo={}
    def imp(k,sn=()):
        if k in memo:return memo[k]
        if k in sn or k not in it:return frozenset()
        o=set()
        for z in it[k]['c']:o|=iz(z,sn+(k,))
        if not sn:memo[k]=frozenset(o)
        return frozenset(o)
    def iz(z,sn):
        if z.get('f'):return set()
        if z.get('k'):return set().union(*[iz(y,sn) for y in z['k']])
        if z.get('h'):return set()
        os_=[x for x in z.get('r',[])]+[x for q in z.get('s',[]) for x in q[1]];os_=[x for x in os_ if x not in sn]
        if not os_:return set()
        ss=[{x}|set(imp(x,sn)) for x in os_];return set.intersection(*ss)
    for k in new:
        c=it[k]['c'];keep=[]
        for i,z in enumerate(c):
            if 'n' not in z and len(z.get('r',[]))==1 and any(j!=i and z['r'][0] in iz(y,(k,)) for j,y in enumerate(c)):continue
            keep.append(z)
        it[k]['c']=keep
    return it
def lab2(t):   # DLC 문구 → 짧은 말 (나무 작은 글자)
    t=t.strip().rstrip('.').replace(' · 🗺 지도',' 지도')
    for a,b in [(r'(?:을|를) 횟수에 상관없이 진화시키세요$',' 진화'),(r'(?:을|를) 완전히 진화(?:시키세요|하세요)$',' 완전히 진화'),(r'(?:을|를)? ?진화(?:합니다|시킵니다|시키세요|시키기)$',' 진화'),(r'(?:을|를)? ?통합(?:합니다)?$',' 통합'),
      (r'(?:을|를)? ?레벨 ?(\d+)(?:으로|로|까지|에) ?(?:올리세요|올립니다|맞추기|상승시키세요)$',r' 레벨 \1'),(r' 레벨을 (\d+)에 맞추세요$',r' 레벨 \1'),(r'레벨 (\d+)에 도달(?:히세요|하세요)?$',r'레벨 \1 달성'),
      (r'분(?: 동안)? 생존(?:합니다|하세요)?$','분 생존'),(r'(?:을|를)? ?찾아서? ?(?:엽니다|여세요|열기|열어보세요)$',' 열기'),(r'(?:을|를) 찾고 엽니다$',' 열기'),(r'(?:을|를) (?:찾아|발견해) ?구매하세요$',' 사기'),
      (r'(?:을|를)? ?(?:처치합니다|처치하세요|처치하기|물리치세요)$',' 처치'),(r'(?:을|를) 파괴합니다$',' 파괴'),(r'(?:을|를)? ?(?:발견합니다|찾으세요|찾습니다|찾기)$',' 찾기'),(r'(?:을|를)? ?획득(?:하세요|하기)$',' 얻기'),(r'(?:을|를) 처치한 후 ',' 처치 → '),(r'(?:을|를) 처치하고 ',' 처치 → '),(r'^에메랄드 디오라마에서 |^Ode to Castlevania에서 ',''),(r'만큼 입히세요$','만큼 주기')]:t=re.sub(a,b,t)
    return t
_CP=_clpre_dlc(_clpre());_uf=R/'_src/vs/unlocks.html';_ut=re.sub(r'<!--RC:(ed-\d+)-->',lambda m:dlc_rc(m.group(1)),_uf.read_text(encoding='utf-8'))
_uf.write_text(_ut.rstrip('\n')+'\n<script type="application/json" id="clprej">'+json.dumps(_CP,ensure_ascii=False,separators=(',',':')).replace('</','<\\/').replace('[[','[ [').replace(']]','] ]')+'</script>\n',encoding='utf-8')

_rb=json.loads((D/'ed/rbar.json').read_text(encoding='utf-8'))
for u in BU:
    _rb['b-'+u['id']]={'n':u['gi'],'t':u['text_fix'],'th':chipify(esc(u['text_fix'])),'rw':' · '.join(u['reward']),'rwh':' · '.join(link_names(r) for r in u['reward']),'need':u.get('need',[]),'g':''.join(f'<p class="guide">{x}</p>' for x in BTIP.get(u['id'],[]))}
for _u in [x for _d in DLCU.values() for x in _d['rows']]:_rb[_u['k']]={'n':_u['n'],'t':_u['text'],'th':chipify(esc(_u['text']),_u['k'].split('-')[0])+oyeok(_u['k'].split('-')[0],_u['n'],txt=_u['text'],ch=lambda z:chipify(esc(z),_u['k'].split('-')[0])),'rw':' · '.join(_u['rw']),'rwh':' · '.join(dlc_rw(r,_u['k'].split('-')[0]) for r in _u['rw']),'need':_u.get('need',[]),'g':''.join(f'<p class="guide">{x}</p>' for x in DTIP.get(_u['k'],[]))}
# 12/22 제이: 찾기 줄 = 필드 위치 지도 (전체 DLC) · 아이템 자리가 맵 데이터에 있는 것만 · 이미 위치 그림 있는 줄은 그대로
_FIX={}
for _m in json.loads((D/'base_map.json').read_text(encoding='utf-8'))+json.loads((D/'dlc/maps.json').read_text(encoding='utf-8')):
    for _o in _m['o']:_FIX.setdefault(_o['t'],{}).setdefault(_m['k'],[]).append(_o['pos'])
_FIZ={}
for _z in _CFZ.values():
    for _q in _z['pins']:_FIZ.setdefault(_q['t'],{}).setdefault(_z['z'],[]).append(_q['pos'])
def _fdmap(k):
    R=BRC['rows'].get(k) or {};t=re.sub('<[^>]+>','',(_rb.get(k) or {}).get('t',''))
    _fw=[w for w in (R.get('w') or []) if w in BRC['drop'].get(k.split('-')[0],{}).get('f',{}) and not BRC['drop'][k.split('-')[0]]['f'][w]]   # 12/25 제이: 바닥 무기 진화 줄도 무기 자리 지도
    if 'Coffin' in k or not (re.search(r'찾|발견',t) or (_fw and '진화' in t)):return ''
    out=[]
    for x in (R.get('w') or [])+(R.get('it') or []):
        for c in (x,'DW_'+x):
            if c in _FIX:
                ms=_FIX[c];sel=[m for m in ms if m in (R.get('st') or [])] or list(ms)
                for mk in sel[:2]:
                    m=_CFM0[mk];ic=(items.get(c) or items.get(x) or {}).get('i','')
                    mk2=''.join(f'<span class="mp hit" style="left:{a:.1f}%;top:{b:.1f}%">'+(f'<img class="ic" src="{ic}" alt="">' if ic else '📍')+'</span>' for a,b in {tuple(p) for p in ms[mk]})
                    out.append(f'<a class="mmap" href="/vs/map.html#m-{mk.lower()}" title="지도"><img src="{m["img"]}" alt="{esc(m["n"])} 지도" loading="lazy">{mk2}<i>📍 {esc(m["n"])}</i></a>')
                break
            if c in _FIZ:
                for zn,ps in list(_FIZ[c].items())[:2]:
                    z=_CFZ[zn];ic=(items.get(c) or items.get(x) or {}).get('i','')
                    mk2=''.join(f'<span class="mp hit" style="left:{a:.1f}%;top:{b:.1f}%">'+(f'<img class="ic" src="{ic}" alt="">' if ic else '📍')+'</span>' for a,b in ps)
                    out.append(f'<a class="mmap" href="/vs/map.html#cz{zn}" title="지도"><img src="{z["img"]}" alt="지도" loading="lazy">{mk2}<i>📍 {zn-1}구역</i></a>')
                break
    return ''.join(out)
_FDN=[]
_upt=_up.read_text(encoding='utf-8')
for _k in list(_rb):
    _h=_fdmap(_k)
    if not _h:continue
    _i=_upt.find(f'data-id="{_k}"')
    if _i>=0:
        _j=_upt.find('</details>',_i);_bd=_upt[_i:_j]
        if not('mmap' in _bd or 'ucrop' in _bd or '/map/c/' in _bd):
            _q=_upt.find('<div class="advpre clpre"',_i,_j);_j=_q if _q>=0 else _upt.rfind('</div>',_i,_j);_upt=_upt[:_j]+_h+_upt[_j:]
    if 'mmap' not in (_rb[_k].get('g') or ''):_rb[_k]['g']=(_rb[_k].get('g') or '')+_h
    _FDN.append(_k)
_up.write_text(_upt,encoding='utf-8');print('찾기 지도',len(_FDN),_FDN)
for _k in _CFK:
    if _k in _rb and 'mmap' not in (_rb[_k].get('g') or ''):_rb[_k]['g']=(_rb[_k].get('g') or '')+_cfmap(_k)
(D/'ed/rbar.json').write_text(json.dumps(_rb,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
RB0=_rb   # 12/26 영상 페이지용
# ── 🎬 영상 공략 /vs/videos.html + 편마다 /vs/video/<k>.html (12/26 제이: 목록 = 사용법 공지 + 카드 · 편 페이지 = 영상 + 이번 편 해금 + 빌드 + 진행 순서) ──
def _yt(v):return f'<div class="ytbox"><iframe src="https://www.youtube-nocookie.com/embed/{v["id"]}" title="{esc(v["t"])}" loading="lazy" allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div>'
def _ic(k):
    it=items.get(k,{});ic=it.get('i')
    return f'<span class="pop" data-pop="{k}">'+(f'<img class="ic" src="{ic}" alt="">' if ic else '')+esc(it.get('n',k))+'</span>'
def _mmss(t):return f'{t//60:02d}:{t%60:02d}'
_VL=_VID['list']
_cards=''.join(f'<a class="vcard" href="/vs/video/{v["k"]}.html"><img src="https://i.ytimg.com/vi/{v["id"]}/hqdefault.jpg" alt="" loading="lazy"><b>{esc(v["t"])}</b><span>{esc(v.get("d",""))}</span></a>' for v in _VL)
(R/'_src/vs/videos.html').write_text(f"""title: 🎬 영상 공략 · 사용법 · 블러드문
desc: LucKey's Lab 영상 공략 · 사이트 사용법 영상과 뱀파이어 서바이벌 블러드문 DLC 해금 영상 공략.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 영상 공략</div>
<h1>🎬 영상 공략</h1>
<div class="vidnt"><b>📌 공지 · 사이트 사용법</b>{_yt(_VID['howto'])}<p class="note">해금 → DLC 선택 → 추천 스위치 ON → 위쪽 🧭 추천 (영상 속 왼쪽 버튼들은 위로 옮겼습니다) · <a href="/vs/howto.html">🧭 글로 보는 사용법 →</a></p></div>
<h2>🌕 블러드문 영상 공략</h2>
<div class="vcards">{_cards}</div>
""",encoding='utf-8')
(R/'_src/vs/video').mkdir(exist_ok=True)
for _n,v in enumerate(_VL):
    _un=''.join(f'<li><a href="/vs/unlocks.html#{k}"><b>#{RB0[k]["n"]}</b> {RB0[k]["th"]}</a></li>' for k in v.get('un',[]) if k in RB0)
    _ev=''.join('<li>'+(' + '.join(_ic(x) for x in e[:-1])+' → ' if len(e)>1 else '')+_ic(e[-1])+'</li>' for e in v.get('evo',[]))
    _st=''.join(f'<li><button type="button" class="vts" data-t="{t}">{_mmss(t)}</button> {esc(x)}</li>' for t,x in v.get('steps',[]))
    _pv=f'<a href="/vs/video/{_VL[_n-1]["k"]}.html">◀ {esc(_VL[_n-1]["t"])}</a>' if _n else '<span></span>'
    _nx=f'<a href="/vs/video/{_VL[_n+1]["k"]}.html">{esc(_VL[_n+1]["t"])} ▶</a>' if _n+1<len(_VL) else '<span>다음 편 준비 중</span>'
    (R/f'_src/vs/video/{v["k"]}.html').write_text(f"""title: 🎬 {v['t']} · 뱀파이어 서바이벌
desc: LucKey's Lab 영상 공략 · {v['t']} · {v.get('d','')} · 이번 편 해금 · 빌드 · 진행 순서.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/videos.html">영상 공략</a> › {esc(v['t'])}</div>
<h1>🎬 {esc(v['t'])}</h1>
<div id="vplayer" data-id="{v['id']}">{_yt(v)}</div>
<p class="note"><a href="https://youtu.be/{v['id']}" target="_blank" rel="noopener">▶ 유튜브에서 보기</a></p>
<h2>🔓 이번 편 해금 ({len(v.get('un',[]))}개)</h2><ul class="vun">{_un}</ul>
<h2>⚔️ 빌드</h2><div class="vbuild"><p><b>🃏 아르카나</b> {' · '.join(_ic(a) for a in v.get('arc',[]))}</p><ul>{_ev}</ul></div>
<h2>⏱ 진행 순서</h2><p class="note">시간을 누르면 영상이 그 장면으로 갑니다</p><ol class="vsteps">{_st}</ol>
<nav class="vnav">{_pv}<a href="/vs/videos.html">📋 목록</a>{_nx}</nav>
<script>document.addEventListener('click',function(e){{var b=e.target.closest&&e.target.closest('.vts');if(!b)return;var p=document.getElementById('vplayer'),f=p.querySelector('iframe');f.src='https://www.youtube-nocookie.com/embed/'+p.dataset.id+'?start='+b.dataset.t+'&autoplay=1';p.scrollIntoView({{behavior:'smooth',block:'start'}})}})</script>
""",encoding='utf-8')
print('breco rows',len(BRC['rows']),'chars',len(BRC['chars']),'stages',len(BRC['stages']),'cum',len(BRC['cum']))


# ── 📰 1.17 업데이트 /vs/update-1-17.html · 📊 진행 현황 /vs/progress.html (12/17 제이) ──
def _ck(k):
    it=items.get(k)
    if not it:return esc(k)
    return f'<span class="pop" data-pop="{k}">'+(f'<img class="ic" src="{it["i"]}" alt="">' if it.get('i') else '')+esc(it['n'])+'</span>'
_UL=lambda a,t:f'<a href="/vs/unlocks.html#{a}">{t}</a>'
_UP=f'''title: 뱀파이어 서바이벌 1.17 비거스 디스커스 업데이트 정리 · 해금 방법
desc: 뱀파이어 서바이벌 1.17 비거스 디스커스 업데이트 · 새 스테이지 · 앰버본 · 칸노네 · 숨은 캐릭터 허스커 · 리얼 트리오 · 마트-헬로 진화 해머-다 · 가네톤 카나곤 하트 · 다크아나 · 박쥐 드래곤 조건 변경 · 패치 노트에 없는 변경까지 게임 데이터 기준 정리.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 1.17 업데이트</div>
<h1>📰 1.17 비거스 디스커스 업데이트</h1>
<p class="sub">2026년 12월 15일 무료 업데이트 · 게임 데이터(새 버전)와 공식 패치 노트 기준 · 이름을 누르면 설명 · 링크를 누르면 해금 줄로 이동합니다</p>
<section class="tsec"><h2>✨ 한눈에 보기</h2>
<p>새 스테이지 1 · 캐릭터 4 (숨은 캐릭터 2 포함) · 무기 3 + 진화 3 · 선물(아미믹) 5 · 유물 4 · 다크아나 3 · 비밀 3 · 주문 14 · 해금 12. PC는 스팀 창작마당 공식 모드(커스텀 캐릭터)도 열렸습니다.</p></section>
<section class="tsec"><h2>🗺️ 새 스테이지 · 비거스 디스커스</h2>
<p>▶ {_UL('b-FindManyGildedClovers','금박 클로버 40개 모으기')} → 스테이지 + 하이퍼 해금 · 시작 지점에서 {_ck('RELIC_MAP_BD')} · {_ck('RELIC_MPSHOUT')} 구매</p>
<p>▶ 처음 깨기 전까지는 캐릭터가 통통 튑니다 (스테이지 설명)</p></section>
<section class="tsec"><h2>🧛 캐릭터 4</h2><table class="ttb"><tr><th>캐릭터</th><th>해금</th></tr>
<tr><td>{_ck('CH_AMBERBORNE')}</td><td>{_UL('b-Survive20minutesInScutum','비거스 디스커스 20분 생존')}</td></tr>
<tr><td>{_ck('CH_CANNONE')}</td><td>{_UL('b-EvolveGarneton','가네톤 진화')}</td></tr>
<tr><td>{_ck('CH_EX_BARONHUSKER')} 🤫</td><td>{_UL('s-FeedTheCrows','비밀 · 까마귀에게 옥수수 먹이기')}</td></tr>
<tr><td>{_ck('CH_EX_SEFIROTTO')} 🤫</td><td>{_UL('s-TrioChallenge','비밀 · 트리스테베레 경 · 체스텔로 · 치코바 처치')} (베르가메나도 같이)</td></tr></table>
<p class="note">캐릭터를 누르면 고유 능력 · 능력치 · 시작 스킬이 나옵니다</p></section>
<section class="tsec"><h2>⚔️ 무기 · 진화</h2><table class="ttb"><tr><th>무기</th><th>해금</th><th>진화</th></tr>
<tr><td>{_ck('EX_HAMMER1')}</td><td>{_UL('b-GetMartHelloToLevel7','새 스테이지에서 줍고 7레벨')}</td><td>+ {_ck('PARMA')} → {_ck('EX_HAMMER2')}</td></tr>
<tr><td>{_ck('EX_CANNON1')}</td><td>{_UL('b-Defeat1000SelfDestructEnemies','자폭하는 적 1999마리 (누적)')}</td><td>+ {_ck('POWER')} → {_ck('EX_CANNON2')}</td></tr>
<tr><td>{_ck('EX_VERGAMENA1')}</td><td>{_UL('s-TrioChallenge','비밀 (리얼 트리오와 같이)')}</td><td>+ {_ck('TETRAFORCE')} → {_ck('EX_VERGAMENA2')}</td></tr></table>
<p>🎁 선물 {_ck('EX_AMIMIC1')} ({_UL('b-FindAmimic','새 스테이지에서 찾기')}) → 3레벨 이후 레벨업 선택지에 아폴로 · 오메가 · 발키리 · 헤파이스토스 아미믹이 나옵니다 · 📍 오른쪽 데인저 존 체스텔로 처치</p></section>
<section class="tsec"><h2>💍 유물 · 🃏 다크아나</h2><ul>
<li>{_ck('RELIC_ANTIPYRETIC')} · {_UL('b-FindAntipyretic','탐욕의 벽에 큰 피해')} → 파워업 <b>피버</b> 구매 가능 (황금 피버 · 골드 핑거 시간 최대 +25%)</li>
<li>{_ck('RELIC_JET')} · {_UL('s-KillBatDragonScutum','비밀 · 비거스 디스커스 박쥐 드래곤')} → 리얼 트리오 80레벨 변신</li>
<li>{_ck('CORN')} · 숨겨진 템 · 협동 농장 왼쪽 끝 6개 → {_UL('s-FeedTheCrows','검은 비둘기가 먹게 하기')} → 허스커</li>
<li>{_ck('ARCANA_36')} · {_UL('b-Dark_14Amberborne','앰버본으로 30초 무적 유지')}</li>
<li>{_ck('ARCANA_29')} · {_UL('b-Dark_07Cannone','칸노네 무적 폭발로 누적 100만 피해')}</li>
<li>{_ck('ARCANA_37')} · {_UL('b-Dark_15Challenge','달빛 시작 오른쪽 분홍 마법진 → 유령 들린 보물창고에서 100만 골드')}</li></ul>
<p class="note">다크아나는 {_ck('RELIC_DARKASSO')}가 있어야 나옵니다</p></section>
<section class="tsec"><h2>🔧 바뀐 것 (패치 노트)</h2><ul>
<li>🦇 {_UL('b-DefeatBatDragons','박쥐 드래곤 해금')} = 아무 박쥐 드래곤 → <b>광기의 숲 박쥐 드래곤</b>만 인정 · ⚠ 한글 문구는 아직 옛날 그대로("박쥐 드래곤 1마리")</li>
<li>📖 그리모어에 빠져 있던 주문 추가 · 레벨업 화면에 그리모어 버튼</li>
<li>⚙️ 옵션 "Reduce huge projectiles"(거대 투사체 줄이기) 추가 · 아직 한글 번역 없음</li>
<li>🐛 글라우쿠스 선물 구매 · 천국으로 가는 길 판매 · RISK 오르던 버그 · 캐슬바니아 그림 깨짐 등 수정</li></ul></section>
<section class="tsec"><h2>🚢 패치 노트에 없는 변경 (게임 데이터 비교)</h2><ul>
<li>🦇 {_UL('s-BatDragonsCount2','박쥐 드래곤 비밀')} = 아무 박쥐 드래곤 2마리 → <b>일 몰리제 박쥐 드래곤</b></li>
<li>🥛 {_UL('b-Defeat3000Milk','우유의 정령 3000마리')} = 새 우유 몹도 같이 세어 조금 쉬워짐</li>
<li>🤫 숨은 캐릭터 2명 ({_ck('CH_EX_BARONHUSKER')} · {_ck('CH_EX_SEFIROTTO')}) · 패치 노트의 "캐릭터 4"는 이 둘을 포함한 숫자</li>
<li>🌙 문스펠 주문 5개 새로 들어감 ({_ck('DW_PEARLMAGATAMA')} · {_ck('DC_SPIRITOSO')} · {_ck('DC_SPIRITOSA')} · {_ck('DC_GEKKOJIN')} · {_ck('DC_MEGAMIANG')}) · <a href="/vs/unlocks.html#ms">해금 목록 문스펠 탭</a></li>
<li>✍️ 한글 문구 엇갈림: "안티파이레틱" = {_ck('RELIC_ANTIPYRETIC')} · "캐노네 라도나" = {_ck('CH_CANNONE')}</li></ul></section>
<section class="tsec"><h2>📋 추천 순서 (💬 럭키)</h2><ol>
<li>{_UL('b-FindManyGildedClovers','금박 클로버 40개')} → 새 스테이지</li>
<li>비거스 디스커스에서 마트-헬로 줍고 20분 → <b>마트-헬로 7레벨 + 앰버본</b>이 한 판에</li>
<li>같은 판에 MP 샤우트 · 아미믹 · 탐욕의 벽까지 노리기</li>
<li>가네톤(자폭 몹 누적) → 시금치로 진화 → 칸노네</li></ol></section>
<section class="tsec"><h2>🔜 다음 업데이트 예고</h2><ul>
<li>2027년 2월 · <b>파이널 업데이트</b> (테라리아 콜라보 · 유료 DLC) · 캐릭터 30+ · 무기·진화 80+</li>
<li>2027년 · 1.19 Pyroclasm · 1.20 poncle 4번째 확장 · 1.21 Final Flight ("파이널"은 테라리아식 농담이라 그 뒤로도 이어집니다)</li></ul></section>
<p class="note">📊 사이트 공략이 어디까지 됐는지는 <a href="/vs/progress.html">진행 현황</a>에서 볼 수 있습니다</p>
<div class="ad" data-slot="end"></div>
'''
(R/'_src/vs/update-1-17.html').write_text(_UP,encoding='utf-8')
# 진행 현황
_PG=json.loads((D/'progress.json').read_text(encoding='utf-8'))
_CVT={r['id']:(r.get('d') or '') for r in _DPJ['cv']['sec']}
def _pgt(x):
    k=x['k']
    if k.startswith('s-tp_'):return esc(_CVT.get(k[2:]) or k)
    return esc(x['t'])
# 12/20 제이: 업데이트 기록 = 날짜 카드 · 줄마다 (아이콘, 꼬리표 new/fix/chk, 한 줄, 링크) · 최신 날짜만 펼침
_PGL=[('2027-01-02',[('☰','new','위쪽 바 새로: 🔍 검색 · 🧭 추천 · ☰ 메뉴 (왼쪽 떠 있던 버튼은 ☰ 안으로)',''),
        ('🔎','fix','클래식 해금 501개를 게임 원본(1.17.129)과 맞춤','/vs/unlocks.html'),
        ('🧭','fix','추천 해금: 지금 할 수 있는 것만 · 여러 판 걸리는 것은 아래로 접기','/vs/unlocks.html'),
        ('🌳','new','해금마다 먼저 할 것 나무','/vs/unlocks.html'),
        ('🧭','new','어드벤처 9개 세계 전부 공개','/vs/adv/'),
        ('💬','new','댓글창: 해금 페이지에서 세계마다 하나씩','/vs/unlocks.html#cmt'),
        ('🏠','new','홈 · 뱀서 첫 화면 새로: Classic / Adventure로 나눔','/vs/'),
        ('🖼️','new','해금 · 지도 · 캐릭터 · 컬렉션 · 진화 화면 통일',''),
        ('🔑','new','비밀 주문 339개를 DLC별 탭으로','/vs/secret/spells.html'),
        ('🔓','fix','모두 해금 버튼 하나로 · 되돌리기','/vs/unlocks.html')]),
      ('2026-12-30',[('☰','new','메뉴 정리: 공통 · 🏰 Classic · 🧭 Adv',''),
        ('🧭','new','어드벤처 해금 · 캐릭터 · 컬렉션 · 지도 페이지','/vs/adv/unlocks.html'),
        ('🌙','new','어드벤처 문스펠 공개 (7장 지도 확인)','/vs/adv/moonspell.html'),
        ('🌊','new','어드벤처 포스카리 공개 (7장 지도 확인)','/vs/adv/foscari.html'),
        ('🗺️','fix','맵에 놓인 템 = 🗺️ 맵에 있음 (에피 · 방향) · 사탕 상자 잘못 안내 12줄','/vs/adv/unlocks.html'),
        ('🗺️','fix','어드벤처 지도: 100% 나오는 템만 · 반복 맵 13개 다시 그림','/vs/adv/maps.html'),
        ('🟪','new','지도에 아르카나 상자 표시','/vs/adv/maps.html'),
        ('💀','new','처치 해금에 보스 나오는 에피 · 분',''),
        ('🎨','new','어드벤처 엔딩 동화책 그림 9장','/vs/adv/')]),
      ('2026-12-29',[('🧭','new','🧭 어드벤처 공개: 빙하기 · 마늘 천국 · 빛과 어둠 · 블러드문','/vs/adv/'),
        ('📖','new','에피소드마다 동화책 인트로 · 다 끝내면 엔딩 · 완주 카드',''),
        ('🌕','chk','블러드문 어드벤처 지도 7장 게임과 맞춤 · 사르곤 소환 자리','/vs/adv/bloodmoon.html'),
        ('🌗','chk','빛과 어둠 어드벤처 지도 6장 게임과 맞춤','/vs/adv/lightdark.html'),
        ('🧭','new','원정 일지: 지금 할 수 있는 해금 추천 · 🔄 갱신','')]),
      ('2026-12-28',[('🛒','new','어드벤처 상인 카드 · 🏪 시장','/vs/adv/collection.html'),
        ('🧭','fix','해금 공략 줄 통일 (방법 → 보상 · 🛒 상인)',''),
        ('❄️','chk','빙하기 · 마늘 천국 지도 게임과 맞춤','/vs/adv/iceage.html'),
        ('👀','fix','방문자 수 새 카운터','')]),
      ('2026-12-27',[('🗺️','new','어드벤처 지도 (게임 파일에서 직접)','/vs/adv/maps.html')]),
      ('2026-12-26',[('🌕','chk','블러드문 검수 100%','/vs/unlocks.html#bm'),('🃏','chk','안테 챔버 검수 100%','/vs/unlocks.html#ac'),
        ('🎬','new','영상 공략 메뉴','/vs/videos.html'),('💀','fix','지도 보스 = 해골 아이콘 통일','/vs/map.html')]),
      ('2026-12-25',[('🔫','new','작전 총기: 빅 퍼즈 가는 길 · 하이웨이 관','/vs/unlocks.html#og'),('⏱️','new','25분 보스 카드',''),('💿','new','DLC 디스크 구매 공략','')]),
      ('2026-12-24',[('🌊','chk','포스카리 검수 100%','/vs/unlocks.html#fs'),('🚨','new','긴급회의 공략 보강','/vs/unlocks.html#em')]),
      ('2026-12-23',[('🌊','new','포스카리 봉인 지도 · 새미 자리','/vs/unlocks.html#fs')]),
      ('2026-12-22',[('🌙','chk','문스펠 검수','/vs/unlocks.html#ms'),('⚰️','new','관 위치 전부 지도',''),('📍','new','찾기 해금 = 필드 위치 지도',''),('📖','fix','우화집 전부 그림','/vs/bestiary.html')]),
      ('2026-12-21',[('💎','chk','디오라마 비밀 확인 (도어 스피릿 · 이마쿠)','/vs/unlocks.html#ed'),('✨','new','디오라마 섬광 공략',''),('💰','new','캐릭터 💰 구입 체크','/vs/chars.html')]),
      ('2026-12-20',[('🦇','fix','캐슬 지도 · 엘리고르 · 올록스 · 강시 = 6구역','/vs/map.html#cv'),
        ('🦇','new','보스 표시 = 빨간 해골 하나로','/vs/map.html#cv'),
        ('🦇','fix','지도에서도 아이템 카드 하나로',''),
        ('💎','new','추천 해금에 👤 추천 캐릭터',''),
        ('💎','fix','추천: 관은 하나씩 · 스킬은 시작 캐릭터가 있을 때만',''),
        ('🦇','chk','성 비밀 공략 검수 16개','/vs/unlocks.html#cv'),
        ('🦇','new','페이크 트리오 연합 진화 체크 목록','/vs/unlocks.html#cv'),
        ('🎮','new','스팀 겨울 세일 90%','/review/free.html'),
        ('💾','fix','세이브 코드 짧게 · 관으로 연 캐릭터 해금 반영','')]),
      ('2026-12-17',[('🧛','new','1.17 비거스 디스커스 반영 · 진화 3 · 해금 12 · 캐릭터 4 · 우화집 9','/vs/update-1-17.html'),
        ('🆕','new','새것만 보기 · ⚡ 한 번에 체크','/vs/unlocks.html'),
        ('🃏','new','캐릭터 카드 팝업 · 폰 코드에 DLC','/vs/chars.html'),
        ('🗺️','new','비거스 디스커스 지도','/vs/map.html#m-ex_scutum')]),
      ('2026-12-16',[('🗡️','fix','진화 페이지 정리','/vs/evo.html'),('🦇','new','"라인 전부 진화" 체크 목록',''),('🦇','fix','말파스 오역','')]),
      ('2026-12-15',[('🦇','new','캐슬바니아 비밀 공략 12개',''),('🗺️','new','포탈 번호 · 안내 지도 이정표','/vs/map.html#cv'),('👀','new','방문자 수','')]),
      ('2026-12-14',[('🔓','fix','비밀을 해금 목록으로 합침',''),('🔓','new','비밀 보상 체크 목록','')]),
      ('2026-12-03',[('🗺️','new','웨스트우드 구역 지도','')]),('2026-11-27',[('🔓','new','DLC 7개 해금 · 세이브 자동 체크','')])]
_PGT={'new':'🆕 새 기능','fix':'🔧 고침','chk':'✅ 검수'}
def _pgday(i,d,L):
    li=''.join(f'<li><span class="pgt {t}">{_PGT[t]}</span> {ic} '+(f'<a href="{u}">{x}</a>' if u else x)+'</li>' for ic,t,x,u in L)
    return f'<details class="pgday"{" open" if i==0 else ""}><summary><b class="pgd">📅 {d[5:].replace("-","/")}</b> <small>{len(L)}개</small></summary><ul>{li}</ul></details>'
_g=_PG['groups'];_ord=['base','cv','em','og','ac','ms','bm','fs','ed']
def _bar(p):return f'<div class="pgb"><i style="width:{p}%"></i><b>{p}%</b></div>'
# 1/2 제이: ADV 도 넣기 · 세계 목록 = 어드벤처 입구 페이지에서 읽음 · 완성도 = (해금 + 지도 - 게임 화면과 비교 전 지도) / 전체
_AVL={'/vs/adv/otc.html':['에피 6 침몰한 도시','에피 7 에클레시아']}
_AV=[]
for _u,_n,_ec,_uc in re.findall(r'href="(/vs/adv/[a-z]+\.html)"(?:(?!</a>).)*?<b[^>]*>([^<]+)</b>(?:(?!</a>).)*?Episode (\d+) · 🔓 (\d+)',(R/'_src/vs/adv/index.html').read_text(encoding='utf-8'),re.S):
    _n={'garlic':'🧄','lightdark':'🌗','iceage':'❄️','moonspell':'🌙','foscari':'🌊','emergency':'🚀','guns':'🔫','otc':'🦇','bloodmoon':'🌕'}[_u.split('/')[-1][:-5]]+' '+_n
    _l=_AVL.get(_u,[]);_t=int(_uc)+int(_ec);_AV.append((_n,_u,int(_uc),int(_ec),_l,100*(_t-len(_l))//_t))
assert len(_AV)==9,_AV
_at=sum(x[2]+x[3] for x in _AV);_al=sum(len(x[4]) for x in _AV);_pa=100*(_at-_al)//_at
_pall=100*(_at+_PG['all']['total']-_al-_PG['all']['left'])//(_at+_PG['all']['total'])
_PGH=f'''title: 공략 진행 현황
desc: LucKey's Lab 뱀파이어 서바이벌 공략 진행 현황 · 본편 · DLC별 완성도 · 검수 남은 해금 · 업데이트 기록.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 진행 현황</div>
<h1>📊 공략 진행 현황</h1>
<div class="pgpin">🎍 <b>새해 복 많이 받으세요!</b> · 1월 2일 · 💬 댓글창을 열었습니다. 사이트 화면도 새로 정리했습니다 · <a href="/vs/unlocks.html#cmt">댓글 쓰러 가기 →</a></div>
<section class="tsec"><h2>전체 완성도 {_pall}%</h2>{_bar(_pall)}
<p class="note">레벨 · 생존 · 진화처럼 방법만 알면 되는 해금은 기본 공략으로 완성 · 위치 · 특정 보스 · 캐릭터 지정 · 비밀은 직접 플레이나 게임 원본으로 확인한 뒤 완성으로 셉니다</p></section>
<section class="tsec"><h2>🏰 Classic {_PG["all"]["pct"]}%</h2><div class="pgl">'''+''.join(f'<details class="pgi"><summary><span class="pgn">{esc(_g[k]["name"])}</span>{_bar(_g[k]["pct"])}<small>검수 남음 {_g[k]["left"]}</small></summary><ul>'+''.join(f'<li><a href="/vs/unlocks.html#{x["k"]}">{x["w"]}</a> {_pgt(x)}</li>' for x in _g[k]['items'])+('<li>✅ 다 끝났습니다</li>' if not _g[k]['items'] else '')+'</ul></details>' for k in _ord if k in _g)+f'''</div></section>
<section class="tsec"><h2>⚔️ Adventure {_pa}%</h2><div class="pgl">'''+''.join(f'<details class="pgi"><summary><span class="pgn">{n}</span>{_bar(p)}<small>{"지도 확인 남음 "+str(len(l)) if l else "검수 남음 0"}</small></summary><ul><li><a href="{u}">🔓 해금 {uc} · 📜 Episode {ec}</a></li>'+(''.join(f'<li>🗺️ {x} 지도: 게임 화면과 비교 전</li>' for x in l) or '<li>✅ 다 끝났습니다</li>')+'</ul></details>' for n,u,uc,ec,l,p in _AV)+f'''</div></section>
<section class="tsec"><h2>📝 업데이트 기록</h2><div class="pglog">'''+''.join(_pgday(i,d,L) for i,(d,L) in enumerate(_PGL))+'''</div></section>
<div class="ad" data-slot="end"></div>
'''
(R/'_src/vs/progress.html').write_text(_PGH,encoding='utf-8')
print('update+progress',_PG['all'])

