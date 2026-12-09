# 캐슬바니아(OTC) 지도 데이터 → data/vs/cv/map.json + assets/vs/cv/* (11/30)
# 입력: /tmp/otc/c2/new.json (C:\vs_rip\CastleDracula.zip 의 tp_castledraculanew 번들 · /home/claude/otcwork/cstage.py)
#       /tmp/otc/mapfull.jpg (dynamic\sprites\MapTP_Full.png) · /tmp/otc/out/{i,e,c} (otcwork/spr.py·icons.py) · /tmp/otc/i2.json · /tmp/cards/cards/thosepeople
# 보스 번호 1~31 = 위키 지도 순서 (참고) · 잠금(블랙 디스크/켜켜히 쌓인 비밀)은 게임 데이터 requiresItem
import json,re,shutil,os
from PIL import Image,ImageEnhance
R='/home/claude/luckeys-lab.github.io/';A=R+'assets/vs/cv/'
L=json.load(open('/tmp/otc/c2/new.json'));I2=json.load(open('/tmp/otc/i2.json'))
C='/tmp/cards/cards/thosepeople/';W=json.load(open(C+'weapon.json'));IT=json.load(open(C+'item.json'));CH=json.load(open(C+'character.json'))
items=json.load(open(R+'data/vs/items.json'))
WX,WY=1132*0.32,572*0.32   # 11/30: 타일 1칸 = 0.32 · 지도 그림 1px = 1칸 (벽 데이터로 확인)
def pos(x,y):return [round(x/WX*100,2),round(-y/WY*100,2)]
# 바탕: 본편 지도처럼 살짝 어둡게 (11/28 럭키: 감마 살짝 · 채도)
im=Image.open('/tmp/otc/mapfull.jpg').convert('RGB')
im=ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(0.82)).enhance(0.7)
im=im.resize((im.width*2,im.height*2),Image.NEAREST);im.save(A+'castle.jpg',quality=82)
def ko_e(k):
    v=(I2.get('enemiesLang/{%s}bName'%k) or {}).get('ko')
    if v:return v
    c='TP_'+k.replace('TP_BOSS_','')   # 비밀 캐릭터 보스 = 캐릭터 이름
    if c in CH:return ' '.join(x for x in [CH[c]['ko'].get('charName'),CH[c]['ko'].get('surname')] if x)
    return k
newit={}
def addw(k):
    if k in items and items[k].get('i'):return k
    src=W.get(k) or IT.get(k)
    if not src:return None
    fn=k.lower()+'.png'
    if os.path.exists('/tmp/otc/out/i/'+fn):shutil.copy('/tmp/otc/out/i/'+fn,A+'i/'+fn)
    t='유물' if 'RELIC' in k else '스킬' if k in W else '아이템'
    newit[k]={'n':src['ko'].get('name') or src['raw']['name'],'t':t,'d':src['ko'].get('description',''),'i':'/assets/vs/cv/i/'+fn}
    return k
PH={'TP_RELIC_BLACK_DISK':1,'TP_RELIC_TELEPORT5':1,'TP_RELIC_PILEOFSECRETS':2}
pins=[]
for x in L:
    b=re.sub(r' \(\d+\)','',x['n']);pr=x['pr'];ph=PH.get(pr.get('requiresItem'),0)
    if b=='CFF':
        c=pr['cffCharacterType'];fn=c.lower()+'.png';shutil.copy('/tmp/otc/out/c/'+fn,A+'c/'+fn)
        nm=' '.join(v for v in [CH[c]['ko'].get('charName'),CH[c]['ko'].get('surname')] if v)
        pins.append({'k':'cof','t':'CVC_'+c,'n':nm,'i':'/assets/vs/cv/c/'+fn,'pos':pos(x['x'],x['y']),'ph':ph})
        newit['CVC_'+c]={'n':'⚰️ '+nm,'t':'관 · 캐슬바니아','d':CH[c]['ko'].get('description',''),'i':'/assets/vs/cv/c/'+fn}
    elif b=='RELIC':
        k=addw(pr['type']);pins.append({'k':'rel','t':k,'n':newit.get(k,items.get(k,{})).get('n',k),'pos':pos(x['x'],x['y']),'ph':ph})
    elif b=='Yellow':
        k={'GOLD':'GOLD','SILVER':'SILVER','LEFT':'LEFT','RIGHT':'RIGHT'}[x['so'][1]]
        pins.append({'k':'yel','t':k,'n':items[k]['n'],'pos':pos(x['x'],x['y']),'ph':ph})
    elif b=='Weapon':
        k=addw(x['so'][1]);
        if k:pins.append({'k':'w','t':k,'n':(newit.get(k) or items.get(k))['n'],'pos':pos(x['x'],x['y']),'ph':ph})
    elif b=='PlayerStart':pins.append({'k':'st','pos':pos(x['x'],x['y']),'ph':0})
    elif b=='CYCLEGATE':pins.append({'k':'gate','n':'순간이동 포탈','pos':pos(x['x'],x['y']),'ph':0})
