import json,numpy as np,collections
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
C='/tmp/cards/cards/thosepeople/';R='/home/claude/luckeys-lab.github.io/data/vs/cv/'   # 12/10 실행: python3 -I tools/proto/cvrounds.py → tools/proto/cv_rounds.md
A=json.load(open(C+'achievement.json'));CH=json.load(open(C+'character.json'));WP=json.load(open(C+'weapon.json'));IT=json.load(open(C+'item.json'))
M=json.load(open(R+'map.json'));lab=np.load('/tmp/otc/c2/z7lab.npy');H,W=lab.shape
AN={k:i+1 for i,k in enumerate(A)}
def cn(c):v=CH.get(c);return v['ko'].get('charName',c) if v else c
def wn(w):v=WP.get(w);return (v.get('ko',{}).get('name') or v['raw']['name']) if v else w
def zone(p):
    r,c=min(H-1,int(p[1]/100*H)),min(W-1,int(p[0]/100*W));z=int(lab[r,c])
    if z:return z
    for d in range(1,60):
        s=lab[max(0,r-d):r+d+1,max(0,c-d):c+d+1];s=s[s>0]
        if len(s):return int(np.bincount(s).argmax())
START=dict((v['raw']['startingWeapon'],k) for k,v in CH.items())
SW={k:v['raw']['startingWeapon'] for k,v in CH.items()}
EF={k:v['raw'].get('evolvesFrom') for k,v in WP.items()}
# 보스
BOSS={}
for b in M['bosses']:
    t=b['t'][4:];BOSS['TP_BOSS_'+t]=b;b['z']=zone(b['pos'])
BOSS['TP_BOSS_GAIBON']=BOSS['TP_BOSS_SLOGRA']
PH={0:None,1:'TP_RELIC_BLACK_DISK',2:'TP_RELIC_PILEOFSECRETS'}
PINS=[p for p in M['pins'] if p['k'] in('w','rel','cof','yel')]
for p in PINS:p['z']=zone(p['pos'])
COF={p['t'][4:]:p for p in PINS if p['k']=='cof'}
CVBDROP={'TP_EARTH1':2,'TP_ICE1':13,'TP_WIND1':11,'TP_ELEC1':19,'TP_ACID1':17,'TP_EVIL1':23,'TP_HOLY1':15}   # 12/10 새 번호
NO={b['no']:k for k,b in BOSS.items()}
BDROP={w:NO[n] for w,n in CVBDROP.items()}
GATEITEM={'TP_HEART_REFRESH':1,'TP_KARMA_COIN':2,'TP_MIRROR_OF_TRUTH':3,'TP_NEUTRON_BOMB':4}
# 12/10 제이: 구역 조건 = data/vs/cv/zones7.json need 하나 · 빠진 캐릭터 = data/vs/dlc/extra_cond.json 하나 (gen.py 와 같은 파일)
Z7=json.load(open(R+'zones7.json'))['zones'];XC=json.load(open('/home/claude/luckeys-lab.github.io/data/vs/dlc/extra_cond.json'))
GK={'T%d'%i:'TP_RELIC_TELEPORT%d'%i for i in range(1,7)}
def zones(S):return {z['z'] for z in Z7 if all(GK[n] in S['rel'] for n in z['need'])}
def phok(S,ph):return ph==0 or PH[ph] in S['rel']
def bossok(S,bt):
    b=BOSS.get(bt)
    if not b:return False
    if b['t']=='CVB_DEATH':return b['z'] in zones(S) and set(XC['cv-TP_Relic_BlackDisk']['chars'])<=S['ch']
    return b['z'] in zones(S) and phok(S,b['ph'])
CLOCK={'TP_HEADS_WEAPON','TP_GEARS_WEAPON','TP_PENDULUM_WEAPON','TP_ELEVATOR_WEAPON'}
def pinok(S,p):return p['z'] in zones(S) and phok(S,p['ph']) and (p.get('t') not in CLOCK or 'TP_RELIC_TELEPORT5' in S['rel'])
FIELDW={p['t']:p for p in PINS if p['k']=='w'}
def wuse(S,w):   # 기본 무기 손에 넣기
    if w in S['w']:return True
    if any(SW.get(c)==w for c in S['ch']):return True
    if w in BDROP and bossok(S,BDROP[w]):return True
    p=FIELDW.get(w);return bool(p and pinok(S,p))
def wget(S,w):   # 진화 포함
    if WP.get(w,{}).get('raw',{}).get('isEvolution') or EF.get(w):
        f=EF.get(w) or []
        return all(wget(S,x) for x in f) if len(f)>1 else any(wget(S,x) for x in f)
    return wuse(S,w)
