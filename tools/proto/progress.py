# 12/17 제이: 진행 현황 % → data/vs/progress.json (python3 -I)
# 기본 공략 = 완성 (레벨 · 생존 · 진화 · 통합 · 스킬 레벨 · "○○로 아무 적 N" · 치트 코드)
# 검수 대상 = 📍 위치 · ⚔ 특정 대상 · ⚔ 특정 조건 · 🔐 비밀  → VERIFIED(제이 확인)에 들면 완성
import json,re
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'data/vs'
J=lambda p:json.loads((D/p).read_text(encoding='utf-8'))
u=J('dlc/unlocks.json');ed=J('ed/unlocks.json')['unlocks'];sec=J('secrets.json');cvs=list(J('cv/secret_raw.json'));base=J('base_unlocks.json')
# ✅ 제이 검수 끝 (늘어나면 여기에 추가)
VERIFIED={'bm':{'bm-BMN17_EvolveScreamsOfTheVoi', 'bm-BMN22_Survive15BaalThasar', 'bm-BMN13_UniteFire', 'bm-BMN14_GetMiseryToLevel9', 'bm-BMN11_GetFireBallToLevel6', 'bm-BMN04_Survive15Calogero', 'bm-BMN19_DefeatAllBosses', 'bm-BMN10_Survive15Sargon', 'bm-BMN18_Defeat6000Witches', 'bm-BMN23_EvolveBlackenFirmam', 'bm-BMN15_Die7TimesWithFool', 'bm-BMN05_EvolveAshella', 'bm-BMN21_DefeatBaal', 'bm-BMN01_FindCoffinMalice', 'bm-BMN24_25MinuteBoss', 'bm-BMN03_EvolveScarletNeedle', 'bm-BMN07_EvolveIncineration', 'bm-BMN12_GetFireWallToLevel6', 'bm-BMN25_FindMap_Bloodmoon', 'bm-BMN20_BreakStatue', 'bm-BMN16_GetScreamsToLevel7', 'bm-BMN02_Survive15Malice', 'bm-BMN06_Survive15Ashtart'},  # 12/26 제이: 블러드문 전부
 'em':{'em-CHAL01_FindCoffin','em-CHAL17_Defeat6000Cute','em-CHAL19_DefeatBoss25','em-CHAL20_FindMap'},  # 1/2 제이: 긴급회의 완료 (관 = 캡처 · 25분 보스 · 적 목록 · 지도 자리 = 게임 원본)
 'ac':{'ac-LEM_FindJokerDisc','ac-LEM_FindCoffin1','ac-LEM_GetInfernolatroToLevel6','ac-LEM_EvolveInfernolatro','ac-LEM_GetFibonacciToLevel6','ac-LEM_EvolveFibonacci','ac-LEM_GetGrosMichelToLevel6','ac-LEM_EvolveGrosMichel','ac-LEM_GetRichRocketToLevel6','ac-LEM_EvolveRichRocket','ac-LEM_DefeatBoss'},  # 12/26 제이: 안테 챔버 전부
 'base':{'b-FindAntipyretic','b-FindManyGildedClovers','b-Defeat1000SelfDestructEnemies','b-FindMPShout','b-GetMartHelloToLevel7','b-EvolveMartHello','b-Survive20minutesInScutum','b-FindAmimic','b-EvolveGarneton','b-Dark_14Amberborne','b-Dark_07Cannone','b-Dark_15Challenge','s-FeedTheCrows','s-TrioChallenge','s-KillBatDragonScutum','b-DefeatBatDragons','s-BatDragonsCount2'},'cv':{'bloodisthicker','vaccuumproserpina','skelenun','aljibarian','odakira','dampmage','gemstonelegacy','abouttimeyoushowedup','ismycontrollerbroken','platonicpartners','tp_draculamega','tp_clocktower','tp_arsenal','tp_librarian','tp_familiar','tp_innocent','tp_hammer','tp_wind','tp_brauner','tp_dario','tp_graham','tp_ferryman','tp_axearmor','tp_frozenshade','tp_keremet','tp_stella','tp_loretta','tp_cavetroll','tp_deathmega','enviousblade','hophophophophophophophophophophophophop','rulersword','nomancandefy','inadvertentresurrector','theysmelldifferent','tp_soleil','tp_dmitri','tp_joachim','tp_walter','tp_carmilla','tp_olrox','tp_fleaman','tp_succubus','tp_sniper','tp_blackmore','tp_malphas','tp_death','tp_galamoth'},'ms':{'ms-MOON01_FindCoffin','ms-MOON13_Defeat6kWater','ms-MOON14_FindNightSword','ms-MOON24_FindPearlMagatama','ms-MOON25_EvolveFestiveWinds','ms-MOON16_DefeatBossRuins','ms-MOON18_FindMap_Moonspell'},'og':{'og-FB_01_Find__Coffin','og-FB_02_SurvivLong','og-FB_03_EvolveLong','og-FB_04_SurvivShort','og-FB_05_EvolveShort','og-FB_06_SurvivSpread','og-FB_07_EvolveSpread','og-FB_08_SurvivLaser','og-FB_09_EvolveLaser','og-FB_10_Find__Coffin','og-FB_11_SurvivFire','og-FB_12_EvolveFire','og-FB_13_SurvivSonic','og-FB_14_EvolveSonic','og-FB_15_SurvivCross','og-FB_16_EvolveCross','og-FB_17_Find__Barrier','og-FB_18_SurvivPrism','og-FB_19_EvolvePrism','og-FB_20_Find__Rapid','og-FB_21_SurvivHoming','og-FB_22_EvolveHoming','og-FB_23_Find__Grenade','og-FB_24_SurvivMines','og-FB_25_EvolveMines','og-FB_26_DefeatSpecial','og-FB_27_SurvivClaw','og-FB_28_EvolveClaw','og-FB_29_DefeatBoss','og-FB_30_Find__Map'},'fs':{'fs-FOSC01_FindCoffin','fs-FOSC02_Survive15Eleanor','fs-FOSC03_GetStreamToLevel6','fs-FOSC04_GetStrikeToLevel6','fs-FOSC05_UniteSpells','fs-FOSC06_Survive15Viktor','fs-FOSC07_EvolveEskizzibur','fs-FOSC08_Survive15Keira','fs-FOSC09_EvolveFlashArrow','fs-FOSC10_BreakSeal1','fs-FOSC11_BreakSeal2','fs-FOSC12_BreakSeal3','fs-FOSC13_Survive15Luminaire','fs-FOSC14_EvolvePrismatic','fs-FOSC15_Survive15Genevieve','fs-FOSC16_EvolveShadow','fs-FOSC17_Defeat100kGenevieve','fs-FOSC18_Defeat6kFairy','fs-FOSC19_Defeat6kHorror','fs-FOSC20_DefeatBossLake','fs-FOSC21_DefeatBossAbyss','fs-FOSC22_FindMap_Foscari'},'ed':{'ed-1','ed-2','ed-21','ed-22','ed-23','ed-24','ed-25','ed-30','ed-31','ed-32','ed-33','ed-34','ed-35','ed-36','ed-37','ed-38','ed-39','ed-40','s-EME_CATS','s-EME_KINA','s-EME_IMAKOO','s-EME_DEMON','ed-41'}}
