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
# 11/30 제이: 전 보스가 아니라 🌀 포탈에서 출발 · 그 보스 차례에 열려 있는 포탈 중 걸어서 가장 가까운 곳
# 포탈 n번 = n번째 게이트 유물 (❓ 짝 확인 필요) · 0번 = 시작 포탈(처음부터) · 게이트 보스 번호: 3·7·9·13·17·21
GATE={1:(3,'종마 게이트'),2:(7,'스콜피온 게이트'),3:(9,'카프라 게이트'),4:(13,'킹스 게이트'),5:(17,'거대 뱀 게이트'),6:(21,'비스트 게이트')}
POR={}
for x in L:
    if x['n'].startswith('CYCLEGATE'):POR[int(x['pr']['index'])]=cell(x['x'],x['y'])
def nearest(b,srcs,g):
    prev=np.full((H,W),-1,np.int64);q=collections.deque([b]);prev[b]=b[0]*W+b[1];tg={v:k for k,v in srcs.items()}
    while q:
        r,c=q.popleft()
        if (r,c) in tg:
            p=[(r,c)]
            while p[-1]!=b:i=prev[p[-1]];p.append((i//W,i%W))
            return tg[(r,c)],p
        for dr,dc in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            rr,cc=r+dr,c+dc
            if 0<=rr<H and 0<=cc<W and g[rr,cc] and prev[rr,cc]<0:
                if dr and dc and not(g[r+dr,c] and g[r,c+dc]):continue
                prev[rr,cc]=r*W+c;q.append((rr,cc))
    return None,None
res=[]
for b in M['bosses']:
    n=b['no'];bc=(int(round(b['pos'][1]/100*H)),int(round(b['pos'][0]/100*W)))
    av={0:POR[0]};av.update({k:POR[k] for k,(gb,_) in GATE.items() if gb<n})
    for g,tag in ((safe,'ok'),(walk,'narrow')):
        B=snap(bc,g);srcs={k:snap(v,g) for k,v in av.items()}
        k,p=nearest(B,{k:v for k,v in srcs.items() if v},g)
        if p:break
    if not p:res.append({'to':n,'ok':False});print(n,'NO');continue
    sm=simp(p,g)
    res.append({'to':n,'ok':True,'tag':tag,'from':k,'fromn':'시작 포탈' if k==0 else GATE[k][1]+' 포탈','len':len(p),'pts':[[round(c/W*100,2),round(r/H*100,2)] for r,c in sm]})
    print(n,'<-',k,tag,len(p))

M['routes']=res;json.dump(M,open('/home/claude/luckeys-lab.github.io/data/vs/cv/map.json','w'),ensure_ascii=False,indent=0)