WHERE={}
def cond(S,k):
    r=A[k]['raw'];loc=[];who=None
    if r.get('requiresItem') and r['requiresItem'] not in S['rel']:return None
    if r.get('requiresChar') or k.startswith('CompleteAdv'):return None
    cs=r.get('UnlockConditions') or []
    if not [c for c in cs if c]:
        if k.startswith('TP_Weapon_WEAPON'):
            w=r['weaponToUnlock']
            if not wuse(S,w):return None
            return ([],next((c for c in sorted(S['ch']) if SW.get(c)==w),None) if w not in S['w'] else None)
        if k=='TP_Selector_FamiliarForge':
            p=FIELDW['TP_FAMILIARFORGE'];return ([p],None) if pinok(S,p) else None
        if k=='TP_Maria_unlock':return ([],None) if set(XC['cv-TP_Maria_unlock']['chars'])<=S['ch'] else None
        return None
    for c in cs:
        t=c.get('AchievementUnlockType')
        if t=='FindItems':
            for i in c['RequiredItems']:
                if i not in S['rel'] and i not in S['gain']:return None
        elif t=='PlayXCharacter':
            if c['RequiredCharacterType'] not in S['ch']:return None
            who=c['RequiredCharacterType']
        elif t in('SurviveXSeconds','KillXNumberOfEnemiesInRun'):pass
        elif t in('HaveLeveledWeaponToSpecificLevel','HaveLeveledWeaponToSpecificLevelOrEvolved'):
            for w in c['RequiredWeapons']:
                if not wuse(S,w):return None
                if w not in S['w'] and not FIELDW.get(w):who=who or next((c for c in sorted(S['ch']) if SW.get(c)==w),None)
                if FIELDW.get(w) and w not in S['w'] and not any(SW.get(x)==w for x in S['ch']):loc.append(FIELDW[w])
            for w in c.get('RequiredEvolvedWeapons',[]):
                if not wget(S,w):return None
        elif t=='KillBossTypesInRun':
            for b in c['RequiredEnemyTypes']:
                if not bossok(S,b):return None
                loc.append(BOSS[b])
        elif t=='HaveOpenedCoffinForXCharacter':
            p=COF.get(c['RequiredCharacterType'])
            if not p or not pinok(S,p):return None
            loc.append(p)
        elif t=='FindXNumberOfItems':
            if 'TP_RELIC_TELEPORT%d'%GATEITEM[c['RequiredItems'][0]] not in S['rel']:return None
        elif t in('FindWeapons','CollectedWeapons'):
            for w in c['RequiredWeapons']:
                if not wget(S,w):return None
        else:return None
    return (loc,who)
SEC=json.load(open(C+'secret.json'))
RID=[r for r in json.load(open('/home/claude/luckeys-lab.github.io/data/vs/dlc/pages.json'))['cv']['sec'] if r['kind']=='riddle']
MEGA={'tp_olroxmega':'TP_OLROX','tp_deathmega':'TP_DEATH','tp_draculamega':'TP_DRACULA','tp_elizabethmega':'TP_ELIZABETH'}
def secok(S,r):
    if 'TP_RELIC_PILEOFSECRETS' not in S['rel']:return False
    if r['id'] in MEGA:return MEGA[r['id']] in S['ch']
    if r['id']=='tp_chaos':return all(x['id'] in sdone for x in RID if x['id']!='tp_chaos')
    return True
