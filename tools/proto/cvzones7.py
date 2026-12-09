# 12/9 럭키: 캐슬 구역 7개 (제이가 위키 지도에 그린 선) → data/vs/cv/zones7.json + /tmp/otc/c2/z7lab.npy (python3 -I)
# 위키 지도 캡처(OdeToCastlevaniaMapwithStuff · 1920px 화면) 좌표 → 우리 지도 % : 보스 31개 자리로 맞춤(최소제곱)
import json,numpy as np,collections
from pathlib import Path
from matplotlib.path import Path as MP
R=Path(__file__).resolve().parents[2];D=R/'data/vs/cv'
M=json.loads((D/'map.json').read_text(encoding='utf-8'));Z=json.loads((D/'zones.json').read_text(encoding='utf-8'))
WK={1:(220,700),2:(205,420),3:(610,665),4:(590,598),5:(460,595),6:(480,400),7:(690,295),10:(840,305),9:(1085,335),8:(1125,468),13:(1040,765),11:(1490,595),12:(1500,325),14:(1420,200),19:(565,505),17:(455,170),20:(720,855),23:(1535,808),26:(1735,805),25:(1640,955),16:(1685,660),15:(1685,400),18:(245,175),28:(875,620),31:(415,500),22:(1255,620),21:(1490,370),30:(300,875),29:(1160,885),24:(1315,875),27:(1610,655)}
B={b['no']:b for b in M['bosses']}
A=np.array([[WK[n][0],WK[n][1],1] for n in WK]);P=np.array([B[n]['pos'] for n in WK])
T,res,_,_=np.linalg.lstsq(A,P,rcond=None)
err=np.abs(A@T-P).max(axis=1);print('맞춤 오차 % 최대',round(err.max(),2),'평균',round(err.mean(),2))
POLY={1:[(150,365),(332,362),(336,590),(425,605),(428,715),(300,805),(158,808)],
2:[(345,370),(765,382),(758,778),(470,778),(428,715),(425,605),(336,590)],
3:[(195,152),(762,158),(766,360),(335,357)],
4:[(780,152),(1125,152),(1370,772),(1150,752),(950,752),(760,778)],   # 11 크랩 방은 6구역
5:[(1290,172),(1775,172),(1780,772),(1430,775)],
6:[(160,812),(745,800),(950,752),(1150,752),(1182,785),(1188,970),(775,982),(750,934),(170,942)],
7:[(1190,782),(1782,770),(1778,988),(1200,992)]}
ZB={1:[1,2],2:[3,4,5,6,19,31],3:[7,17,18],4:[8,9,10,22,28],5:[11,12,14,15,16,21,27],6:[13,20,29,30],7:[23,24,25,26]}
walk=~np.load('/tmp/otc/c2/walls.npy');H,W=walk.shape
rr,cc=np.mgrid[0:H,0:W];px=np.stack([(cc+.5)/W*100,(rr+.5)/H*100],-1).reshape(-1,2)
wp=(px-T[2])@np.linalg.inv(T[:2])   # % → 위키 px
lab=np.zeros(H*W,np.int8)
for z,pg in POLY.items():
    m=MP(pg).contains_points(wp);lab[m&(lab==0)]=z
lab=lab.reshape(H,W);lab[~walk]=0
_r0,_r1,_c0,_c1=int(.25*H),int(.52*H),int(.61*W),int(.75*W);_m=lab[_r0:_r1,_c0:_c1];_m[_m==5]=4   # 달 방 하나 = 4구역 (대각선에 잘리지 않게)
q=collections.deque(zip(*np.nonzero(lab)))
while q:   # 선 밖·틈 칸 = 붙어 있는 구역으로
    r,c=q.popleft()
    for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
        a,b=r+dr,c+dc
        if 0<=a<H and 0<=b<W and walk[a,b] and lab[a,b]==0:lab[a,b]=lab[r,c];q.append((a,b))
np.save('/tmp/otc/c2/z7lab.npy',lab)
def zof(pos):
    r,c=min(H-1,int(pos[1]/100*H)),min(W-1,int(pos[0]/100*W))
    if lab[r,c]:return int(lab[r,c])
    ys,xs=np.nonzero(lab);i=np.argmin((ys-r)**2+(xs-c)**2);return int(lab[ys[i],xs[i]])
bad=[(n,z,zof(B[n]['pos'])) for z,ns in ZB.items() for n in ns if zof(B[n]['pos'])!=z]
print('보스 구역 다름',bad)
gates=[p for p in M['pins'] if p['k']=='gate'];GZ={}
for g in gates:GZ.setdefault(zof(g['pos']),[]).append(g)
print('포탈',{z:len(v) for z,v in sorted(GZ.items())})
pins=[p for p in M['pins'] if p['k'] in('w','cof','yel','rel')]
olditems={t for z in Z['zones'] for t in z['items']+z['cof']}
out=[]
for z in range(1,8):
    zp=[p for p in pins if zof(p['pos'])==z and p.get('t') in olditems]
    out.append({'z':z,'bosses':ZB[z],'ph':min(B[n]['ph'] for n in ZB[z]),'cof':[p['t'] for p in zp if p['k']=='cof'],'items':[p['t'] for p in zp if p['k']!='cof'],'ul':[]})
# 해금 줄: 옛 구역 해금 → 이름이 나오는 보스·템의 새 구역 (없으면 옛 구역 보스가 제일 많이 간 구역)
U={u['k']:u for u in json.loads((R/'data/vs/dlc/unlocks.json').read_text(encoding='utf-8'))['cv']['rows']}
I=json.loads((R/'data/vs/items.json').read_text(encoding='utf-8'))
nz={n:z for z,ns in ZB.items() for n in ns}
for oz in Z['zones']:
    maj=collections.Counter(nz[n] for n in oz['bosses']).most_common(1)[0][0]
    for k in oz['ul']:
        u=U.get(k,{});txt=u.get('text','')+' '.join(u.get('rw',[]));z=None
        for n in oz['bosses']:
            if B[n]['n'] in txt:z=nz[n]
        for p in pins:
            nm=(I.get(p.get('t')) or I.get('DW_'+str(p.get('t'))) or {}).get('n') or p.get('n')
            if p.get('t') in oz['items']+oz['cof'] and nm and nm in txt:z=zof(p['pos'])
        out[(z or maj)-1]['ul'].append(k)
(D/'zones7.json').write_text(json.dumps({'zones':out},ensure_ascii=False),encoding='utf-8')
for z in out:print(z['z'],z['bosses'],len(z['cof']+z['items']),len(z['ul']))
