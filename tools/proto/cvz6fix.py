# 🦇 12/20 제이: 화면 4구역(데이터 z5) 오른쪽 건물 = 4번 포탈에서 길 없음 → 화면 6구역(데이터 z7)
#  보스 16 엘리고르 → 27 올록스 → 15 강시 (아래에서 올라가는 순) · 템 DOMINION · TP_DOMINUS2 · ARMADIO 도 같이
#  벽 데이터(/tmp/otc) 없이 손으로 찍은 길 (원본 성 그림 좌표 px · castle.jpg 2264x1144)
#  엘리고르 = 비스트 게이트(🌀6)를 주는 보스 → 처음엔 🌀5 거대 뱀 쪽에서 초록 미로로 걸어옴 · 강시·올록스 = 🌀6
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
R=Path(__file__).resolve().parents[2];D=R/'data/vs/cv'
BG=Image.open(R/'assets/vs/cv/castle.jpg').convert('RGB');W,H=BG.size
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',24,index=1)
FS=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
M=json.loads((D/'map.json').read_text(encoding='utf-8'));B={b['no']:b for b in M['bosses']}
def ab(pos):return (pos[0]/100*W,pos[1]/100*H)
G6=(1847,990);MAZE=(1405,1098)
TRUNK=[G6,(1847,1013),(1890,1013),(1890,875),(2110,875),(2110,758)]   # 🌀6 → 초록 미로 → 오른쪽 건물 가운데 통로
P16=[MAZE,(1812,1098),(1812,1013),(1890,1013),(1890,875),(2110,875),(2110,758),ab(B[16]['pos'])]
P27=TRUNK+[(2010,758),ab(B[27]['pos'])]
P15=TRUNK+[ab(B[16]['pos']),ab(B[15]['pos'])]
ROUTES={16:(P16,'출발 · 포탈 5 거대 뱀 쪽에서 걸어서'),27:(P27,'출발 · 포탈 6'),15:(P15,'출발 · 포탈 6')}
MOVE_B=[16,27,15];MOVE_P=['DOMINION','TP_DOMINUS2','ARMADIO']

