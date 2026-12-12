# DLC 타일맵 prefab(YAML) → 지도 그림 + 오브젝트 목록  (python3 r.py <prefab> <out_prefix>)
import re,sys,os,glob,json
from PIL import Image
pf,out=sys.argv[1],sys.argv[2]
root=pf.split('/dynamic/')[0]
G={}   # guid -> path
for m in glob.glob(root+'/**/*.meta',recursive=True):
    with open(m,errors='ignore') as f:
        for ln in f:
            if ln.startswith('guid:'):G[ln.split()[1]]=m[:-5];break
docs=[];cur=None
for ln in open(pf,errors='ignore'):
    if ln.startswith('--- !u!'):
        t,i=re.match(r'--- !u!(\d+) &(-?\d+)',ln).groups();cur={'t':t,'id':i,'L':[]};docs.append(cur)
    elif cur is not None:cur['L'].append(ln.rstrip('\n'))
GO={};TR={};TM=[];REN={};SO={};PROP={};LAY={}
num=lambda s:float(s)
for d in docs:
    L=d['L'];txt='\n'.join(L[:40])
    g=re.search(r'm_GameObject: \{fileID: (-?\d+)',txt);g=g.group(1) if g else None
    if d['t']=='1':
        m=re.search(r'm_Name: (.*)',txt);GO[d['id']]=m.group(1) if m else ''
    elif d['t']=='4':
        p=re.search(r'm_LocalPosition: \{x: ([-\d.e]+), y: ([-\d.e]+)',txt);f=re.search(r'm_Father: \{fileID: (-?\d+)',txt)
        TR[g]=(num(p.group(1)),num(p.group(2)),f.group(1) if f else '0',d['id'])
    elif d['t']=='1839735485':TM.append((g,d))
    elif d['t']=='483693784':
        s=re.search(r'm_SortingOrder: (-?\d+)','\n'.join(L));e=re.search(r'm_Enabled: (\d)',txt);REN[g]=(int(s.group(1)) if s else 0,int(e.group(1)))
    elif d['t']=='114':
        full='\n'.join(L)
        if 'm_TiledName:' in full and 'm_X:' in full:
            gv=lambda k:(re.search(r'\n  '+k+r': (.*)',full) or [None,''])[1]
            SO[g]={'name':gv('m_TiledName'),'type':gv('m_Type'),'x':num(gv('m_X') or 0),'y':num(gv('m_Y') or 0),'w':num(gv('m_Width') or 0),'h':num(gv('m_Height') or 0)}
        elif 'm_TiledName:' in full and 'm_Visible' in full:
            LAY[g]={'name':(re.search(r'm_TiledName: (.*)',full) or [0,''])[1],'vis':(re.search(r'm_Visible: (\d)',full) or [0,'1'])[1]}
        if 'm_Properties:' in full and '- m_Name:' in full:
            pr={};
            for a,b in re.findall(r'- m_Name: (.*)\n    m_Type: .*\n    m_Value: (.*)',full):pr[a]=b
            PROP.setdefault(g,{}).update(pr)
TRid={v[3]:k for k,v in TR.items()}
def wpos(g):
    x=y=0;n=0
    while g in TR and n<50:
        a,b,f,_=TR[g];x+=a;y+=b;g=TRid.get(f);n+=1
    return x,y
# 스프라이트
SC={};TEX={}
def sprite(guid):
    if guid in SC:return SC[guid]
    r=None;p=G.get(guid)
    if p and p.endswith('.asset'):
        t=open(p,errors='ignore').read()
        m=re.search(r'm_Rect:\n.*\n    x: ([\d.]+)\n    y: ([\d.]+)\n    width: ([\d.]+)\n    height: ([\d.]+)',t);pv=re.search(r'm_Pivot: \{x: ([-\d.e]+), y: ([-\d.e]+)',t);tx=re.search(r'texture: \{fileID: \d+, guid: (\w+)',t);ppu=re.search(r'm_PixelsToUnits: ([\d.]+)',t)
        if m and tx and tx.group(1) in G:
            tp=G[tx.group(1)]
            if tp not in TEX:TEX[tp]=Image.open(tp).convert('RGBA')
            T=TEX[tp];x,y,w,h=[float(v) for v in m.groups()]
            im=T.crop((int(x),int(T.height-y-h),int(x+w),int(T.height-y)))
            r=(im,float(pv.group(1)) if pv else 0.5,float(pv.group(2)) if pv else 0.5,float(ppu.group(1)) if ppu else 100.0)
    SC[guid]=r;return r
