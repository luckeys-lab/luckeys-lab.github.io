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
KEEP={'PlayerStart':'st','CFF':'cof','AdventureMerchant':'mer','Weapon':'it','Yellow':'it','RELIC':'rel','MRC':'mrc','ARCANACHEST':'arc','BossSpawn':'boss'}   # 1/1 제이: 보스 소환 자리도 (캐슬 필드 보스 등)   # 12/30 제이: 아르카나 상자 = 게임 보라 상자 그림
BASE={'whiteout':['ADV_SHEMOON_001'],'chapel':['ADV_IME_6_Magna','ADV_SHEMOON_003'],'coop':['ADV_SHEMOON_005'],'forest':['ADV_POE_2_Forest','ADV_IME_3_Forest'],
      'library':['ADV_IME_2_Library'],'tower':['ADV_IME_4_Tower'],'astralstair':['ADV_IME_5_Stair'],'moonspell':['ADV_M007MOONSPELL'],
      'foscari':['ADV_FOSCARI_006'],'foscari2':['ADV_FOSCARI_007'],'polus':['ADV_CHAL_006_Trouble']}
def _ch(o):   # 12/31 제이: chance 0 = 값 없음 → 100% (긴급회의 2장 크기 줄이기 · 1장 묵주 게임에 나옴)
    c=float((o.get('props') or {}).get('chance',1) or 1)
    return 1 if c<=0 else c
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
        if _ch(o)<1:continue   # 12/30 제이: 100% 나오는 것만 지도에 (확률 템은 뺌)
        if p[2].startswith('ADV') and p[2]!=grp:continue   # 1/2: 자기 세계 묶음(Grid/ADV_BMN_002)까지 버려서 파멸의 장원 관이 빠졌던 것 → grp = 자기 이름
                 # 다른 어드벤처 묶음은 뺌
        if n==3:
            l,t,r,b=bb;x=((o['x']-l)/(r-l)+1)/3*100;y=((o['y']-t)/(b-t)+1)/3*100
        else:x=o['x']/d['w']*100;y=o['y']/d['h']*100
        if kd=='boss' and not (o.get('props') or {}).get('enemyType'):continue
        out.append({'k':kd,'t':(o.get('props') or {}).get('enemyType','') if kd=='boss' else (o.get('props') or {}).get('cffCharacterType','') if kd=='cof' else o['type'],'x':round(x,1),'y':round(y,1)})
    return out
for f in sorted(T.glob('ADV_*.json')):
    sk=f.stem;d=json.load(open(f));til=tiling(sk)
    img,w,h,n=image(T/sk,sk.lower(),til);M[sk]={'img':img,'w':w,'h':h,'tile':n==3,'pins':pins(d,n,sk,BB.get(str(T/sk)))}
for b,sks in BASE.items():
    f=T/f'base_{b}.json'
    if not f.exists():continue
    d=json.load(open(f))
    for sk in sks:
        til=tiling(sk);img,w,h,n=image(T/f'base_{b}',f'base_{b}'+('_t' if til else ''),til)
        M[sk]={'img':img,'w':w,'h':h,'tile':n==3,'base':b,'pins':pins(d,n,sk,BB.get(str(T/f'base_{b}')))}
# 1/2 제이: 위아래로만 이어지는 맵 = 옆 빈칸 자르고 위아래 두 칸 더 (관이 끝에 걸려 잘리던 것) · (남길 너비, 칸 높이)
HCOL={'ADV_OTC_001_004_Clock':(1000,80)}
for sk,(W_,t_) in HCOL.items():
    m=M.get(sk)
    if not m or m.get('vcol') and m['w']==W_:continue
    f=R/m['img'].lstrip('/');im=Image.open(f).convert('RGB');x0=im.width//2-W_//2;H_=im.height;n=Image.new('RGB',(W_,H_+4*t_));c_=im.crop((x0,0,x0+W_,H_))
    n.paste(c_.crop((0,0,W_,2*t_)),(0,0));n.paste(c_,(0,2*t_));n.paste(c_.crop((0,H_-2*t_,W_,H_)),(0,H_+2*t_));n.save(f)
    for q in m['pins']:q['x']=round((q['x']/100*im.width-x0)/W_*100,1);q['y']=round((q['y']/100*H_+2*t_)/(H_+4*t_)*100,1)
    m['w'],m['h']=W_,H_+4*t_;m['vcol']=True
