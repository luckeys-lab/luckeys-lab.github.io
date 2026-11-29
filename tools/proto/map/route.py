# 형태 있는 맵: 벽 데이터로 시작→목표 최단 길 (python3 -I route.py <bundle>) → /tmp/<b>_R.json {객체인덱스: [[x%,y%],…]}
import UnityPy,json,sys,collections
b=sys.argv[1]
B='/mnt/user-data/uploads/C:--vs_rip/AssetRipper_export_20261127_110646/ExportedProject/Assets/StreamingAssets/aa/StandaloneWindows64/'
env=UnityPy.load(B+'vs_local_assets_'+b+'.bundle')
G=json.load(open(f'/tmp/{b}.png.json'));W,H=None,None
lay={}
for o in env.objects:
  if o.type.name=='Tilemap':
    t=o.read_typetree();n=o.read().m_GameObject.read().m_Name
    s=lay.setdefault(n,set())
    for e in t['m_Tiles']:
      pos=e['first'] if isinstance(e,dict) else e[0];s.add((pos['x'],pos['y']))
floor=set().union(*[lay.get(k,set()) for k in ('Floor','FloorOverlay')])
block=set().union(*[lay.get(k,set()) for k in ('Walls','PlayerWall','Obstacle')])-lay.get('FakeWalls',set())
allt=set().union(*lay.values());xs=[p[0] for p in allt];ys=[p[1] for p in allt]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys);TW,TH=x1-x0+1,y1-y0+1
ok=lambda p:p in floor and p not in block
L=json.load(open(f'/tmp/{b}_L.json'))
tile=lambda o:(int((o['px']/100)//0.32),int((-o['py']/100)//0.32))
st=[o for o in L if o['t']=='PlayerStart']
if not st:print(b,'no start');json.dump({},open(f'/tmp/{b}_R.json','w'));sys.exit()
def near(p):
  if ok(p):return p
  for r in range(1,6):
    for dx in range(-r,r+1):
      for dy in range(-r,r+1):
        q=(p[0]+dx,p[1]+dy)
        if ok(q):return q
s0=near(tile(st[0]))
prev={s0:None};dq=collections.deque([s0])
while dq:
  c=dq.popleft()
  for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
    q=(c[0]+d[0],c[1]+d[1])
    if q in prev or not ok(q):continue
    if d[0] and d[1] and not (ok((c[0]+d[0],c[1])) and ok((c[0],c[1]+d[1]))):continue
    prev[q]=c;dq.append(q)
def pct(p):return [round((p[0]+0.5-x0)/TW*100,2),round((y1-p[1]+0.5)/TH*100,2)]
R={};miss=0
for i,o in enumerate(L):
  if o['n'].startswith('Object_') or o['t'] in('PlayerStart',):continue
  g=near(tile(o))
  if not g or g not in prev:miss+=1;continue
  path=[];c=g
  while c:path.append(c);c=prev[c]
  path.reverse()
  # 방향 바뀌는 점만
  pts=[path[0]]
  for a,bb,c in zip(path,path[1:],path[2:]):
    if (bb[0]-a[0],bb[1]-a[1])!=(c[0]-bb[0],c[1]-bb[1]):pts.append(bb)
  pts.append(path[-1])
  R[i]=[pct(p) for p in pts]
json.dump(R,open(f'/tmp/{b}_R.json','w'))
print(b,'reach',len(prev),'routes',len(R),'miss',miss)
