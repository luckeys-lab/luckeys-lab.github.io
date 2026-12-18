# 12/17 제이: 1.17 "비거스 디스커스" 반영 (python3 -I · 새 립 F:\yuhwa\rip\rip_Unity 2026-12-17)
# 본편 데이터(TextAsset) + I2 한국어 → items · evo_rows · evo_recipes · base_unlocks · secrets · base_chars · dlc/pages(문스펠 주문)
# 여러 번 돌려도 같은 결과 (있으면 덮어씀)
import json,json5
from pathlib import Path
R=Path('/home/claude/luckeys-lab.github.io');D=R/'data/vs'
RIP='/mnt/user-data/uploads/F:--yuhwa/rip/rip_Unity/AssetRipper_export_20261217_105308/ExportedProject/Assets/'
L=lambda p:json5.load(open(RIP+p,encoding='utf-8-sig'))
W=L('TextAsset/WEAPON_DATA.json');C=L('TextAsset/CHARACTER_DATA.json');I=L('TextAsset/ITEM_DATA.json');AR=L('TextAsset/ARCANA_DATA.txt')
# I2 (한국어 = 11번째)
I2={};cur=None;inl=False
for line in open(RIP+'Resources/I2Languages.asset',encoding='utf-8'):
    if line.startswith('    - Term: '):cur=line[12:].strip();I2[cur]=[];inl=False;continue
    if cur is None:continue
    if line.startswith('      Languages:'):inl=True;continue
    if inl:
        if line.startswith('      - '):
            v=line[8:].rstrip('\n')
            if len(v)>1 and v[0]==v[-1] and v[0] in "'\"":v=v[1:-1].replace("''","'")
            I2[cur].append(v)
        else:inl=False
I2L={k.lower():v for k,v in I2.items()}
def T(fam,k,f,lang=11):
    v=I2.get(f'{fam}/{{{k}}}{f}') or I2L.get(f'{fam}/{{{k}}}{f}'.lower())
    return (v[lang] if v and len(v)>lang and v[lang] else (v[0] if v else '')).replace('\\n',' ').strip()
J=lambda p:json.loads((D/p).read_text(encoding='utf-8'))
def S(p,o):(D/p).write_text(json.dumps(o,ensure_ascii=False,separators=(',',':')) if p=='items.json' else json.dumps(o,ensure_ascii=False,indent=1 if p=='base_unlocks.json' else 0),encoding='utf-8')
items=J('items.json')
NEW='🆕 1.17'
# ── 무기 · 진화 · 선물 ──
WK={'EX_HAMMER1':('스킬',None),'EX_HAMMER2':('진화 스킬',None),'EX_CANNON1':('스킬',None),'EX_CANNON2':('진화 스킬',None),
    'EX_VERGAMENA1':('스킬',None),'EX_VERGAMENA2':('진화 스킬',None)}
for k in ['EX_AMIMIC1','EX_AMIMIC2','EX_AMIMIC3','EX_AMIMIC4','EX_AMIMIC5']:WK[k]=('패시브',None)
for k,(t,_) in WK.items():
    r=W[k][0];o=items.get(k,{})
    o.update({'n':T('weaponLang',k,'name') or r.get('name'),'t':t,'d':T('weaponLang',k,'description'),'p':T('weaponLang',k,'tips'),'v117':1})
    o.setdefault('i','/assets/vs/i/'+r.get('frameName','')) if r.get('frameName') else None
    items[k]=o
EVO=[(['EX_HAMMER1','PARMA'],'EX_HAMMER2'),(['EX_CANNON1','POWER'],'EX_CANNON2'),(['EX_VERGAMENA1','TETRAFORCE'],'EX_VERGAMENA2')]
for p,t in EVO:
    items[p[0]]['ev']=[[p,t]];items[p[0]]['e']=f"{items[p[0]]['n']} + {items[p[1]]['n']} → {items[t]['n']}"
    items[t]['f']=[f"{items[p[0]]['n']} + {items[p[1]]['n']}"];items[t]['ux']=['✨ 진화하면 해금','']
    ev=items[p[1]].setdefault('ev',[])
    if [p,t] not in [x[:2] for x in ev]:ev.append([p,t])