sdone=set()
S={'ch':set(),'w':set(),'rel':set(),'gain':set(),'kill':set()}
done=set();rounds=[]
for rn in range(1,30):
    acts=[]
    # 보스 처치 (해금 아니어도 길목)
    for bt,b in BOSS.items():
        if b['t'] in S['kill'] or bt=='TP_BOSS_GAIBON':continue
        if bossok(S,bt):acts.append(('boss',b))
    for p in PINS:
        if p['k'] in('w','yel','rel') and ('pin',p['t'],p['pos'][0]) not in S['kill'] and pinok(S,p):acts.append(('pin',p))
    for k in A:
        if k in done or A[k]['raw'].get('relicToUnlock'):continue
        x=cond(S,k)
        if x is not None:acts.append(('ach',k,x))
    for r in RID:
        if r['id'] not in sdone and secok(S,r):acts.append(('sec',r))
    if not acts:break
    # 적용
    new={'ch':set(),'w':set(),'rel':set()}
    for a in acts:
        if a[0]=='boss':
            S['kill'].add(a[1]['t'])
            if a[1].get('drop'):new['rel'].add(a[1]['drop'])
        elif a[0]=='pin':
            S['kill'].add(('pin',a[1]['t'],a[1]['pos'][0]))
            if a[1]['k']=='rel':new['rel'].add(a[1]['t'])
        elif a[0]=='sec':
            sdone.add(a[1]['id']);c=SEC.get(a[1]['id'],{}).get('raw',{}).get('characterToUnlock')
            if c:new['ch'].add(c)
        else:
            k=a[1];done.add(k);r=A[k]['raw']
            if r.get('characterToUnlock'):new['ch'].add(r['characterToUnlock'])
            if r.get('weaponToUnlock'):new['w'].add(r['weaponToUnlock'])
    # 위치 미상 유물 (블랙 디스크 → 교본·비밀 / 비밀 → 돌)
    if 'TP_RELIC_BLACK_DISK' in S['rel']:
        for x in('TP_RELIC_LIBRARIAN','TP_RELIC_PILEOFSECRETS'):
            if x not in S['rel']:new['rel'].add(x);acts.append(('relq',x))
    if 'TP_RELIC_PILEOFSECRETS' in S['rel'] and 'TP_RELIC_STONES' not in S['rel']:new['rel'].add('TP_RELIC_STONES');acts.append(('relq','TP_RELIC_STONES'))
    for k in new:S[k]|=new[k]
    rounds.append((rn,acts,new))
json.dump({'rounds':[(rn,[[a[0],a[1]['t'] if a[0] in('boss','pin') else (a[1]['id'] if a[0]=='sec' else a[1])] for a in acts]) for rn,acts,new in rounds]},open('/tmp/rd/rounds.json','w'),ensure_ascii=False)
for rn,acts,new in rounds:
    print('=== 라운드',rn,len(acts),'| 새:',[cn(c) for c in new['ch']],[wn(w) for w in new['w']],[IT.get(r,{}).get('ko',{}).get('name',r) for r in new['rel']])
left=[k for k in A if k not in done and not A[k]['raw'].get('relicToUnlock')]
print('남음',[(AN[k],A[k]['ko']['description'][:30]) for k in left])
print('관',{k:(p['z'],p['ph']) for k,p in COF.items()})

# ---- 문서 ----
walk=~np.load('/tmp/otc/c2/walls.npy')
idx=-np.ones((H,W),int);cells=np.argwhere(walk);idx[walk]=np.arange(len(cells))
rr=[];cc=[]
for dr,dc in((0,1),(1,0)):
    a=walk[:H-dr,:W-dc]&walk[dr:,dc:];y,x=np.nonzero(a);rr+=list(idx[y,x]);cc+=list(idx[y+dr,x+dc])
G=coo_matrix((np.ones(len(rr)),(rr,cc)),shape=(len(cells),)*2).tocsr()
def cell(p):
    r,c=int(p[1]/100*H),int(p[0]/100*W)
    for d in range(40):
        sub=walk[max(0,r-d):r+d+1,max(0,c-d):c+d+1]
        if sub.any():
            ys,xs=np.nonzero(sub);k=np.argmin(abs(ys+max(0,r-d)-r)+abs(xs+max(0,c-d)-c));return idx[ys[k]+max(0,r-d),xs[k]+max(0,c-d)]
GI={0:(8.57,63.71),1:(31.1,58.57),2:(27.47,19.23),3:(61.31,56.19),4:(85.69,25.7),5:(41.17,93.01),6:(81.63,86.72)}
st=[p for p in M['pins'] if p['k']=='st'][0]['pos']
def desc(k):return '%d. %s'%(AN[k],A[k]['ko']['description'].strip())
def rew(k):
    r=A[k]['raw'];o=[]
    if r.get('characterToUnlock'):o.append('👤 '+cn(r['characterToUnlock']))
    if r.get('weaponToUnlock'):o.append('🗡️ '+wn(r['weaponToUnlock']))
    return ' · '.join(o)
def ro(n):
    c=ord(n[-1])-0xAC00
    if 0<=c<11172 and c%28 and c%28!=8:return n+'으로'
    return n+'로'
