# 12/6 럭키: 추천 순서 공통 룰(tools/reco_rule.py) → DLC 해금 ord · data/vs/dlc/reco.json (python3 -I)
# 입력: /tmp/cards/cards (PC yuhwa\vs_cards.zip) · 지금 = 디오라마(ed) · 캐슬바니아(cv)
import json,sys,os;R='/home/claude/luckeys-lab.github.io/';sys.path.insert(0,R+'tools')
from reco_rule import cond,order,score,evo_map,implicit_need,extra
C='/tmp/cards/cards/';D=R+'data/vs/'
out={}
def prov_of(ach,key):
    pv={}
    for i,v in ach.items():
        r=v['raw']
        for f,t in (('characterToUnlock','C'),('weaponToUnlock','I'),('relicToUnlock','I')):
            if r.get(f):pv.setdefault((t,r[f]),set()).add(key(i))
        for w in r.get('weaponListToUnlock') or []:pv.setdefault(('I',w),set()).add(key(i))
    return pv
def run(U,A,W,key,kk,needf,IT={}):
    base,evos=evo_map(W);pv=prov_of(A,key);ireq={i:v['raw'].get('requiresItem') for i,v in IT.items() if v.get('raw',{}).get('requiresItem')}
    cs={kk(u):extra(kk(u),cond(A[u['id']]['raw'].get('UnlockConditions'),A[u['id']]['raw'].get('mistery'))) for u in U}
    nd={}
    for u in U:
        g=[list(x) for x in needf(u)]
        for x in implicit_need(kk(u),cs[kk(u)],pv,base,ireq):
            if x not in g:g.append(x)
        nd[kk(u)]=g
    od,gp=order([{'k':kk(u)} for u in U],nd,cs,base,evos)
    return {k:[round(v,3),score(cs[k]),gp.get(k)] for k,v in od.items()}
# 💎 디오라마
EU=json.load(open(D+'ed/unlocks.json'))['unlocks'];A=json.load(open(C+'emeralds/achievement.json'));W=json.load(open(C+'emeralds/weapon.json'))
_en={u['id']:u['n'] for u in EU}
out['ed']=run(EU,A,W,lambda i:'ed-%d'%_en[i],lambda u:'ed-%d'%u['n'],lambda u:u['need'],json.load(open(C+'emeralds/item.json')))
# 🧛 12/6 럭키: DLC 전부 같은 룰 (색만 다름)
TAB=[('ms','moonspell'),('fs','foscari'),('em','chalcedony'),('og','firstblood'),('cv','thosepeople'),('ac','lemon'),('bm','bloodmoon')]
DU=json.load(open(D+'dlc/unlocks.json'))
for t,cd in TAB:
    U=DU[t]['rows'];A=json.load(open(C+cd+'/achievement.json'));W=json.load(open(C+cd+'/weapon.json')) if os.path.exists(C+cd+'/weapon.json') else {}
    IT=json.load(open(C+cd+'/item.json')) if os.path.exists(C+cd+'/item.json') else {}
    out[t]=run(U,A,W,lambda i,t=t:t+'-'+i,lambda u:u['k'],lambda u:u['need'],IT)
# 🦇 OTC 추가 조건 ❓ (럭키 검수 전): 조건 칸 없는 "전부 진화 · 모든 스테이지 · 모험 완료" = 다른 해금이 다 끝나야 → 맨 뒤
CU=DU['cv']['rows']
for u in CU:
    if u["n"] in (98,99,100,101,102,103,104):out["cv"][u["k"]][0]+=900   # 12/10 제이: 19(마리아)는 뺌 = 리히터·블랙 디스크로 이어지는 사슬 (extra_cond 샤노아·쥬스트로 순서 잡힘)
json.dump(out,open(D+'dlc/reco.json','w'),ensure_ascii=False,separators=(',',':'))
print({k:len(v) for k,v in out.items()})
# ── 🧭 추천 카드 엔진(breco)용 DLC 데이터 → data/vs/dlc/dlc_breco.json (gen.py 가 breco.json · rbar.json 에 합침)
import shutil
def icon(src,sub,fn):
    s='/tmp/otc/out/'+src+'/'+fn
    if not os.path.exists(s):return None
    os.makedirs(R+'assets/vs/cv/'+sub,exist_ok=True);shutil.copy(s,R+'assets/vs/cv/'+sub+'/'+fn);return '/assets/vs/cv/'+sub+'/'+fn
