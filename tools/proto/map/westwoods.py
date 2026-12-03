# 웨스트우드 구역 지도 (12/3) · python3 -I westwoods.py
# 입력: /tmp/westwoods.png(rend.py) · /tmp/westwoods_L.json(stage.py) · /tmp/ww_tiles.json(타일 칸 목록)
# 출력: assets/vs/map/b/ex_westwoods_z.png + data/vs/base_map.json 의 EX_WESTWOODS 항목 교체
# 구역 = 맵 데이터(벽·다리 위치) · 여는 조건 = 럭키 확인(상인 룰렛 1회 당첨 → ②, 2회 → ③)
import json,sys
from PIL import Image,ImageDraw,ImageEnhance
R='/home/claude/luckeys-lab.github.io/'
W,H=160,66
T=json.load(open('/tmp/ww_tiles.json'));L=json.load(open('/tmp/westwoods_L.json'))
bg=Image.open('/tmp/westwoods.png').convert('RGBA')
P=bg.width//W
d=ImageDraw.Draw(bg)
for x,y in T['Walls']:d.rectangle([x*P,(-y-1)*P,x*P+P-1,(-y)*P-1],fill=(18,16,22,255))   # 벽 = 어둡게 (빨간 X 충돌 타일 가림)
ZN=[(99,160,(255,210,60)),(65,99,(80,200,255)),(0,65,(255,90,200))]   # ①시작 ②가운데 ③왼쪽 (칸 x 범위)
ov=Image.new('RGBA',bg.size,(0,0,0,0));od=ImageDraw.Draw(ov)
for a,b,c in ZN:od.rectangle([a*P,0,b*P-1,bg.height],fill=c+(38,))
bg=Image.alpha_composite(bg,ov)
s=1600/bg.width;img=bg.resize((1600,int(bg.height*s)),Image.LANCZOS).convert('RGB')
img=ImageEnhance.Brightness(img).enhance(0.9)
out='assets/vs/map/b/ex_westwoods_z.png';img.save(R+out,optimize=True)
pc=lambda px,py:[round(px/32/W*100,1),round(py/32/H*100,1)]
bm=json.load(open(R+'data/vs/base_map.json'))
m=next(x for x in bm if x['k']=='EX_WESTWOODS')
info={o['t']:(o['n'],o['i']) for o in m['o']}
info['GIOCARE']=('지오카레 · 룰렛 상인','/assets/vs/c/ex_giocare.png')
zone=lambda px:'①' if px/32>=99 else '②' if px/32>=65 else '③'
ob=[]
for o in L:
  if o['n'].startswith('Object_') or o['t'] not in info:continue
  n,i=info[o['t']]
  e={'t':o['t'],'n':n,'i':i,'xm':0,'ym':o['ym'],'ch':float(o['ch']) if o.get('ch') else None,'pos':pc(o['px'],o['py']),'z':zone(o['px'])}
  if o['ym']:e['pos'][1]=5.0 if o['ym']>0 else 94.0   # 12/3 럭키: 반복 칸 템은 일시정지 지도처럼 위/아래 가장자리
  if o['t']=='GIOCARE':e['cd']=f'{e["z"]}구역 · 서쪽 통로 앞' if e['z']!='③' else '③구역 가운데'
  ob.append(e)
st=next(o for o in L if o['t']=='PlayerStart')
m.update({'img':'/'+out,'w':img.width,'h':img.height,'o':ob,'st':[pc(st['px'],st['py'])],
 'zones':[{'n':'①','pos':[80.6,14]},{'n':'②','pos':[45,14]},{'n':'③','pos':[20,14]}],
 'locks':[{'pos':[63.4,40],'n':'🔒 룰렛 1승','d':'①→② 다리'},{'pos':[40.9,40],'n':'🔒 룰렛 2승','d':'②→③ 다리'}],
 'zinfo':'🎰 상인(지오카레) 룰렛에 골드를 걸어 당첨될 때마다 다음 구역이 열림 · 1회 → ②구역 · 2회 → ③구역'})
open(R+'data/vs/base_map.json','w').write(json.dumps(bm,ensure_ascii=False,separators=(',',':')))
print(img.size,len(ob),[(e['t'],e['z'],e['ym']) for e in ob if e['t'] not in('CLOVER','PICKUP_REROLL_DICE','PIZZA')])
