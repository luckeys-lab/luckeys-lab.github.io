# 🧭 추천 순서 공통 룰 (12/6 럭키 · 본편+추가 basecat.py 룰 그대로 → 모든 DLC에 같은 틀)
# ord = 선행 깊이 × 100 + 난이도 점수 × 10  (작을수록 먼저)
#   ① 선행 깊이: need(먼저 필요한 해금) 사슬 길이 · 갈림길(또는)은 짧은 쪽
#   ② 난이도 점수 (score): 시간 · 레벨 · 반전 등 모드 · 스킬/아이템 수 · 처치 · 특수/비밀 가산 · 누적 개수
#   ③ 스킬 묶음 🔗: 같은 스킬의 레벨 → 진화는 붙여서 (묶음 안 가장 이른 순서에 맞추고 레벨 먼저)
#   ④ 조건에 나오는 캐릭터 · 스킬을 주는 해금 = 먼저 (implicit_need · 12/6 DLC에서 requires 칸이 비어 있는 경우 보강)
#   ⑥ 조건 아이템이 나오려면 필요한 유물(아이템 데이터 requiresItem)을 주는 해금 = 먼저
#   ⑤ CollectedWeapons(컬렉션에 진화형) = 누적 · 진화형은 기본 스킬 묶음 🔗 진화 칸
# DLC별 추가 조건은 dlcreco.py 에서 따로 (없으면 공통 룰만)
def L(x):return [] if x is None else (x if isinstance(x,list) else [x])
CUM={'KillXNumberOfEnemiesOfTypes','KillXNumberOfEnemies','FindXNumberOfItems','FindXNumberOfAnyItems'}
def cond(cs,mistery=False):
    """게임 UnlockConditions → 조건 카드 (base cond.py 와 같은 칸)"""
    cs=cs or [];c={'chars':[],'sec':0,'lvl':0,'weap':[],'evo':[],'items':[],'mods':[],'kill':0,'boss':0,'num':[]}
    ts={u.get('AchievementUnlockType') for u in cs}
    for u in cs:
        t=u.get('AchievementUnlockType') or ''
        c['chars']+=L(u.get('RequiredCharacterType'))
        c['sec']=max(c['sec'],u.get('RequiredSurvivedSeconds') or 0)
        if t in('ReachedXLevel','ReachedXLevelAsCharacter'):c['lvl']=max(c['lvl'],u.get('RequiredLevel') or 0)
        if t.startswith('HaveLeveledWeapon'):c['weap']+=[[w,u.get('RequiredLevel') or 0] for w in L(u.get('RequiredWeapons'))];c['evo']+=L(u.get('RequiredEvolvedWeapons'))
        if t=='FindWeapons':c['items']+=L(u.get('RequiredWeapons'))
        if t=='FindItems':c['items']+=L(u.get('RequiredItems'))
        elif u.get('RequiredItems'):c['nitems']=c.get('nitems',[])+L(u.get('RequiredItems'))   # 누적 찾기 등 (점수엔 안 넣고 선행만)
        if u.get('RequiredWeapons') and not (t.startswith('HaveLeveledWeapon') or t in('FindWeapons','CollectedWeapons')):c['nitems']=c.get('nitems',[])+L(u.get('RequiredWeapons'))   # 피해 총량 등 (선행 · 아이콘)
        if t=='HaveModifiers':c['mods']+=L(u.get('RequiredMofiers'))
        if t=='CollectedWeapons':c['coll']=c.get('coll',[])+L(u.get('RequiredWeapons'))   # 컬렉션에 한 번이라도 (판 상관없음)
        if t=='KillBossTypesInRun':c['boss']+=len(L(u.get('RequiredEnemyTypes')))
        elif t.startswith('Kill'):c['kill']=u.get('RequiredNumEnemiesKilled') or 0
        n=u.get('RequiredNumberOfItems') or u.get('RequiredNumberOfWeapons')
        if n:c['num'].append([t,n])
    if mistery:c['kind']='비밀'
    elif not cs or ts=={None}:c['kind']='특수'
    elif ts&CUM or ts=={'CollectedWeapons'}:c['kind']='누적'
    else:c['kind']='한판'
    return c
