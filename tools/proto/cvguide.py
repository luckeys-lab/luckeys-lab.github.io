# 12/14 제이: 비밀 · 해금 공략 확대 지도 (성 원본에서 잘라 크게 · 로드맵 + 🚪 무늬 벽 + 도착 하늘색 박스)
# basic §4 해금 공략 그림 = 출발 → 큰길 → 가지 → 목적지 그 길 하나 · 왕복 X
import json,math
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/luckeys-lab.github.io'
M=json.load(open(R+'/data/vs/cv/map.json'));BG=Image.open(R+'/assets/vs/cv/castle.jpg').convert('RGB');W,H=BG.size
DOOR=json.load(open(R+'/data/vs/cv/doors.json'))
def px(p):return (p[0]/100*W,p[1]/100*H)
import numpy as np,heapq
from scipy import ndimage
WALL=np.load('/tmp/otc/c2/walls.npy');GH,GW=WALL.shape
for _b in DOOR.get('blocks',[]):   # 12/15 제이: 데이터엔 뚫렸지만 게임에선 막힌 자리
    _x0,_y0,_x1,_y1=_b['r'];WALL=WALL.copy();WALL[_y0:_y1,_x0:_x1]=True
DT=ndimage.distance_transform_edt(~WALL)
ZL=np.load('/tmp/otc/c2/z7lab.npy')   # 12/15 제이: 구역 사이는 게임에서 막혀 있음 (포탈로만 이동) → 길은 목적지 구역 안에서만
def zone_of(p,r=6):
    y,x=(min(GH-1,int(p[1]/100*GH)),min(GW-1,int(p[0]/100*GW)))
    w=ZL[max(0,y-r):y+r+1,max(0,x-r):x+r+1];v=w[w>0]
    return int(np.bincount(v).argmax()) if len(v) else 0
