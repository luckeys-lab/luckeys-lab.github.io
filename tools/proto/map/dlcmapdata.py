# DLC 지도 데이터 (12/12) · dlcr.py 결과(/tmp/dlcmap_<k>.png/.json) → data/vs/dlc/maps.json + assets/vs/map/d/<k>.png
# 규칙 basic §4: 장비 · 관 · 유물 · 반지 · 메탈리오 · 아르카나 상자 + 특수(봉인 · 발판 · 텔레포트) · 확률 자리 = 확정 하나만
import json
from PIL import Image
R='/home/claude/luckeys-lab.github.io';I=json.load(open(R+'/data/vs/items.json'))
M=[('ms','ms','MOONSPELL','문스펠산'),('fs','fs1','FOSCARI','Foscari 호수'),('fs','fs2','FOSCARI2','Foscari 심연'),('em','em','POLUS','Polus 레플리카'),
   ('og','og1','FB_GALUGA','네오 갈루가'),('og','og2','FB_HIGHWAY','빡빡한 하이웨이'),('ac','ac','LEM_CHAMBER','안테 챔버'),('bm','bm','BMN_BLOODMOON','붉은 달 장원')]
SP={'FS_SEAL1':'호수의 봉인','FS_SEAL2':'심연의 봉인','FS_SEAL3':'추방자의 봉인','EventTarget':'긴급사태 발판','BossPlateSpawn':'빅 퍼즈 발판','TELEPORT':'텔레포트','StatueLocation':'쿠자타 동상','ARCANACHEST':'아르카나 상자'}
out=[]
for g,f,k,n in M:
    d=json.load(open(f'/tmp/dlcmap_{f}.json'));im=Image.open(f'/tmp/dlcmap_{f}.png');W,H=im.size
    s=min(1,1400/max(W,H));w,h=int(W*s),int(H*s)
    im.resize((w,h),Image.LANCZOS).quantize(256,method=Image.Quantize.MEDIANCUT).save(f'{R}/assets/vs/map/d/{f}.png',optimize=True)
    pos=lambda o:[round(o['px']/W*100,1),round(o['py']/H*100,1)]
    cand=[];st=[]
    for o in d['objs']:
        nm,t=o['name'],o['type']
        if nm=='PlayerStart':st.append(pos(o));continue
        if nm in('Weapon','RELIC','Yellow'):
            if t not in I and 'DW_'+t in I:t='DW_'+t
            it=I.get(t)
            if not it:continue
            ch=o['pr'].get('chance');ch=float(ch) if ch else None
            cand.append({'t':t,'n':it['n'],'i':it.get('i'),'xm':0,'ym':0,'ch':ch,'pos':pos(o)})
        elif nm=='CFF':cand.append({'t':'CFF','n':'관','i':None,'xm':0,'ym':0,'ch':None,'pos':pos(o)})
        elif nm in SP:cand.append({'t':nm,'n':SP[nm],'i':None,'xm':0,'ym':0,'ch':None,'pos':pos(o),'sp':1})
    # 확률 자리: 같은 t 중 확정(ch 없음 · 1 이상)만 · 확정이 없으면 가장 높은 하나
    ob=[];by={}
    for o in cand:by.setdefault(o['t'],[]).append(o)
    for t,L in by.items():
        sure=[o for o in L if o['ch'] is None or o['ch']>=1]
        ob+=sure if sure else [max(L,key=lambda o:o['ch'])]
    out.append({'g':g,'k':k,'n':n,'tiled':False,'img':f'/assets/vs/map/d/{f}.png','w':w,'h':h,'o':ob,'st':st[:1],'far':[],'road':k=='FB_HIGHWAY'})
    print(g,n,len(cand),'→',len(ob))
json.dump(out,open(R+'/data/vs/dlc/maps.json','w'),ensure_ascii=False,separators=(',',':'))