for k in ['EX_AMIMIC2','EX_AMIMIC3','EX_AMIMIC4','EX_AMIMIC5']:items[k]['ux']=['🎁 아미믹에서 나옴','']
# ── 유물 ──
for k in ['RELIC_ANTIPYRETIC','RELIC_JET','RELIC_MAP_BD','RELIC_MPSHOUT']:
    r=I[k];r=r[0] if isinstance(r,list) else r;o=items.get(k,{})
    o.update({'n':T('itemLang',k,'name'),'t':'유물','d':T('itemLang',k,'description'),'v117':1});o.setdefault('i','/assets/vs/i/'+r.get('frameName',''))
    items[k]=o
# ── 다크아나 3 ──
for a in (29,36,37):
    k=f'ARCANA_{a}';o=items.get(k,{})
    o.update({'n':T('arcanaLang',str(a),'name'),'t':'아르카나','d':T('arcanaLang',str(a),'description'),'v117':1,'i':f'/assets/vs/i/arc_{a:02d}.png'});items[k]=o
# ── 캐릭터 4 ──
CH={'AMBERBORNE':'amberborne','CANNONE':'cannone','EX_BARONHUSKER':'ex_baronhusker','EX_SEFIROTTO':'ex_sefirotto'}
ST=('maxHp','armor','regen','moveSpeed','power','area','speed','duration','amount','cooldown','luck','growth','greed','curse','magnet','revivals','rerolls','skips','banish')
BCH=J('base_chars.json');have={c['id'] for c in BCH}
UN={'AMBERBORNE':'비거스 디스커스에서 20분 동안 생존하세요.','CANNONE':'가네톤을 진화시키세요.','EX_BARONHUSKER':'🔒 까마귀에게 옥수수를 먹이세요.','EX_SEFIROTTO':'🔒 비거스 디스커스 게임에서 트리스테베레 경, 체스트엘로, 시코바를 처치하세요.'}
for k,sl in CH.items():
    r=C[k][0];nm=' '.join(x for x in (T('characterLang',k,'charName'),T('characterLang',k,'surname')) if x).strip()
    sw=r.get('startingWeapon');swn=items.get(sw,{}).get('n','') if sw and sw!='VOID' else ''
    items['CH_'+k]={**items.get('CH_'+k,{}),'n':nm,'t':'캐릭터','d':T('characterLang',k,'description'),'s':swn,'si':items.get(sw,{}).get('i'),'sw':sw if swn else None,'l':f'/vs/base/c/{sl}.html','v117':1}
    c={'id':k,'ko':nm,'blog':nm,'grp':'extra','desc':T('characterLang',k,'description'),'start':sw,'stats':{f:r[f] for f in ST if f in r},'price':r.get('price'),'skins':[s.get('name') or s.get('skinType') for s in r.get('skins') or []],'img':None,'un':UN[k],'tip':'','secret':UN[k].startswith('🔒'),'v117':1}
    if k in have:BCH=[c if x['id']==k else x for x in BCH]
    else:BCH.append(c)
S('base_chars.json',BCH)
S('items.json',items)
# ── 진화 줄 ──
ER=J('evo_rows.json');RC=J('evo_recipes.json')
for p,t in EVO:
    if not any(e['to']==t for e in ER):ER.append({'g':'EXTRA','parts':p,'to':t})
    if not any(x[1]==t for x in RC):RC.append([p,t])