IC={'w':'🎁','yel':'🟡','rel':'💠','cof':'⚰️'}
S2={'rel':set()}
L=['# 🦇 캐슬 추천 해금 라운드 (자동 계산 · 검수용)','','- 라운드 = 지금 열린 것 전부 한 바퀴 → 새로 열린 것으로 다음 라운드','- 길 순서 = 시작 위치에서 실제 걷는 길로 가까운 순 (열린 포탈 순간이동 포함) · 기준일 뿐 · 같은 캐릭터로 한 판에 묶이거나 가는 길에 있으면 살짝 돌아가도 됨','- 구역 조건 = data/vs/cv/zones7.json need (1·2구역 처음부터 · 게이트 n → n+2구역 · 거대 뱀 → 7구역) · ⚫ 블랙 디스크 / 📜 비밀 단계는 게임 데이터\n- 보스 번호 = 12/10 새 번호 (이 라운드에서 처음 잡는 순 · data/vs/cv/bossno.json)','- 보스 드랍 무기는 그 판에서 주워 쓸 수 있는 걸로 침','- 빠진 캐릭터(데스 = 리히터로 · 19번 = 샤노아·쥬스트) = data/vs/dlc/extra_cond.json','- 🤫 비밀 수수께끼 54개 = 게임 데이터엔 풀이 조건이 없음 → 📚 비밀 얻은 다음 라운드에 한꺼번에 · 메가 4개는 원래 캐릭터 다음 · 카오스는 맨 끝\n- 비밀·교본 위치는 데이터에 없음 → 블랙 디스크 다음 라운드에 얻는 걸로 둠','']
relnow=set()
for rn,acts,new in rounds:
    have={0}|{int(r[-1]) for r in relnow if r.startswith('TP_RELIC_TELEPORT')}
    stops={}
    play=[];sec=[]
    for a in acts:
        if a[0]=='boss':
            b=a[1];key=('b',b['no']);stops.setdefault(key,{'pos':b['pos'],'t':'👹 %d %s'%(b['no'],b['n'])+(' → 💠 '+IT.get(b['drop'],{}).get('ko',{}).get('name',b['drop']) if b.get('drop') else ''),'a':[]})
        elif a[0]=='pin':
            p=a[1];stops.setdefault(('p',p['t'],p['pos'][0]),{'pos':p['pos'],'t':IC[p['k']]+' '+p['n'],'a':[]})
        elif a[0]=='sec':sec.append('🧩 '+a[1]['d'].strip()+' → '+' · '.join(x for x in a[1]['rw'] if x!='게임 효과(모드)'))
        elif a[0]=='relq':play.append('💠 '+IT.get(a[1],{}).get('ko',{}).get('name',a[1])+' (위치 미상)')
        else:
            k,(loc,who)=a[1],a[2]
            line=desc(k)+(' → '+rew(k) if rew(k) else '')+(' 〔👤 '+ro(cn(who))+'〕' if who else '')
            if loc:
                l=loc[0]
                key=('b',l['no']) if 'no' in l else ('p',l['t'],l['pos'][0])
                stops.setdefault(key,{'pos':l['pos'],'t':('👹 %d %s'%(l['no'],l['n'])) if 'no' in l else IC[l['k']]+' '+l['n'],'a':[]})['a'].append(line)
            else:play.append(line)
    ks=list(stops);pts=[cell(st)]+[cell(stops[k]['pos']) for k in ks]+[cell(GI[g]) for g in range(7)]
    D=dijkstra(G,indices=pts,directed=False)[:,pts];n=len(ks);GS=1+n
    cur=0;left=set(range(n));order=[]
    while left:
        def cost(j):
            c=D[cur,1+j];g=min(D[cur,GS+h] for h in have);return min(c,g+min(D[GS+h,1+j] for h in have))
        j=min(left,key=cost);left.remove(j);order.append(j);cur=1+j
    L.append('## 라운드 %d'%rn);L.append('')
    if order:
        L.append('**🗺️ 길 순서**')
        for i,j in enumerate(order,1):
            s=stops[ks[j]];z=zone(s['pos'])
            L.append('%d. %s  `%d구역`'%(i,s['t'],z))
            for x in s['a']:L.append('   - 🔓 '+x)
    if play:
        L.append('');L.append('**🎮 플레이 과제 (어디서든)**')
        for x in sorted(play):L.append('- '+x)
    if sec:
        L.append('');L.append('**🤫 비밀 수수께끼 (📚 켜켜이 쌓인 비밀 필요)**')
        for x in sec:L.append('- '+x)
    nn=[cn(c) for c in new['ch']]+[wn(w) for w in new['w']]
    L.append('');L.append('➡️ 새로 열림: '+(' · '.join(nn) or '-')+(' · 💠 '+' · '.join(IT.get(r,{}).get('ko',{}).get('name',r) for r in new['rel']) if new['rel'] else ''));L.append('')
    relnow|=new['rel']
L.append('## 계산이 안 된 것');L.append('')
for k in left_ if False else [k for k in A if k not in done and not A[k]['raw'].get('relicToUnlock')]:L.append('- '+desc(k))
open('/home/claude/luckeys-lab.github.io/tools/proto/cv_rounds.md','w').write('\n'.join(L))
