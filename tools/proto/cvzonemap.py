# 🦇 12/8 럭키: 캐슬 구역 지도 (python3 -I)
#  ① 전체 지도 = 구역 9개 색 + 번호 (assets/vs/cv/zones.jpg)
#  ② 구역 지도 = 그 구역만 잘라 크게 + 한 바퀴 로드맵(포탈 → 템·관·보스 가까운 순) (assets/vs/cv/z/zN.jpg) · 아이콘은 페이지 핀
#  ③ 해금 공략 = 구역 지도 + 대상에 하늘색 박스 (assets/vs/cv/u/zN_*.jpg)
#  벽 = 게임 타일맵 Walls+PlayerWall (/tmp/otc/c2/walls.npy ← CastleDracula.zip tp_castledraculanew) · 구역 = 그 구역 보스·템 자리에서 걸어서 가까운 칸
import json,collections,math,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage
R=Path(__file__).resolve().parents[2];D=R/'data/vs/cv'
M=json.loads((D/'map.json').read_text(encoding='utf-8'));Z=json.loads((D/'zones.json').read_text(encoding='utf-8'))['zones']
W,H=1132,572;walk=~np.load('/tmp/otc/c2/walls.npy')
BG=Image.open(R/'assets/vs/cv/castle.jpg').convert('RGB');S=BG.width/W   # 그림 1칸 = S px
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',40);FS=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
COL=['#ff5c5c','#ff9f40','#ffd84d','#5ee07a','#4db4ff','#a98bff','#ff7ec7','#3fd9c0','#c4e65a']
def rgb(h):return tuple(int(h[i:i+2],16) for i in (1,3,5))
def cell(pos):return (min(H-1,int(round(pos[1]/100*H))),min(W-1,int(round(pos[0]/100*W))))
def snap(rc):
    r,c=rc
    if walk[r,c]:return rc
    for d in range(1,40):
        for dr in range(-d,d+1):
            for dc in (-d,d):
                for rr,cc in ((r+dr,c+dc),(r+dc,c+dr)):
                    if 0<=rr<H and 0<=cc<W and walk[rr,cc]:return (rr,cc)
    return rc
N8=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))
def bfs(src):
    dist=np.full((H,W),-1,np.int32);prev=np.full((H,W),-1,np.int64);q=collections.deque([src]);dist[src]=0
    while q:
        r,c=q.popleft();d=dist[r,c]+1
        for dr,dc in N8:
            rr,cc=r+dr,c+dc
            if 0<=rr<H and 0<=cc<W and walk[rr,cc] and dist[rr,cc]<0:
                if dr and dc and not(walk[r+dr,c] and walk[r,c+dc]):continue
                dist[rr,cc]=d;prev[rr,cc]=r*W+c;q.append((rr,cc))
    return dist,prev
