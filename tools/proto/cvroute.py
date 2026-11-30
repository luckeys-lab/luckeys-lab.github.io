# 캐슬바니아 로드맵 (11/30 · 제이: 보스 순서대로 길) · 벽 = tp_castledraculanew 타일맵 Walls+PlayerWall (otcwork/ctiles.py → /tmp/otc/c2/*.npy) · 벽에서 1칸 띄운 최단 길 → data/vs/cv/map.json routes
import json,numpy as np,collections
from scipy import ndimage
D='/tmp/otc/c2/';W,H=1132,572
walls=np.load(D+'walls.npy');walk=~walls
safe=ndimage.binary_erosion(walk,iterations=1)   # 벽에서 1칸 떨어진 길
L=json.load(open(D+'new.json'));M=json.load(open('/home/claude/luckeys-lab.github.io/data/vs/cv/map.json'))
def cell(x,y):return (int(round(-y/0.32)),int(round(x/0.32)))
def snap(rc,g):
    r,c=rc
    if g[r,c]:return rc
    for d in range(1,40):
        for dr in range(-d,d+1):
            for dc in (-d,d):
                for rr,cc in ((r+dr,c+dc),(r+dc,c+dr)):
                    if 0<=rr<H and 0<=cc<W and g[rr,cc]:return (rr,cc)
    return None
def bfs(a,b,g):
    prev=np.full((H,W),-1,np.int64);q=collections.deque([a]);prev[a]=a[0]*W+a[1]
    while q:
        r,c=q.popleft()
        if (r,c)==b:break
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            rr,cc=r+dr,c+dc
            if 0<=rr<H and 0<=cc<W and g[rr,cc] and prev[rr,cc]<0:
                if dr and dc and not(g[r+dr,c] and g[r,c+dc]):continue
                prev[rr,cc]=r*W+c;q.append((rr,cc))
    if prev[b]<0:return None
    p=[b]
    while p[-1]!=a:i=prev[p[-1]];p.append((i//W,i%W))
    return p[::-1]
def los(a,b,g):
    n=max(abs(b[0]-a[0]),abs(b[1]-a[1]))+1
    for t in np.linspace(0,1,n*2):
        r=int(round(a[0]+(b[0]-a[0])*t));c=int(round(a[1]+(b[1]-a[1])*t))
        if not g[r,c]:return False
    return True
def simp(p,g):
    out=[p[0]];i=0
    while i<len(p)-1:
        j=min(len(p)-1,i+400)
        while j>i+1 and not los(p[i],p[j],g):j-=1
        out.append(p[j]);i=j
    return out
st=next(x for x in L if x['n']=='PlayerStart');pts=[('start',cell(st['x'],st['y']))]
for b in M['bosses']:
    x=b['pos'][0]/100*W;y=b['pos'][1]/100*H;pts.append((b['no'],(int(round(y)),int(round(x)))))
res=[]
for (na,a),(nb,b) in zip(pts[:15],pts[1:15]):
    g=safe;A=snap(a,g);B=snap(b,g);p=bfs(A,B,g) if A and B else None
    if p is None:
        g=walk;A=snap(a,g);B=snap(b,g);p=bfs(A,B,g);tag='narrow'
    else:tag='ok'
    if p is None:res.append({'from':na,'to':nb,'ok':False});print(na,nb,'NO PATH');continue
    s=simp(p,g);res.append({'from':na,'to':nb,'ok':True,'tag':tag,'len':len(p),'pts':[[round(c/W*100,2),round(r/H*100,2)] for r,c in s]})
    print(na,'->',nb,tag,len(p),len(s))
json.dump(res,open(D+'routes.json','w'))
M['routes']=res;json.dump(M,open('/home/claude/luckeys-lab.github.io/data/vs/cv/map.json','w'),ensure_ascii=False,indent=0)
