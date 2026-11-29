# 11/29: 카를로 카트 = 철로 띠만 · 시작 칸에 장비가 몰린 반복 맵 = 시작 주변 확대 (python3 -I)
import json
from PIL import Image,ImageEnhance
Image.MAX_IMAGE_PIXELS=None
R='/home/claude/luckeys-lab.github.io';items=json.load(open(R+'/data/vs/items.json'))
M=json.load(open(R+'/data/vs/base_map.json'))
dim=lambda im:ImageEnhance.Color(ImageEnhance.Brightness(im.convert('RGB')).enhance(0.82)).enhance(0.7)
def tp(o,G):return (((o['px']/100/0.32)-G['x0'])*G['P'],((G['y1']+1)+o['py']/100/0.32)*G['P'])
# 카를로 카트: 시작 높이 ±10타일 띠
G=json.load(open('/tmp/carlocart.png.json'));L=json.load(open('/tmp/carlocart_L.json'));st=[o for o in L if o['t']=='PlayerStart'][0]
BG=Image.open('/tmp/carlocart.png');sx,sy=tp(st,G);band=dim(BG.crop((0,int(sy-10*G['P']),BG.width,int(sy+10*G['P']))))
band=band.resize((1000,int(band.height*1000/band.width)),Image.LANCZOS);band.quantize(256).save(R+'/assets/vs/map/b/carlocart.png',optimize=True)
for m in M:
    if m['k']=='CARLOCART':m.update({'w':band.width,'h':band.height,'o':[],'st':[[round(sx/BG.width*100,1),50.0]],'road':1})
# 시작 칸 확대: 시작 칸(0,0)에 보이는 장비 4개 이상
BUN={'SINKING':'water','WAREHOUSE':'plant2'}
for m in M:
    if m['k'] not in BUN:continue
    b=BUN[m['k']];G=json.load(open(f'/tmp/{b}.png.json'));L=json.load(open(f'/tmp/{b}_L.json'));BG=Image.open(f'/tmp/{b}.png')
    st=[o for o in L if o['t']=='PlayerStart'][0];sx,sy=tp(st,G)
    ob=[o for o in L if o['xm']==0 and o['ym']==0 and not o['n'].startswith('Object_') and o['t'] not in('PlayerStart','MRC','BatDragonSpawn') and items.get(o['t'],{}).get('t')!='소모품' and not o['t'].startswith('PIZZA')]
    ps=[tp(o,G) for o in ob];xs=[p[0] for p in ps]+[sx];ys=[p[1] for p in ps]+[sy]
    pad=6*G['P'];x0,x1,y0,y1=min(xs)-pad,max(xs)+pad,min(ys)-pad,max(ys)+pad
    cr=dim(BG.crop((int(x0),int(y0),int(x1),int(y1))));s=min(1,800/cr.width);cr=cr.resize((int(cr.width*s),int(cr.height*s)),Image.LANCZOS)
    fn=f'/assets/vs/map/b/{m["k"].lower()}_start.png';cr.quantize(256).save(R+fn,optimize=True)
    m['ins']={'img':fn,'w':cr.width,'h':cr.height,'st':[round((sx-x0)/(x1-x0)*100,1),round((sy-y0)/(y1-y0)*100,1)],
      'o':[{'t':o['t'],'n':items.get(o['t'],{}).get('n',o['t']),'i':items.get(o['t'],{}).get('i'),'pos':[round((p[0]-x0)/(x1-x0)*100,1),round((p[1]-y0)/(y1-y0)*100,1)]} for o,p in zip(ob,ps)]}
    import math
    for o,pp in zip(ob,ps):   # 시작 칸 안 방향 (11/29)
        h=round(math.degrees(math.atan2(pp[0]-sx,sy-pp[1]))/30)%12 or 12
        h={'SINKING':{4:5,8:7}}.get(m['k'],{}).get(h,h)   # 게임 화면 기준 (제이 캡처 11/29: 11·1·5·7시)
        for q in m['o']:
            if q['t']==o['t'] and q['xm']==0 and q['ym']==0 and 'cd' not in q:q['cd']=f'{h}시 방향 (시작 주변)';break
    print(m['k'],len(ob),cr.size)
json.dump(M,open(R+'/data/vs/base_map.json','w'),ensure_ascii=False,separators=(',',':'))