def gpath(a,b,zz=None):   # 12/14: 포탈 → 목적지 · 통로 가운데로 (벽에 가까울수록 비쌈) · 무늬 벽은 지나감
    cell=lambda p:(min(GH-1,int(p[1]/100*GH)),min(GW-1,int(p[0]/100*GW)))
    R0=30
    def near(c):
        OK=(~WALL)&((ZL==zz) if zz else True);ys,xs=np.where(OK[max(0,c[0]-R0):c[0]+R0+1,max(0,c[1]-R0):c[1]+R0+1]);k=np.argmin((ys-min(R0,c[0]))**2+(xs-min(R0,c[1]))**2);return (max(0,c[0]-R0)+ys[k],max(0,c[1]-R0)+xs[k])
    s,t=near(cell(a)),near(cell(b));D={s:0};P={};q=[(0,s)]
    while q:
        d,u=heapq.heappop(q)
        if u==t:break
        if d>D.get(u,1e18):continue
        for dy,dx in((1,0),(-1,0),(0,1),(0,-1)):
            v=(u[0]+dy,u[1]+dx)
            if 0<=v[0]<GH and 0<=v[1]<GW and not WALL[v] and (not zz or ZL[v]==zz):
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
GATES=json.load(open(R+'/data/vs/cv/gates.json'))['gates']   # 12/15 포탈 번호
def gno(pos):return min(GATES,key=lambda q:(q['pos'][0]-pos[0])**2+(q['pos'][1]-pos[1])**2)['no']
def gname(pos):n=gno(pos);return '시작 포탈' if n==0 else f'포탈 {n}'
ITEMS=json.load(open(R+'/data/vs/items.json',encoding='utf-8'));ITEMS=ITEMS.get('items',ITEMS)
_ICC={}
def _icon(path,sz):
    k=(path,sz)
    if k not in _ICC:
        try:
            im=Image.open(R+path).convert('RGBA');im.thumbnail((sz,sz),Image.NEAREST if max(im.size)<sz else Image.LANCZOS)
            if max(im.size)<sz:im=im.resize((im.width*sz//max(im.size),im.height*sz//max(im.size)),Image.NEAREST)
            _ICC[k]=im
        except Exception:_ICC[k]=None
    return _ICC[k]
def _pinicon(p):
    if p.get('i'):return p['i']
    t=p.get('t','')
    for k in (t,'DW_'+t,'CH_'+t):
        if k in ITEMS and ITEMS[k].get('i'):return ITEMS[k]['i']
    return None
def landmarks(d,box,scale,skip=None,im=None,start=None):   # 12/15 제이: 이정표 = 게임 일시정지 지도처럼 보스 · 스킬 · 관 · 반지 · 유물 · 포탈
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',18,index=1)
    Wd,Hd=(box[2]-box[0])*scale,(box[3]-box[1])*scale
    def inb(pos):
        x,y=px(pos);x,y=(x-box[0])*scale,(y-box[1])*scale
        return (x,y) if 14<x<Wd-14 and 14<y<Hd-14 else None
    def paste(path,x,y,sz):
        ic=_icon(path,sz) if path else None
        if ic is None or im is None:return False
        bg=Image.new('RGBA',(ic.width+6,ic.height+6),(0,0,0,150));im.paste(bg,(int(x-ic.width/2-3),int(y-ic.height/2-3)),bg)
        im.paste(ic,(int(x-ic.width/2),int(y-ic.height/2)),ic);return True
    for p in M['pins']:   # 스킬 · 관 · 반지 · 유물 · 포탈
        q=inb(p['pos'])
        if not q:continue
        x,y=q
        if p['k']=='gate' and start and math.hypot(x-start[0],y-start[1])<30:continue   # 출발 포탈은 이미 표시
        if p['k']=='gate':
            d.ellipse((x-12,y-12,x+12,y+12),outline=(0,0,0),width=6);d.ellipse((x-12,y-12,x+12,y+12),outline=(120,200,255),width=4)
            d.text((x+14,y-12),gname(p['pos']),font=f,fill=(190,230,255),stroke_width=3,stroke_fill=(0,0,0));continue
        if p['k'] in ('st',):continue
        if not paste(_pinicon(p),x,y,40):
            d.ellipse((x-7,y-7,x+7,y+7),fill=(255,210,80),outline=(0,0,0),width=2)
    import re as _re
    for b in M['bosses']:   # 보스 소환진
        if b['no']==skip:continue
        q=inb(b['pos'])
        if not q:continue
        x,y=q;nm=_re.sub(r'\s*[A-Za-z][A-Za-z .&\'-]*$','',b['n']).strip()
        if not paste(b.get('i'),x,y,46):
            d.ellipse((x-9,y-9,x+9,y+9),outline=(0,0,0),width=5);d.ellipse((x-9,y-9,x+9,y+9),outline=(255,90,90),width=3)
        d.text((x+26,y-12),f"#{b['no']} {nm}",font=f,fill=(255,200,200),stroke_width=3,stroke_fill=(0,0,0))
def guide(out,to,start_pos,doors,pad=110,scale=2,start_n='출발 · 포탈',same=True):
    _bp=next(x for x in M['bosses'] if x['no']==to)['pos'];seg=gpath(start_pos,_bp,zone_of(_bp) if same else None)
    b=next(x for x in M['bosses'] if x['no']==to);end=px(b['pos'])
    xs=[px(p)[0] for p in seg]+[end[0]];ys=[px(p)[1] for p in seg]+[end[1]]
    box=(int(min(xs)-pad),int(min(ys)-pad),int(max(xs)+pad),int(max(ys)+pad))
    im=BG.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale),Image.NEAREST)
    from PIL import ImageEnhance;im=ImageEnhance.Brightness(im).enhance(2.2);d=ImageDraw.Draw(im)   # 12/15 제이: 밝게
    tr=lambda p:((px(p)[0]-box[0])*scale,(px(p)[1]-box[1])*scale)
    L=[tr(p) for p in seg]
    d.line(L,fill=(0,0,0),width=11,joint='curve');d.line(L,fill=(255,214,90),width=6,joint='curve')
    for a,c in zip(L,L[1:]):   # 주황 점선
        n=max(1,int(((c[0]-a[0])**2+(c[1]-a[1])**2)**.5//14))
        for k in range(0,n,2):d.line([(a[0]+(c[0]-a[0])*k/n,a[1]+(c[1]-a[1])*k/n),(a[0]+(c[0]-a[0])*(k+1)/n,a[1]+(c[1]-a[1])*(k+1)/n)],fill=(240,120,30),width=3)
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',24,index=1) if __import__('os').path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') else ImageFont.load_default()
    x,y=L[0];d.ellipse((x-11,y-11,x+11,y+11),fill=(60,140,255),outline=(255,255,255),width=3);d.text((x-20,y+14),start_n,font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    for dd in doors:   # 🚪 무늬 벽
        x,y=tr(dd['pos']);d.rectangle((x-14,y-14,x+14,y+14),fill=(150,60,200),outline=(255,255,255),width=3);d.text((x+18,y-34),'무늬 벽 통과',font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    landmarks(d,box,scale,skip=to,im=im,start=L[0]);d=ImageDraw.Draw(im)
    x,y=((end[0]-box[0])*scale,(end[1]-box[1])*scale)
    d.rectangle((x-30,y-30,x+30,y+30),outline=(20,30,60),width=9);d.rectangle((x-30,y-30,x+30,y+30),outline=(120,210,255),width=5);d.rectangle((x-24,y-24,x+24,y+24),outline=(255,255,255),width=2)
    import re as _re;lab=f'#{to} '+_re.sub(r'\s*[A-Za-z][A-Za-z .&\'-]*$','',b['n']).strip()   # 12/15 영어 이름 뗌
    tw=d.textlength(lab,font=f);lx=min(max(4,x-tw/2),im.width-tw-6);ly=y+34 if y+70<im.height else y-70
    d.text((lx,ly),lab,font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    if im.width>1200:im=im.resize((1200,int(im.height*1200/im.width)),Image.LANCZOS)
    im.save(R+out,quality=85);print(out,im.size)
def guide2(g,pad=90,scale=3):   # 12/14 제이: 보스 말고 자리로 가는 공략 (페리맨 = 도개교 아래 강) · 출발 → 길 → 하늘색 박스
    if g['from']=='auto':   # 12/15 가장 가까운 포탈
        import math;best=None
        for same in (True,False):   # 12/15 같은 구역 포탈 먼저 · 막혀서 없으면 구역 넘어서 (액스 아머 = 아래 7구역에서 들어감)
            for p in M['pins']:
                if p['k'] not in('gate','st'):continue
                if same and zone_of(p['pos'])!=zone_of(g['dest']):continue
                try:sg=gpath(p['pos'],g['dest'],zone_of(g['dest']) if same else None)
                except Exception:continue
                L=sum(math.hypot((b[0]-a[0])*W/100,(b[1]-a[1])*H/100) for a,b in zip(sg,sg[1:]))
                if best is None or L<best[0]:best=(L,p,same)
            if best:break
        g=dict(g,**{'_same':best[2],'from':best[1]['pos'],'from_n':'출발 · '+gname(best[1]['pos']) if best[1]['k']=='gate' else '출발 · 시작 지점'})
    seg=gpath(g['from'],g['dest'],zone_of(g['dest']) if g.get('_same',True) else None);b0,b1=px(g['dbox'][0]),px(g['dbox'][1])
    xs=[px(p)[0] for p in seg]+[b0[0],b1[0]];ys=[px(p)[1] for p in seg]+[b0[1],b1[1]]
    box=(int(min(xs)-pad),int(min(ys)-pad),int(max(xs)+pad),int(max(ys)+pad))
    im=BG.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale),Image.NEAREST)
    from PIL import ImageEnhance;im=ImageEnhance.Brightness(im).enhance(2.4);d=ImageDraw.Draw(im)
    tr=lambda p:((px(p)[0]-box[0])*scale,(px(p)[1]-box[1])*scale)
    L=[tr(p) for p in seg]
    d.line(L,fill=(0,0,0),width=11,joint='curve');d.line(L,fill=(255,214,90),width=6,joint='curve')
    e=tr(g['dest']);a0=L[-1];n=12   # 대시 구간 = 주황 점선 + 화살촉
    for k in range(0,n,2):d.line([(a0[0]+(e[0]-a0[0])*k/n,a0[1]+(e[1]-a0[1])*k/n),(a0[0]+(e[0]-a0[0])*(k+1)/n,a0[1]+(e[1]-a0[1])*(k+1)/n)],fill=(240,120,30),width=7)
    import math;ang=math.atan2(e[1]-a0[1],e[0]-a0[0]);d.polygon([e,(e[0]-22*math.cos(ang-0.5),e[1]-22*math.sin(ang-0.5)),(e[0]-22*math.cos(ang+0.5),e[1]-22*math.sin(ang+0.5))],fill=(240,120,30))
    f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',24,index=1)
    landmarks(d,box,scale,im=im,start=L[0]);d=ImageDraw.Draw(im)
    a,c=tr(g['dbox'][0]),tr(g['dbox'][1])
    d.rectangle((a[0],a[1],c[0],c[1]),outline=(20,30,60),width=9);d.rectangle((a[0],a[1],c[0],c[1]),outline=(120,210,255),width=5)
    d.text((a[0],a[1]-36),g['dest_n'],font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    x,y=L[0];d.ellipse((x-11,y-11,x+11,y+11),fill=(60,140,255),outline=(255,255,255),width=3);d.text((x-20,y+14),g.get('from_n','출발'),font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
    if im.width>1200:im=im.resize((1200,int(im.height*1200/im.width)),Image.LANCZOS)
    im.save(R+g['out'],quality=85);print(g['out'],im.size)
for g in DOOR['guides']:
    if 'dest' in g:guide2(g)
    else:guide(g['out'],g['to'],g['from'],[x for x in DOOR['doors'] if x['id'] in g['doors']],start_n='출발 · '+gname(g['from']))

# 12/15 제이: 위치가 필요한 비밀 = 전부 확대 지도 · 보스 = 가장 가까운 포탈(또는 시작 지점)에서 출발
import math
def plen(seg):return sum(math.hypot((b[0]-a[0])*W/100,(b[1]-a[1])*H/100) for a,b in zip(seg,seg[1:]))
STARTS=[(p['pos'],'출발 · '+gname(p['pos'])) for p in M['pins'] if p['k']=='gate']+[(p['pos'],'출발 · 시작 지점') for p in M['pins'] if p['k']=='st']
done={g['to'] for g in DOOR['guides'] if 'to' in g}
AUTO={}
for no in sorted(set(json.load(open('/tmp/cvloc_nos.json')))-done):
    bp=next(x for x in M['bosses'] if x['no']==no)['pos'];best=None
    for same in (True,False):   # 같은 구역 먼저 · 없으면 구역 넘어서
        for sp,sn in STARTS:
            if same and zone_of(sp)!=zone_of(bp):continue
            try:seg=gpath(sp,bp,zone_of(bp) if same else None)
            except Exception:continue
            L=plen(seg)
            if best is None or L<best[0]:best=(L,sp,sn,same)
        if best:break
    if not best:print('길 없음',no);continue
    out=f'/assets/vs/cv/g/g_b{no}.jpg';_sg=gpath(best[1],bp,zone_of(bp) if best[3] else None)   # 12/15 길 옆 무늬 벽 = 그림에 🚪
    def _sd(p,a,b):   # 점과 선분 거리 (원본 픽셀)
        P,A,B=[(q[0]*W/100,q[1]*H/100) for q in (p,a,b)];dx,dy=B[0]-A[0],B[1]-A[1];L2=dx*dx+dy*dy or 1
        t=max(0,min(1,((P[0]-A[0])*dx+(P[1]-A[1])*dy)/L2));return math.hypot(P[0]-A[0]-t*dx,P[1]-A[1]-t*dy)
    _dr=[d for d in DOOR['doors'] if not d.get('ic') and any(_sd(d['pos'],a,b)<14 for a,b in zip(_sg,_sg[1:]))]
    guide(out,no,best[1],_dr,start_n=best[2],same=best[3]);AUTO[no]=out
json.dump(AUTO,open(R+'/data/vs/cv/gauto.json','w'),ensure_ascii=False)
