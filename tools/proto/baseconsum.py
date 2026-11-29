# 본편 소모품 카드 + 빠진 설명 채우기 → data/vs/items.json (python3 -I · 11/29)
import json,os,UnityPy
R='/home/claude/luckeys-lab.github.io';C='/tmp/cards/cards/base/'
items=json.load(open(R+'/data/vs/items.json',encoding='utf-8'))
W=json.load(open(C+'weapon.json'));I=json.load(open(C+'item.json'))
n=0
I2={};cur=None;inl=False
for line in open('/mnt/user-data/uploads/C:--vs_rip/AssetRipper_export_20261127_110646/ExportedProject/Assets/Resources/I2Languages.asset',encoding='utf-8'):
    if line.startswith('    - Term: '):cur=line[12:].strip();I2[cur]=[];inl=False;continue
    if cur is None or not cur.startswith('weaponLang/'):continue
    if line.startswith('      Languages:'):inl=True;continue
    if inl:
        if line.startswith('      - '):
            v=line[8:].rstrip('\n')
            if len(v)>1 and v[0]==v[-1] and v[0] in "'\"":v=v[1:-1].replace("''","'")
            I2[cur].append(v)
        else:inl=False
for k in W:
    t=I2.get('weaponLang/{%s}description'%k,[])
    if k in items and not items[k].get('d') and len(t)>11 and t[11]:items[k]['d']=t[11].replace('\\n',' ');n+=1
for k,v in W.items():   # 설명 빠진 스킬 → 게임 문구
    if k in items and not items[k].get('d') and v.get('ko',{}).get('description'):items[k]['d']=v['ko']['description'];n+=1
CONS=['GEM','COIN','COINBAG1','COINBAG2','COINBAGMAX','TREASURE','ROSARY','NFT','SORBETTO','OROLOGION','VACUUM','ROAST','CLOVER','GILDED','PICKUP_REROLL_DICE','GOLDFINGER','SV_DRAFT1','BONUS_FROZENSOUL']
idx={}
for o in UnityPy.load('/mnt/user-data/uploads/Vampire Survivors/VampireSurvivors_Data/resources.assets').objects:
    if o.type.name=='Sprite':
        s=o.read()
        try:t=s.m_RD.texture.read().m_Name
        except Exception:continue
        idx[(t,s.m_Name)]=s
for k in CONS:
    v=I[k];ko=v.get('ko',{});fr=(v['raw'].get('frameName') or '').replace('.png','');p=None
    tx=v['raw'].get('texture');sp=idx.get((tx,fr))
    if sp:
        p=f'/assets/vs/i/{fr}.png'
        if not os.path.exists(R+p):im=sp.image;bb=im.getbbox();(im.crop(bb) if bb else im).save(R+p,optimize=True)
    d=ko.get('description','');d='' if '#ERROR' in d else d
    items[k]={**items.get(k,{}),'n':ko.get('name',k),'t':'소모품','d':d,**({'p':ko['tips']} if ko.get('tips') else {}),**({'i':p} if p else {})}
json.dump(items,open(R+'/data/vs/items.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('d 채움',n,'소모품',len(CONS),[k for k in CONS if not items[k].get('i')])
