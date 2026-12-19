# 🗺️ 12/19 제이: 1.17 비밀·해금 확대 그림 (사이트 지도 그림에서 잘라 핀 표시) → assets/vs/map/c/<id>.png + data/vs/base_crops.json 에 합침
# 위치 = data/vs/base_map.json 핀 (게임 맵 데이터) · crops.py 는 /tmp 렌더가 필요해서 따로 만듦 (crops.py 다시 돌리면 이 스크립트도 다시 돌리기)
import json
from PIL import Image,ImageDraw,ImageEnhance,ImageFont
FT=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',13)
R='/home/claude/luckeys-lab.github.io'
M={m['k']:m for m in json.load(open(R+'/data/vs/base_map.json'))}
items=json.load(open(R+'/data/vs/items.json'))
def P(k,t,i=0):return [o['pos'] for o in M[k]['o'] if o['t']==t][i]
GOLD,RED,GRN,VIO=(255,225,77),(255,90,90),(77,255,136),(215,120,255)
# id, 스테이지, 가운데(%) , 반폭(%) , 반높이(%), [(pos, 색, 글자 or 아이템키)]
J=[
 ('TrioChallenge','EX_SCUTUM',(50.5,50),(21,50),[(P('EX_SCUTUM','BOSS_PIZZA_TRISTEVERE'),RED,'1'),(P('EX_SCUTUM','BOSS_PIZZA_CHESTELLO'),RED,'2'),(P('EX_SCUTUM','CourseStart'),GOLD,'출발'),(P('EX_SCUTUM','CourseEnd'),GOLD,'도착')]),
 ('KillBatDragonScutum','EX_SCUTUM',(65.6,62),(9,36),[(P('EX_SCUTUM','BatDragonSpawn'),VIO,'')]),
 ('FindAmimic','EX_SCUTUM',(65.6,50),(9,40),[(P('EX_SCUTUM','BOSS_PIZZA_CHESTELLO'),RED,'EX_AMIMIC1')]),
 ('FindAntipyretic','EX_SCUTUM',(65.6,30),(9,30),[(P('EX_SCUTUM','BOSS_MidasMedusas'),GRN,'RELIC_ANTIPYRETIC')]),
 ('Dark_15Challenge','SINKING',(61.8,48.3),(7,7),[(P('SINKING','TREASURY_PORTAL'),VIO,''),(P('SINKING','DOMINION'),GRN,'DOMINION')]),
]
def ic(k):
    it=items.get(k,{});return Image.open(R+it['i']).convert('RGBA') if it.get('i') else None
B=json.load(open(R+'/data/vs/base_crops.json'))
for uid,st,(cx,cy),(hw,hh),pins in J:
    m=M[st];BG=Image.open(R+m['img']).convert('RGB');W,H=BG.size
    x0,x1=max(0,(cx-hw)/100*W),min(W,(cx+hw)/100*W);y0,y1=max(0,(cy-hh)/100*H),min(H,(cy+hh)/100*H)
    cr=BG.crop((int(x0),int(y0),int(x1),int(y1)))
    cr=ImageEnhance.Color(ImageEnhance.Brightness(cr).enhance(0.85)).enhance(0.75)
    s=480/cr.width;cr=cr.resize((480,int(cr.height*s)),Image.LANCZOS).convert('RGBA');D=ImageDraw.Draw(cr)
    for (px,py),col,lab in pins:
        x=(px/100*W-int(x0))*s;y=(py/100*H-int(y0))*s;r=16
        D.ellipse((x-r-2,y-r-2,x+r+2,y+r+2),outline=(0,0,0),width=2);D.ellipse((x-r,y-r,x+r,y+r),outline=col,width=4)
        im=ic(lab) if lab in items else None
        if im:k=max(1,26//max(im.size));im=im.resize((im.width*k,im.height*k),Image.NEAREST);cr.alpha_composite(im,(int(x-im.width/2),int(y-im.height/2)))
        elif lab:
            tw=D.textlength(lab,font=FT);ly=y+r+2 if y+r+22<cr.height else y-r-22;lx=min(max(x,tw/2+5),cr.width-tw/2-5);D.rectangle((lx-tw/2-4,ly,lx+tw/2+4,ly+18),fill=(20,16,30));D.text((lx-tw/2,ly),lab,fill=col,font=FT)
    fn=f'/assets/vs/map/c/{uid}.png';cr.convert('RGB').quantize(128).save(R+fn)
    B[uid]={'img':fn,'st':st};print(uid,cr.size)
json.dump(B,open(R+'/data/vs/base_crops.json','w'),ensure_ascii=False)
