# 💎 12/20 제이: 디오라마 지도 = 캐슬 틀 (시안) · 구역 화면(256x280)을 옆으로 이어 붙인 띠
#  포탈 도착 화면 = 0칸 · 핀 xm = 몇 칸 옆 · 도착 → 대상 노란 길 · 인버스 = 180° 회전
#  out: assets/vs/ed/strip/zN.png (+ 핀 좌표 data/vs/ed/strip.json)
import json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2]
M=json.loads((R/'data/vs/ed/map.json').read_text(encoding='utf-8'))
IT=json.loads((R/'data/vs/items.json').read_text(encoding='utf-8'))
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22,index=1)
TW,TH,SC=256,280,3
OUT=R/'assets/vs/ed/strip';OUT.mkdir(exist_ok=True);INFO={}
def line(d,L,w=7):
    d.line(L,fill=(0,0,0),width=w+5,joint='curve');d.line(L,fill=(255,214,90),width=w,joint='curve')
    for a,c in zip(L,L[1:]):
        n=max(1,int(((c[0]-a[0])**2+(c[1]-a[1])**2)**.5//14))
        for k in range(0,n,2):d.line([(a[0]+(c[0]-a[0])*k/n,a[1]+(c[1]-a[1])*k/n),(a[0]+(c[0]-a[0])*(k+1)/n,a[1]+(c[1]-a[1])*(k+1)/n)],fill=(240,120,30),width=3)
def build(z,preview=False):
    ps=[p for p in M['pins'] if p['zone']==z];por=next(p for p in ps if p['kind']=='portal')
    xs=[p['xm'] for p in ps];lo,hi=min(xs+[0]),max(xs+[0])
    _t=Image.open(R/f'assets/vs/ed/map/z{z}.png').convert('RGBA');tile=Image.new('RGB',_t.size,(8,10,14));tile.paste(_t,(0,0),_t)   # 투명 = 검게
    n=hi-lo+1;pad=TW//2   # 양 끝 반 칸 여유
    W=n*TW+2*pad;base=Image.new('RGB',(W,TH))
    for i in range(-1,n+1):base.paste(tile,(pad+i*TW,0))
    base=base.resize((W*SC,TH*SC),Image.NEAREST);d=ImageDraw.Draw(base)
    gx=lambda p:(pad+(p['xm']-lo)*TW+p['x'])*SC;gy=lambda p:p['y']*SC
    tiles=[]
    for i in range(n):   # 칸 경계 (이름은 페이지 글자로)
        x0=(pad+i*TW)*SC;k=lo+i
        d.line([(x0,0),(x0,TH*SC)],fill=(255,255,255),width=2)
        tiles.append(dict(k=k,x=round((x0+TW*SC/2)/(W*SC)*100,2)))
    d.line([((pad+n*TW)*SC,0),((pad+n*TW)*SC,TH*SC)],fill=(255,255,255),width=2)
    # 도착 지점 = 0칸 · 정션 포탈이 0칸이면 그 자리, 아니면 0칸 가운데 (포탈은 돌아가는 문으로 따로 표시)
    ARR={1:(200,127),6:(128,144)}   # 12/20 제이 게임 지도 캡처 (지도 가운데 = 도착): 미야코시 = 주문 속박기 오른쪽 아래 · 프로비던스 = 살아있는 고뇌 자리
    a=(gx(por),gy(por)) if por['xm']==0 else ((pad-lo*TW+ARR.get(z,(128,140))[0])*SC,ARR.get(z,(128,140))[1]*SC)
    pins=[]
    if por['xm']!=0:
        b=(gx(por),gy(por));line(d,[a,(b[0],a[1]),b]);pins.append(dict(kind='back',x=round(b[0]/base.width*100,2),y=round(b[1]/base.height*100,2)))
    for p in ps:
        if p is por:continue
        b=(gx(p),gy(p));line(d,[a,(b[0],a[1]),b]);pins.append(dict(kind=p['kind'],id=p['id'],label=p['label'],x=round(b[0]/base.width*100,2),y=round(b[1]/base.height*100,2)))
    d.ellipse((a[0]-13,a[1]-13,a[0]+13,a[1]+13),fill=(60,140,255),outline=(255,255,255),width=3)
    pins.append(dict(kind='arrive',x=round(a[0]/base.width*100,2),y=round(a[1]/base.height*100,2)))
    base.save(OUT/f'z{z}.png',optimize=False);INFO[str(z)]=dict(w=base.width,h=base.height,tiles=tiles,pins=pins)
    if preview:   # 시안 그림 = 핀까지 그려서 한 장
        pv=base.copy();dp=ImageDraw.Draw(pv);sk=Image.open(R/'assets/vs/cv/boss_skull.png').convert('RGBA');sk=sk.resize((sk.width*3//4,sk.height*3//4),Image.NEAREST)
        for q in pins:
            x,y=q['x']/100*pv.width,q['y']/100*pv.height
            if q['kind']=='boss':pv.paste(sk,(int(x-sk.width/2),int(y-sk.height/2)),sk);dp.text((x+30,y-12),q['label'],font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
            elif q['kind']=='item':
                ic=Image.open(R/IT[q['id']]['i'].lstrip('/')).convert('RGBA');ic=ic.resize((ic.width*3,ic.height*3),Image.NEAREST);pv.paste(ic,(int(x-ic.width/2),int(y-ic.height/2)),ic)
                dp.text((x+28,y-12),IT[q['id']]['n'],font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
            elif q['kind']=='coffin':
                ci=(IT.get('CH_'+q['id']) or {}).get('i')
                if ci:ic=Image.open(R/ci.lstrip('/')).convert('RGBA');ic=ic.resize((ic.width*2,ic.height*2),Image.NEAREST);pv.paste(ic,(int(x-ic.width/2),int(y-ic.height/2)),ic)
                dp.rectangle((x-26,y-26,x+26,y+26),outline=(170,120,255),width=3);dp.text((x+30,y-12),'관 · '+q['label'],font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
            elif q['kind']=='back':dp.ellipse((x-13,y-13,x+13,y+13),fill=(160,90,255),outline=(255,255,255),width=3);dp.text((x+18,y+12),'정션으로 돌아가는 포탈',font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
            elif q['kind']=='arrive':dp.text((x-60,y+18),'도착',font=F,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
        pv.save(f'/tmp/out/ed_z{z}_preview.png');pv.rotate(180).save(f'/tmp/out/ed_z{z}_inverse.png')
    return pins
if __name__=='__main__':
    zs=[int(a) for a in sys.argv[1:] if a.isdigit()] or range(1,7)
    for z in zs:build(z,preview='-p' in sys.argv)
    (R/'data/vs/ed/strip.json').write_text(json.dumps(INFO,ensure_ascii=False),encoding='utf-8');print(json.dumps(INFO,ensure_ascii=False)[:300])
