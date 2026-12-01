# 관·유물 해금 줄용 작은 확대 그림 → assets/vs/map/c/<해금id>.png · data/vs/base_crops.json (python3 -I)
import json,os
from PIL import Image,ImageDraw,ImageEnhance
R='/home/claude/luckeys-lab.github.io'
BUN={'FOREST':'forest','LIBRARY':'library','WAREHOUSE':'plant2','TOWER':'tower','CHAPEL':'chapel','SINKING':'water','GREENACRES':'02greenacres','RASH':'rash','MACHINE':'machine','STAGEX':'stage5wip','WHITEOUT':'whiteout','EX_LYCAEUM':'lycaeum','COOP':'coop','SPAZIE':'space','CARLOCART':'carlocart','LABORRATORY':'laborratory','EX_WESTWOODS':'westwoods','BATCOUNTRY':'forest_batcountry','ASTRALSTAIR':'astralstair','EX_MAZERELLA':'mazerella','TOWERBRIDGE':'towerbridge','DEVILROOM':'devilroom'}
items=json.load(open(R+'/data/vs/items.json'));BU=json.load(open(R+'/data/vs/base_unlocks.json'));CO=json.load(open(R+'/data/vs/base_cond.json'))['cond']
os.makedirs(R+'/assets/vs/map/c',exist_ok=True)
COF=Image.open(R+'/assets/vs/i/coffin.png').convert('RGBA')
T=[]
for i,st in enumerate(['FOREST','LIBRARY','WAREHOUSE','TOWER','CHAPEL'],1):T.append(('FindCoffinStage%d'%i,st,'CFF'))
for u in BU:
    if not u['id'].startswith(('Find','Obtain')):continue
    for it in CO.get(u['id'],{}).get('items',[]):
        if not it.startswith('RELIC_'):continue
        for st,b in BUN.items():
            L=json.load(open(f'/tmp/{b}_L.json'))
            if any(o['t']==it for o in L):T.append((u['id'],st,it))
T=[x+(False,) for x in T]+[('MaFaiPianooo','LIBRARY','Piano',True)]
T+=[('BreakMazerellaWall','EX_MAZERELLA','EX_17COLOSSUS_BURIED',False),('BatDragonsCount2','FOREST','BatDragonSpawn',False),('BringMeBackThere','TOWER','UNO',False),('PureHeart','CHAPEL','REVIVAL',False)]   # 12/1 비밀 자리 (맵 물체 이름표 · 제이 확인)
T+=[('FindAParmAegis','COOP','PARMA',False),('FindKaromasMana','EX_WESTWOODS','DOMINION',False),('FindAnArmaDio','EX_MAZERELLA','ARMADIO',False)]   # 12/1 바닥 장비 해금 (게임 맵 데이터)   # 🤫 피아노 비밀 = 반전 도서관 (반전 = 180도 회전)
out={}
for uid,st,t,inv in T:
    b=BUN[st];L=json.load(open(f'/tmp/{b}_L.json'));G=json.load(open(f'/tmp/{b}.png.json'))
    o=next(o for o in L if o['t']==t)
    BG=Image.open(f'/tmp/{b}.png').convert('RGB');P=G['P']
    x=((o['px']/100/0.32)-G['x0'])*P;y=((G['y1']+1)+o['py']/100/0.32)*P
    hw,hh=14*P,9*P   # 목표 주변 가로 28칸 · 세로 18칸
    tiled=bool(o['xm'] or o['ym'])
    if tiled:   # 반복 맵 = 조각을 3×3으로 이어 붙여서 가장자리도 자연스럽게
        W,H=BG.size;big=Image.new('RGB',(W*3,H*3))
        for gx in range(3):
            for gy in range(3):big.paste(BG,(gx*W,gy*H))
        BG,x,y=big,x+W,y+H
    cr=BG.crop((int(x-hw),int(y-hh),int(x+hw),int(y+hh)))
    cr=ImageEnhance.Color(ImageEnhance.Brightness(cr).enhance(0.85)).enhance(0.75)
    s=480/cr.width;cr=cr.resize((480,int(cr.height*s)),Image.NEAREST if s>=1 else Image.LANCZOS).convert('RGBA')
    D=ImageDraw.Draw(cr);cx,cy=cr.width//2,cr.height//2
    D.ellipse((cx-30,cy-30,cx+30,cy+30),outline=(255,225,77) if t=='CFF' else (77,255,136) if t.startswith('RELIC_') else (190,140,255),width=4)
    if inv:cr=cr.rotate(180)
    ic=COF if t=='CFF' else Image.open(R+items[t]['i']).convert('RGBA') if t in items and items[t].get('i') else None
    if ic:k=max(1,40//max(ic.size));ic=ic.resize((ic.width*k,ic.height*k),Image.NEAREST);cr.alpha_composite(ic,(cx-ic.width//2,cy-ic.height//2))
    fn=f'/assets/vs/map/c/{uid}.png';cr.convert('RGB').quantize(128).save(R+fn,optimize=True)
    out[uid]={'img':fn,'st':st}
json.dump(out,open(R+'/data/vs/base_crops.json','w'),ensure_ascii=False)
print(len(out),sorted(out))