def score(c):
    s=0;sec=c.get('sec',0);s+=0 if sec<=60 else 1 if sec<=600 else 2 if sec<=900 else 3 if sec<=1200 else 4
    l=c.get('lvl',0);s+=0 if not l else 1 if l<=40 else 2 if l<=60 else 3 if l<=80 else 4
    s+=2*len(c.get('mods',[]))+len(c.get('weap',[]))+len(c.get('items',[]))+len(c.get('coll',[]))+(3 if c.get('kill',0)>=5000 else 1 if c.get('kill') else 0)+c.get('boss',0)
    if c['kind']=='특수':s+=3
    if c['kind']=='비밀':s+=6
    for t,n in c.get('num',[]):s+=min(8,n//15 if t=='FindXNumberOfAnyItems' else 1+n//50)
    return s
def evo_map(weapons):
    """weapon.json raw → (진화형→기본형, 기본형 집합) · evoInto 사슬"""
    up={}
    for k,v in weapons.items():
        e=(v.get('raw') or v).get('evoInto')
        if e:up[e]=k
    def base(w):
        seen=set()
        while w in up and w not in seen:seen.add(w);w=up[w]
        return w
    return base,set(up)
def implicit_need(k,c,prov,base=lambda w:w,ireq={}):
    """④ 조건에 나오는 캐릭터·스킬(기본형)을 주는 해금 = 먼저 (게임 requires 칸이 비어 있어도)"""
    g=[]
    for ch in c.get('chars',[]):
        p=sorted(prov.get(('C',ch),set())-{k})
        if p:g.append(p)
    for w in [w for w,_ in c.get('weap',[])]+c.get('evo',[])+c.get('items',[])+c.get('coll',[])+c.get('nitems',[]):
        p=sorted(prov.get(('I',base(w)),set())-{k})
        if p and p not in g:g.append(p)
        for r in L(ireq.get(w)):   # ⑥ 그 아이템이 나오려면 필요한 유물 (예: 하트 리프레시 ← 종마 게이트)
            p=sorted(prov.get(('I',r),set())-{k})
            if p and p not in g:g.append(p)
    return g
def order(rows,need,conds,base_of=lambda w:w,evos=frozenset()):
    """rows: [{'k':키,...}] · need: 키→[[또는…],…] · conds: 키→cond() → 키→ord (스킬 묶음 포함)"""
    memo={}
    def depth(k,seen=()):
        if k in memo:return memo[k]
        if k in seen or k not in need:return 0
        d=0
        for g in need[k] or []:
            d=max(d,1+min(depth(x,seen+(k,)) for x in g))
        memo[k]=d;return d
    od={};grp={}
    for r in rows:
        k=r['k'];c=conds.get(k) or {'kind':'특수'}
        od[k]=depth(k)*100+score(c)*10
        ev=c.get('evo',[])+[w for w in c.get('items',[])+c.get('coll',[]) if w in evos]
        ws=[w for w,_ in c.get('weap',[])]+ev
        if ws and len(set(base_of(w) for w in ws))==1:   # 한 스킬만 걸린 것만 묶음 (여러 스킬 동시 진화는 따로)
            g=base_of(ws[0]);step=1 if ev or any(lv>=8 for _,lv in c.get('weap',[])) else 0
            grp[k]=(g,step)
    gmin={}
    for k,(g,_) in grp.items():gmin[g]=min(gmin.get(g,9e9),od[k])
    for i,r in enumerate(rows):
        k=r['k']
        if k in grp:g,st=grp[k];od[k]=gmin[g]+st+0.001*i
    return od,{k:g for k,(g,_) in grp.items()}

# ⑦ DLC 추가 조건: 게임 조건 칸에 빠진 플레이 캐릭터 (data/vs/dlc/extra_cond.json · 12/7 럭키 확인)
import json as _j,os as _o
_EX=_j.load(open(_o.path.join(_o.path.dirname(__file__),'..','data','vs','dlc','extra_cond.json'),encoding='utf-8'))
def extra(k,c):
    e=_EX.get(k)
    if e:c['chars']=list(dict.fromkeys(c.get('chars',[])+e.get('chars',[])))
    return c