json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
# 12/27 반복 맵 숨은 값(xMultiplier · yMultiplier): 클래식 유제품 공장처럼 "시작에서 몇 칸(맵 한 장) 떨어졌나"
#  → 맵 N×N 이어 붙이고 시작은 가운데 칸 · 배수 있는 아이템 = 시작 + 배수 칸 · 배수 0 = 가운데 칸 안 제자리
#  ⚠️ 시험: 아이스크림만 (제이 스샷 일치 확인 후 다른 반복 맵) · 어드벤처는 유물 안 나옴 → 유물 핀 뺌 (verify_list)
MULT={'ADV_SHEMOON_002','ADV_SHEMOON_001','ADV_POE_1_Acres','ADV_SHEMOON_003','ADV_SHEMOON_004','ADV_SHEMOON_005','ADV_POE_2_Forest','ADV_POE_3_Woods','ADV_IME_2_Library','ADV_IME_3_Forest','ADV_IME_4_Tower','ADV_IME_6_Magna','ADV_M002SHRINESVALLEY'}   # 12/27 1장 = 제이 스샷 일치 · 12/28 마늘 1장 광기의 숲 = 제이 스샷 일치(은 북 · 금 남 · 메탈 좌우 7칸)
from PIL import ImageChops
# 12/29 제이: 문스펠 2장 신전의 계곡 = 하트 5개가 오른쪽으로 0~4칸 (집 블록마다 신사 아래) · 버블 오른쪽 3 · 아래 1 · 관 오른쪽 5 · 아래 1 → 가로 띠로 잘라서 · 같은 템도 다 찍음
STRIP={'ADV_M002SHRINESVALLEY':(-1,7,-1,2)}   # 칸 범위 (시작 칸 기준 왼 · 오른쪽 끝+1 · 위 · 아래 끝+1)
KEEPALL={'ADV_M002SHRINESVALLEY'}
HROW={'ADV_IME_2_Library'}
VROW={'ADV_IME_4_Tower'}   # 12/29 위아래만 반복 (빛과 어둠 4장 갈로의 탑)   # 12/29 제이: 좌우만 반복 · 위아래는 한 번 (빛과 어둠 2장 화려한 도서관)
NOYEL={'ADV_SHEMOON_003','ADV_IME_6_Magna'}   # 12/28 제이: 빙하기 3장은 금 · 은 · 메탈 반지 안 나옴 (🟡 앞 장에서 이미 주워서?)
# 12/30 제이: 숨은 값(배수) 있는데 반복 맵으로 안 그린 13개 → 한꺼번에 · 같은 템도 다 찍음(100퍼만 남았으니) · 금은 메탈 반지는 멀리(±7~9) 있어서 뺌 · 한 방향만 배수면 그 방향 한 줄
NEWM=['ADV_M005FROZENLAKE', 'ADV_M006TANUKIFOREST', 'ADV_FB_002_Bullet', 'ADV_FB_004_OperationGun', 'ADV_FB_005_RunAndGun', 'ADV_OTC_001_001_Woods', 'ADV_OTC_001_002_Entrance', 'ADV_OTC_001_003_Library', 'ADV_OTC_001_004_Clock', 'ADV_OTC_001_005_Throne', 'ADV_OTC_001_006_Sunken', 'ADV_OTC_001_008_Infinite', 'ADV_CHAL_003_Ejected']
MULT=set(MULT)|set(NEWM);KEEPALL|=set(NEWM)   # 1/1 제이: 작전 총기 2장 게임에 금 · 은 반지 있음 → 반복 맵도 반지 살림 (메탈 반지 LEFT · RIGHT는 아직 뺌)
def _mv(o,k):return int(float(o['props'].get(k,0) or 0))
for sk in MULT:
    bk=next((b for b,v in BASE.items() if sk in v),None);src=T/(f'base_{bk}' if bk else sk)   # 본편 맵 쓰는 장은 base_ 렌더 + 그 장 묶음
    f=T/f'{src.name}.json'
    if not f.exists() or sk not in M:continue
    d=json.load(open(f));im=Image.open(str(src)+'.png').convert('RGB')
    bb=ImageChops.difference(im,Image.new('RGB',im.size,(12,16,30))).getbbox();l,t,r,b=bb;im=im.crop(bb)
    ob=[o for o in d['objs'] if o['go'].count('/')>=3 and KEEP.get(o['name']) and not (o['go'].split('/')[2].startswith('ADV') and o['go'].split('/')[2]!=sk)]
    if sk in NEWM:ob=[o for o in ob if _ch(o)>=1]   # 1/1 제이: 금 · 은 반지 + 좌 · 우 메탈리오도 (작전 총기 2장 스샷 양옆 빨간 표시 = 메탈리오)
    mx=max([abs(_mv(o,k)) for o in ob if KEEP.get(o['name'])!='boss' for k in ('xMultiplier','yMultiplier')]+[1]);N=2*mx+3;c=N//2   # 보스 자리는 판 크기에 안 넣음 (가장자리에 붙임)
    _h=sk in HROW or (sk in NEWM and not any(_mv(o,'yMultiplier') for o in ob));_v=sk in VROW or (sk in NEWM and not any(_mv(o,'xMultiplier') for o in ob))
    NR=1 if _h else N;NC=1 if _v else N
    tw=max(40,1400//N) if sk not in STRIP else 1400//(STRIP[sk][1]-STRIP[sk][0]);th=round(tw*im.height/im.width);im=im.resize((tw,th),Image.LANCZOS)   # 칸 먼저 줄이고 이어 붙임(메모리)
    # 12/29 제이: 한 방향만 반복하는 맵도 기존처럼 정사각형 틀 · 가운데 한 줄 + 나머지는 어두운 빈칸 (게임 가이드 지도 모양)
    big=Image.new('RGB',(tw*N,th*N),(12,16,30));ox=(N-NC)//2*tw;oy=(N-NR)//2*th
    for i in range(NC):
        for j in range(NR):big.paste(im,(ox+i*tw,oy+j*th))
    cx=c;cy=c
    out=f'{sk.lower()}.png';big.quantize(colors=256,method=Image.FASTOCTREE).save(R/f'assets/vs/map/a/{out}')
    st=next(o for o in ob if o['name']=='PlayerStart');fx=lambda o:(o['x']-l)/(r-l);fy=lambda o:(o['y']-t)/(b-t)
    # 12/29 제이: 갈로의 탑은 관이 남북에 하나씩 (본편 관 위 9칸 + 이 장 관 아래 8칸) → 둘 다 둠
    P=[]
    for o in ob:
        kd=KEEP[o['name']]
        if kd=='rel':continue
        if sk in NOYEL and o['type'] in ('LEFT','RIGHT','GOLD','SILVER'):continue
        xm=_mv(o,'xMultiplier');ym=_mv(o,'yMultiplier')
        if xm or ym:x=(cx+fx(st)+xm)/N;y=(cy+fy(st)+ym)/N
        else:x=(cx+fx(o))/N;y=(cy+fy(o))/N
        if _ch(o)<1:continue   # 12/30 100%만
        if kd=='boss' and not o['props'].get('enemyType'):continue
        P.append({'k':kd,'t':o['props'].get('enemyType','') if kd=='boss' else o['props'].get('cffCharacterType','') if kd=='cof' else o['type'],'x':round(min(98,max(2,x*100)),1),'y':round(y*100,1),'xm':xm,'ym':ym,'ch':float(o['props'].get('chance',1))})
    # 12/28 제이: 같은 장비가 여러 자리(클로버 4 · 시금치 4)면 하나만 → 나올 확률 제일 높은 자리(같으면 시작에서 가까운 쪽)
    best={}
    for q in P:
        if q['k']!='it':continue
        r=(-q['ch'],abs(q['xm'])+abs(q['ym']));
        if q['t'] not in best or r<best[q['t']][0]:best[q['t']]=(r,q)
    P=[q for q in P if q['k']!='it' or best[q['t']][1] is q or sk in KEEPALL]
    for q in P:q.pop('ch',None)
    from collections import defaultdict   # 12/28 같은 칸에 겹친 핀(왕관 · 티라미수)은 좌우로 살짝 벌림 · 게임에서도 그 근처에 같이 있음
    G=defaultdict(list)
    for q in P:G[(q['x'],q['y'])].append(q)
    for g in G.values():
        for i,q in enumerate(g):q['x']=round(q['x']+(i-(len(g)-1)/2)*1.6,1)
    if sk in STRIP:
        a0,a1,b0,b1=STRIP[sk];box=((c+a0)*tw,(c+b0)*th,(c+a1)*tw,(c+b1)*th);big=big.crop(box)
        big.quantize(colors=256,method=Image.FASTOCTREE).save(R/f'assets/vs/map/a/{out}')
        for q in P:q['x']=round((q['x']/100*N*tw-box[0])/big.width*100,1);q['y']=round((q['y']/100*N*th-box[1])/big.height*100,1)
        M[sk]['strip']=f'{a1-a0}×{b1-b0}'
    M[sk].update({'img':f'/assets/vs/map/a/{out}','w':big.width,'h':big.height,'tile':False,'mult':N,'pins':P})
    json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
# 12/29 제이: 반복 패턴 없이 한 번으로 끝나는 맵 (빛과 어둠 1장 심오한 전통 = 게임 스샷: 성경 · 촛대 위 · 관 7~8시) → 이어 붙이지 않고 hardBounds만 · 겉 위치 그대로 (숨은 값 없음)
ONE={'ADV_IME_1_Chapel'}
for sk in ONE:
    f=T/f'{sk}.json'
    if not f.exists():continue
    d=json.load(open(f));im=Image.open(T/f'{sk}.png').convert('RGB')
    hb=((S.get(sk) or [{}])[0].get('tileset') or {}).get('hardBounds')
    l,t,r,b=(hb['x'],hb['y'],hb['x']+hb['width'],hb['y']+hb['height']) if hb else (0,0,im.width,im.height)
    im=im.crop((l,t,r,b));sc=min(1,1400/max(im.size));im=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
    out=f'{sk.lower()}.png';im.quantize(colors=256,method=Image.FASTOCTREE).save(R/f'assets/vs/map/a/{out}')
    P=[]
    for o in d['objs']:
        kd=KEEP.get(o['name'])
        if o['go'].count('/')<3 or not kd or kd=='rel':continue
        P.append({'k':kd,'t':(o.get('props') or {}).get('enemyType','') if kd=='boss' else (o.get('props') or {}).get('cffCharacterType','') if kd=='cof' else o['type'],'x':round((o['x']-l)/(r-l)*100,1),'y':round((o['y']-t)/(b-t)*100,1)})
    M[sk]={'img':f'/assets/vs/map/a/{out}','w':im.width,'h':im.height,'tile':False,'pins':P}
    json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
# 12/29 제이: 지역 보스 자리 💀 (블러드문 3장 = 가운데 제단 발판 밟으면 사르곤 소환 · 제이 확인) + 🌀 순간이동 자리
BOSSPIN={'ADV_BMN_003'}
import numpy as np
for sk in BOSSPIN:
    f=T/f'{sk}.json'
    if not f.exists() or sk not in M:continue
    d=json.load(open(f));pins=M[sk]['pins']
    raw=[(o['x'],o['y'],o['type'] or o['go'].split('/')[-1]) for o in d['objs'] if o['go'].count('/')>=3]
    A=[];B=[]
    for q in pins:
        for x,y,t in raw:
            if (q['t'] and t==q['t']) or (q['k']=='st' and t=='PlayerStart'):A.append((x,y));B.append((q['x'],q['y']));break
    if len(A)<2:continue
    A=np.array(A,float);B=np.array(B,float)
    ax=np.polyfit(A[:,0],B[:,0],1) if np.ptp(A[:,0])>0 else None;ay=np.polyfit(A[:,1],B[:,1],1) if np.ptp(A[:,1])>0 else None
    if ax is None or ay is None:continue
    pins=[q for q in pins if q['k'] not in('boss','tel')]
    for o in d['objs']:
        n=o['go'].split('/')[-1]
        if n.startswith('BossSpawn') or 'BossTeleport' in n:
            pins.append({'k':'boss' if n.startswith('BossSpawn') else 'tel','t':o['type'],'x':round(float(np.polyval(ax,o['x'])),1),'y':round(float(np.polyval(ay,o['y'])),1)})
    M[sk]['pins']=pins
    json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
# 12/28 일 몰리제(은퇴) = 타일 맵이 아니라 배경 그림 한 장 (vs_local_assets_bg_molise) · 오브젝트 데이터 없음
#  → 배경 9×9 이어 붙이고 반지 4개는 제이 스샷 기준 십자가 (🟡 거리 축소: 실제론 훨씬 멀리) · 큰 식물들 = 몰리사노(적)라 핀 X
MO=R/'tools/proto/map/src/bg_molise.png'
if MO.exists():
    N=9;t=Image.open(MO).convert('RGB');tw=1400//N;t=t.resize((tw,tw),Image.LANCZOS);big=Image.new('RGB',(tw*N,tw*N))
    for i in range(N):
        for j in range(N):big.paste(t,(i*tw,j*tw))
    big.quantize(colors=256,method=Image.FASTOCTREE).save(R/'assets/vs/map/a/adv_poe_6_molise.png')
    c=50.0;dd=round(4/N*100,1)
    M['ADV_POE_6_Molise']={'img':'/assets/vs/map/a/adv_poe_6_molise.png','w':big.width,'h':big.height,'tile':False,'pins':[
        {'k':'st','t':'','x':c,'y':c},{'k':'it','t':'SILVER','x':c,'y':c-dd},{'k':'it','t':'GOLD','x':c,'y':c+dd},{'k':'it','t':'LEFT','x':c-dd,'y':c},{'k':'it','t':'RIGHT','x':c+dd,'y':c}]}
    json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
# 12/28 제이: 숨은 값이 없는(전부 0) 맵도 같은 장비 여러 자리면 하나만 · 시작에서 가까운 자리
DEDUP={'ADV_POE_4_Orchard'}   # 썩은 과수원 = 제이 스샷 일치 (시작 위 꽃 · 클로버 · 시금치 · 월계수 무더기 + 멀리 북쪽 붉은 장미 덩쿨)
for sk in DEDUP:
    if sk not in M:continue
    st=next((q for q in M[sk]['pins'] if q['k']=='st'),None);seen={};out=[]
    for q in sorted(M[sk]['pins'],key=lambda q:((q['x']-st['x'])**2+(q['y']-st['y'])**2) if st else 0):
        if q['k']=='it':
            if q['t'] in seen:continue
            seen[q['t']]=1
        out.append(q)
    M[sk]['pins']=out
# 12/29 제이: 1665호실은 게임에서 위아래 반대 (위층 시작 → 맨 아래 관) · 상인 금지(isMerchantBanned) · 관은 데이터 없음 → 제이 확인으로 맨 아래 빨간 방
# 12/30 제이: 포스카리 3장 = 상인(사미 · 지렁이)이 맵 밖 남쪽에 있음 → 스테이지 데이터 merchantXPos/YPos 로 (지도 밖이면 가장자리에 붙이고 표시)
MERPOS={'ADV_FOSCARI_003'}
for sk in MERPOS:
    d=json.load(open(T/f'{sk}.json'));W_,H_=d['w'],d['h']
    for a in S[sk][0].get('adventureMerchants') or []:
        x=a['merchantXPos']-d['x0']*32;y=-a['merchantYPos']+d['y0']*32+H_
        far=not(0<=x<=W_ and 0<=y<=H_)
        M[sk]['pins'].append({'k':'mer','t':a['merchantCharacter'],'x':round(min(97,max(3,x/W_*100)),1),'y':round(min(96,max(4,y/H_*100)),1),'far':'남쪽' if far and y>H_ else ('북쪽' if far and y<0 else '') })
# 12/30 제이: 문스펠 7장 = 벨벳 십이면체 · 기도문은 게임 지도에 안 나옴 (다른 DLC 템 조건 🟡) → 뺌
DROP={'ADV_M007MOONSPELL':{'BMN_DODECAHEDRON','PRAYERS'}}
for sk,ts in DROP.items():
    if sk in M:M[sk]['pins']=[q for q in M[sk]['pins'] if q['t'] not in ts]
FLIPV={'ADV_BMN_006':[{'k':'cof','t':'','x':50.0,'y':98.0}]}
for sk,add in FLIPV.items():
    if sk not in M:continue
    f=R/M[sk]['img'].lstrip('/');im=Image.open(f);im.transpose(Image.FLIP_TOP_BOTTOM).save(f)
    M[sk]['pins']=[dict(q,y=round(100-q['y'],1)) for q in M[sk]['pins'] if q['k']!='mrc']+add
# 1/1 제이: 좌우로만 이어지는 맵 = 위아래 빈칸 자르기 (캐슬 2장 캐슬 회랑) · 값 = 남길 높이
VCROP={'ADV_OTC_001_002_Entrance':440}
for sk,H_ in VCROP.items():
    m=M.get(sk)
    if not m or m.get('hrow') and m['h']==H_:continue
    f=R/m['img'].lstrip('/');im=Image.open(f);y0=im.height//2-H_//2;im.crop((0,y0,im.width,y0+H_)).save(f)
    for q in m['pins']:q['y']=round((q['y']/100*im.height-y0)/H_*100,1)
    m['h']=H_;m['hrow']=True
json.dump(M,open(J,'w'),ensure_ascii=False,indent=0)
for k,v in M.items():print(k,v['w'],v['h'],'3x3' if v['tile'] else '',len(v['pins']),'mer:'+','.join(q['t'] for q in v['pins'] if q['k']=='mer'))
