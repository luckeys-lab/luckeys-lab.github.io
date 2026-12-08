# 🦇 12/8 럭키: 캐슬 구역 지도 (python3 -I)
#  ① 전체 지도 = 구역 7개 색 + 번호 (assets/vs/cv/zones.jpg)
#  ② 구역 지도 = 그 구역만 잘라 크게 + 길망(12/9 제이: 포탈끼리 메인 도로 → 목적지마다 가까운 길에서 가지) (assets/vs/cv/z/zN.jpg) · 아이콘은 페이지 핀
#  ③ 해금 공략 = 구역 지도 + 대상에 하늘색 박스 (assets/vs/cv/u/zN_*.jpg)
#  벽 = 게임 타일맵 Walls+PlayerWall (/tmp/otc/c2/walls.npy ← CastleDracula.zip tp_castledraculanew) · 구역 = 그 구역 보스·템 자리에서 걸어서 가까운 칸
import json,collections,math,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage
R=Path(__file__).resolve().parents[2];D=R/'data/vs/cv'
M=json.loads((D/'map.json').read_text(encoding='utf-8'));Z=json.loads((D/'zones7.json').read_text(encoding='utf-8'))['zones']   # 12/9 제이 7구역 (tools/proto/cvzones7.py)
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
# 12/9 제이: 로드맵 = 큰 통로 따라 가로세로 직선 (꺾을수록 손해 · 통로 가운데 선호) · 4칸 묶은 굵은 칸에서 찾음
import heapq
class Grid:   # 12/9: 굵은 칸(G) 길찾기 · 꺾을수록 손해 · 벽에 붙을수록 손해
    def __init__(s,G,th):
        s.G=G;s.CH,s.CW=H//G,W//G
        s.w=walk[:s.CH*G,:s.CW*G].reshape(s.CH,G,s.CW,G).mean(axis=(1,3))>=th
        s.step=1+3.0/(1+ndimage.distance_transform_edt(s.w))
    def zok(s,n):
        G=s.G;zl=(lab==n)[:s.CH*G,:s.CW*G].reshape(s.CH,G,s.CW,G).mean(axis=(1,3))>=0.25;return s.w&ndimage.binary_dilation(zl,iterations=2)
    def snap(s,rc,ok):
        r,c=min(s.CH-1,rc[0]//s.G),min(s.CW-1,rc[1]//s.G)
        if ok[r,c]:return (r,c)
        ys,xs=np.nonzero(ok);i=np.argmin((ys-r)**2+(xs-c)**2)
        if (ys[i]-r)**2+(xs[i]-c)**2>(12//s.G)**2:return None   # 너무 멀리 붙으면 포기
        return (int(ys[i]),int(xs[i]))
    def route(s,a,b,ok):
        a,b=s.snap(a,ok),s.snap(b,ok)
        if a is None or b is None:return None
        if a==b:return s.corners([a])
        best={(a[0],a[1],-1):0};pq=[(0,a[0],a[1],-1)];prev={};T=18*4/s.G
        while pq:
            d,r,c,k=heapq.heappop(pq)
            if (r,c)==b:
                out=[(r,c)];st=(r,c,k)
                while st in prev:st=prev[st];out.append(st[:2])
                return s.corners(out[::-1])
            if d>best.get((r,c,k),1e18):continue
            for kk,(dr,dc) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
                rr,cc=r+dr,c+dc
                if not(0<=rr<s.CH and 0<=cc<s.CW and ok[rr,cc]):continue
                nd=d+s.step[rr,cc]+(T if k>=0 and kk!=k else 0)
                if nd<best.get((rr,cc,kk),1e18):best[(rr,cc,kk)]=nd;prev[(rr,cc,kk)]=(r,c,k);heapq.heappush(pq,(nd,rr,cc,kk))
        return None
    def route_to(s,a,tset,ok):   # 12/9: a → 이미 있는 길(tset) 중 가장 가까운 곳 · 굵은 칸 그대로 돌려줌
        r0,c0=min(s.CH-1,a[0]//s.G),min(s.CW-1,a[1]//s.G)
        if not ok[r0,c0]:
            ys,xs=np.nonzero(ok);i=np.argmin((ys-r0)**2+(xs-c0)**2)
            if (ys[i]-r0)**2+(xs[i]-c0)**2>(16//s.G)**2:return None
            r0,c0=int(ys[i]),int(xs[i])
        if (r0,c0) in tset:return [(r0,c0)]
        best={(r0,c0,-1):0};pq=[(0,r0,c0,-1)];prev={};T=18*4/s.G
        while pq:
            d,r,c,k=heapq.heappop(pq)
            if (r,c) in tset:
                out=[(r,c)];st=(r,c,k)
                while st in prev:st=prev[st];out.append(st[:2])
                return out[::-1]
            if d>best.get((r,c,k),1e18):continue
            for kk,(dr,dc) in enumerate(((1,0),(-1,0),(0,1),(0,-1))):
                rr,cc=r+dr,c+dc
                if not(0<=rr<s.CH and 0<=cc<s.CW and (ok[rr,cc] or (rr,cc) in tset)):continue
                nd=d+s.step[rr,cc]*(0.35 if (rr,cc) in tset else 1)+(T if k>=0 and kk!=k else 0)
                if nd<best.get((rr,cc,kk),1e18):best[(rr,cc,kk)]=nd;prev[(rr,cc,kk)]=(r,c,k);heapq.heappush(pq,(nd,rr,cc,kk))
        return None
    def corners(s,cp):
        G=s.G;out=[cp[0]]
        for i in range(1,len(cp)-1):
            if (cp[i][0]-cp[i-1][0],cp[i][1]-cp[i-1][1])!=(cp[i+1][0]-cp[i][0],cp[i+1][1]-cp[i][1]):out.append(cp[i])
        if len(cp)>1:out.append(cp[-1])
        return [(r*G+G//2,c*G+G//2) for r,c in out]
G4,G2=Grid(4,0.4),Grid(2,0.5)
def simp(p):
    out=[p[0]];i=0
    while i<len(p)-1:
        j=min(len(p)-1,i+300)
        while j>i+1 and not los(p[i],p[j]):j-=1
        out.append(p[j]);i=j
    return out
B={b['no']:b for b in M['bosses']}
UB={2,3,4,5,6,7,9,10,11,12,13,14,15,16,17,18,21,22}   # 해금 공략에 쓰는 보스 (gen.py DTIP · 12/9 드랍 보스 추가)
POR={}   # 포탈 이름 → 칸 (길 데이터 출발점)
for r in M['routes']:
    if r.get('ok'):POR.setdefault(r['fromn'],cell(r['pts'][0]))
PINS=[p for p in M['pins'] if p['k'] in('w','cof','yel','rel')]
lab=np.load('/tmp/otc/c2/z7lab.npy')   # 12/9: 제이 그림 선 + 틈은 붙은 구역 (cvzones7.py)
def zpins(z):   # 12/9: 같은 템(상자 등)이 여러 구역에 있어서 구역 칸 안 핀만
    t=set(z['items'])|set(z['cof']);return [p for p in PINS if p.get('t') in t and lab[snap(cell(p['pos']))]==z['z']]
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
# ── ①-2 12/9 제이: 길망 = 포탈끼리 메인 도로 먼저 → 목적지마다 가장 가까운 길에서 가지 (길을 새로 만들지 않음)
GW=Grid(4,0.25);NET=set();EDGES=[]   # EDGES: (종류 'm' 메인 · 'b' 가지, 굵은 칸 목록, 목적지)
NEAR=set()   # 12/9: 길망 둘레 3칸 = 여기 닿으면 바로 합류 (나란히 두 줄 생기지 않게)
def addp(cp,kind,tgt):
    if not cp:return
    EDGES.append((kind,cp,tgt));NET.update(cp)
    for r,c in cp:
        for dr in range(-3,4):
            for dc in range(-3,4):NEAR.add((r+dr,c+dc))
def joinp(cp):   # 둘레에서 멈춘 길 끝 → 가장 가까운 길망 칸까지 곧게
    if not cp:return cp
    e=cp[-1]
    if e in NET:return cp
    t=min(NET,key=lambda x:abs(x[0]-e[0])+abs(x[1]-e[1]));out=list(cp);r,c=e
    while c!=t[1]:c+=1 if t[1]>c else -1;out.append((r,c))
    while r!=t[0]:r+=1 if t[0]>r else -1;out.append((r,c))
    return out
PC={nm:snap(rc) for nm,rc in POR.items()}
_ps=list(PC);addp([(PC[_ps[0]][0]//4,PC[_ps[0]][1]//4)],'m',_ps[0]);left=_ps[1:]
while left:   # 포탈 하나씩: 지금 길망에 가장 싸게 붙는 포탈부터
    cand=[(nm,joinp(G4.route_to(PC[nm],NEAR or NET,G4.w) or GW.route_to(PC[nm],NEAR or NET,GW.w))) for nm in left]
    nm,cp=min(cand,key=lambda t:len(t[1]) if t[1] else 10**9);addp(cp[::-1] if cp else None,'m',nm);left.remove(nm)
TGS=[('b',b['no'],snap(cell(b['pos']))) for b in M['bosses']]+[('p',p.get('t'),snap(cell(p['pos']))) for p in PINS]
JUN={};left=list(TGS)
while left:   # 12/9: 매번 지금 길망에서 가장 가까운 목적지부터 (나중 길이 먼저 길을 타게)
    nm=np.ones((G4.CH,G4.CW),bool)
    for r,c in NET:
        if 0<=r<G4.CH and 0<=c<G4.CW:nm[r,c]=False
    d0=ndimage.distance_transform_edt(nm)
    t=min(left,key=lambda t:d0[min(G4.CH-1,t[2][0]//4),min(G4.CW-1,t[2][1]//4)]);left.remove(t)
    cp=joinp(G4.route_to(t[2],NEAR,G4.w) or GW.route_to(t[2],NEAR,GW.w))
    if cp:addp(cp[::-1],'b',t[:2]);JUN[t[:2]]=cp
def netpath(a,b):   # 길망 안에서 a → b (굵은 칸 BFS)
    a,b=(a[0]//4,a[1]//4),(b[0]//4,b[1]//4)
    a=min(NET,key=lambda x:(x[0]-a[0])**2+(x[1]-a[1])**2);b=min(NET,key=lambda x:(x[0]-b[0])**2+(x[1]-b[1])**2)
    pv={a:None};q=collections.deque([a])
    while q:
        u=q.popleft()
        if u==b:break
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
            v=(u[0]+dr,u[1]+dc)
            if v in NET and v not in pv:pv[v]=u;q.append(v)
    if b not in pv:return []
    out=[b]
    while pv[out[-1]] is not None:out.append(pv[out[-1]])
    return G4.corners(out[::-1])
print('길망',len(NET),'메인',sum(1 for e in EDGES if e[0]=='m'),'가지',sum(1 for e in EDGES if e[0]=='b'))
def drawlines(im,dd,lines,box,k,wid=6):
    for kind,pts in lines:
        P=[((c*S-box[0])*k,(r*S-box[1])*k) for r,c in pts]
        if len(P)<2:continue
        w=wid+3 if kind=='m' else wid
        dd.line(P,fill=(20,20,20),width=w+6,joint='curve');dd.line(P,fill=(255,214,90),width=w,joint='curve')
        for a,b2 in zip(P,P[1:]):
            L=math.dist(a,b2);q_=int(L//14)
            for i in range(0,q_,2):
                t0,t1=i/q_,min(1,(i+1)/q_);dd.line([(a[0]+(b2[0]-a[0])*t0,a[1]+(b2[1]-a[1])*t0),(a[0]+(b2[0]-a[0])*t1,a[1]+(b2[1]-a[1])*t1)],fill=(240,120,20),width=3)
# ── ② 구역 지도 + 한 바퀴 로드맵
(R/'assets/vs/cv/z').mkdir(exist_ok=True);(R/'assets/vs/cv/u').mkdir(exist_ok=True)
cnt=collections.Counter
for z in Z:
    n=z['z'];zo=out['zones'][n-1];col=rgb(COL[n-1]);m=zmask(n)
    fr=next((nm for nm,rc in POR.items() if lab[snap(rc)]==n),None) or cnt(r['fromn'] for r in M['routes'] if r.get('ok') and r['to'] in z['bosses']).most_common(1)[0][0];st=snap(POR[fr])   # 12/9 구역마다 포탈 1개
    tg=[('b',x,snap(cell(B[x]['pos']))) for x in z['bosses']]+[('p',p.get('t'),snap(cell(p['pos']))) for p in zpins(z)]
    zin=ndimage.binary_dilation(lab==n,iterations=6)
    def clipz(cp):   # 굵은 칸 길에서 구역 안 토막만
        segs=[];cur=[]
        for r,c in cp:
            if zin[min(H-1,r*4+2),min(W-1,c*4+2)]:cur.append((r,c))
            elif cur:segs.append(cur);cur=[]
        if cur:segs.append(cur)
        return [G4.corners(x) for x in segs if len(x)>1]
    LINES=[(kind,pp) for kind,cp,_ in EDGES for pp in clipz(cp)]
    pts=[p for _,pp in LINES for p in pp] or [st]
    order=sorted([t[:2] for t in tg],key=lambda t:len(JUN.get(t,[])))
    rr,cc=np.nonzero(m|(lab==n));ys=[p[0] for p in pts]+list(rr);xs=[p[1] for p in pts]+list(cc)
    r0,r1,c0,c1=max(0,min(ys)-14),min(H,max(ys)+14),max(0,min(xs)-14),min(W,max(xs)+14)
    if (c1-c0)<(r1-r0)*1.2:e=int(((r1-r0)*1.2-(c1-c0))/2);c0,c1=max(0,c0-e),min(W,c1+e)
    box=(int(c0*S),int(r0*S),int(c1*S),int(r1*S));k=max(1,min(3,1100/(box[2]-box[0])))
    im=BG.crop(box);dm=Image.blend(im,Image.new('RGB',im.size,(0,0,0)),0.6);mm=up(m).crop(box)
    im=Image.composite(Image.blend(im,Image.new('RGB',im.size,(0,0,0)),0.15),dm,mm)
    im=im.resize((int(im.width*k),int(im.height*k)),Image.NEAREST);dd=ImageDraw.Draw(im)
    edge=m^ndimage.binary_erosion(m,iterations=1);em=up(edge).crop(box).resize(im.size,Image.NEAREST);im.paste(col,mask=em)
    base=im.copy();drawlines(im,dd,LINES,box,k)
    f=f'z{n}.jpg';im.save(R/'assets/vs/cv/z'/f,quality=86)
    def rel(pos):x=pos[0]/100*BG.width;y=pos[1]/100*BG.height;return [round((x-box[0])/(box[2]-box[0])*100,2),round((y-box[1])/(box[3]-box[1])*100,2)]
    inb=lambda p:0<=p[0]<=100 and 0<=p[1]<=100
    gates=[{'n':nm,'pos':rel([c_/W*100,r_/H*100])} for nm,(r_,c_) in POR.items()]
    zo.update({'img':f'/assets/vs/cv/z/{f}','w':im.width,'h':im.height,'from':fr,'gates':[g for g in gates if inb(g['pos'])],
      'bosses':[{'no':x,'pos':rel(B[x]['pos'])} for x in z['bosses']],'pins':[dict(p,pos=rel(p['pos'])) for p in zpins(z)],'order':order,'box':box,'k':k})
    # ③ 해금 공략용: 구역 지도 + 보스마다 하늘색 박스
    for x in z['bosses']:
        if x not in UB:continue
        im2=base.copy();d2=ImageDraw.Draw(im2)   # 12/9 제이: 출발 포탈 → 메인 도로 → 가지 → 보스 · 그 길 하나만
        drawlines(im2,d2,[('m',netpath(st,snap(cell(B[x]['pos']))))],box,k,7)
        sx,sy=(st[1]*S-box[0])*k,(st[0]*S-box[1])*k;d2.ellipse([sx-16,sy-16,sx+16,sy+16],fill=(60,110,255),outline='white',width=4)
        tw0=d2.textlength('출발',font=FS);d2.rounded_rectangle([sx-tw0/2-6,sy+18,sx+tw0/2+6,sy+52],6,fill=(30,40,90));d2.text((sx-tw0/2,sy+20),'출발',font=FS,fill='white')
        bx,by=[v/100 for v in rel(B[x]['pos'])];bx*=im2.width;by*=im2.height;r_=34
        d2.rectangle([bx-r_-4,by-r_-4,bx+r_+4,by+r_+4],outline=(10,30,60),width=5);d2.rectangle([bx-r_,by-r_,bx+r_,by+r_],outline=(120,200,255),width=6);d2.rectangle([bx-r_+6,by-r_+6,bx+r_-6,by+r_-6],outline='white',width=2)
        if B[x]['i']:
            ic=Image.open(R/B[x]['i'].lstrip('/')).convert('RGBA');s_=max(1,int(52/max(ic.size)));ic=ic.resize((ic.width*s_,ic.height*s_),Image.NEAREST);ic.thumbnail((56,56));im2.paste(ic,(int(bx-ic.width/2),int(by-ic.height/2)),ic)
        nm=f"{x}. {B[x]['n']}";tw=d2.textlength(nm,font=FS);tx=min(max(6,bx-tw/2),im2.width-tw-6);ty=by-r_-42 if by-r_-42>4 else by+r_+8
        d2.rounded_rectangle([tx-6,ty-2,tx+tw+6,ty+32],6,fill=(120,20,20));d2.text((tx,ty),nm,font=FS,fill='white')
        im2.save(R/f'assets/vs/cv/u/z{n}_b{x:02d}.jpg',quality=84)
    print(n,fr,len(order),im.size)
(D/'zmap.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf-8')