# 보스 (번호 = 위키 지도 순서 · 위치 = 게임 데이터)
ORD=['STONEROSE','BEHEMOTH','GIANTBAT','GIANTMEDUSAHEAD','SLOGRA','DOPPLEGANGER','PUPPETMASTER','GERGOTH','PARANOIA','BLACKMORE','ZEPHYR','ABBADON','BRACHYURA','DEATH','JIANGSHI','ELIGOR','KEREMET','BEELZEBUB','CREATURE','MENACE','STELLA','CARMILLA','MUMMY','GALAMOTH','LEGION','SUCCUBUS','OLROX','WALTER','JOACHIM','TREANT','SOLEIL']   # 12/10 제이: 번호 = 추천 라운드 순 (옛 위키 순 → data/vs/cv/bossno.json)
EXTRA={'SLOGRA':['GAIBON'],'STELLA':['LORETTA']}
SP={}
for x in L:
    if x['n'].startswith('BossSpawn'):SP[x['pr']['enemyType'].replace('TP_BOSS_','')]=x
arena={'DOPPLEGANGER':'DopplegangerSpawn','LEGION':'LegionSpawn','BEELZEBUB':'BeelzebubSpawn','DEATH':'Cutscene'}
for k,n in arena.items():
    o=next(x for x in L if x['n']==n);SP[k]={'x':o['x'],'y':o['y'],'pr':{}}
PHN={'BEELZEBUB':1,'LEGION':1,'DEATH':0}
DROP={'GIANTBAT':'TP_RELIC_TELEPORT1','PUPPETMASTER':'TP_RELIC_TELEPORT2','PARANOIA':'TP_RELIC_TELEPORT3','ABBADON':'TP_RELIC_TELEPORT4','MENACE':'TP_RELIC_TELEPORT5','ELIGOR':'TP_RELIC_TELEPORT6','DEATH':'TP_RELIC_BLACK_DISK'}
E=json.load(open('/tmp/otc/json/enemyData_ThosePeople.json'))
bosses=[]
for i,k in enumerate(ORD,1):
    s=SP[k];ph=PHN.get(k,PH.get(s['pr'].get('requiresItem'),0))
    ids=[k]+EXTRA.get(k,[]);nm=' & '.join(ko_e('TP_BOSS_'+j) for j in ids)
    fn='tp_boss_'+k.lower()+'.png'
    if os.path.exists('/tmp/otc/out/e/'+fn):shutil.copy('/tmp/otc/out/e/'+fn,A+'e/'+fn)
    ic='/assets/vs/cv/e/'+fn if os.path.exists(A+'e/'+fn) else None
    dr=DROP.get(k);drk=addw(dr) if dr else None
    ex=E.get('TP_BOSS_'+k);ex=ex[0] if isinstance(ex,list) else ex or {}
    bd=(ko_e('TP_BOSS_'+k) and (I2.get('enemiesLang/{TP_BOSS_%s}bDesc'%k) or {}).get('ko')) or ''
    key='CVB_'+k
    newit[key]={'n':nm,'t':f'보스 #{i} · 캐슬바니아','d':bd,'i':ic,'p':('🔒 블랙 디스크 후' if ph==1 else '🔒 켜켜히 쌓인 비밀 후' if ph==2 else '언제든')+(' · 🎁 '+(newit.get(drk) or items[drk])['n'] if drk else '')}
    bosses.append({'no':i,'k':k,'t':key,'n':nm,'i':ic,'ph':ph,'drop':drk,'pos':pos(s['x'],s['y'])})
# 드라큘라 관 = 탑 꼭대기 왕좌의 방 (리히터로 · 관 데이터 없음 = 이벤트) · 위치 = Cutscene
cs=next(x for x in L if x['n']=='Cutscene');fn='tp_dracula.png';shutil.copy('/tmp/otc/out/c/'+fn,A+'c/'+fn)
newit['CVC_TP_DRACULA']={'n':'⚰️ 블라드 테페스 드라큘라','t':'관 · 캐슬바니아 · 왕좌의 방','d':'리히터 벨몬드로 탑 꼭대기 왕좌의 방에 들어가면 나오는 세 번째 관 · 열면 데스와 싸움 → 이기면 엔딩 + 블랙 디스크','i':'/assets/vs/cv/c/'+fn}
pins.append({'k':'cof','t':'CVC_TP_DRACULA','n':'블라드 테페스 드라큘라','i':'/assets/vs/cv/c/'+fn,'pos':pos(cs['x']+2.5,cs['y']-1.5),'ph':0})
for v in newit.values():   # 게임 번역의 \n 글자 → 띄어쓰기 (11/30 게고스 카드)
    for f in ('d','n','t'):
        if isinstance(v.get(f),str):v[f]=re.sub(r'\s+',' ',v[f].replace('\\n',' ')).strip()
items.update(newit)
json.dump(items,open(R+'data/vs/items.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
json.dump({'img':'/assets/vs/cv/castle.jpg','w':im.width,'h':im.height,'pins':pins,'bosses':bosses},open(R+'data/vs/cv/map.json','w'),ensure_ascii=False,indent=0)
print('pins',len(pins),'bosses',len(bosses),'new items',len(newit),[b['n'] for b in bosses if not b['i']])
