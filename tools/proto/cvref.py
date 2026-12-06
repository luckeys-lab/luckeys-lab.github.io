# 12/6 OTC 검수용 참고 데이터 → data/vs/cv/ref.json + /tmp/cvref.md (python3 -I)
# 입력: /tmp/otc/json/*_ThosePeople.json (C:\vs_rip 번들 TextAsset) · /tmp/otc/i2.json · /tmp/cards/cards/thosepeople · data/vs/cv/map.json
import json,json5,collections
R='/home/claude/luckeys-lab.github.io/';J='/tmp/otc/json/';C='/tmp/cards/cards/thosepeople/'
I2=json.load(open('/tmp/otc/i2.json'))
S=json5.load(open(J+'stageData_ThosePeople.json'))['TP_CASTLE'];E=json5.load(open(J+'enemyData_ThosePeople.json'))
WD=json5.load(open(J+'weaponData_ThosePeople.json'));ID=json5.load(open(J+'itemData_ThosePeople.json'))
W=json.load(open(C+'weapon.json'));IT=json.load(open(C+'item.json'));CH=json.load(open(C+'character.json'));A=json.load(open(C+'achievement.json'))
M=json.load(open(R+'data/vs/cv/map.json'));U=json.load(open(R+'data/vs/dlc/unlocks.json'))['cv']['rows']
def ko(k):v=I2.get(k);return v.get('ko') if isinstance(v,dict) else None
def en(e):   # 정확한 키만 (TP_ 떼면 본편 이름으로 잘못 감) · 없으면 게임 영문 이름
    v=ko(f'enemiesLang/{{{e}}}bName')
    if v:return v
    c='TP_'+e.replace('TP_BOSS_','')
    if c in CH:return cn(c)
    x=E.get(e);x=x[0] if isinstance(x,list) and x else (x or {})
    return (x.get('bName')+' ❓') if isinstance(x,dict) and x.get('bName') else e
BI=json.load(open(R+'data/vs/items.json'))
def wn(w):v=W.get(w) or IT.get(w);return ((v or {}).get('ko') or {}).get('name') or (BI.get(w) or {}).get('n') or w
def cn(c):v=CH.get(c,{}).get('ko',{});return ' '.join(x for x in (v.get('charName'),v.get('surname')) if x) or c
BZ={'Entrance':'입구','Forest':'숲','Library':'도서관','Aqueduct':'수로','Gallery':'화랑','Alchemy':'연금술 실험실','Tower':'탑','Underground':'지하','Chapel':'예배당',None:'(공통)'}
# 1) 구역별 분 단위 적 · 보스 · 이벤트
waves={}
for x in S[1:]:
    b=BZ.get(x.get('biome'),x.get('biome'));waves.setdefault(b,[]).append({'m':x.get('minute'),'en':[en(e) for e in x.get('enemies',[])],'boss':[en(e) for e in x.get('bosses',[])],'ev':[(e.get('eventType'),en(str(e.get('moreY','')))) for e in x.get('events',[])]})
# 2) 보스 (지도 위치 · 떨굼 · 체력 · 이 보스를 조건으로 쓰는 해금)
bk=collections.defaultdict(list)
for u in U:
    for c in A[u['id']]['raw'].get('UnlockConditions') or []:
        for e in c.get('RequiredEnemyTypes') or []:bk[e].append(u['n'])
boss=[]
for b in M['bosses']:
    eid='TP_BOSS_'+b['k'];e=E.get(eid) or {}
    e0=e[0] if isinstance(e,list) and e else e
    boss.append({'no':b['no'],'id':eid,'n':b['n'],'drop':wn(b['drop']) if b.get('drop') else None,'pos':b['pos'],'hp':e0.get('maxHp') if isinstance(e0,dict) else None,'unlock':bk.get(eid,[])})
# 3) 진화표 (기본 → 진화 · 필요한 패시브)
evo=[]
for k,v in W.items():
    r=v['raw']
    if r.get('evoInto'):evo.append({'w':wn(k),'id':k,'to':wn(r['evoInto']),'need':[wn(x) for x in r.get('evoSynergy') or []]})
# 4) 줍는 것 (하트 리프레시 등 · 조건 아이템)
pick=[]
for k in ('TP_HEART_REFRESH','TP_KARMA_COIN','TP_MIRROR_OF_TRUTH'):
    r=ID.get(k,{});pick.append({'id':k,'n':wn(k),'desc':r.get('description'),'tips':r.get('tips'),'rarity':r.get('rarity'),'req':r.get('requires') or r.get('requiresItem') or r.get('requiresRelic')})
# 5) 해금별 참고 (보스 · 아이템 · 무기 · 캐릭터)
ref={}
for u in U:
    rs=[]
    for c in A[u['id']]['raw'].get('UnlockConditions') or []:
        t=c.get('AchievementUnlockType');x={'t':t}
        if c.get('RequiredEnemyTypes'):x['boss']=[en(e) for e in c['RequiredEnemyTypes']]
        if c.get('RequiredItems'):x['items']=[wn(i) for i in c['RequiredItems']]
        if c.get('RequiredWeapons'):x['weap']=[wn(i) for i in c['RequiredWeapons']]
        if c.get('RequiredCharacterType'):x['char']=[cn(i) for i in ([c['RequiredCharacterType']] if isinstance(c['RequiredCharacterType'],str) else c['RequiredCharacterType'])]
        for f in ('RequiredSurvivedSeconds','RequiredLevel','RequiredNumEnemiesKilled','RequiredNumberOfItems','RequiredDamage'):
            if c.get(f):x[f]=c[f]
        rs.append(x)
    raw=A[u['id']]['raw'];ref[u['k']]={'n':u['n'],'c':rs,'req':{f:raw[f] for f in ('requiresChar','requiresItem','requiresStage','requiresWeapon','requiresRelic') if raw.get(f)}}
out={'waves':waves,'boss':boss,'evo':evo,'pick':pick,'unlock':ref}
json.dump(out,open(R+'data/vs/cv/ref.json','w'),ensure_ascii=False,separators=(',',':'))
# 검수 문서
L=['# 🦇 OTC 검수용 소스 정리 (12/6 · 게임 데이터 기준)','','## 보스 31 (지도 번호 · 떨굼 · 이 보스가 조건인 해금 #)']
for b in boss:L.append(f"- {b['no']}. {b['n']}"+(f" → 🎁 {b['drop']}" if b['drop'] else '')+(f" · 해금 #{', #'.join(map(str,b['unlock']))}" if b['unlock'] else ''))
L+=['','## 진화표 (기본 + 패시브 → 진화)']+[f"- {e['w']} + {' · '.join(e['need']) or '없음'} → {e['to']}" for e in evo]
L+=['','## 줍는 것 (7개 찾기 해금)']+[f"- {p['n']}: {p['desc']} · {p['tips']} · 희귀도 {p['rarity']}" for p in pick]
L+=['','## 구역별 시간표 (분 · 보스 등장만)']
for b,ws in waves.items():
    bs=[f"{w['m']}분 {'·'.join(w['boss'])}" for w in ws if w['boss']]
    if bs:L.append(f"- {b}: "+' / '.join(bs))
open('/tmp/cvref.md','w').write('\n'.join(L)+'\n')
print(len(boss),len(evo),len(pick),len(ref),{k:len(v) for k,v in waves.items()})
