# 12/7 럭키: OTC 구역 = 게임 SoftBounds 칸(44.8 × 44.8) · 들어가려면 필요한 게이트(KeyToUnlock) 기준 → data/vs/cv/zones.json (python3 -I)
# 보스 분류: 🏰 일반(지도 자리 고정) · ⏱️ 필드(구역 시간표 웨이브) · 🎭 이벤트(특정 조건에서만)
import json,math
R='/home/claude/luckeys-lab.github.io/';D=R+'data/vs/'
L=json.load(open('/tmp/otc/c2/new.json'));M=json.load(open(D+'cv/map.json'));REF=json.load(open(D+'cv/ref.json'))
U=json.load(open(D+'dlc/unlocks.json'))['cv']['rows'];A=json.load(open('/tmp/cards/cards/thosepeople/achievement.json'))
WX,WY=1132*0.32,572*0.32;CS=44.8;NC,NR=math.ceil(WX/CS),math.ceil(WY/CS)
BZ={'Entrance':'입구','Forest':'숲','Library':'도서관','Aqueduct':'수로','Gallery':'화랑','Alchemy':'연금술 실험실','Tower':'탑','Underground':'지하','Chapel':'예배당'}
KEYS=[None,'TP_RELIC_TELEPORT1','TP_RELIC_TELEPORT2','TP_RELIC_TELEPORT3','TP_RELIC_TELEPORT4','TP_RELIC_TELEPORT5','TP_RELIC_TELEPORT6','TP_RELIC_BLACK_DISK']
IT=json.load(open(D+'items.json'))
def I_n(k):return (IT.get(k) or {}).get('n',k)
KN={None:'시작 (게이트 없이)','TP_RELIC_TELEPORT1':'종마 게이트','TP_RELIC_TELEPORT2':'스콜피온 게이트','TP_RELIC_TELEPORT3':'카프라 게이트','TP_RELIC_TELEPORT4':'킹스 게이트','TP_RELIC_TELEPORT5':'거대 뱀 게이트','TP_RELIC_TELEPORT6':'비스트 게이트','TP_RELIC_BLACK_DISK':'블랙 디스크'}
# 구역 = 보스 번호 순서로 "게이트 → 다음 게이트" (12/7 제이) · 게임 SoftBounds 칸은 경계라 칸 나누기엔 안 씀
SEG=[(1,3),(4,7),(8,9),(10,13),(14,14),(15,17),(18,21),(22,23),(24,31)]
EV={'DEATH':'🧛 리히터로만 · 왕좌의 방 · 이기면 엔딩 + 블랙 디스크 (럭키)'}
B={b['no']:b for b in M['bosses']}
zones=[]
for i,(a_,b_) in enumerate(SEG,1):
    ns=list(range(a_,b_+1));last=B[b_];dr=last.get('drop')
    zones.append({'z':i,'bosses':ns,'drop':dr,'ph':max(B[n]['ph'] for n in ns),'cof':[],'items':[],'ul':[],
      'kn':(I_n(dr) if dr else ('에필로그 · 블랙 디스크 후' if B[b_]['ph']==1 else '에필로그 · 켜켜히 쌓인 비밀 후'))})
bz_={n:z['z'] for z in zones for n in z['bosses']}
bcls={n:{'c':'event' if B[n]['k'] in EV else 'normal','why':EV.get(B[n]['k'],''),'z':bz_[n]} for n in B}
def near(pos,ph):
    best=None
    for n,b in B.items():
        if b['ph']>ph:continue
        d=(b['pos'][0]-pos[0])**2+(b['pos'][1]-pos[1])**2*0.25
        if best is None or d<best[0]:best=(d,n)
    return bz_[best[1]]
for p_ in M['pins']:
    if p_['k'] in('st','gate'):continue
    z={'CVC_TP_LEON':1}.get(p_['t']) or near(p_['pos'],p_.get('ph',0));zones[z-1]['cof' if p_['k']=='cof' else 'items'].append(p_['t'])
bz={'TP_BOSS_'+b['k']:bz_[n] for n,b in B.items()}
iz={}
for zz in zones:
    for t in zz['items']:iz[t]=zz['z']
    for t in zz['cof']:iz[t.replace('CVC_','')]=zz['z']
    if zz['drop']:iz[zz['drop']]=zz['z']
GATE=set(z['drop'] for z in zones if z['drop'])
for u in U:
    zs=set()
    for c in A[u['id']]['raw'].get('UnlockConditions') or []:
        for e in c.get('RequiredEnemyTypes') or []:
            if e in bz:zs.add(bz[e])
        for i_ in (c.get('RequiredItems') or [])+(c.get('RequiredWeapons') or []):
            if i_ in GATE and len(A[u['id']]['raw'].get('UnlockConditions') or [])>1:continue   # 게이트·블랙 디스크가 '먼저 필요'로만 걸린 건 위치 아님
            if i_ in iz:zs.add(iz[i_])
    r=A[u['id']]['raw']
    if 'Coffin' in u['id'] and r.get('characterToUnlock') in iz:zs.add(iz[r['characterToUnlock']])
    for z in sorted(zs):zones[z-1]['ul'].append(u['k'])
# ⏱️ 필드 보스 = 구역 시간표 웨이브 보스 (게임 stageData · 적 id로 해금 연결)
import json5
SD=json5.load(open('/tmp/otc/json/stageData_ThosePeople.json'))['TP_CASTLE'];I2=json.load(open('/tmp/otc/i2.json'))
def ename(e):
    v=I2.get(f'enemiesLang/{{{e}}}bName');return v.get('ko') if isinstance(v,dict) and v.get('ko') else {'TP_BOSS_MALPHAS':'말파스'}.get(e,e)
fb={}
for w in SD[1:]:
    for e in w.get('bosses',[]):fb.setdefault(e,{}).setdefault(BZ.get(w.get('biome'),'모든 구역'),[]).append(w.get('minute'))
mapb={'TP_BOSS_'+b['k'] for b in M['bosses']}
field=[]
for e,wh in fb.items():
    ul=[u['n'] for u in U if any(e in (c.get('RequiredEnemyTypes') or []) for c in A[u['id']]['raw'].get('UnlockConditions') or [])]
    field.append({'id':e,'n':ename(e),'where':[[bi,sorted(set(ms))] for bi,ms in wh.items()],'ul':ul,'onmap':e in mapb})
out={'zones':zones,'bcls':bcls,'field':field}
json.dump(out,open(D+'cv/zones.json','w'),ensure_ascii=False,separators=(',',':'))
for z in zones:print(z['z'],z['kn'],'보스',z['bosses'],'관',z['cof'],'템',z['items'],'해금',len(z['ul']))
print('field',[(f['n'],f['ul']) for f in field])