CV_BASIC={'tp_mariab','tp_bluecornell','tp_celia','tp_elizabethmega','tp_olroxmega','tp_deathmega','tp_draculamega','tp_chaos'}   # 진화 · 아무 적 10만 · 전부 해금 = 기본
BASIC_SPECIAL={'bm-13'}
def target(g,r):
    c=r['cat'];t=r['text']
    if ('진화' in t and not re.search('찾|발견',t)) or '통합' in t:return None
    if c=='find':return '⚔ 특정 조건' if '획득' in t else '📍 위치'
    if c=='kill':return None if re.search(r'적[을]?\s*[0-9]|적 1명|적을',t) else '⚔ 특정 대상'
    if c=='special':return None if f'{g}-{r["n"]}' in BASIC_SPECIAL else '⚔ 특정 조건'
    return None
out={}
# 본편: 1.17 전까지 완성 (제이) · 1.17 위치·비밀만 검수 대상
B117=[('b-FindManyGildedClovers','📍 위치','금박 클로버 40개'),('b-FindMPShout','📍 위치','MP 샤우트'),('b-FindAmimic','📍 위치','아미믹 (특수 보스)'),('b-FindAntipyretic','⚔ 특정 조건','탐욕의 벽 큰 피해 → 해열제'),
      ('b-DefeatBatDragons','⚔ 특정 대상','광기의 숲 박쥐 드래곤'),('s-BatDragonsCount2','⚔ 특정 대상','일 몰리제 박쥐 드래곤'),
      ('s-FeedTheCrows','🔐 비밀','까마귀에게 옥수수 (허스커)'),('s-TrioChallenge','🔐 비밀','트리스테베레 경 · 체스텔로 · 치코바 (리얼 트리오)'),('s-KillBatDragonScutum','🔐 비밀','비거스 디스커스 박쥐 드래곤 (카오스 제트)')]
VB=VERIFIED.get('base',set())
tot=len(base)+len(sec[0]['rows']);left=[x for x in B117 if x[0] not in VB]
out['base']={'name':'🧛 본편','total':tot,'left':len(left),'items':[{'k':k,'w':w,'t':t} for k,w,t in left]}
for g,v in u.items():
    T=[];n=len(v['rows'])
    if g=='cv':
        n+=len(cvs);T=[{'k':'s-'+k,'w':'🔐 비밀','t':k} for k in cvs if k not in VERIFIED['cv'] and k not in CV_BASIC]
    else:
        for r in v['rows']:
            w=target(g,r)
            if w and f'{g}-{r["id"]}' not in VERIFIED.get(g,set()):T.append({'k':f'{g}-{r["id"]}','w':w,'t':r['text']})
    out[g]={'name':v['name'],'total':n,'left':len(T),'items':T}
EDT=[{'k':f'ed-{x["n"]}','w':'📍 위치' if x['type'] in('발견','찾아서진화') else '⚔ 특정 대상' if x['type']=='사냥' else '⚔ 특정 조건','t':x['text']} for x in ed if x['type'] in('발견','사냥','찾아서진화','특수')]
EDS=[r for r in sec[1]['rows'] if not r['id'].startswith('_cheat')]
EDT+=[{'k':'s-'+r['id'],'w':'🔐 비밀','t':r['d']} for r in EDS]
EDT=[x for x in EDT if x['k'] not in VERIFIED.get('ed',set())]
out['ed']={'name':'💎 에메랄드 디오라마','total':len(ed)+len(EDS),'left':len(EDT),'items':EDT}
for o in out.values():o['pct']=round(100*(o['total']-o['left'])/o['total'])
T=sum(o['total'] for o in out.values());Lf=sum(o['left'] for o in out.values())
res={'all':{'total':T,'left':Lf,'pct':round(100*(T-Lf)/T)},'groups':out}
(D/'progress.json').write_text(json.dumps(res,ensure_ascii=False,indent=0),encoding='utf-8')
print(res['all'],{g:(o['pct'],o['left']) for g,o in out.items()})
