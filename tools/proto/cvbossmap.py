# 🦇 12/8 럭키: 캐슬 보스 처치 해금 공략 = 출발 포탈 → 보스 길 지도 조각 (원본 castle.jpg에서 잘라 확대 · dlc_rules 길 표시)
import json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2]
M=json.loads((R/'data/vs/cv/map.json').read_text(encoding='utf-8'))
BG=Image.open(R/'assets/vs/cv/castle.jpg').convert('RGB');W,H=BG.size
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
OUT=R/'assets/vs/cv/u';OUT.mkdir(exist_ok=True)
def px(p):return (p[0]*W/100,p[1]*H/100)
def make(no):
    b=[x for x in M['bosses'] if x['no']==no][0];rt=[r for r in M['routes'] if r['to']==no][0]
    pts=[px(p) for p in rt['pts']];bp=px(b['pos'])
    xs=[p[0] for p in pts]+[bp[0]];ys=[p[1] for p in pts]+[bp[1]]
    x0,x1,y0,y1=min(xs)-70,max(xs)+70,min(ys)-60,max(ys)+60
    if x1-x0<420:c=(x0+x1)/2;x0,x1=c-210,c+210
    if y1-y0<260:c=(y0+y1)/2;y0,y1=c-130,c+130
    x0,y0=max(0,int(x0)),max(0,int(y0));x1,y1=min(W,int(x1)),min(H,int(y1))
    im=BG.crop((x0,y0,x1,y1));k=max(1,min(3,round(760/(x1-x0))))
    im=im.resize((im.width*k,im.height*k),Image.NEAREST)
    im=Image.blend(im,Image.new('RGB',im.size,(0,0,0)),0.2)   # 바탕만 살짝 어둡게
    d=ImageDraw.Draw(im);P=[((x-x0)*k,(y-y0)*k) for x,y in pts];B=((bp[0]-x0)*k,(bp[1]-y0)*k)
    d.line(P,fill=(20,20,20),width=11,joint='curve');d.line(P,fill=(255,214,90),width=6,joint='curve')
    for a,b2 in zip(P,P[1:]):   # 주황 점선
        L=math.dist(a,b2);n=int(L//14)
        for i in range(0,n,2):
            t0,t1=i/n if n else 0,min(1,(i+1)/n) if n else 1
            d.line([(a[0]+(b2[0]-a[0])*t0,a[1]+(b2[1]-a[1])*t0),(a[0]+(b2[0]-a[0])*t1,a[1]+(b2[1]-a[1])*t1)],fill=(240,120,20),width=3)
    s=P[0];d.rectangle([s[0]-9,s[1]-9,s[0]+9,s[1]+9],fill='white',outline='black',width=3)
    lab=rt['fromn']+' 출발'
    tw=d.textlength(lab,font=F);tx=min(max(6,s[0]-tw/2),im.width-tw-6);dn=(P[1][1]-P[0][1]) if len(P)>1 else 0;ty=s[1]-46 if (dn>0 and s[1]>50) or s[1]>im.height-50 else s[1]+14
    d.rounded_rectangle([tx-6,ty-2,tx+tw+6,ty+32],6,fill=(15,18,40));d.text((tx,ty),lab,font=F,fill='white')
    r=34;d.rectangle([B[0]-r-3,B[1]-r-3,B[0]+r+3,B[1]+r+3],outline=(10,30,60),width=4);d.rectangle([B[0]-r,B[1]-r,B[0]+r,B[1]+r],outline=(120,200,255),width=5);d.rectangle([B[0]-r+5,B[1]-r+5,B[0]+r-5,B[1]+r-5],outline='white',width=1)
    if b['i']:
        ic=Image.open(R/b['i'].lstrip('/')).convert('RGBA');sc=max(1,int(56/max(ic.size)));ic=ic.resize((ic.width*sc,ic.height*sc),Image.NEAREST)
        ic.thumbnail((60,60));im.paste(ic,(int(B[0]-ic.width/2),int(B[1]-ic.height/2)),ic)
    else:d.ellipse([B[0]-14,B[1]-14,B[0]+14,B[1]+14],fill=(200,30,30),outline='white',width=3)
    nm=f"{no}. {b['n']}";tw=d.textlength(nm,font=F);tx=min(max(6,B[0]-tw/2),im.width-tw-6);ty=B[1]-r-42 if B[1]-r-42>4 else B[1]+r+8
    d.rounded_rectangle([tx-6,ty-2,tx+tw+6,ty+32],6,fill=(120,20,20));d.text((tx,ty),nm,font=F,fill='white')
    f=OUT/f'boss{no:02d}.jpg';im.save(f,quality=86);return f.name
if __name__=='__main__':
    import sys
    for n in map(int,sys.argv[1:]):print(make(n))
