#!/usr/bin/env python3
"""12/26~27 ADV 지도 데이터: advr.py 결과(/tmp/advb/<이름>.png/.json) → assets/vs/map/a/*.png + data/vs/adv/maps.json
- 어드벤처 전용 맵: /tmp/advb/<STAGE>
- 본편 맵을 쓰는 장: /tmp/advb/base_<맵> 안의 ADV_<스테이지> 묶음(어드벤처 상인 · 관 · 장비) + 본편 장비 + MRC(공통 상인)
- 반복 맵(tileset.isTiling)은 3×3으로 이어 붙이고 핀은 가운데 칸에만
쓰는 법: python3 advmapdata.py  (있는 것만 처리)"""
import json,pathlib,os
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
R=pathlib.Path(__file__).resolve().parents[3];J=R/'data/vs/adv/maps.json';T=pathlib.Path('/tmp/advb')
S=json.load(open(R/'data/vs/adv/AdventureStages.json',encoding='utf-8-sig'))
M={}
KEEP={'PlayerStart':'st','CFF':'cof','AdventureMerchant':'mer','Weapon':'it','Yellow':'it','RELIC':'rel','MRC':'mrc'}
BASE={'whiteout':['ADV_SHEMOON_001'],'chapel':['ADV_IME_6_Magna','ADV_SHEMOON_003'],'coop':['ADV_SHEMOON_005'],'forest':['ADV_POE_2_Forest','ADV_IME_3_Forest'],
      'library':['ADV_IME_2_Library'],'tower':['ADV_IME_4_Tower'],'astralstair':['ADV_IME_5_Stair'],'moonspell':['ADV_M007MOONSPELL'],
      'foscari':['ADV_FOSCARI_006'],'foscari2':['ADV_FOSCARI_007'],'polus':['ADV_CHAL_006_Trouble']}
def tiling(sk):return bool(((S.get(sk) or [{}])[0].get('tileset') or {}).get('isTiling'))
IMC={};BB={}
def image(src,out,til):
    key=(src,til)
    if key in IMC:return IMC[key]
    im=Image.open(str(src)+'.png').convert('RGB');n=1
    if til and max(im.size)<=2600:
        from PIL import ImageChops
        bb=ImageChops.difference(im,Image.new('RGB',im.size,(12,16,30))).getbbox()   # 바탕색 여백 잘라야 이음매 없음
        BB[str(src)]=bb;im=im.crop(bb)
        n=3;big=Image.new('RGB',(im.width*3,im.height*3))
        for i in range(3):
            for j in range(3):big.paste(im,(i*im.width,j*im.height))
        im=big
    s=min(1.0,1400/max(im.size));s=max(s,min(1.0,300/min(im.size)))
    if s<1:im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS if n==3 else Image.NEAREST)
    (R/'assets/vs/map/a').mkdir(parents=True,exist_ok=True);im.quantize(colors=256,method=Image.FASTOCTREE).save(R/f'assets/vs/map/a/{out}.png')
    IMC[key]=(f'/assets/vs/map/a/{out}.png',im.width,im.height,n);return IMC[key]
def pins(d,n,grp=None,bb=None):
    out=[]
    for o in d['objs']:
        kd=KEEP.get(o['name']);p=o['go'].split('/')
        if not kd or len(p)<4:continue
        if p[2].startswith('ADV') and p[2]!=grp:continue          # 다른 어드벤처 묶음은 뺌
        if n==3:
            l,t,r,b=bb;x=((o['x']-l)/(r-l)+1)/3*100;y=((o['y']-t)/(b-t)+1)/3*100
        else:x=o['x']/d['w']*100;y=o['y']/d['h']*100
        out.append({'k':kd,'t':o['type'],'x':round(x,1),'y':round(y,1),'id':o.get('id',0),'g':int(p[2]==grp)})
    return out
for f in sorted(T.glob('ADV_*.json')):
    sk=f.stem;d=json.load(open(f));til=tiling(sk)
    img,w,h,n=image(T/sk,sk.lower(),til);M[sk]={'img':img,'w':w,'h':h,'tile':n==3,'pins':pins(d,n,None,BB.get(str(T/sk)))}
for b,sks in BASE.items():
    f=T/f'base_{b}.json'
    if not f.exists():continue
    d=json.load(open(f))
    for sk in sks:
        til=tiling(sk);img,w,h,n=image(T/f'base_{b}',f'base_{b}'+('_t' if til else ''),til)
        M[sk]={'img':img,'w':w,'h':h,'tile':n==3,'base':b,'pins':pins(d,n,sk,BB.get(str(T/f'base_{b}')))}
# 12/27 제이 스샷 2장으로 찾은 규칙: 어드벤처는 아이템을 데이터 자리 대신 시작 주변에 깜
#  반지·메탈리오 = 종류별 방향 고정 · 장비 = 데이터 번호 순으로 빈 칸을 마주 보는 쌍으로 (십자 서→동→북→남, 그다음 대각 11→5→1→7시)
YD={'SILVER':'N','GOLD':'S','LEFT':'W','RIGHT':'E'}
CARD=['W','E','N','S'];DIAG=['NW','SE','NE','SW']
for sk,m in M.items():
    lay={};more=[];own=lambda q:True   # 12/27 제이: 어느 장이든 배치는 거의 같음 → 장비 전부 시작 둘레로
    for q in sorted([q for q in m['pins'] if own(q) and q['k']=='it' and q['t'] in YD],key=lambda q:q['id']):
        d=YD[q['t']]
        if d not in lay:lay[d]=q['t']
        else:more.append(q['t'])
    for q in sorted([q for q in m['pins'] if own(q) and q['k']=='it' and q['t'] not in YD],key=lambda q:q['id']):
        f=next((d for d in CARD+DIAG if d not in lay),None)
        if f:lay[f]=q['t']
        else:more.append(q['t'])
    m['lay']=lay;m['more']=more
    m['rel']=[q['t'] for q in m['pins'] if own(q) and q['k']=='rel']
    m['mers']=list(dict.fromkeys(q['t'] for q in m['pins'] if q['k']=='mer'))
    m['hascof']=any(q['k']=='cof' for q in m['pins'])
json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
for k,v in M.items():print(k,v['w'],v['h'],'3x3' if v['tile'] else '',len(v['pins']),'mer:'+','.join(q['t'] for q in v['pins'] if q['k']=='mer'))
