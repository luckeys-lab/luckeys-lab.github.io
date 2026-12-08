# 12/8 럭키: 캐슬 게임 지역(SoftBounds BiomeType) 색 시안 + 포탈 P1~P7 (python3 -I · /tmp/otc/c2/new.json · walls.npy = C:\\vs_rip\\CastleDracula.zip) · 구역 다시 나누기 검토용
import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
R='/home/claude/luckeys-lab.github.io/'
o=json.load(open('/tmp/otc/c2/new.json'));SB=[x for x in o if x['n'].startswith('SoftBounds')]
walk=~np.load('/tmp/otc/c2/walls.npy');H,W=walk.shape
B=[(int(round(-x['y']/0.32)),int(round(x['x']/0.32)),x['pr'].get('BiomeType') or '-',x['pr'].get('KeyToUnlock'),x['n']) for x in SB]
lab=np.full((H,W),-1)
rr,cc=np.mgrid[0:H,0:W]
best=np.full((H,W),10**9)
for i,(r,c,k,bt,n) in enumerate(B):
    ok=(rr>=r-3)&(cc>=c-3);d=(rr-r)+(cc-c);m=ok&(d<best);lab[m]=i;best[m]=d[m]
keys=sorted(set(b[2] for b in B));print(keys)
BG=Image.open(R+'assets/vs/cv/castle.jpg').convert('RGB');S=BG.width/W
ov=Image.blend(BG,Image.new('RGB',BG.size,(0,0,0)),0.45)
COL=[(255,255,255),(255,92,92),(255,159,64),(255,216,77),(94,224,122),(77,180,255),(169,139,255),(255,126,199),(63,217,192),(196,230,90),(160,160,160)]
for j,k in enumerate(keys):
    m=np.isin(lab,[i for i,b in enumerate(B) if b[2]==k])&walk
    mi=Image.fromarray((m*255).astype(np.uint8)).resize(BG.size,Image.NEAREST)
    ov=Image.composite(Image.blend(ov,Image.new('RGB',ov.size,COL[j]),0.55),ov,mi)
d=ImageDraw.Draw(ov);F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',int(9*S))
for r,c,k,bt,n in B:d.text((c*S+4,r*S+4),str(k),fill='white',font=F,stroke_width=3,stroke_fill='black')
ov.thumbnail((1600,1600));ov.save('/tmp/cvsb.png')
ov=Image.open('/tmp/cvsb.png');sc=ov.width/BG.width
M=json.load(open(R+'data/vs/cv/map.json'));d=ImageDraw.Draw(ov);F2=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',22)
i=0
for p in M['pins']:
    if p['k'] in('gate','st'):
        x,y=p['pos'][0]/100*ov.width,p['pos'][1]/100*ov.height
        if p['k']=='gate':
            i+=1;d.ellipse([x-15,y-15,x+15,y+15],fill=(40,90,255),outline='white',width=3);d.text((x,y),'🌀'if False else f'P{i}',fill='white',font=F2,anchor='mm',stroke_width=2,stroke_fill='black')
        else:d.rectangle([x-12,y-12,x+12,y+12],fill='white',outline='black',width=3);d.text((x+16,y),'시작',fill='white',font=F2,anchor='lm',stroke_width=3,stroke_fill='black')
ov.save('/tmp/cvsb2.png')
