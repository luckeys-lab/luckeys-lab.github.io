# 12/5 럭키: 게임은 "보상이 이미 열려 있으면" 비밀을 찾은 걸로 침 → 세이브 Secrets 목록 + 보상 해금 둘 다 봄
# python3 -I secret_reward.py → data/vs/secret_reward.json  {비밀ID: [[세이브 칸, 대상ID], ...]}
import json5,json
A='/mnt/user-data/uploads/vs_unit/ExportedProject/Assets/TextAsset/'
S=json5.load(open(A+'SECRET_DATA.json'))
F={'characterToUnlock':'UnlockedCharacters','arcanaToUnlock':'UnlockedArcanas','stageToUnlock':'UnlockedStages','hyperToUnlock':'UnlockedHypers',
   'weaponToUnlock':'UnlockedWeapons','relicToUnlock':'CollectedItems','skinsToUnlock':'UnlockedSkins'}
O={}
for k,v in S.items():
  r=[]
  for f,sf in F.items():
    t=v.get(f)
    if not t:continue
    for x in (t if isinstance(t,list) else [t]):r.append(['SKIN',x['character']+'/'+x['skin']] if isinstance(x,dict) else [sf,x])
  if r:O[k]=r
json.dump(O,open('/home/claude/luckeys-lab.github.io/data/vs/secret_reward.json','w'),ensure_ascii=False,separators=(',',':'))
# 확인: 세이브로 수수께끼 개수
s=json.load(open('/mnt/user-data/uploads/1794680/remote/SaveData5',encoding='utf-8-sig'))
def has(sf,x):
  if sf=='SKIN':c,k=x.split('/');return k in (s.get('UnlockedSkinsV2') or {}).get(c,[])
  return x in s.get(sf,[])
done=[k for k in S if k in s.get('Secrets',[]) or any(has(a,b) for a,b in O.get(k,[]))]
R=json.load(open('/home/claude/luckeys-lab.github.io/data/vs/secrets.json'))
import collections;c=collections.Counter();t=collections.Counter()
for r in [r for sec in R for r in sec.get('rows',[])]:
  t[r['kind']]+=1;c[r['kind']]+=r['id'] in done
print({k:f'{c[k]}/{t[k]}' for k in t})
