# 처치 해금 → 그 몹이 나오는 스테이지·시간 · python3 tools/proto/killspawn.py <원본 폴더> → data/vs/kill_spawns.json
# 1/2 제이 최종 검수: 게임 원본(ACHIEVEMENT_DATA · STAGE_DATA · ENEMY_DATA)에서 새로 · 맵이 정해진 보스는 그 맵만 · 보스판 이름이 다른 몹은 안 셈
import json,json5,collections,sys,pathlib
R=pathlib.Path(__file__).resolve().parents[2]/'data/vs';A=pathlib.Path(sys.argv[1])
def load(n):
    t=(A/n).read_text(encoding='utf-8',errors='surrogateescape').lstrip('\ufeff')
    try:return json.loads(t)
    except ValueError:return json5.loads(t)
ach=load('ACHIEVEMENT_DATA.txt');st=load('STAGE_DATA.txt');en=load('ENEMY_DATA.txt')
SN={s['s']:s['sn'] for s in json.load(open(R/'breco.json'))['stages']};best={b['id']:b for b in json.load(open(R/'base_bestiary.json'))}
old=json.load(open(R/'kill_spawns.json'));T={};ONLY={}
for k,v in ach.items():
    cs=v.get('UnlockConditions',[])
    for c in cs:
        if c.get('RequiredEnemyTypes'):T[k]=c['RequiredEnemyTypes']
        if c.get('RequiredStageType'):ONLY[k]=c['RequiredStageType']
T['DefeatManyBats']=old['DefeatManyBats']['t']   # 조건이 데이터에 없음 · 글자("박쥐") 기준 ❓
T['DefeatShootingEnemies']=[k for k,v in en.items() if (v[0] if isinstance(v,list) else v).get('bulletType')]   # 총알 쏘는 몹
def ranges(ms):
    ms=sorted(set(ms));out=[[ms[0],ms[0]]]
    for m in ms[1:]:
        if m==out[-1][1]+1:out[-1][1]=m
        else:out.append([m,m])
    return out
OUT={}
for k,ts in T.items():
    hit=collections.defaultdict(list);boss=collections.defaultdict(list);wt=collections.Counter()
    for s,w in st.items():
        if s not in SN or (k in ONLY and s!=ONLY[k]):continue
        for x in w:
            m=x.get('minute')
            if m is None:continue
            if any(e in ts for e in x.get('enemies') or []):hit[s].append(m);wt[s]+=x.get('minimum') or 0
            if any(e in ts for e in x.get('bosses') or []):boss[s].append(m)
    rows=[]
    for s in set(hit)|set(boss):
        b=k.startswith('DefeatBoss') and bool(boss[s]) or not hit[s]
        rows.append({'s':SN[s],'k':s,'n':0 if b else len(hit[s]),'r':ranges(boss[s] if b else hit[s]),'b':b})
    rows.sort(key=lambda r:(-r['n'],-wt[r['k']],r['s']));e=next((best[t] for t in ts if t in best),None)
    OUT[k]={'t':ts,'e':{'n':e['n'],'i':e['i']} if e and k!='DefeatShootingEnemies' else None,'where':rows[:4 if k=='DefeatShootingEnemies' else 3],'more':0 if k=='DefeatShootingEnemies' else max(0,len(rows)-3)}
json.dump(OUT,open(R/'kill_spawns.json','w'),ensure_ascii=False,indent=1)
for k,v in OUT.items():print(k,[(r['s'],r['r'],r['b']) for r in v['where']],v['more'])
