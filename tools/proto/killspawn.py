# 12/5 럭키: 처치 해금 → 그 몹이 나오는 스테이지·시간 · python3 -I killspawn.py → data/vs/kill_spawns.json
# 근거: ACHIEVEMENT_DATA RequiredEnemyTypes + STAGE_DATA 분별 enemies/bosses (본편 스테이지만)
import json5,json,collections
A='/mnt/user-data/uploads/vs_unit/ExportedProject/Assets/TextAsset/'
R='/home/claude/luckeys-lab.github.io/data/vs/'
ach=json5.load(open(A+'ACHIEVEMENT_DATA.json'));st=json5.load(open(A+'STAGE_DATA.json'))
SN={m['k']:m['n'] for m in json.load(open(R+'base_map.json'))}
best={b['id']:b for b in json.load(open(R+'base_bestiary.json'))}
T={}
for k,v in ach.items():
  for c in v.get('UnlockConditions',[]):
    if c.get('RequiredEnemyTypes'):T[k]=c['RequiredEnemyTypes']
T['DefeatManyBats']=['BAT1','BAT2','BAT3','BAT4','BAT5','BAT6','XLBAT','MOON_BAT']   # 데이터에 조건 없음 · 글자("박쥐") 기준 ❓
def ranges(ms):
  ms=sorted(set(ms));out=[];a=b=ms[0]
  for m in ms[1:]:
    if m==b+1:b=m
    else:out.append((a,b));a=b=m
  out.append((a,b));return out
OUT={}
for k,ts in T.items():
  hit=collections.defaultdict(list);boss=collections.defaultdict(list)
  for s,w in st.items():
    if s not in SN or not isinstance(w,list):continue
    for x in w:
      if not isinstance(x,dict) or 'minute' not in x:continue
      m=x['minute']
      if any(e in ts for e in x.get('enemies',[])):hit[s].append(m)
      if any(e in ts or e.replace('BOSS_','') in ts for e in x.get('bosses',[])):boss[s].append(m)
  rows=[]
  for s in set(hit)|set(boss):
    if hit[s]:rows.append({'s':SN[s],'k':s,'n':len(hit[s]),'r':[list(r) for r in ranges(hit[s])],'b':False})
    elif boss[s]:rows.append({'s':SN[s],'k':s,'n':0,'r':[list(r) for r in ranges(boss[s])],'b':True})
  rows.sort(key=lambda r:(-r['n'],r['s']))
  e=next((best[t] for t in ts if t in best),None)
  OUT[k]={'t':ts,'e':{'n':e['n'],'i':e['i']} if e else None,'where':rows[:3],'more':max(0,len(rows)-3)}
json.dump(OUT,open(R+'kill_spawns.json','w'),ensure_ascii=False,indent=1)
for k,v in OUT.items():print(k,v['e'] and v['e']['n'],[(r['s'],r['r'][:3],r['b']) for r in v['where']],v['more'])