S('evo_rows.json',ER);S('evo_recipes.json',RC)
# ── 해금 12 ──
BU=J('base_unlocks.json');gi=max(u['gi'] for u in BU)
A=[('FindManyGildedClovers','금박 클로버 40개를 찾으세요.',['스테이지 비거스 디스커스'],'발견','누적','find',10,[['b-FindMilkyWayMap']]),
   ('FindMPShout','비거스 디스커스에서 MP 샤우트를 찾으세요.',['유물 MP 샤우트'],'발견','한판','find',110,[['b-FindManyGildedClovers']]),
   ('GetMartHelloToLevel7','마트-헬로를 레벨 7까지 올리세요.',['스킬 마트-헬로'],'성장','한판','skill',30,[['b-FindManyGildedClovers']]),
   ('EvolveMartHello','마트-헬로를 진화시키세요.',['골드 500'],'진화','한판','skill',30,[['b-GetMartHelloToLevel7']]),
   ('Survive20minutesInScutum','비거스 디스커스에서 20분 동안 생존하세요.',['캐릭터 앰버본'],'생존','한판','survive',120,[['b-FindManyGildedClovers']]),
   ('FindAmimic','비거스 디스커스에서 아미믹을 찾으세요.',['스킬 아미믹'],'발견','한판','find',110,[['b-FindManyGildedClovers']]),
   ('FindAntipyretic','탐욕의 벽에 큰 피해를 입혀 안티파이레틱을 찾으세요.',['유물 해열제'],'특수','한판','special',230,[['b-FindManyGildedClovers']]),
   ('Defeat1000SelfDestructEnemies','자폭하는 적 1999마리를 처치하세요.',['스킬 가네톤'],'처치 수','누적','kill',10,[]),
   ('EvolveGarneton','가네톤을 진화시키세요.',['캐릭터 칸노네 라돈나'],'진화','한판','skill',30,[['b-Defeat1000SelfDestructEnemies']]),
   ('Dark_14Amberborne','앰버본으로 30초 동안 무적 상태를 유지하세요.',['아르카나 '+items['ARCANA_36']['n']],'특수','한판','special',430,[['b-Survive20minutesInScutum'],['b-ObtainDarkasso']]),
   ('Dark_07Cannone','캐노네 라도나의 시간차 폭발로 누적 1000000 피해를 입히세요.',['아르카나 '+items['ARCANA_29']['n']],'특수','누적','special',430,[['b-EvolveGarneton'],['b-ObtainDarkasso']]),
   ('Dark_15Challenge','문고라이트에서 유령의 보물고를 찾아 1000000코인을 털어내세요.',['아르카나 '+items['ARCANA_37']['n']],'특수','한판','special',430,[['b-ObtainDarkasso']])]
CH_OF={'Survive20minutesInScutum':[],'Dark_14Amberborne':['앰버본'],'Dark_07Cannone':['칸노네 라돈나']}
ids={u['id'] for u in BU}
for aid,tx,rw,ty,md,cat,od,nd in A:
    u={'id':aid,'text':tx,'text_fix':tx,'reward':rw,'type':ty,'mode':md,'char':CH_OF.get(aid,[]),'group':'추가','need':nd,'cat':cat,'gi':0,'ord':od,'v117':1}
    if aid in ids:BU=[dict(u,gi=x['gi']) if x['id']==aid else x for x in BU]
    else:gi+=1;u['gi']=gi;BU.append(u)
# 박쥐 드래곤: 1.17부터 광기의 숲 지정 (한글 문구는 옛날 그대로) · 우유 정령: 새 우유(MILK2)도 셈
for u in BU:
    if u['id']=='DefeatBatDragons':u['text_fix']='광기의 숲에서 박쥐 드래곤을 처치하세요.';u['v117c']='광기의 숲 박쥐 드래곤만 인정 (1.17)'
