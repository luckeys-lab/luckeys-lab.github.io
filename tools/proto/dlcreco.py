# 12/6 럭키: 추천 순서 공통 룰(tools/reco_rule.py) → DLC 해금 ord · data/vs/dlc/reco.json (python3 -I)
# 입력: /tmp/cards/cards (PC yuhwa\vs_cards.zip) · 지금 = 디오라마(ed) · 캐슬바니아(cv)
import json,sys;R='/home/claude/luckeys-lab.github.io/';sys.path.insert(0,R+'tools')
from reco_rule import cond,order,score,evo_map,implicit_need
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
    cs={kk(u):cond(A[u['id']]['raw'].get('UnlockConditions'),A[u['id']]['raw'].get('mistery')) for u in U}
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
# 🦇 캐슬바니아
CU=json.load(open(D+'dlc/unlocks.json'))['cv']['rows'];A=json.load(open(C+'thosepeople/achievement.json'));W=json.load(open(C+'thosepeople/weapon.json'))
out['cv']=run(CU,A,W,lambda i:'cv-'+i,lambda u:u['k'],lambda u:u['need'],json.load(open(C+'thosepeople/item.json')))
# 🦇 OTC 추가 조건 ❓ (럭키 검수 전): 조건 칸 없는 "전부 진화 · 모든 스테이지 · 모험 완료" = 다른 해금이 다 끝나야 → 맨 뒤
for u in CU:
    if u['n'] in (19,98,99,100,101,102,103,104):out['cv'][u['k']][0]+=900
json.dump(out,open(D+'dlc/reco.json','w'),ensure_ascii=False,separators=(',',':'))
for t,U,tx in (('cv',CU,lambda u:u['text']),('ed',EU,lambda u:u['text'])):
    kk=(lambda u:u['k']) if t=='cv' else (lambda u:'ed-%d'%u['n'])
    print('==',t);[print(round(out[t][kk(u)][0]),out[t][kk(u)][1],u['n'],tx(u)[:45],'|',' · '.join(u['rw']) if isinstance(u.get('rw'),list) else u.get('reward','')[:30]) for u in sorted(U,key=lambda u:out[t][kk(u)][0])]