cell=0.32
layers=[]
for g,d in TM:
    full='\n'.join(d['L'])
    tiles=re.findall(r'- first: \{x: (-?\d+), y: (-?\d+), z: -?\d+\}\n    second:\n      serializedVersion: 2\n      m_TileIndex: \d+\n      m_TileSpriteIndex: (\d+)\n      m_TileMatrixIndex: (\d+)',full)
    sa=re.search(r'm_TileSpriteArray:\n((?:  - m_RefCount: \d+\n    m_Data: \{.*\}\n)*)',full+'\n')
    sp=re.findall(r'guid: (\w+)',sa.group(1)) if sa else []
    sp_all=re.findall(r'  - m_RefCount: \d+\n    m_Data: \{fileID: (-?\d+)(?:, guid: (\w+))?',sa.group(1)) if sa else []
    ma=re.search(r'm_TileMatrixArray:\n(.*?)\n  m_TileColorArray',full,re.S)
    mats=[]
    if ma:
        for blk in ma.group(1).split('  - m_RefCount')[1:]:
            e=dict(re.findall(r'(e\d\d): ([-\d.e]+)',blk));mats.append(e)
    nm=GO.get(g,'?');lay=LAY.get(g,{});so,en=REN.get(g,(0,1))
    layers.append({'go':g,'name':nm,'tiles':tiles,'sp':sp_all,'mats':mats,'ord':so,'en':en,'vis':lay.get('vis','1'),'off':wpos(g)})
allx=[];ally=[]
for l in layers:
    for x,y,_,_ in l['tiles']:allx.append(int(x)+round(l['off'][0]/cell));ally.append(int(y)+round(l['off'][1]/cell))
x0,x1,y0,y1=min(allx),max(allx),min(ally),max(ally)
W,H=x1-x0+1,y1-y0+1
P=int(sys.argv[3]) if len(sys.argv)>3 else (16 if W*H<250000 else 8)
img=Image.new('RGBA',(W*P,H*P),(0,0,0,255));RC={}
for l in sorted(layers,key=lambda l:l['ord']):
    if not l['en'] or l['vis']=='0' or l['name'] in ('Spawning','PlayerWall','Walls'):continue
    ox,oy=round(l['off'][0]/cell),round(l['off'][1]/cell)
    for x,y,si,mi in l['tiles']:
        si=int(si)
        if si>=len(l['sp']):continue
        fid,gu=l['sp'][si]
        if not gu:continue
        s=sprite(gu)
        if not s:continue
        im,px,py,ppu=s;k=(gu,mi,id(l))
        sc=P/(cell*ppu)
        if (gu,mi) not in RC:
            m=l['mats'][int(mi)] if int(mi)<len(l['mats']) else {}
            t=im
            if m:
                a,b,c,dd=float(m.get('e00',1)),float(m.get('e01',0)),float(m.get('e10',0)),float(m.get('e11',1))
                if abs(b)>0.5:   # 90도
                    t=t.transpose(Image.ROTATE_90 if c>0 else Image.ROTATE_270)
                    if a*dd-b*c<0:t=t.transpose(Image.FLIP_LEFT_RIGHT)
                else:
                    if a<0:t=t.transpose(Image.FLIP_LEFT_RIGHT)
                    if dd<0:t=t.transpose(Image.FLIP_TOP_BOTTOM)
            t=t.resize((max(1,round(t.width*sc)),max(1,round(t.height*sc))),Image.NEAREST)
            RC[(gu,mi)]=t
        t=RC[(gu,mi)]
        cx=(int(x)+ox-x0+0.5)*P;cy=(y1-(int(y)+oy)+0.5)*P
        img.alpha_composite(t,(int(cx-t.width*px),int(cy-t.height*(1-py))))
img.convert('RGB').save(out+'.png')
objs=[]
for g,o in SO.items():
    wx,wy=wpos(g)
    objs.append(dict(o,go=GO.get(g,''),wx=round(wx,3),wy=round(wy,3),px=round((wx/cell-x0)*P,1),py=round((y1+1-wy/cell)*P,1),pr=PROP.get(g,{})))
json.dump({'P':P,'x0':x0,'y1':y1,'W':W,'H':H,'layers':[(l['name'],len(l['tiles']),l['ord'],l['en'],l['vis']) for l in layers],'objs':objs},open(out+'.json','w'),ensure_ascii=False,indent=0)
print(pf.split('/')[-1],'cells',W,H,'P',P,'img',img.size,'objs',len(objs),'layers',[(l['name'],len(l['tiles'])) for l in layers])
