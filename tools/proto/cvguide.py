# 12/14 제이: 비밀 · 해금 공략 확대 지도 (성 원본에서 잘라 크게 · 로드맵 + 🚪 무늬 벽 + 도착 하늘색 박스)
# basic §4 해금 공략 그림 = 출발 → 큰길 → 가지 → 목적지 그 길 하나 · 왕복 X
import json
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/luckeys-lab.github.io'
M=json.load(open(R+'/data/vs/cv/map.json'));BG=Image.open(R+'/assets/vs/cv/castle.jpg').convert('RGB');W,H=BG.size
DOOR=json.load(open(R+'/data/vs/cv/doors.json'))
def px(p):return (p[0]/100*W,p[1]/100*H)
import numpy as np,heapq
from scipy import ndimage
WALL=np.load('/tmp/otc/c2/walls.npy');GH,GW=WALL.shape
DT=ndimage.distance_transform_edt(~WALL)
def gpath(a,b):   # 12/14: 포탈 → 목적지 · 통로 가운데로 (벽에 가까울수록 비쌈) · 무늬 벽은 지나감
    cell=lambda p:(min(GH-1,int(p[1]/100*GH)),min(GW-1,int(p[0]/100*GW)))
    def near(c):
        ys,xs=np.where(~WALL[max(0,c[0]-8):c[0]+9,max(0,c[1]-8):c[1]+9]);k=np.argmin((ys-8)**2+(xs-8)**2);return (max(0,c[0]-8)+ys[k],max(0,c[1]-8)+xs[k])
    s,t=near(cell(a)),near(cell(b));D={s:0};P={};q=[(0,s)]
    while q:
        d,u=heapq.heappop(q)
        if u==t:break
        if d>D.get(u,1e18):continue
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            v=(u[0]+dy,u[1]+dx)
            if 0<=v[0]<GH and 0<=v[1]<GW and not WALL[v]:
                nd=d+1+6/(DT[v]+0.5)
                if nd<D.get(v,1e18):D[v]=nd;P[v]=u;heapq.heappush(q,(nd,v))
    L=[t]
    while L[-1]!=s:L.append(P[L[-1]])
    L=L[::-1]
    def rdp(pts,eps):
        if len(pts)<3:return pts
        a,b=np.array(pts[0],float),np.array(pts[-1],float);ab=b-a;n=np.hypot(*ab) or 1
        ds=[abs(ab[0]*(a[1]-p[1])-ab[1]*(a[0]-p[0]))/n for p in pts]
        i=int(np.argmax(ds))
        return rdp(pts[:i+1],eps)[:-1]+rdp(pts[i:],eps) if ds[i]>eps else [pts[0],pts[-1]]
    return [[x/GW*100,y/GH*100] for y,x in rdp(L,2.5)]
def guide(out,to,start_pos,doors,pad=70,scale=2):
    seg=gpath(start_pos,next(x for x in M['bosses'] if x['no']==to)['pos'])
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
    x,y=L[0];d.ellipse((x-11,y-11,x+11,y+11),fill=(60,140,255),outline=(255,255,255),width=3);d.text((x-20,y+14),'출발 · 포탈',font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    for dd in doors:   # 🚪 무늬 벽
        x,y=tr(dd['pos']);d.rectangle((x-14,y-14,x+14,y+14),fill=(150,60,200),outline=(255,255,255),width=3);d.text((x+18,y-34),'무늬 벽 통과',font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    x,y=((end[0]-box[0])*scale,(end[1]-box[1])*scale)
    d.rectangle((x-30,y-30,x+30,y+30),outline=(20,30,60),width=9);d.rectangle((x-30,y-30,x+30,y+30),outline=(120,210,255),width=5);d.rectangle((x-24,y-24,x+24,y+24),outline=(255,255,255),width=2)
    d.text((x-40,y+34),f'#{to} {b["n"]}',font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    if im.width>1200:im=im.resize((1200,int(im.height*1200/im.width)),Image.LANCZOS)
    im.save(R+out,quality=85);print(out,im.size)
for g in DOOR['guides']:guide(g['out'],g['to'],g['from'],[x for x in DOOR['doors'] if x['id'] in g['doors']])
