# 12/14 제이: 비밀 · 해금 공략 확대 지도 (성 원본에서 잘라 크게 · 로드맵 + 🚪 무늬 벽 + 도착 하늘색 박스)
# basic §4 해금 공략 그림 = 출발 → 큰길 → 가지 → 목적지 그 길 하나 · 왕복 X
import json
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/luckeys-lab.github.io'
M=json.load(open(R+'/data/vs/cv/map.json'));BG=Image.open(R+'/assets/vs/cv/castle.jpg').convert('RGB');W,H=BG.size
DOOR=json.load(open(R+'/data/vs/cv/doors.json'))
def px(p):return (p[0]/100*W,p[1]/100*H)
def guide(out,to,start_pos,doors,pad=70,scale=2):
    r=next(r for r in M['routes'] if r['to']==to)
    pts=r['pts'];i0=min(range(len(pts)),key=lambda i:(pts[i][0]-start_pos[0])**2+(pts[i][1]-start_pos[1])**2)
    seg=[start_pos]+pts[i0+1:]
    b=next(x for x in M['bosses'] if x['no']==to);end=px(b['pos'])
    xs=[px(p)[0] for p in seg]+[end[0]];ys=[px(p)[1] for p in seg]+[end[1]]
    box=(int(min(xs)-pad),int(min(ys)-pad),int(max(xs)+pad),int(max(ys)+pad))
    im=BG.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale),Image.NEAREST)
    im=Image.blend(im,Image.new('RGB',im.size,(0,0,0)),0.2);d=ImageDraw.Draw(im)
    tr=lambda p:((px(p)[0]-box[0])*scale,(px(p)[1]-box[1])*scale)
    L=[tr(p) for p in seg]
    d.line(L,fill=(0,0,0),width=11,joint='curve');d.line(L,fill=(255,214,90),width=6,joint='curve')
    for a,c in zip(L,L[1:]):   # 주황 점선
        n=max(1,int(((c[0]-a[0])**2+(c[1]-a[1])**2)**.5//14))
        for k in range(0,n,2):d.line([(a[0]+(c[0]-a[0])*k/n,a[1]+(c[1]-a[1])*k/n),(a[0]+(c[0]-a[0])*(k+1)/n,a[1]+(c[1]-a[1])*(k+1)/n)],fill=(240,120,30),width=3)
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',24,index=1) if __import__('os').path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') else ImageFont.load_default()
    x,y=L[0];d.ellipse((x-11,y-11,x+11,y+11),fill=(60,140,255),outline=(255,255,255),width=3);d.text((x-20,y+14),'출발',font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    for dd in doors:   # 🚪 무늬 벽
        x,y=tr(dd['pos']);d.rectangle((x-14,y-14,x+14,y+14),fill=(150,60,200),outline=(255,255,255),width=3);d.text((x+18,y-34),'무늬 벽 통과',font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    x,y=((end[0]-box[0])*scale,(end[1]-box[1])*scale)
    d.rectangle((x-30,y-30,x+30,y+30),outline=(20,30,60),width=9);d.rectangle((x-30,y-30,x+30,y+30),outline=(120,210,255),width=5);d.rectangle((x-24,y-24,x+24,y+24),outline=(255,255,255),width=2)
    d.text((x-40,y+34),f'#{to} {b["n"]}',font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    if im.width>1200:im=im.resize((1200,int(im.height*1200/im.width)),Image.LANCZOS)
    im.save(R+out,quality=85);print(out,im.size)
for g in DOOR['guides']:guide(g['out'],g['to'],g['from'],[x for x in DOOR['doors'] if x['id'] in g['doors']])