BI=json.load(open(D+'items.json'))
cb={'rows':{},'chars':[],'stages':[],'lock':{}}
for t,cd in TAB:
    U=DU[t]['rows'];AC=json.load(open(C+cd+'/achievement.json'));J=lambda f:json.load(open(C+cd+'/'+f)) if os.path.exists(C+cd+'/'+f) else {}
    CHC=J('character.json');WC=J('weapon.json');SC=J('stage.json')
    chn=lambda c:' '.join(x for x in ((CHC.get(c,{}).get('ko') or {}).get('charName'),(CHC.get(c,{}).get('ko') or {}).get('surname')) if x) or c
    wpn=lambda w:(WC.get(w,{}).get('ko') or {}).get('name') or (BI.get(w) or {}).get('n') or w
    key=lambda i,t=t:t+'-'+i;pv=prov_of(AC,key)
    for i,v in AC.items():
        if v['raw'].get('stageToUnlock'):pv.setdefault(('S',v['raw']['stageToUnlock']),set()).add(key(i))
    for (k_,x),ks in pv.items():
        if k_=='I':cb['lock'].setdefault(x,[]).extend(sorted(ks))
    sts=[k for k,v in SC.items() if not v['raw'].get('hidden') and (v.get('ko') or {}).get('stageName')]
    for st in sts:cb['stages'].append({'s':st,'sn':SC[st]['ko']['stageName'],'need':sorted(pv.get(('S',st),[]))})
    base,evos=evo_map(WC)
    for u in U:
        r=AC[u['id']]['raw'];k=u['k'];c=extra(k,cond(r.get('UnlockConditions'),r.get('mistery')))
        if (c['kind']=='누적' and not c.get('coll')) or c['kind']=='특수':continue   # 누적 · 특수 = 카드 밖 (본편과 같음)
        rst=[x for cc in r.get('UnlockConditions') or [] for x in ([cc['RequiredStageType']] if isinstance(cc.get('RequiredStageType'),str) else cc.get('RequiredStageType') or [])]
        cb['rows'][k]={'g':t,'ak':0,'ch':c['chars'],'st':rst or sts,'nl':0,'w':[base(w) for w,_ in c['weap']]+[base(w) for w in c.get('coll',[])+[i for i in c['items'] if i in evos]],
          'it':[i for i in c['items'] if i not in evos],'inv':False,'rk':1 if any(x.startswith('스킬') for x in u['rw']) else 0,'sc':max(1,score(c)),'sec':c['sec']}
    _have={x['s'] for x in cb['stages']}
    for rr_ in [v for v in cb['rows'].values() if v['g']==t]:
        for x in rr_['st']:
            if x not in _have and (SC.get(x,{}).get('ko') or {}).get('stageName'):cb['stages'].append({'s':x,'sn':SC[x]['ko']['stageName'],'need':sorted(pv.get(('S',x),[]))});_have.add(x)
    for ck,ks in sorted(((x,ks) for (k_,x),ks in pv.items() if k_=='C'),key=lambda z:z[0]):
        w=(CHC.get(ck,{}).get('raw') or {}).get('startingWeapon');ws=[w] if w else []
        ci=icon('c','c',ck.lower()+'.png') if t=='cv' else (BI.get('CH_'+ck) or {}).get('i')
        wi=icon('i','i',w.lower()+'.png') if (t=='cv' and w) else (BI.get(w) or {}).get('i') if w else None
        cb['chars'].append({'c':ck,'ms':(CHC.get(ck,{}).get('raw') or {}).get('moveSpeed') or 1,'cn':chn(ck),'ci':ci,'w':ws,'wn':wpn(w) if w else '','wi':wi,'need':sorted(ks)})
json.dump(cb,open(D+'dlc/dlc_breco.json','w'),ensure_ascii=False,separators=(',',':'))
print('dlc_breco rows',len(cb['rows']),'chars',len(cb['chars']),'stages',[x['s'] for x in cb['stages']])
