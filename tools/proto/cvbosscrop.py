# 1/2 길망 자료가 없는 보스(유물 떨구는 18 · 25 · 30) = 성 지도에서 그 자리만 잘라 하늘색 박스 (길 선 없음)
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[2];M=json.loads((R/'data/vs/cv/map.json').read_text(encoding='utf-8'));Z=json.loads((R/'data/vs/cv/zones7.json').read_text(encoding='utf-8'))['zones']
BG=Image.open(R/'assets/vs/cv/castle.jpg').convert('RGB');W,H=BG.size;print(W,H)
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',26)
ST=next(p for p in M['pins'] if p['k']=='st')['pos']
for n in(18,25,30):
    b=next(x for x in M['bosses'] if x['no']==n);z=next(x['z'] for x in Z if n in x['bosses']);x,y=b['pos'][0]/100*W,b['pos'][1]/100*H
    w,h=int(W*.34),int(H*.46);l=int(min(max(0,x-w/2),W-w));t=int(min(max(0,y-h/2),H-h));im=BG.crop((l,t,l+w,t+h));im=im.resize((900,int(900*h/w)));s=900/w
    im=im.point(lambda v:min(255,int(v*1.35)));d=ImageDraw.Draw(im);X,Y=(x-l)*s,(y-t)*s;d.rectangle((X-34,Y-34,X+34,Y+34),outline='#7fe0ff',width=6)
    tx=f'{n}. {b["n"]}';tw=d.textlength(tx,font=F);ty=Y-76 if Y>90 else Y+42;tx0=min(max(6,X-tw/2),900-tw-14);d.rectangle((tx0-8,ty-2,tx0+tw+8,ty+34),fill='#a01818');d.text((tx0,ty-4),tx,font=F,fill='#fff')
    im.save(R/f'assets/vs/cv/u/z{z}_b{n:02d}.jpg',quality=84);print(n,b['n'],z,b['pos'],'시작',ST)