S('base_unlocks.json',BU)
# ── 비밀 · 주문 ──
SEC=J('secrets.json');base=SEC[0]['rows'];sid={r['id'] for r in base}
NS=[('FeedTheCrows','riddle','까마귀에게 옥수수를 먹이세요.',['캐릭터 허스커'],''),
    ('TrioChallenge','riddle','비거스 디스커스 게임에서 트리스테베레 경, 체스트엘로, 시코바를 처치하세요.',['캐릭터 리얼 트리오','스킬 베르가메나'],''),
    ('KillBatDragonScutum','riddle','비거스 디스커스에서 박쥐 드래곤을 처치하세요.',['유물 카오스 제트'],''),
    ('IHaveAveryGreatFriend','spell','',['스테이지 비거스 디스커스'],'ihaveaverygreatfriend'),
    ('TreasureFound','spell','',['스킬 아미믹'],'treasurefound'),
    ('LostInTheMaize','spell','',['캐릭터 허스커'],'lostinthemaize'),
    ('ThorTretteste','spell','',['캐릭터 리얼 트리오','스킬 베르가메나'],'thortretteste'),
    ('Ambranata','spell','',['캐릭터 앰버본'],'ambranata'),
    ('FollesFolly','spell','',['유물 해열제'],'follesfolly'),
    ('orraClI','spell','',['아르카나 '+items['ARCANA_29']['n']],'orracli'),
    ('aznarepmeTaL','spell','',['아르카나 '+items['ARCANA_36']['n']],'aznarepmetal'),
    ('olovaiDlI','spell','',['아르카나 '+items['ARCANA_37']['n']],'olovaidli')]
for i,(k,kd,d,rw,sp) in enumerate(NS):
    r={'id':k,'kind':kd,'d':d,'rw':rw,'spell':sp,'v117':1}
    if k in sid:base[:]=[r if x['id']==k else x for x in base]
    else:base.append(r)
for r in base:
    if r['id']=='BatDragonsCount2':r['d']='일 몰리제에서 박쥐 드래곤을 처치하세요.';r['v117c']='일 몰리제 박쥐 드래곤 (1.17 · 전에는 아무 박쥐 드래곤 2마리)'
S('secrets.json',SEC)
# ── 문스펠 주문 5 (dlc/pages.json · 1.17에 새로 들어감) ──
P=J('dlc/pages.json');ms=P['ms']['sec'];mid={r['id'] for r in ms}
nm=lambda k:items[k]['n']
MS=[('ThirdTreasure',['스킬 '+nm('DW_PEARLMAGATAMA')],'thirdtreasure'),('Suijin',['캐릭터 '+nm('DC_SPIRITOSO')],'suijin'),('Gesshin',['캐릭터 '+nm('DC_SPIRITOSA')],'gesshin'),
    ('SwordOfMoonlight',['캐릭터 '+nm('DC_GEKKOJIN'),'스킬 '+nm('DW_MS_LUNAR1_MIGHT'),'스킬 '+nm('DW_MS_LUNAR2_SIGHT'),'스킬 '+nm('DW_MS_LUNAR3_BIGHT')],'swordofmoonlight'),('ZoharModifier',['캐릭터 '+nm('DC_MEGAMIANG')],'zoharmodifier')]
for k,rw,sp in MS:
    r={'id':k,'kind':'spell','d':'','rw':rw,'spell':sp,'pile':False,'v117':1}
    if k in mid:ms[:]=[r if x['id']==k else x for x in ms]
    else:ms.append(r)
(D/'dlc/pages.json').write_text(json.dumps(P,ensure_ascii=False),encoding='utf-8')
print('ok',len(BU),len(base),len(ms),[items[k]['n'] for k in ('EX_HAMMER2','EX_CANNON2','EX_VERGAMENA2','CH_AMBERBORNE','CH_EX_SEFIROTTO','ARCANA_36')])

