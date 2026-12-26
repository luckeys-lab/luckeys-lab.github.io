#!/usr/bin/env python3
"""12/26 ADV 전용 맵: advr.py 결과(<out>.png/.json) → assets/vs/map/a/<stage>.png + data/vs/adv/maps.json
쓰는 법: python3 advr.py <bundle> /tmp/advb/<STAGE> ; python3 advmapdata.py /tmp/advb/<STAGE> ..."""
import json,sys,pathlib
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R=pathlib.Path(__file__).resolve().parents[3];J=R/'data/vs/adv/maps.json'
M=json.load(open(J)) if J.exists() else {}
KEEP={'PlayerStart':'st','CFF':'cof','AdventureMerchant':'mer','Weapon':'it','Yellow':'it','RELIC':'rel'}
for src in sys.argv[1:]:
    p=pathlib.Path(src);sk=p.name;d=json.load(open(str(p)+'.json'));im=Image.open(str(p)+'.png').convert('RGB')
    s=min(1.0,1400/max(im.size));s=max(s,min(1.0,300/min(im.size)));im=im.resize((round(im.width*s),round(im.height*s)),Image.NEAREST) if s<1 else im
    (R/'assets/vs/map/a').mkdir(parents=True,exist_ok=True);im.save(R/f'assets/vs/map/a/{sk.lower()}.png')
    pins=[]
    for o in d['objs']:
        kd=KEEP.get(o['name'])
        if not kd or o['go'].count('/')<3:continue
        pins.append({'k':kd,'t':o['type'],'x':round(o['x']/d['w']*100,1),'y':round(o['y']/d['h']*100,1)})
    M[sk]={'img':f'/assets/vs/map/a/{sk.lower()}.png','w':im.width,'h':im.height,'pins':pins}
    print(sk,im.size,len(pins))
json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