def path(prev,a,b):
    p=[b]
    while p[-1]!=a:
        i=prev[p[-1]]
        if i<0:return None
        p.append((i//W,i%W))
    return p[::-1]
def los(a,b):
    n=max(abs(b[0]-a[0]),abs(b[1]-a[1]))+1
    for t in np.linspace(0,1,n*2):
        if not walk[int(round(a[0]+(b[0]-a[0])*t)),int(round(a[1]+(b[1]-a[1])*t))]:return False
    return True
def simp(p):
    out=[p[0]];i=0
    while i<len(p)-1:
        j=min(len(p)-1,i+300)
        while j>i+1 and not los(p[i],p[j]):j-=1
        out.append(p[j]);i=j
    return out
B={b['no']:b for b in M['bosses']}
UB={3,4,5,6,7,9,10,13,14,17,21}   # 해금 공략에 쓰는 보스 (gen.py DTIP)
POR={}   # 포탈 이름 → 칸 (길 데이터 출발점)
for r in M['routes']:
    if r.get('ok'):POR.setdefault(r['fromn'],cell(r['pts'][0]))
PINS=[p for p in M['pins'] if p['k'] in('w','cof','yel','rel')]
def zpins(z):
    t=set(z['items'])|set(z['cof']);return [p for p in PINS if p.get('t') in t]
# ── 구역 칸 나누기: 구역 보스·템 자리에서 동시에 퍼지는 BFS
lab=np.zeros((H,W),np.int8);q=collections.deque()
for z in Z:
    for pos in [B[n]['pos'] for n in z['bosses']]+[p['pos'] for p in zpins(z)]:
        s=snap(cell(pos))
        if lab[s]==0:lab[s]=z['z'];q.append(s)
while q:
    r,c=q.popleft()
    for dr,dc in N8[:4]:
        rr,cc=r+dr,c+dc
        if 0<=rr<H and 0<=cc<W and walk[rr,cc] and lab[rr,cc]==0:lab[rr,cc]=lab[r,c];q.append((rr,cc))
np.save('/tmp/otc/c2/zlab.npy',lab)
def zmask(n,grow=3):
    m=lab==n;m=ndimage.binary_closing(m,iterations=4);return ndimage.binary_dilation(m,iterations=grow)
def up(m):return Image.fromarray((m*255).astype(np.uint8)).resize(BG.size,Image.NEAREST)
# ── ① 전체 지도
ov=BG.copy();ov=Image.blend(ov,Image.new('RGB',ov.size,(0,0,0)),0.35);out={'zones':[]}
for z in Z:
    m=zmask(z['z']);col=rgb(COL[z['z']-1])
    fill=Image.new('RGB',ov.size,col);ov=Image.composite(Image.blend(ov,fill,0.38),ov,up(m))
    edge=m^ndimage.binary_erosion(m,iterations=2);ov.paste(col,mask=up(edge))
d=ImageDraw.Draw(ov)
for z in Z:
    m=lab==z['z'];lb,nl=ndimage.label(m);sz=ndimage.sum(m,lb,range(1,nl+1));big=lb==(int(np.argmax(sz))+1)
    rr,cc=np.nonzero(big);i=np.argmin((rr-rr.mean())**2+(cc-cc.mean())**2);cy,cx=rr[i]*S,cc[i]*S
    # 번호는 페이지에서 누를 수 있는 배지로 (그림엔 안 그림)
    out['zones'].append({'z':z['z'],'col':COL[z['z']-1],'c':[round(cx/ov.width*100,2),round(cy/ov.height*100,2)]})
ov.save(R/'assets/vs/cv/zones.jpg',quality=85)
# ── ② 구역 지도 + 한 바퀴 로드맵
(R/'assets/vs/cv/z').mkdir(exist_ok=True);(R/'assets/vs/cv/u').mkdir(exist_ok=True)
cnt=collections.Counter
for z in Z:
    n=z['z'];zo=out['zones'][n-1];col=rgb(COL[n-1]);m=zmask(n)
    fr=cnt(r['fromn'] for r in M['routes'] if r.get('ok') and r['to'] in z['bosses']).most_common(1)[0][0];st=snap(POR[fr])
    tg=[('b',x,snap(cell(B[x]['pos']))) for x in z['bosses']]+[('p',p.get('t'),snap(cell(p['pos']))) for p in zpins(z)]
    cur=st;left=list(tg);tour=[cur];order=[]
    while left:
        dist,prev=bfs(cur);best=min(left,key=lambda t:dist[t[2]] if dist[t[2]]>=0 else 10**9)
        if dist[best[2]]<0:left.remove(best);continue
        tour+=path(prev,cur,best[2])[1:];order.append(best[:2]);cur=best[2];left.remove(best)
    pts=simp(tour)
    rr,cc=np.nonzero(m|(lab==n));ys=[p[0] for p in pts]+list(rr);xs=[p[1] for p in pts]+list(cc)
    r0,r1,c0,c1=max(0,min(ys)-14),min(H,max(ys)+14),max(0,min(xs)-14),min(W,max(xs)+14)
    if (c1-c0)<(r1-r0)*1.2:e=int(((r1-r0)*1.2-(c1-c0))/2);c0,c1=max(0,c0-e),min(W,c1+e)
    box=(int(c0*S),int(r0*S),int(c1*S),int(r1*S));k=max(1,min(3,1100/(box[2]-box[0])))
    im=BG.crop(box);dm=Image.blend(im,Image.new('RGB',im.size,(0,0,0)),0.6);mm=up(m).crop(box)
    im=Image.composite(Image.blend(im,Image.new('RGB',im.size,(0,0,0)),0.15),dm,mm)
    im=im.resize((int(im.width*k),int(im.height*k)),Image.NEAREST);dd=ImageDraw.Draw(im)
    edge=m^ndimage.binary_erosion(m,iterations=1);em=up(edge).crop(box).resize(im.size,Image.NEAREST);im.paste(col,mask=em)
    P=[((c*S-box[0])*k,(r*S-box[1])*k) for r,c in pts]
    if len(P)>1:
        dd.line(P,fill=(20,20,20),width=12,joint='curve');dd.line(P,fill=(255,214,90),width=6,joint='curve')
        for a,b2 in zip(P,P[1:]):
            L=math.dist(a,b2);q_=int(L//14)
            for i in range(0,q_,2):
                t0,t1=i/q_,min(1,(i+1)/q_);dd.line([(a[0]+(b2[0]-a[0])*t0,a[1]+(b2[1]-a[1])*t0),(a[0]+(b2[0]-a[0])*t1,a[1]+(b2[1]-a[1])*t1)],fill=(240,120,20),width=3)
    f=f'z{n}.jpg';im.save(R/'assets/vs/cv/z'/f,quality=86)
    def rel(pos):x=pos[0]/100*BG.width;y=pos[1]/100*BG.height;return [round((x-box[0])/(box[2]-box[0])*100,2),round((y-box[1])/(box[3]-box[1])*100,2)]
    inb=lambda p:0<=p[0]<=100 and 0<=p[1]<=100
    gates=[{'n':nm,'pos':rel([c_/W*100,r_/H*100])} for nm,(r_,c_) in POR.items()]
    zo.update({'img':f'/assets/vs/cv/z/{f}','w':im.width,'h':im.height,'from':fr,'gates':[g for g in gates if inb(g['pos'])],
      'bosses':[{'no':x,'pos':rel(B[x]['pos'])} for x in z['bosses']],'pins':[dict(p,pos=rel(p['pos'])) for p in zpins(z)],'order':order,'box':box,'k':k})
    # ③ 해금 공략용: 구역 지도 + 보스마다 하늘색 박스
    for x in z['bosses']:
        if x not in UB:continue
        im2=im.copy();d2=ImageDraw.Draw(im2);bx,by=[v/100 for v in rel(B[x]['pos'])];bx*=im2.width;by*=im2.height;r_=34
        d2.rectangle([bx-r_-4,by-r_-4,bx+r_+4,by+r_+4],outline=(10,30,60),width=5);d2.rectangle([bx-r_,by-r_,bx+r_,by+r_],outline=(120,200,255),width=6);d2.rectangle([bx-r_+6,by-r_+6,bx+r_-6,by+r_-6],outline='white',width=2)
        if B[x]['i']:
            ic=Image.open(R/B[x]['i'].lstrip('/')).convert('RGBA');s_=max(1,int(52/max(ic.size)));ic=ic.resize((ic.width*s_,ic.height*s_),Image.NEAREST);ic.thumbnail((56,56));im2.paste(ic,(int(bx-ic.width/2),int(by-ic.height/2)),ic)
        nm=f"{x}. {B[x]['n']}";tw=d2.textlength(nm,font=FS);tx=min(max(6,bx-tw/2),im2.width-tw-6);ty=by-r_-42 if by-r_-42>4 else by+r_+8
        d2.rounded_rectangle([tx-6,ty-2,tx+tw+6,ty+32],6,fill=(120,20,20));d2.text((tx,ty),nm,font=FS,fill='white')
        im2.save(R/f'assets/vs/cv/u/z{n}_b{x:02d}.jpg',quality=84)
    print(n,fr,len(order),im.size)
(D/'zmap.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf-8')