# ── 12/17 제이: 캐릭터 카드(팝업)에 능력치 · 본편 + DLC 전부 (cs = 기본값과 다른 것만 + 체력 · 이속) ──
DLCF={'bloodmoon':'Bloodmoon','chalcedony':'Chalcedony','emeralds':'Emeralds','firstblood':'FirstBlood','foscari':'Foscari','lemon':'Lemon','moonspell':'Moonspell','thosepeople':'ThosePeople'}
DEF={'maxHp':None,'armor':0,'regen':0,'moveSpeed':None,'power':1,'area':1,'speed':1,'duration':1,'amount':0,'cooldown':1,'luck':1,'growth':1,'greed':1,'curse':1,'magnet':0,'revivals':0,'rerolls':0,'skips':0,'banish':0,'charm':0,'shields':0,'defang':0}
def cs(r):
    o={}
    for f,d in DEF.items():
        v=r.get(f)
        if v is None:continue
        if d is None or abs(float(v)-d)>1e-9:o[f]=round(v,4) if isinstance(v,float) else v
    return o
items=J('items.json');n=0
for k,v in C.items():
    if 'CH_'+k in items:items['CH_'+k]['cs']=cs(v[0]);n+=1
for d,s in DLCF.items():
    try:CD=json5.load(open(RIP+f'BundledAssets/dlc/{d}/persistent/data/json/characterData_{s}.json',encoding='utf-8-sig'))
    except Exception as e:print('skip',d,e);continue
    for k,v in CD.items():
        for _p in ('DC_','CH_'):
            if _p+k in items and 'cs' not in items[_p+k]:items[_p+k]['cs']=cs(v[0] if isinstance(v,list) else v);n+=1
S('items.json',items);print('char stats',n)
# 그림 파일이 아직 없으면 i 빼기 (깨진 그림 대신 이름만)
items=J('items.json')
for k,v in items.items():
    if v.get('v117') and v.get('i') and not (R/v['i'].lstrip('/')).exists():v.pop('i')
    if v.get('v117') and v.get('si') and not (R/v['si'].lstrip('/')).exists():v.pop('si')
S('items.json',items)
# 12/17 제이: 디오라마 캐릭터 카드 = 시작 스킬 + 진화 (데이터에 있는데 비어 있었음) · 소개 글 \n 정리
items=J('items.json')
CD=json5.load(open(RIP+'BundledAssets/dlc/emeralds/persistent/data/json/characterData_Emeralds.json',encoding='utf-8-sig'))
for k,v in CD.items():
    o=items.get('CH_'+k)
    if not o:continue
    if o.get('d'):o['d']=o['d'].replace('\\n',' ').replace('\n',' ').strip()
    sw=v[0].get('startingWeapon');wk='ED_'+str(sw)
    if wk in items:o['sw']=wk;o['s']=items[wk]['n'];o['si']=items[wk].get('i')
S('items.json',items)
# ── 12/17 제이: 우화집 1.17 새 몹 9 (그림은 나중에) ──
EN=L('TextAsset/ENEMY_DATA.json');BB=J('base_bestiary.json');bid={x['id'] for x in BB}
for k,v in EN.items():
    v=v[0] if isinstance(v,list) else v
    if not v.get('bInclude') or k in bid:continue
    BB.append({'id':k,'i':None,'n':T('enemiesLang',k,'bName') or v.get('bName') or k,'en':T('enemiesLang',k,'bName',0),'d':T('enemiesLang',k,'bDesc').replace('\\n',' ').strip(),
      'hp':v.get('maxHp'),'pw':v.get('power'),'sp':v.get('speed'),'xp':v.get('xp'),'boss':'BOSS' in k,'hpxlv':'HP_x_Level' in (v.get('skills') or []),'idx':v.get('bIndex',999),
      'res':{x[4:]:v[x] for x in ('res_Freeze','res_Rosary','res_Debuffs','res_Defang') if v.get(x)},'v117':1})
BB.sort(key=lambda x:(x['idx'] if isinstance(x['idx'],(int,float)) else 999))
S('base_bestiary.json',BB);print('bestiary',len(BB))
for x in BB:
    p=f'/assets/vs/e/{x["id"].lower()}.png'
    if x.get('v117') and (R/p.lstrip('/')).exists():x['i']=p