def line(d,L,wid=6):
    d.line(L,fill=(0,0,0),width=wid+5,joint='curve');d.line(L,fill=(255,214,90),width=wid,joint='curve')
    for a,c in zip(L,L[1:]):
        n=max(1,int(((c[0]-a[0])**2+(c[1]-a[1])**2)**.5//14))
        for k in range(0,n,2):d.line([(a[0]+(c[0]-a[0])*k/n,a[1]+(c[1]-a[1])*k/n),(a[0]+(c[0]-a[0])*(k+1)/n,a[1]+(c[1]-a[1])*(k+1)/n)],fill=(240,120,30),width=3)
def start(d,x,y,t,f=F):d.ellipse((x-11,y-11,x+11,y+11),fill=(60,140,255),outline=(255,255,255),width=3);d.text((x-20,y+14),t,font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
def target(d,x,y,lab,f=F,imh=9999,imw=9999):
    d.rectangle((x-30,y-30,x+30,y+30),outline=(20,30,60),width=9);d.rectangle((x-30,y-30,x+30,y+30),outline=(120,210,255),width=5);d.rectangle((x-24,y-24,x+24,y+24),outline=(255,255,255),width=2)
    tw=d.textlength(lab,font=f);lx=min(max(4,x-tw/2),imw-tw-6);ly=y+34 if y+70<imh else y-70
    d.text((lx,ly),lab,font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))

# ① 팝업 · 비밀 공략 확대 그림 (g_bNN · cvguide.py 와 같은 모양)
ga=json.loads((D/'gauto.json').read_text(encoding='utf-8'))
for no,(P,sn) in ROUTES.items():
    pad,sc=110,2;xs=[p[0] for p in P];ys=[p[1] for p in P]
    box=(int(max(0,min(xs)-pad)),int(max(0,min(ys)-pad)),int(min(W,max(xs)+pad)),int(min(H,max(ys)+pad)))
    im=BG.crop(box).resize(((box[2]-box[0])*sc,(box[3]-box[1])*sc),Image.NEAREST);im=ImageEnhance.Brightness(im).enhance(2.2);d=ImageDraw.Draw(im)
    tr=lambda p:((p[0]-box[0])*sc,(p[1]-box[1])*sc);L=[tr(p) for p in P]
    line(d,L);start(d,*L[0],sn);x,y=L[-1];target(d,x,y,f'#{no} '+B[no]['n'],imh=im.height,imw=im.width)
    if im.width>1200:im=im.resize((1200,int(im.height*1200/im.width)),Image.LANCZOS)
    out=f'/assets/vs/cv/g/g_b{no}.jpg';im.save(R/out.lstrip('/'),quality=85);ga[str(no)]=out;print(out,im.size)
(D/'gauto.json').write_text(json.dumps(ga,ensure_ascii=False),encoding='utf-8')

# ② zones7.json
Z=json.loads((D/'zones7.json').read_text(encoding='utf-8'))
z5=next(z for z in Z['zones'] if z['z']==5);z7=next(z for z in Z['zones'] if z['z']==7)
z5['bosses']=[b for b in z5['bosses'] if b not in MOVE_B];z7['bosses']=MOVE_B+[b for b in z7['bosses'] if b not in MOVE_B]
z5['items']=[i for i in z5['items'] if i not in MOVE_P];z7['items']=z7['items']+[i for i in MOVE_P if i not in z7['items']]
(D/'zones7.json').write_text(json.dumps(Z,ensure_ascii=False,indent=1),encoding='utf-8')

# ③ zmap.json + 구역 지도 그림 (z5 = 건물 어둡게 · z7 = 위로 넓혀서 건물 포함)
ZM=json.loads((D/'zmap.json').read_text(encoding='utf-8'));m5=ZM['zones'][4];m7=ZM['zones'][6]
def toabs(z,p):b=z['box'];return (b[0]+p[0]/100*(b[2]-b[0]),b[1]+p[1]/100*(b[3]-b[1]))
def rel(box,a):return [round((a[0]-box[0])/(box[2]-box[0])*100,2),round((a[1]-box[1])/(box[3]-box[1])*100,2)]
BLD=(1965,280,2250,868)   # 오른쪽 건물 (원본 px)
# z5
im5=Image.open(R/m5['img'].lstrip('/')).convert('RGB');b5,k5=m5['box'],m5['k']
pb=(max(BLD[0],b5[0]),max(BLD[1],b5[1]),min(BLD[2]+14,b5[2]),min(BLD[3],b5[3]))
pc=BG.crop(pb);pc=Image.blend(pc,Image.new('RGB',pc.size,(0,0,0)),0.6).resize((int((pb[2]-pb[0])*k5),int((pb[3]-pb[1])*k5)),Image.NEAREST)
im5.paste(pc,(int((pb[0]-b5[0])*k5),int((pb[1]-b5[1])*k5)));im5.save(R/m5['img'].lstrip('/'),quality=86)
mp=[p for p in m5['pins'] if p.get('t') in MOVE_P]
m5['bosses']=[b for b in m5['bosses'] if b['no'] not in MOVE_B];m5['pins']=[p for p in m5['pins'] if p.get('t') not in MOVE_P]
m5['order']=[o for o in m5['order'] if not ((o[0]=='b' and o[1] in MOVE_B) or (o[0]=='p' and o[1] in MOVE_P))]
# z7
ob,ok=m7['box'],m7['k'];nb=[ob[0],BLD[1]-10,max(ob[2],BLD[2]+14),ob[3]];nk=max(1,min(3,1100/(nb[2]-nb[0])))
base=BG.crop(tuple(nb));base=Image.blend(base,Image.new('RGB',base.size,(0,0,0)),0.6)
bc=BG.crop(BLD);base.paste(Image.blend(bc,Image.new('RGB',bc.size,(0,0,0)),0.15),(BLD[0]-nb[0],BLD[1]-nb[1]))
base=base.resize((int((nb[2]-nb[0])*nk),int((nb[3]-nb[1])*nk)),Image.NEAREST)
old=Image.open(R/m7['img'].lstrip('/')).convert('RGB');old=old.resize((int((ob[2]-ob[0])*nk),int((ob[3]-ob[1])*nk)),Image.NEAREST)
base.paste(old,(int((ob[0]-nb[0])*nk),int((ob[1]-nb[1])*nk)))
d=ImageDraw.Draw(base);T=lambda p:((p[0]-nb[0])*nk,(p[1]-nb[1])*nk)
d.rectangle([T((BLD[0],BLD[1])),T((BLD[2],BLD[3]))],outline=(255,126,199),width=3)
clean=base.copy()
for P in (P16[:3],TRUNK,P27[-3:],P15[-2:]):line(d,[T(p) for p in P],7)
base.save(R/m7['img'].lstrip('/'),quality=86)
oldpins=[dict(p,pos=rel(nb,toabs(m7,p['pos']))) for p in m7['pins']]+[dict(p,pos=rel(nb,toabs(m5,p['pos']))) for p in mp]
m7.update({'box':nb,'k':nk,'w':base.width,'h':base.height,'gates':[dict(g,pos=rel(nb,toabs(m7,g['pos']))) for g in m7['gates']],
  'bosses':[{'no':x,'pos':rel(nb,ab(B[x]['pos']))} for x in MOVE_B]+[dict(b,pos=rel(nb,toabs(m7,b['pos']))) for b in m7['bosses'] if b['no'] not in MOVE_B],
  'pins':oldpins,'order':[['b',x] for x in MOVE_B]+[o for o in m7['order'] if not (o[0]=='b' and o[1] in MOVE_B)]+[['p',t] for t in MOVE_P]})
# z7 다른 보스 해금 그림(z7_b23 …)도 박스가 바뀌었으니 다시 · 16 · 15 해금 공략 그림 새로
for x in (16,15):
    P,sn=ROUTES[x];im2=clean.copy();d2=ImageDraw.Draw(im2);L=[T(p) for p in P];line(d2,L,7);start(d2,*L[0],sn,FS)
    bx,by=L[-1];target(d2,bx,by,f"{x}. {B[x]['n']}",FS,im2.height,im2.width);im2.save(R/f'assets/vs/cv/u/z7_b{x:02d}.jpg',quality=84)
for f in ('z5_b15.jpg','z5_b16.jpg'):
    p=R/'assets/vs/cv/u'/f
    if p.exists():p.unlink()
(D/'zmap.json').write_text(json.dumps(ZM,ensure_ascii=False),encoding='utf-8')
print('z7',nb,base.size)
