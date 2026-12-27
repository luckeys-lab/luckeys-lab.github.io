import UnityPy,sys,json
from PIL import Image
f,out=sys.argv[1],sys.argv[2];deps=sys.argv[3:]
e=UnityPy.load(f);O={o.path_id:o for o in e.objects}
IDX={}
for d in deps:
    for af in UnityPy.load(d).assets:IDX[af.name.split('/')[-1]]={o.path_id:o for o in af.objects.values()}
MF=e.assets[0];EXT=[x.path.split('/')[-1] for x in MF.externals]
def tt(o):return o.read_typetree()
GO={};TR={};MB={}
for o in e.objects:
    n=o.type.name
    if n=='GameObject':GO[o.path_id]=tt(o)
    elif n=='Transform':TR[o.path_id]=tt(o)
trof={t['m_GameObject']['m_PathID']:(pid,t) for pid,t in TR.items()}
def wpos(gopid):
    x=y=0;pid,t=trof[gopid]
    while True:
        p=t['m_LocalPosition'];s=t['m_LocalScale'];x+=p['x'];y+=p['y']
        par=t['m_Father']['m_PathID']
        if not par:break
        t=TR[par]
    return x,y
def gname(pid):return GO[pid]['m_Name']
def path(gopid):
    ns=[gname(gopid)];pid,t=trof[gopid]
    while t['m_Father']['m_PathID']:
        t=TR[t['m_Father']['m_PathID']];ns.append(gname(t['m_GameObject']['m_PathID']))
    return '/'.join(reversed(ns))
import os
SK={'Spawning','PlayerWall','Collision','Collisions','Spawners'}|({'Walls','FakeWalls'} if os.environ.get('SKIPW') else set())
rend={}
for o in e.objects:
    if o.type.name=='TilemapRenderer':
        t=tt(o);rend[t['m_GameObject']['m_PathID']]=t.get('m_SortingOrder',0)
maps=[]
for o in e.objects:
    if o.type.name!='Tilemap':continue
    t=tt(o);g=t['m_GameObject']['m_PathID'];nm=gname(g)
    maps.append((rend.get(g,0),nm,g,t))
maps.sort(key=lambda m:m[0])
spc={}
def spr(pid):
    if pid not in spc:
        s=O[pid].read();im=s.image;r=s.m_Rect;pv=s.m_Pivot
        spc[pid]=(im,r.width,r.height,pv.x,pv.y)
    return spc[pid]
P=32;cells=[];MISS=set()
for so,nm,g,t in maps:
    if nm in SK or any(k in path(g).lower() for k in ('spawn','playerwall')) or (os.environ.get('SKIPW') and nm.lower() in ('walls','fakewalls')):print('skip',path(g));continue
    ox,oy=wpos(g)
    for pos,tl in t['m_Tiles']:
        si=tl['m_TileSpriteIndex']
        if si>=len(t['m_TileSpriteArray']):continue
        dd=t['m_TileSpriteArray'][si]['m_Data'];fid,sp=dd['m_FileID'],dd['m_PathID']
        if not sp:continue
        if fid:
            cab=EXT[fid-1] if fid-1<len(EXT) else ''
            ob=IDX.get(cab,{}).get(sp)
            if not ob:MISS.add(cab);continue
            sp=('x',cab,sp);O[sp]=ob
        elif sp not in O:continue
        m=t['m_TileMatrixArray'][tl['m_TileMatrixIndex']]['m_Data']
        cells.append((pos['x']+ox/0.32,pos['y']+oy/0.32,sp,m['e00'],m['e11'],m['e01']))
    print('layer',so,path(g),len(t['m_Tiles']))
print('missing deps',MISS) if MISS else None
xs=[c[0] for c in cells];ys=[c[1] for c in cells]
x0,x1,y0,y1=int(min(xs))-2,int(max(xs))+3,int(min(ys))-2,int(max(ys))+3
W,H=(x1-x0)*P,(y1-y0)*P
img=Image.new('RGBA',(W,H),(12,16,30,255))
for x,y,sp,a,d,b in cells:
    im,w,h,px,py=spr(sp)
    if a<0:im=im.transpose(Image.FLIP_LEFT_RIGHT);px=1-px
    if d<0:im=im.transpose(Image.FLIP_TOP_BOTTOM);py=1-py
    cx=(x-x0+0.5)*P;cy=(y-y0+0.5)*P
    L=int(round(cx-px*w));B=int(round(cy-py*h))
    img.alpha_composite(im.convert('RGBA'),(L,H-B-int(h))) if 0<=L and L+w<=W and 0<=H-B-h and H-B<=H else img.paste(im,(L,H-B-int(h)),im.convert('RGBA'))
img.save(out+'.png')
# 오브젝트 (Tiled) · 12/27 숨은 값(SuperCustomProperties: xMultiplier · yMultiplier · chance) 같이 읽음
PROPS={}
for o in e.objects:
    if o.type.name!='MonoBehaviour':continue
    try:t=tt(o)
    except Exception:continue
    if 'm_Properties' in t and t['m_Properties']:PROPS[t['m_GameObject']['m_PathID']]={p['m_Name']:p['m_Value'] for p in t['m_Properties']}
objs=[]
for o in e.objects:
    if o.type.name!='MonoBehaviour':continue
    try:t=tt(o)
    except Exception:continue
    g=t.get('m_GameObject',{}).get('m_PathID')
    if not g or g not in GO:continue
    if 'm_TiledName' in t or 'm_Type' in t and 'm_TileId' not in t:
        x,y=wpos(g);objs.append({'id':t.get('m_Id',0),'go':path(g),'name':t.get('m_TiledName',''),'type':t.get('m_Type',''),'x':round((x/0.32-x0)*P),'y':round(H-(y/0.32-y0)*P),
              'props':PROPS.get(g,{})})
json.dump({'w':W,'h':H,'x0':x0,'y0':y0,'objs':objs},open(out+'.json','w'),ensure_ascii=False,indent=0)
print(W,H,len(objs))