S('base_bestiary.json',BB)
# 캐릭터 그림 (게임 원본 · vs_local_assets_character_*.bundle)
items=J('items.json');BCH=J('base_chars.json')
for k,sl in CH.items():
    p=f'/assets/vs/c/{sl}.png'
    if (R/p.lstrip('/')).exists():
        items['CH_'+k]['i']=p
        for c in BCH:
            if c['id']==k:c['img']=p
    sw=items['CH_'+k].get('sw')
    if sw and items.get(sw,{}).get('i'):items['CH_'+k]['si']=items[sw]['i']
S('items.json',items);S('base_chars.json',BCH)
# 컬렉션 (추가 칸)
BC=J('base_col.json');ex=BC['extra']
for g,ks in {'sk':['EX_HAMMER1','EX_HAMMER2','EX_CANNON1','EX_CANNON2','EX_VERGAMENA1','EX_VERGAMENA2'],'pa':['EX_AMIMIC1','EX_AMIMIC2','EX_AMIMIC3','EX_AMIMIC4','EX_AMIMIC5'],'ar':['ARCANA_29','ARCANA_36','ARCANA_37'],'re':['RELIC_ANTIPYRETIC','RELIC_JET','RELIC_MAP_BD','RELIC_MPSHOUT']}.items():
    for k in ks:
        if k not in ex[g]:ex[g].append(k)
S('base_col.json',BC)
# 🆕 새것 표시 목록 (다음 업데이트 때 VER 바꾸고 새로)
NEWK=['b-'+u['id'] for u in J('base_unlocks.json') if u.get('v117')]+['s-'+r['id'] for r in J('secrets.json')[0]['rows'] if r.get('v117')]+['s-'+r['id'] for r in J('dlc/pages.json')['ms']['sec'] if r.get('v117')]
NEWK+=[c['id'] for c in J('base_chars.json') if c.get('v117')]+['CH_'+c['id'] for c in J('base_chars.json') if c.get('v117')]
NEWK+=[k for k,v in J('items.json').items() if v.get('v117')]+[x['id'] for x in J('base_bestiary.json') if x.get('v117')]
(D/'new.json').write_text(json.dumps({'ver':'1.17','link':'/vs/update-1-17.html','keys':sorted(set(NEWK))},ensure_ascii=False),encoding='utf-8')
print('new',len(set(NEWK)))
# 🧭 추천 엔진 조건 (base_cond.json · 12/17 제이: 추천 해금에 1.17이 안 나옴)
BCd=J('base_cond.json');C0=BCd['cond'];BCd['stn']['EX_SCUTUM']='비거스 디스커스'
C0.update({'FindManyGildedClovers':{'items':['GILDED'],'kind':'누적'},
 'FindMPShout':{'stage':['EX_SCUTUM'],'items':['RELIC_MPSHOUT'],'kind':'한판'},
 'GetMartHelloToLevel7':{'stage':['EX_SCUTUM'],'weap':[['EX_HAMMER1',7]],'kind':'한판'},
 'EvolveMartHello':{'stage':['EX_SCUTUM'],'evo':['EX_HAMMER2'],'items':['EX_HAMMER2','PARMA'],'kind':'한판'},
 'Survive20minutesInScutum':{'stage':['EX_SCUTUM'],'sec':1200,'kind':'한판'},
 'FindAmimic':{'stage':['EX_SCUTUM'],'items':['EX_AMIMIC1'],'kind':'한판'},
 'FindAntipyretic':{'stage':['EX_SCUTUM'],'items':['RELIC_ANTIPYRETIC'],'kind':'한판'},
 'Defeat1000SelfDestructEnemies':{'kill':1999,'kind':'누적'},
 'EvolveGarneton':{'evo':['EX_CANNON2'],'weap':[['EX_CANNON1',8]],'items':['EX_CANNON2','POWER'],'kind':'한판'},
 'Dark_14Amberborne':{'kind':'특수'},'Dark_07Cannone':{'kind':'특수'},'Dark_15Challenge':{'kind':'특수'}})
S('base_cond.json',BCd)
