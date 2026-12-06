# 12/6 럭키: 해금 줄 앞 아이콘 = 조건 기준 (캐릭터 · 스킬 · 진화는 [기본] + [패시브] → [진화형]) → data/vs/dlc/row_icons.json (python3 -I)
import json,os,sys;R='/home/claude/luckeys-lab.github.io/';sys.path.insert(0,R+'tools')
from reco_rule import cond,extra
C='/tmp/cards/cards/';D=R+'data/vs/';I=json.load(open(D+'items.json'))
out={}
def toks(c,K,KC,W):
    """c = cond · K(weapon id)→item key · KC(char id)→item key · W = weapon card (evoInto · evoSynergy)"""
    up={v['raw']['evoInto']:k for k,v in W.items() if v['raw'].get('evoInto')}
    t=[]
    for ch in c.get('chars',[]):
        k=KC(ch)
        if k in I:t.append([k])
    ws=[w for w,_ in c.get('weap',[])]+([] if c.get('weap') else c.get('evo',[]))+c.get('items',[])+c.get('coll',[])+c.get('nitems',[])   # 레벨 조건의 '또는 진화'는 빼기
    for w in dict.fromkeys(ws):
        if w in up:   # 진화형 → 조합
            b=up[w];g=[K(b)]+[x for p in W[b]['raw'].get('evoSynergy') or [] for x in ('+',K(p))]+['→',K(w)]
            g=[x for x in g if x in ('+','→') or x in I]
            if any(x not in('+','→') for x in g):t.append(g)
        elif K(w) in I and I[K(w)].get('i'):t.append([K(w)])   # 스킬 · 패시브 · 유물 · 줍는 것 (그림 있는 것)
    return t
# 🧛 본편 (base_cond · 진화 = items 'f' 레시피)
BC=json.load(open(D+'base_cond.json'))['cond'];BU=json.load(open(D+'base_unlocks.json'))
n2k={}
for k,v in I.items():
    if not v.get('nl'):n2k.setdefault(v['n'],k)
for u in BU:
    c=BC.get(u['id'],{});t=[['CH_'+x] for x in c.get('chars',[]) if 'CH_'+x in I]
    for w in dict.fromkeys([w for w,_ in c.get('weap',[])]+([] if c.get('weap') else c.get('evo',[]))+c.get('items',[])):
        it=I.get(w)
        if not it or not it.get('i'):continue
        if it.get('f') and it.get('t')=='진화 스킬':
            parts=[n2k.get(x.strip()) for x in it['f'][0].split('+')]
            g=[];[g.extend(([ '+'] if g else [])+[p]) for p in parts if p]
            t.append(g+['→',w])
        else:t.append([w])
    if t:out['b-'+u['id']]=t
# 💎 디오라마 · DLC
EU=json.load(open(D+'ed/unlocks.json'))['unlocks'];A=json.load(open(C+'emeralds/achievement.json'));W=json.load(open(C+'emeralds/weapon.json'))
for u in EU:
    r=A[u['id']]['raw'];t=toks(cond(r.get('UnlockConditions')),lambda w:'ED_'+w if 'ED_'+w in I else w,lambda c:'CH_'+c,W)
    if t:out['ed-%d'%u['n']]=t
DU=json.load(open(D+'dlc/unlocks.json'))
for t_,cd in [('ms','moonspell'),('fs','foscari'),('em','chalcedony'),('og','firstblood'),('cv','thosepeople'),('ac','lemon'),('bm','bloodmoon')]:
    A=json.load(open(C+cd+'/achievement.json'));W=json.load(open(C+cd+'/weapon.json')) if os.path.exists(C+cd+'/weapon.json') else {}
    for u in DU[t_]['rows']:
        r=A[u['id']]['raw'];t=toks(extra(u['k'],cond(r.get('UnlockConditions'))),lambda w:'DW_'+w if 'DW_'+w in I else w,lambda c:'DC_'+c if 'DC_'+c in I else 'CH_'+c,W)
        if t:out[u['k']]=t
json.dump(out,open(D+'dlc/row_icons.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),out.get('cv-TP_Jonathan_EvoGrenade') or [v for k,v in out.items() if k.startswith('cv-')][:3], out.get('b-ReachLV5'))
