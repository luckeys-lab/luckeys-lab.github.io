#!/usr/bin/env python3
"""12/26 제이: ADV 테스트 페이지 (숨은 페이지 · 메뉴 X) · 한 권의 책처럼 · 9개 세계 전부
데이터 = 게임 resources.assets (AdventureData · AdventureStages · AdventureMerchants · I2Languages 한글)
gen.py 가 안 돌림 → 손으로: python3 tools/adv_test.py && python3 tools/build.py"""
import json,html,pathlib,re
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'data/vs'
A=json.load(open(D/'adv/AdventureData.json',encoding='utf-8-sig'));S=json.load(open(D/'adv/AdventureStages.json',encoding='utf-8-sig'))
M=json.load(open(D/'adv/AdventureMerchants.json',encoding='utf-8-sig'))
KO=json.load(open(D/'adv/ko.json',encoding='utf-8'));IT=json.load(open(D/'items.json',encoding='utf-8'))
esc=lambda s:html.escape(str(s or ''))
def ko(k,d=''):return KO.get(k) or d
# 세계 순서 · 주소 · 색 · 제목 오역(게임 문구 그대로 + 오역 표시)
W=[('ADV_POES_001','adv-garlic','#c9e07a',None),('ADV_IMEL_001','adv-lightdark','#e0c6ff',None),('ADV_SHEMOON_001','adv-iceage','#7fd8d0',None),
   ('ADV_LMS_001','adv-moonspell','#ff9fb6',None),('ADV_TIDES_001','adv-foscari','#7fb6ff',('Foscari','포스카리')),('ADV_EMER_001','adv-emergency','#ff8a7a',None),
   ('ADV_FBLOOD_001','adv-guns','#ffc26b',('작전 총기','오퍼레이션 건즈')),('ADV_OTC_001','adv-otc','#d9a7ff',None),('ADV_BMN_001','adv-bloodmoon','#ff6b6b',None)]
WI={'ADV_POES_001':('🧄','마늘 천국'),'ADV_IMEL_001':('🌗','빛과 어둠'),'ADV_SHEMOON_001':('❄️','빙하기'),'ADV_LMS_001':('🌙','문스펠'),'ADV_TIDES_001':('🌊','포스카리'),
    'ADV_EMER_001':('🚀','긴급회의'),'ADV_FBLOOD_001':('🔫','작전 총기'),'ADV_OTC_001':('🦇','캐슬바니아'),'ADV_BMN_001':('🌕','블러드문')}
# 제이가 직접 플레이로 확인한 것만 (스테이지 키 → 줄)
WALIAS={'KNIFE':['칼'],'MS_LUNAR3_BIGHT':['루나브라이트'],'DW_MS_LUNAR3_BIGHT':['루나브라이트'],'VENTO2':['붉은장비 덩굴'],'BMN010_FIRE1_FALL':['파이어폴'],'DW_BMN010_FIRE1_FALL':['파이어폴']}   # 12/29 블러드문 #13: 문장 '파이어폴' = 무기 '화염 낙하'   # 게임 원문 이름이 무기 이름이랑 다른 것 (붉은장비 덩굴 = 붉은 장미 덩쿨 오타)
# 12/28 제이: 원정 일지 조건
#  AFTER = 이 장이 열려야 일지에 나옴 (마늘 진화 = 붉은 심장 → 2장 젠나로 상인에서 삼 · 첫판엔 해금 안 됨)
#  RND = 열외 칸: 랜덤 이벤트로 먼저 풀릴 수 있음 (제이가 1장 첫판에서 몰리사니 떼로 해금)
ENDING=set()   # 12/28 은퇴를 엔딩으로 했다가 되돌림 → 제이: 은퇴 = 일 몰리제 (식물 많은 맵 · 플레이함)
GUIDE={w[0] for w in W}   # 12/28 제이: 해금 공략 줄 규칙 전체 적용 (마늘 검수 후)
AFTER={'POES_ACH012':'ADV_POE_2_Forest'}
RND={'POES_ACH006':'몰리사니 떼'}
NMS=sorted(((k,v['n']) for k,v in IT.items() if not k.startswith('MER_') and v.get('n') and len(v['n'])>=3 and v.get('t','').split(' ')[0] in('스킬','패시브','진화')),key=lambda x:-len(x[1]))
import hashlib
def imv(u):   # 12/29 지도 그림 바뀌면 폰이 예전 그림 기억 안 하게 (?v=)
    f=R/u.lstrip('/');return u+('?v='+hashlib.md5(f.read_bytes()).hexdigest()[:8] if f.exists() else '')
EN={e['id']:e['n'] for g in json.load(open(D/'dlc/bestiary.json',encoding='utf-8')).values() for e in g if isinstance(e,dict) and e.get('id')}   # 12/29 적 한글 이름 (우화집)
EN.update({'TP_ADV_BOSS_'+k[4:]:v['n'] for k,v in IT.items() if k.startswith('CVB_') and v.get('n')});EN['TP_ADV_BOSS_PHANTOMBAT']='빅 배트'   # 1/1 제이: 캐슬 ADV 보스 이름 = 보스 카드 이름 (영어로 나오던 것)
# 12/29 제이: 다 끝내고 🔄 갱신하면 엔딩 (유화 작성 · 게임엔 엔딩 문구 없음)
ENDTXT={'ADV_SHEMOON_001': '불새의 불꽃이 얼음 위로 번지자, 얼어붙은 세상이 천천히 숨을 내쉬었습니다. 모르타치오의 뼈는 여전히 덜그럭거렸지만, 이번엔 웃음소리처럼 들렸죠. 그리고 그날 저녁, 오래도록 비어 있던 식탁 위에 따끈한 로스트 치킨이 올랐습니다.', 'ADV_POES_001': '포는 결국 은퇴 생활 사흘 만에 의자에서 일어났습니다. "쉬는 것도 일이네." 그는 투덜대며 마늘 한 자루를 어깨에 멨죠. 세상은 여전히 악취가 났고, 우리의 영웅도 여전히 악취가 났습니다. 그래서 딱 좋았습니다.', 'ADV_IMEL_001': '마그나 예배당의 종이 멈추었을 때, 이멜다는 비로소 알았습니다. 진짜 적은 천국도 지옥도 아닌, 한쪽만 옳다고 믿는 마음이었다는 걸. 푸냘라가 총을 내려놓았고, 두 자매는 처음으로 아무것도 쏘지 않은 밤을 보냈습니다.', 'ADV_LMS_001': '여덟 개의 머리가 모두 쓰러지고, 문스펠 산 위로 다시 달이 떠올랐습니다. 슈토는 여전히 가끔 오니로 변했고, 타누키들은 여전히 꼬리를 흔들었죠. 미앙은 그걸로 됐다고 생각했습니다. 고향이란, 원래 좀 시끄러운 곳이니까요.', 'ADV_EMER_001': '표본실의 콩 생물은 무사히 우주로 방출되었습니다. 실종된 크루원들도 하나둘 돌아왔지만, 누가 처음부터 거짓말을 했는지는 끝내 아무도 몰랐죠. 레드는 보고서 맨 아래에 한 줄을 적었습니다. "다음 회의는 메신저로."', 'ADV_FBLOOD_001': '알 산란지가 불길에 휩싸이고, 본부에서 마침내 무전이 들어왔습니다. "수고했다, 콘트라 유닛. 그런데… 대통령의 사촌의 조카의 개는?" 그 순간, 헬기 문틈으로 꼬리 하나가 신나게 흔들리고 있었습니다.', 'ADV_TIDES_001': '그리고 그들은 모두 살았습니다. 행복하게. 오래도록. 영원히. …라고 적힌 책장을, 누군가 조용히 넘겼습니다. 호수는 오늘도 잔잔했고, 다음 장은 아직 아무도 읽지 않았습니다.', 'ADV_OTC_001': '무한 회랑의 끝에서, 시간과 죽음이 동시에 멈춰 섰습니다. 채찍을 든 손이 떨렸지만, 벨몬트의 후손은 끝내 놓지 않았죠. 성은 다시 무너졌습니다. 언젠가 또 일어나겠지만, 그때도 누군가는 채찍을 들 겁니다.', 'ADV_BMN_001': '붉은 달이 저물고, 저택의 뒤틀린 복도에도 고요가 찾아왔습니다. 신과 마주하고도 살아남은 블러드문 일족은 깨달았습니다. 그들이 찾던 유산은 성배도, 왕관도 아닌, 끝까지 함께 걸어온 서로였다는 것을.'}
HIDE1={'ADV_LMS_001'}   # 12/29 제이: 문스펠 에피1 = 오로치마리오 1분 전투판 → 에피1만 열려 있을 땐 원정일지 숨김
PUB=['ADV_SHEMOON_001','ADV_POES_001','ADV_IMEL_001','ADV_BMN_001','ADV_LMS_001','ADV_TIDES_001','ADV_FBLOOD_001','ADV_EMER_001','ADV_OTC_001'];PUBT=[];MAPOK=set(PUB)   # 1/1 제이: 지도 검증 끝난 세계 = 🟡 안 붙임 · 12/29 공개 (지도 검증 끝)
STARTW={'PEARLMAGATAMA':'GEKKOJIN'}   # 12/30 제이: 문스펠 #8 펄 마가타마 = 게코진 시작 템 → 게코진 해금 뒤에 원정일지
EARLY={'FS001_ACH012':'📖 에피1 '+'세계를 먹는 자에서 30분까지 버티면 해금 (옆의 쥬느비에브 동료 · 럭키 확인)'}   # 12/30 제이: 캐릭터 해금 전에 동료로 풀리는 것 → 처음부터 일지
OVR={'BMN001_ACH005':'⚰️ 시작에서 위쪽 관으로 가기 → 관 대신 메갈로 바알타사르 등장 → 처치 · 🟡 나오는 시간은 확인 중','IMEL_ACH006':'💀 30분이 되면 종식자 등장 → 처치','SHEMOON_ACH005':'🍗 부활, 귀환에서 몰려나오는 닭 떼를 계속 처치','OTC_001_ACH078':'✨ 합체: 하얀 비둘기 + 검은 비둘기 → 둘 다 최고 레벨로 보물상자','OTC_001_ACH080':'✨ 진화: 월계수 + 좌 메탈리오 + 우 메탈리오 → 전부 최고 레벨로 보물상자','FS001_ACH011':'💀 새미로 진정한 공포에서 10만 마리 처치','CHAL_ACH019':'💀 호옥시나 = 쓰레기통 · 장난감 블록 · 치킨 너겟 · 눈덩이로 위장한 적 · 에피1 · 2 · 5 · 6 맵 곳곳 + 에피1 15~26분 · 에피3 15분 너겟 골렘 · 가까이 가야 공격됨','CHAL_ACH016':'🔫 피에라 데 투펠로 + 에잇 더 스패로우 → 피에라지 만들기 · 두 총 다 처음부터 레벨업에 나옴','CHAL_ACH010':'⬆️ 에피6 · 시험관의 고난에서 레벨 80'}   # 12/30 제이: 말장난 비밀 해금 풀이
STORY={w[0] for w in W}   # 12/29 제이: 정리된 이야기 모드 전체 적용 (처음 마늘 · 빙하기)   # 12/26 제이: 이야기 모드(장이 하나씩 열림 · 갱신 버튼) · 빙하기 먼저 보고 basic 정해서 전체 적용 · 12/28 마늘 천국 추가
NOTE={'ADV_OTC_001_006_Sunken':['🟡 이 지도는 게임 데이터로 그렸고 게임 화면과 비교하는 중입니다'],'ADV_OTC_001_007_Ecclesia':['💬 바닥에 진화 재료(스킬 · 패시브)가 모여 있는 맵입니다 · 생존이 남은 캐릭터로 오면 진화까지 한 판에 하기 좋습니다','🟡 지도는 게임 화면과 비교하는 중입니다 (바닥 장비가 더 있음)'],'ADV_POE_6_Molise':['🗺️ 일 몰리제는 배경 그림 한 장짜리 맵입니다. 반지 4개 위치는 게임 스샷 기준 (🟡 실제 거리는 지도보다 훨씬 멉니다) · 큰 식물들은 장식이 아니라 잡아야 하는 몰리사노입니다. · 🎲 #6을 랜덤 이벤트로 먼저 깨면 은퇴는 바로 엔딩입니다.']}   # 12/27 빙하기 1장 상인 = 데이터(화이트아웃 맵 안 ADV_SHEMOON_001 묶음 · 이멜다)로 지도 핀
MAPS={'WHITEOUT':'whiteout','CHAPEL':'chapel','COOP':'coop','FOREST':'forest','LIBRARY':'library','TOWER':'tower','ASTRALSTAIR':'astralstair'}
AM=json.load(open(D/'adv/maps.json')) if (D/'adv/maps.json').exists() else {}
BM={m['k']:m for m in json.load(open(D/'base_map.json'))}
BM.update({m['k']:m for m in json.load(open(D/'dlc/maps.json'))})   # 12/26 문스펠산 · 폴루스 · 호수 · 심연 (클래식 DLC 지도)
BMA={'ADV_FOSCARI_006':'FOSCARI','ADV_FOSCARI_007':'FOSCARI2'}   # 데이터 tileset.mapKey = Foscari / Foscari2
NOMAP={'MOLISE'}
def pin(cls,x,y,inner,pop='',title=''):
    return f'<span class="bpin {cls}"'+(f' data-pop="{pop}"' if pop else '')+f' title="{esc(title)}" style="left:{x}%;top:{y}%">{inner}</span>'
def mapbox(sk,st,nm,cofc=''):
    """12/26 ADV 지도: 전용 맵(게임 번들) 또는 본편 맵 + 핀 · ⭐ 시작 · ⚰️ 관 · 🛒 상인 · 장비 · 유물 (소모품 X)"""
    ps=[]
    if sk in AM:
        m=AM[sk];img,w,h=imv(m['img']),m['w'],m['h'];seen={}
        for q in m['pins']:
            x,y=q['x'],q['y'];kk=(x,y);n_=seen.get(kk,0);seen[kk]=n_+1;x=round(x+n_*2.2,1)   # 같은 자리 겹침 → 옆으로
            if q['k']=='rel':continue   # 12/27 어드벤처에선 유물 안 나옴 (verify_list)
            if q['k']=='st':ps.append(pin('bst',x,y,'⭐','','시작'))
            elif q['k']=='arc':ps.append(pin('barc',x,y,'<img src="/assets/vs/adv/arcanachest.png" alt="">','','🃏 아르카나 상자 (열면 아르카나 고르기)'))
            elif q['k']=='cof':
                c_=q.get('t') or cofc or st.get('cff','');ps.append(pin('bcof',x,y,'<i class="bcofi">⚰️</i>',ckey(c_) if c_ else '','관'+(' · '+cname(c_) if c_ else '')))
            elif q['k']=='mrc':
                ps.append(pin('bmer bmrc',x,y,'<img src="/assets/vs/cv/c/tp_librarian.png" alt="">','MER_COMMON','공통 상인 · 마스터 사서(캐슬 해금) · 트라우저(본편 해금)도 같은 자리'))
                if (mx_:=next((v for k,v in MRCX.items() if sk.startswith(k)),None)):ps.append(pin('bmer',round(x+2.6,1),y,f'<img src="{cimg(mx_)}" alt=""><b>🛒</b>','MER_'+mx_,'상인 · '+cname(mx_)+' (사서 옆 · 럭키 확인)'))   # 12/27 제이: 사서 아이콘만
            elif q['k']=='boss':ps.append(pin('bboss',x,y,'<img src="/assets/vs/cv/boss_skull.png" alt="">',ckey(q['t']) if q['t'] else '','지역 보스 소환 자리 · '+esc(EN.get(q['t'],q['t']))+(' (가운데 회색 제단 왼쪽의 작은 빨간 써클을 밟으면 나옴)' if q['t']=='BMN_BOSS_SARGON' else '')))
            elif q['k']=='tel':ps.append(pin('btel',x,y,'🌀','','보스 순간이동 자리 · '+esc(EN.get(q['t'],q['t']))))
            elif q['k']=='mer':ps.append(pin('bmer',x,y,f'<img src="{cimg(q["t"])}" alt=""><b>{"⬇️" if q.get("far")=="남쪽" else "⬆️" if q.get("far")=="북쪽" else "🛒"}</b>','MER_'+q['t'],'상인 · '+cname(q['t'])+(f' ({q["far"]}으로 지도 밖 멀리 · 시작에서 쭉 내려가기)' if q.get('far')=='남쪽' else f' ({q["far"]}으로 지도 밖 멀리)' if q.get('far') else '')))
            else:
                ic,wn,wk,_=wico(q['t'])
                shr=q['t'].startswith('C1_SHRINK')   # 12/31 제이: 긴급회의 미니 ○○ = 어떤 판은 🛒 어드벤처 상인 · 어떤 판은 패시브 (제이 확인)
                if ic:ps.append(pin('brel' if q['k']=='rel' else '',x,y,f'<img src="{ic}" alt="">',wk,wn+(' · 🟡 판에 따라 🛒 어드벤처 상인으로 나올 때도 있음' if shr else '')+(' · 이미 가진 유물이면 안 나옴' if q['k']=='rel' else '')))
    else:
        tst=st.get('tilesetStageType','');bm=BM.get(BMA.get(sk,tst))
        if tst in NOMAP:return '<div class="advmap ph">🗺️ 맵 데이터 없음 (본편에서도 지도 파일이 없는 맵)</div>'
        if not bm:return '<div class="advmap ph">🗺️ 어드벤처 전용 맵 · 그리는 중</div>'
        img,w,h=imv(bm['img']),bm['w'],bm['h']
        for x,y in bm.get('st',[]):ps.append(pin('bst',x,y,'⭐','','시작'))
        for o_ in bm.get('o',[]):
            it=IT.get(o_['t'],{})
            if it.get('t')=='소모품' or not o_.get('i'):continue
            x,y=o_['pos'];ps.append(pin('brel' if o_['t'].startswith('RELIC') else '',x,y,f'<img src="{o_["i"]}" alt="">',o_['t'],o_['n']))
    return (f'<div class="bmw{" wide" if sk in AM and AM[sk].get("hrow") else ""}"><div class="bmin"><img class="bmbg" src="{img}" alt="{esc(nm)} 지도" loading="lazy" width="{w}" height="{h}">'+rtsvg(sk,w,h)+''.join(ps)+'</div></div>'+(f'<p class="advnote">{ROUTE[sk][1]}</p>' if sk in ROUTE else '')
            +('<p class="advsm">⭐ 시작 · ⚰️ 관 · 🛒 어드벤처 상인 · 📚 공통 상인(마스터 사서 · 트라우저 같은 자리) · 장비'+(' · 🔁 같은 무늬가 반복되는 맵 (3×3으로 이어 붙임 · 핀은 가운데)' if sk in AM and AM[sk].get('tile') else (f' · 🔁 반복 맵 {AM[sk]["strip"]}장 가로로 이어 붙임 · 시작 = 왼쪽 · 오른쪽으로 갈수록 템' if sk in AM and AM[sk].get('strip') else (f' · 🔁 좌우로만 반복되는 맵 ({AM[sk]["mult"]}장 이어 붙임) · 시작 = 가운데' if AM[sk].get('hrow') else ' · 🔁 위아래로만 반복되는 맵 · 시작 = 가운데' if AM[sk].get('vcol') else f' · 🔁 반복 맵 {AM[sk]["mult"]}×{AM[sk]["mult"]}장 이어 붙임 · 시작 = 가운데 · 게임 가이드 지도 기준') if sk in AM and AM[sk].get('mult') else ''))+'</p>'))
def citem(c):return IT.get('CH_'+c) or IT.get('DC_'+c) or {}
def ckey(c):return 'CH_'+c if 'CH_'+c in IT else ('DC_'+c if 'DC_'+c in IT else '')
def cname(c):
    p,n,s=ko(f'characterLang/{{{c}}}prefix'),ko(f'characterLang/{{{c}}}charName'),ko(f'characterLang/{{{c}}}surname')
    n=' '.join(x for x in (p,n,s) if x);return n or citem(c).get('n') or c

# 1/1 제이: 찾기 해금 = 클래식처럼 글 + 🔍 확대 그림(노란 동그라미) + 🗺️ 미니 지도 (한 세계 먼저 → 확인 후 전체)
ZOOMW={w[0] for w in W}   # 1/1 제이: 빛과 어둠 확인 → 전체
from PIL import Image as _I, ImageDraw as _D
def near(k):   # 1/1 제이: 같은 템이 여러 자리면 시작에서 가까운 것부터 안내
    m=AM.get(k,{});ps=m.get('pins',[]);s_=next((q for q in ps if q['k']=='st'),None)
    return sorted(ps,key=lambda q:((q['x']-s_['x'])*m['w'])**2+((q['y']-s_['y'])*m['h'])**2) if s_ else ps
def zoomviz(sk,q,lab,ico,icp=''):
    m=AM.get(sk)
    if not m:return ''
    src=R/m['img'].split('?')[0].lstrip('/')
    if not src.exists():return ''
    Z=R/'assets/vs/adv/z';Z.mkdir(parents=True,exist_ok=True)
    tag=f"{sk}_{q['k']}_{q.get('t') or 'x'}_{int(q['x']*10)}_{int(q['y']*10)}".lower()
    zf=Z/f'{tag}.png';mf=Z/f'{sk.lower()}_mini.png'
    if not zf.exists() or zf.stat().st_mtime<src.stat().st_mtime:
        im=_I.open(src).convert('RGB');W_,H_=im.size
        cx,cy=q['x']/100*W_,q['y']/100*H_;bw=max(160,min(560,int(W_*.3)));bh=int(bw*.62)
        x0=int(min(max(0,cx-bw/2),max(0,W_-bw)));y0=int(min(max(0,cy-bh/2),max(0,H_-bh)))
        cr=im.crop((x0,y0,x0+bw,y0+bh));sc=max(1,480//bw) if bw<480 else 1
        cr=cr.resize((bw*sc if sc>1 else 480,int((bh*sc) if sc>1 else 480*bh/bw)),_I.NEAREST)
        f_=cr.width/bw;d=_D.Draw(cr);px,py=(cx-x0)*f_,(cy-y0)*f_;r_=26
        if icp and (R/icp.lstrip('/')).exists():   # 게임 그림을 그 자리에 (우리 지도엔 템 그림이 없어서)
            ic_=_I.open(R/icp.lstrip('/')).convert('RGBA');k3=max(1,40//max(ic_.size));ic_=ic_.resize((ic_.width*k3,ic_.height*k3),_I.NEAREST)
            cr.paste(ic_,(int(px-ic_.width/2),int(py-ic_.height/2)),ic_)
        if st_xy:=next(((x_['x'],x_['y']) for x_ in m['pins'] if x_['k']=='st'),None):
            sx,sy=(st_xy[0]/100*W_-x0)*f_,(st_xy[1]/100*H_-y0)*f_
            if 0<sx<cr.width and 0<sy<cr.height:d.regular_polygon((sx,sy,12),5,fill=(255,214,74),outline=(90,60,0))
        r_=max(r_,30)
        for k_ in range(4):d.ellipse((px-r_-k_,py-r_-k_,px+r_+k_,py+r_+k_),outline=(255,214,74))
        cr.save(zf,optimize=True)
    if not mf.exists() or mf.stat().st_mtime<src.stat().st_mtime:
        im=_I.open(src).convert('RGB');im.thumbnail((280,280));im.save(mf,optimize=True)
    st_=next((x for x in m['pins'] if x['k']=='st'),None)
    nm=esc(ko(f'stageLang/{{{sk}}}stageName',S[sk][0].get('stageName')))
    return (f'<span class="ucrop"><img src="/assets/vs/adv/z/{tag}.png" alt="{nm} {lab} 위치" loading="lazy"></span>'   # 1/1 제이: 그림 파일 링크는 의미 없음 → 링크 없이
            f'<span class="mmap"><img src="/assets/vs/adv/z/{sk.lower()}_mini.png" alt="{nm} 지도" loading="lazy">'
            +(f'<span class="mp dim" style="left:{st_["x"]}%;top:{st_["y"]}%">⭐</span>' if st_ else '')
            +f'<span class="mp hit" style="left:{q["x"]}%;top:{q["y"]}%">{ico}</span><i>📍 {nm}</i></span>')
MRCX={'ADV_FB_':'AMBROGIO'}   # 1/1 제이: 작전 총기 = 사서 옆에 암브로조 경도 나옴
BNOTE={'BMN_BOSS_SARGON':' · 가운데 회색 제단 왼쪽 작은 빨간 써클을 밟으면 나옴'}   # 1/1 보스 자리 한마디 (럭키 확인)
MISS=[]
GRAPH={}
EVX={'SHADERED':'SHADE_BOMB_RED'}   # 1/1 적 이름 ≠ 이벤트 이름 (시뇨라 로시 = 빨간 그림자 폭탄 이벤트 · 데이터 확인)
GPRE={'FB_ACH028':lambda:'🏪 작전 총기는 여기서 레벨 80을 찍어야 평면 바자회가 열립니다 (다른 세계는 어느 장이든 처음 레벨 80) · 바자회 상인 물건이 필요한 해금은 맨 마지막에','FB_ACH005':lambda:'⚰️ '+cchip('FB_PROBO')+'의 관을 찾으세요 · 🔗 「프로보텍터」 해금과 같은 관 (열면 같이 풀림)','FB_ACH027':lambda:'🔗 「새로운 아군」 해금과 같은 관 (열면 같이 풀림)'}
CHARW={'ADV_OTC_001'}   # 1/1 제이: 무기 = 그 무기로 시작하는 캐릭터가 합류해야 나옴 (사탕 상자 짐작 X) · 캐슬 먼저 → 확인 후 전체
PICKX={'TP_RICHTER':[31]}   # 그 캐릭터로 해야 하는 나머지 (왕좌의 방 25분 · 뱀파이어 킬러)
NOTL={'ADV_OTC_001_008_Infinite'}   # 1/2 데이터엔 2분인데 게임에선 계속됨 (53분 플레이 확인) → ⏱️ 표시 안 함
# 1/2 제이: 로드맵 = 출발 → 목적지 하나 · 바닥 실선 · 안 보이는 길 점선 (x,y = 지도 그림 픽셀)
def _cor(x0,y0):   # 무한 회랑 복도 오른쪽 끝 → 왼쪽 끝 (한 칸 안 자리 · 봉우리 포함)
    X=[348,400,409,419,428,439,448,457,467,476,486,495,504,516];Y=[247,240,247,240,247,240,247,254,247,240,232,240,247]
    pt=[]
    for a_,y_ in zip(range(len(Y)),Y):pt+=[(X[a_]+x0,y_+y0),(X[a_+1]+x0,y_+y0)]
    return pt[::-1]
ROUTE={'ADV_OTC_001_008_Infinite':([('air',[(628,247),(590,247)]),('',[(590,247),(590,451)]),('air',[(590,451),(516,451)]),('',_cor(0,204))],
  '<img class="advclk" src="/assets/vs/adv/clock_guide.png" alt="괘종시계">🧭 제피르 가는 길: 시작에서 왼쪽 허공 → 갈색 길 → 아래로 두 칸 → 왼쪽 허공 → 복도 왼쪽 끝 · <b>점선 = 안 보이는 길 · 괘종시계를 따라 이동</b>')}
def rtsvg(sk,w,h):
    if sk not in ROUTE:return ''
    return f'<svg class="mrt" viewBox="0 0 {w} {h}" preserveAspectRatio="none">'+''.join(f'<polyline{(chr(32)+"class="+chr(34)+c_+chr(34)) if c_ else ""} points="'+' '.join(f'{x_},{y_}' for x_,y_ in L_)+'"/>' for c_,L_ in ROUTE[sk][0])+'</svg>'
HARDSK={'LANCET'}   # 1/2 본편 스킬이라도 맵 한 곳에서만 나오는 것 (시곗바늘 = 시계탑)
NOWOK={'SILF3'}   # 파괴자 = 처음부터 됨 (1/1 제이)
KOK={'FB_SIMONDO'}   # 1/1 럭키 확인: 에피3에서 해금됨 → 🟡 뗌
KSTX={'FB_SIMONDO':'ADV_FB_003_NeoCity'}   # 1/1 🟡 데이터에 없음 · 우화집: 네오 시티 폐차장 출신 → 네오 시티 열린 뒤 (럭키 확인 필요)
# 1/1 제이: 게임 속 오역 · 다른 이름 → 제목은 원문 그대로 (검색용) + 아랫줄 "🔤 바른 이름" (아이콘)
#  (세계, 번호): (원문 속 이름, 바른 이름, 아이콘 키 — 무기/아이템 키 or 'C:'캐릭터)
TFIX={('ADV_FBLOOD_001',7):('무기 강화','무기 파워업','FB_WEAPONPU'),('ADV_FBLOOD_001',12):('칼날 석궁','블레이드 석궁','FB_BLADECROSSBOW'),
      ('ADV_FBLOOD_001',27):('메탈 크로우','메탈 클로','FB_METALCLAW'),('ADV_OTC_001',5):('진입 회랑','캐슬 회랑','S:'),('ADV_OTC_001',32):('진입 회랑','캐슬 회랑','S:'),('ADV_OTC_001',42):('진입 회랑','캐슬 회랑','S:'),('ADV_OTC_001',33):('빈 고서','빈 책','COOLDOWN'),
      ('ADV_OTC_001',35):('티리자수','티라미수','REVIVAL'),('ADV_OTC_001',13):('트레버','랄프','C:TP_TREVOR'),
      ('ADV_OTC_001',20):('샬롯','살럿','C:TP_CHARLOTTE'),('ADV_OTC_001',38):('재블린','투창','TP_JAVELIN1'),
      ('ADV_SHEMOON_001',9):('쉬문 이타','쉬문 에타','C:SHEMOONITA'),('ADV_EMER_001',17):('총 한 쌍','피에라 데 투펠로','GUNS')}
CIMGX={'C1_GHOST':'/assets/vs/dlc/em/w_c1_shrink_ghostt.png','C1_IMPOSTOR':'/assets/vs/dlc/em/w_c1_shrink_impost.png','C1_MEGAIMPOSTOR':'/assets/vs/dlc/em/w_c1_shrink_impost.png'}   # 12/31 제이: 그림 깨짐 → 미니 그림으로 (🟡 원래 캐릭터 그림은 PC에서)
def cimg(c):return citem(c).get('i') or CIMGX.get(c) or f'/assets/vs/c/{c.lower()}.png'
def wkey(w):
    for k in (w,'DW_'+w,'ED_'+w):
        if k in IT:return k
    return ''
def wico(w):
    k=wkey(w);it=IT.get(k,{});return it.get('i'),it.get('n',w),k,it.get('t','')
# 1/2 제이 플레이 스샷: 마지막 이벤트 순서
GAL31=[('왕좌의 방 25분 · 리히터로 뱀파이어 킬러 휘두르기 → 시계탑 계단으로 이동 · 왼쪽 위로 올라가기'),('해골 벽 방의 관 열기'),('드라큘라 합류'),('데스 등장'),('성 지붕에서 거대한 데스와 결투 · 레벨 1 · 무기는 채찍만'),('큰 낫 피하기 · 보석 모아 레벨 올리기'),('버티면 동료들이 하나씩 합류'),('전원 집합 → 총공격'),('데스 격파')]
GALX={'OTC_001_ACH031':'<div class="gshot"><p class="gst">📖 마지막 이벤트 · 데스 결투</p>'+''.join(f'<figure><img loading="lazy" src="/assets/vs/adv/otc31/{i}.jpg" alt="{c}"><figcaption>{i}. {c}</figcaption></figure>' for i,c in enumerate(GAL31,1))+'</div>'}
OVR['OTC_001_ACH031']='⏱️ 왕좌의 방 25분 → 리히터로 뱀파이어 킬러 휘두르기 → 관 열기 → 데스 결투'
def chip(k,ic,n):return (f'<span class="pop" data-pop="{k}">' if k else '<span>')+(f'<img class="ic" src="{ic}" alt="">' if ic else '')+esc(n)+'</span>'
def cchip(c):return chip(ckey(c),cimg(c),cname(c))
def snum(st):
    m=re.match(r'Chapter (\d+)',st.get('stageNumber',''));return int(m.group(1)) if m else 50+st.get('order',0)
def slabel(st):
    n=st.get('stageNumber','');m=re.match(r'(Chapter|Stage) (\d+)',n)
    if m:return f'제 {m.group(2)}장'
    return {'Bonus':'보너스','Challenge':'도전','???':'???','':'번외'}.get(n,n)

def page(key,slug,color,tyo):
    a=A[key];c=a['coreAdventureData'];P=a['PROGRESS_DATA']
    stages=[k for k in {p.get('stageToUnlock') for p in P}|{c['startingStage']} if k in S and S[k][0].get('stageNumber')!='Shop']
    stages.sort(key=lambda k:snum(S[k][0]))
    title=ko(f'adventureLang/{{{key}}}header',c['name'])
    mp_=[q['t'] for k in stages if k in AM for q in AM[k]['pins'] if q['k']=='mer']   # 12/26 상인 = 맵에 놓인 상인(게임 데이터) · 없으면 예전 방식
    merch={m:M[m]['merchantInventory'] for m in dict.fromkeys(mp_) if m in M} or {m:M[m]['merchantInventory'] for m in a['CHARACTER_DATA'] if m in M}
    mstage={q['t']:k for k in stages if k in AM for q in AM[k]['pins'] if q['k']=='mer'}
    sold={}
    for m,inv in merch.items():
        for w in inv:sold.setdefault(w,[]).append(m)
    # 12/28 제이: 해금 종류별 공략 줄 (마늘 천국 먼저 → 검수 후 전체) · 위치 = 숨은 값 지도 기준 (고친 맵만 칸 수 · 나머지 🟡 방향만)
    import math
    def clk(dx,dy):
        if not dx and not dy:return '시작 근처'
        v=(math.degrees(math.atan2(dx,-dy))/30)%12;f=v-math.floor(v)
        if abs(f-.5)<.08:a_=int(math.floor(v))%12;return f'{a_ or 12}~{(a_+1)%12 or 12}시'   # 대각선 정가운데 = 10~11시
        h=round(v)%12;return f'{h or 12}시'
    def dist(q,stq):
        if 'xm' in q and (q['xm'] or q['ym']):
            xm,ym=q['xm'],q['ym'];c=clk(xm,ym)
            return c   # 1/1 제이: 몇 칸은 의미 없음 · 방향만
        if 'xm' in q:return '시작 근처'
        return (clk(q['x']-stq['x'],q['y']-stq['y'])+('' if key in MAPOK else ' 🟡')) if stq else '🟡'
    LOC={}
    for n_,sk_ in enumerate(stages,1):
        m_=AM.get(sk_);
        if not m_:continue
        stq=next((q for q in m_['pins'] if q['k']=='st'),None);nm_=ko(f'stageLang/{{{sk_}}}stageName',S[sk_][0].get('stageName'))
        for q in m_['pins']:
            if q['k']=='it':LOC.setdefault(wkey(q['t']) or q['t'],[]).append(f'{n_}장 {nm_} · {dist(q,stq)}')
            if q['k']=='cof':LOC.setdefault('@cof:'+sk_,[]).append(dist(q,stq))
            if q['k']=='cof' and q.get('t'):LOC.setdefault('@cofc:'+q['t'],[]).append(f'에피{n_} · '+dist(q,stq))   # 1/1 제이: 장 안 정해진 관 해금 → 관 캐릭터로 찾기
    BASEW={wkey(w) for w in a.get('WEAPON_DATA',[])}
    def mchip(m):return f'<span class="pop" data-pop="MER_{m}"><img class="ic" src="{cimg(m)}" alt="">{esc(cname(m))}</span>'
    def wchip(w):
        ic,wn,k_,_=wico(w);al=WALIAS.get(w) or WALIAS.get(k_) or []
        return f'<span class="pop" data-pop="{k_}">'+(f'<img class="ic" src="{ic}" alt="">' if ic else '')+f'{esc(wn)}</span>'+(f' (= {esc(al[0])})' if al else '')
    def where(w):   # 상인 · 맵 드랍
        L=[]
        if w in sold:L.append('🛒 상인 '+' · '.join(mchip(m) for m in sold[w]))
        # 12/28 제이: 맵 드랍은 안 알려 줌 · 상인만 (상인 카드에 어디서 나오는지 있음)
        return L
    REV={}
    for it_ in IT.values():
        for e in it_.get('ev',[]) or []:
            if len(e)<3:REV.setdefault(e[1],e);REV.setdefault(wkey(e[1]) or e[1],e)
    # 12/29 제이: 장 조건 없는 "○○ 처치" = 그 적이 처음 나오는 장이 열린 뒤에 원정 일지에 (1장에선 못 만나는 보스)
    KST={}
    for sk_ in stages:
        js=json.dumps(S.get(sk_,[]))
        for p_ in P:
            kt_=p_['adventureUnlockData'].get('requiredEnemyKillType')
            if kt_ and kt_ not in KST and kt_ in js:KST[kt_]=sk_
    # 1/1 제이: 원정 일지 늦게 나올 애들 (작전 총기 #15 큰 퍼지 주먹 · #21 시몬도) → 찾는 순서 ② 이벤트 이름 ③ 해금 문장 속 장 이름 ④ 손으로 (KSTX)
    def ENM(kt,sk):   # 일반 몹으로 나오는 분
        return sorted({m.get('minute') for m in S.get(sk,[]) if kt in (m.get('enemies') or [])})
    def EMIN(kt,sk):   # 그 적 이름이 들어간 이벤트가 나오는 분 (FB_BIGFUZZ_POINTER = 큰 퍼지 주먹 15분)
        b=EVX.get(kt) or kt.split('_')[-1]
        return sorted({m.get('minute') for m in S.get(sk,[]) if len(b)>=4 and any(b in e.get('eventType','') for e in (m.get('events') or []))})
    for sk_ in stages:
        for p_ in P:
            kt_=p_['adventureUnlockData'].get('requiredEnemyKillType')
            if kt_ and kt_ not in KST and EMIN(kt_,sk_):KST[kt_]=sk_
    for p_ in P:
        kt_=p_['adventureUnlockData'].get('requiredEnemyKillType');tx_=ko(f'progressLang/{{{p_["adventureUnlockData"]["Type"]}}}description',p_.get('description',''))
        if kt_ and kt_ not in KST:
            for sk_ in stages:
                nm_=ko(f'stageLang/{{{sk_}}}stageName','')
                if nm_ and len(nm_)>=3 and (nm_ in tx_ or nm_.split()[0] in tx_ and len(nm_.split()[0])>=3):KST[kt_]=sk_;break
    for kt_,sk_ in KSTX.items():KST.setdefault(kt_,sk_)
    for p_ in P:   # 스테이지 데이터에 없는 보스(이벤트로 나옴) = 같은 보스를 장 조건으로 잡는 과제의 그 장 (블러드문 사르곤 = 3장 · 바알타사르 = 5장)
        u_=p_['adventureUnlockData'];kt_=u_.get('requiredEnemyKillType')
        if kt_ and u_.get('requiredStage') and kt_ not in KST:KST[kt_]=u_['requiredStage']
    def KAF(u,p):
        kt_=u.get('requiredEnemyKillType')
        if not kt_ or rst(p):return ''
        return KST.get(kt_,'')
    _nk=lambda w:(w or '').replace('DW_','',1)
    SWC={};RWU={}
    if key in CHARW:
        for c_ in a.get('CHARACTER_DATA',[]):
            w_=_nk(citem(c_).get('sw'))
            if w_:SWC.setdefault(w_,c_)
    if 1:
        for n_,p_ in enumerate(P,1):
            if p_.get('weaponToUnlock'):RWU.setdefault(_nk(p_['weaponToUnlock']),[]).append((n_,p_['adventureUnlockData']['Type']))
    UCN={p_.get('characterToUnlock'):n_ for n_,p_ in enumerate(P,1) if p_.get('characterToUnlock')}
    BSW={_nk(w) for w in a.get('WEAPON_DATA',[])}
    def srcline(x,me):   # 공략 줄: 무기 = 누구로 시작 · 패시브 = 몇 번 보상
        k=_nk(x)
        if k not in SWC and k not in BSW and k not in RWU:   # 중간 단계 무기 (볼 콘포데레) → 그 재료
            e_=REV.get(x) or REV.get(wkey(x) or x)
            k=next((_nk(y) for y in (e_[0] if e_ else []) if _nk(y) in SWC),k)
        if k in SWC and not k.startswith('TP_'):return ''   # 본편 스킬 = 캐릭터 안내 X (얻기 쉬움)
        if k in SWC:
            c_=SWC[k];nm=cname(c_);ro='로' if (ord(nm[-1])-0xAC00)%28 in(0,8) else '으로'
            return '🧛 '+chip(ckey(c_),cimg(c_),esc(nm))+ro+' 시작'
        if k in BSW:return ''
        return ''   # 1/2 제이: 재료 얻는 법 = ☑️ 먼저 할 것 칸 (없는 것만)
    def guide(u,en,sk):
        G=[];w=None if u.get('requiredEnemyKillType') else u.get('foundWeaponType')
        if w and re.search(r'Evolve|Union|Unite|진화|연합',en,re.I):
            W_=wkey(w) or w;evs=IT.get(W_,{}).get('ev',[]) or []
            ev=next((e for e in evs if (wkey(e[1]) or e[1])==W_),None) or REV.get(W_) or REV.get(w)   # 12/28 키 모양 달라도 (TP_ ↔ DW_TP_)
            to=''
            if not ev:   # "○○을 진화시키세요" = ○○이 재료 쪽 (마법 지팡이 → 신성한 지팡이)
                ev=next((e for e in evs if W_ in [wkey(x) or x for x in e[0]] and len(e)<3),None);to=(' → '+wchip(ev[1])) if ev else ''
            if ev:   # 12/28 제이: 진화 줄 먼저 → 아래에 재료별 "○○ 🛒 상인 누구" (간단하게)
                mats=[];sub_=''
                for x in ev[0]:
                    sub=REV.get(x)
                    if x!=w and sub and '진화' in IT.get(wkey(x),{}).get('t',''):
                        sub_=' ('+wchip(x)+' = '+' + '.join(wchip(y) for y in sub[0])+')';mats+=list(sub[0])
                    else:mats.append(x)
                G.append('✨ 진화: '+' + '.join(wchip(x) for x in ev[0])+to+sub_)
                if key in CHARW:
                    for x in dict.fromkeys(mats):
                        l_=srcline(x,u['Type'])
                        if l_:G.append(l_)
                for x in dict.fromkeys(mats):
                    if x not in sold or (_nk(x) in BSW or any(t_!=u['Type'] for _,t_ in RWU.get(_nk(x),[]))):continue   # 1/2 캐슬 = 가진 재료 · 보상으로 얻는 재료는 상인 줄 안 씀 · 12/28 제이: 기본 무기 · 패시브라도 파는 상인 있으면 표시 (#8 빈 책)
                    G.append(wchip(x)+' 🛒 상인 '+' · '.join(mchip(m) for m in sold[x]))
        elif w:G+=where(w)
        if u.get('foundCoffin') and not sk and LOC.get('@cofc:'+u['foundCoffin']):G.append('⚰️ 관 위치: '+LOC['@cofc:'+u['foundCoffin']][0]+' (🗺️ 지도)')
        if u.get('foundCoffin') and sk:
            lc=LOC.get('@cof:'+sk)
            if lc:G.append('⚰️ 관 위치: '+esc(lc[0])+' (🗺️ 지도)')
        kt=u.get('requiredEnemyKillType')
        if kt and sk in S:
            mins=[m.get('minute') for m in S[sk] if kt in (m.get('bosses') or [])] or EMIN(kt,sk)
            if mins:G.append('💀 나오는 시간: '+' · '.join(f'{x}분' for x in mins))
            elif ENM(kt,sk):G.append(f'💀 일반 몹 · {ENM(kt,sk)[0]}분부터 나옴 (버티면 무기에 잡힘)')
        if kt and not sk and not KST.get(kt):G.append('🟡 이 적이 나오는 장 확인 필요 (플레이하면서 알려 주세요)')
        elif kt and not sk and KST.get(kt):
            wh=[(i_+1,[m.get('minute') for m in S.get(s_,[]) if kt in (m.get('bosses') or []) or 'BOSS_'+kt in (m.get('bosses') or [])] or EMIN(kt,s_)) for i_,s_ in enumerate(stages)]   # 1/1 럭키 확인: 보스 모양(BOSS_킴코)도 인정 · 런앤건 20분에 해금
            wh=[(n_,ms) for n_,ms in wh if ms]   # 12/30 제이: 장 안 정해진 처치 = 나오는 에피 · 분
            if not wh:   # 1/1 제이: 일반 몹 = 처음 나오는 분부터 (킴코 = 런앤건 16분부터 · 화면에서 못 찾아도 버티면 잡힘)
                we=[(i_+1,ENM(kt,s_)[0]) for i_,s_ in enumerate(stages) if ENM(kt,s_)]
                wb=[(i_+1,[m.get('minute') for m in S.get(s_,[]) if 'BOSS_'+kt in (m.get('bosses') or [])]) for i_,s_ in enumerate(stages)];wb=[(n_,ms) for n_,ms in wb if ms]
                if we:G.append('💀 일반 몹 · '+' · '.join(f'에피{n_} {m_}분부터' for n_,m_ in we)+' (버티면 무기에 잡힘)'+(' · 보스 모양으로는 '+' · '.join(f'에피{n_} '+'·'.join(f'{x}분' for x in ms) for n_,ms in wb)+' 🟡' if wb else ''));return G
            G.append('💀 나오는 곳: '+' · '.join(f'에피{n_} '+'·'.join(f'{x}분' for x in ms) for n_,ms in wh) if wh else '💀 '+esc(ko(f'stageLang/{{{KST[kt]}}}stageName',S[KST[kt]][0].get('stageName')))+'에서 만날 수 있음'+(' 🟡 (우화집 기준 · 플레이 확인 필요)' if kt in KSTX and kt not in KOK else ''))
        return G
    GRND={'OTC_001_ACH010':'⚠️ 이 맵 바닥엔 시곗바늘이 없습니다 → 레벨업에서 시곗바늘 선택 (스킬 칸 하나 비워 두기)','OTC_001_ACH059':'💡 알루카드 검 다음 단계인 알루카드 쉴드는 장착한 다른 진화 무기를 모두 흡수합니다 (무기가 사라진 것 아님)','OTC_001_ACH079':'✨ 시곗바늘 (에피4 시계탑 6시) + 은 반지 + 금 반지 · 침몰한 도시에서 마리아로 진화시키면 같이 해금됩니다','POES_ACH006':'🎲 랜덤 이벤트 (몰리사니 떼)가 나오면 다른 장에서도 해금 가능 · 먼저 깨면 은퇴는 바로 엔딩'}
    def how(u,en=''):
        w=u.get('foundWeaponType')
        if u.get('requiredEnemyKillType') and w:return '💀','처치'   # 12/28 처치하면 무기가 생기는 과제
        if w and re.search(r'Evolve|Union|Unite|진화|연합',en,re.I):return '✨','진화'
        if w:
            t=wico(w)[3]
            if w in sold:return '🛒','상인 '+' · '.join(cname(m) for m in sold[w])
            for n_,k_ in enumerate(stages):   # 12/30 제이: 맵에 고정으로 놓인 템 = 🗺️ 맵에 있음 (사탕 상자 아님)
                if k_ not in AM:continue
                q_=next((q for q in near(k_) if q['k'] in ('it','rel') and q['t'] and (q['t']==w or wkey(q['t'])==wkey(w))),None)
                if q_:
                    stq=next((q for q in AM[k_]['pins'] if q['k']=='st'),None)
                    return '🗺️','맵에 있음: 에피'+str(n_+1)+' · '+dist(q_,stq)+' (지도)'
            return ('🍬','사탕 상자 · 레벨업') if t=='스킬' else ('⬆️','레벨업 · 상인')
        if u.get('foundCoffin'):return '⚰️','관'
        if u.get('requiredEnemyKillType'):return '💀','처치'
        if u.get('requiredMinute'):return '⏱️','생존'
        if u.get('requiredLevel'):return '⬆️','레벨'
        return '🎯',''
    SNM=sorted(((ko(f'stageLang/{{{k}}}stageName',S[k][0].get('stageName')),k) for k in stages),key=lambda x:-len(x[0]))
    SNMS={ko(f'stageLang/{{{k}}}stageName',S[k][0].get('stageName')) for k in S}|{'시계탑','무한 회랑'}
    def rst(p):
        u=p['adventureUnlockData'];r=u.get('requiredStage','')
        if r:return r
        txt=ko(f'progressLang/{{{u["Type"]}}}description',p['description'])
        for nm,k in SNM:
            if nm and nm in txt:return k   # 데이터엔 장이 없지만 문구에 장 이름이 있으면 그 장
        return ''
    # 1/1 제이: 🧭 해금 순서도 — 해금 하나 = "필요한 것" 묶음 (🗺️ 장 · 🧛 캐릭터 · ⚔️ 스킬/패시브 · 💀 적 · 🏪 바자회 · ⏱ 시간)
    #  토큰 s:장 / c:캐릭터 · "a|b" = 둘 중 하나 · 확실도 ✅ 데이터 / 👀 럭키 확인 / 🟡 추론 / ❓ 못 찾음
    base_={wkey(w) or w for w in a.get('WEAPON_DATA',[])}|set(a.get('WEAPON_DATA',[]))
    rwd_={p_.get('characterToUnlock') for p_ in P if p_.get('characterToUnlock')}
    def avail(w,d=0):   # → (AND 묶음 [토큰 "a|b"...], 확실도) · None = 못 찾음 · 진화 무기면 재료 따라감 (피눈물 = 채찍 + 검은 심장)
        if w in STARTW:return ['c:'+STARTW[w]],'👀'
        if w in base_ or (wkey(w) or w) in base_:return [],'✅'
        o=[]
        if key in CHARW:
            if _nk(w) not in HARDSK and (_nk(w) in SWC and not _nk(w).startswith('TP_') or wico(w)[3].startswith('스킬') and not _nk(w).startswith('TP_')):return [],'✅'   # 1/1 제이: 본편 스킬 = 상인도 있고 얻기 쉬움 → 조건 없이 · 캐슬 스킬 = 캐릭터 합류 순
            if _nk(w) in SWC:o.append('c:'+SWC[_nk(w)])
            o+=['u:'+t_ for _,t_ in RWU.get(_nk(w),[]) if t_!=ME[0]]
        for m in sold.get(w,[])+sold.get(wkey(w) or w,[]):
            if m in mstage:o.append('s:'+mstage[m])
            if m in rwd_:o.append('c:'+m)
        for k_ in stages:
            if any(x['k'] in('it','rel') and x['t'] and (x['t']==w or wkey(x['t'])==(wkey(w) or w)) for x in AM.get(k_,{}).get('pins',[])):o.append('s:'+k_);break
        if o:return ['|'.join(dict.fromkeys(o))],'✅'
        W_=wkey(w) or w;ev=next((e for e in IT.get(W_,{}).get('ev',[]) or [] if (wkey(e[1]) or e[1])==W_),None) or REV.get(W_) or REV.get(w)
        if ev and d<3:
            g=[];cf_='✅'
            for x in ev[0]:
                r,c2=avail(x,d+1)
                if r is None:return None,'❓'
                g+=[z for z in r if z not in g]
                if c2!='✅':cf_=c2 if c2!='🍬' or cf_=='✅' else cf_
            return g,cf_
        if wico(w)[3].startswith('스킬'):return [],'🍬'   # 맵 · 상인에 없는 무기 = 사탕 상자 · 레벨업으로 (처음부터)
        return None,'❓'
    ME=['']
    def need(p,i):
        u=p['adventureUnlockData'];t=u['Type'];ME[0]=t;N=[];cf='✅';nt=[]
        def add(x,c='✅',why=''):
            nonlocal cf
            if x and x not in N:N.append(x)
            if why:nt.append(why)
            if c!='✅' and (cf=='✅' or c=='❓' or (c=='🟡' and cf=='👀')):cf=c
        if rst(p):add('s:'+rst(p),why='🗺️ '+ko(f'stageLang/{{{rst(p)}}}stageName',rst(p)))
        if t in EARLY:add('',c='👀',why='👀 플레이 확인 (동료로 먼저 가능)')
        elif u.get('requiredCharacter') and u['requiredCharacter']!=c['startingCharacter']:add('c:'+u['requiredCharacter'],why='🧛 '+cname(u['requiredCharacter']))
        fc=u.get('foundCoffin')
        if fc and not rst(p):
            k_=next((k_ for k_ in stages if any(x['k']=='cof' and x.get('t')==fc for x in AM.get(k_,{}).get('pins',[]))),'')
            if k_:add('s:'+k_,why='⚰️ 관 = '+ko(f'stageLang/{{{k_}}}stageName',k_))
            else:add('',c='❓',why='❓ 관이 있는 장 못 찾음')
        kt=u.get('requiredEnemyKillType')
        if kt and not rst(p):
            if KST.get(kt):add('s:'+KST[kt],c=('👀' if kt in KOK else '🟡') if kt in KSTX else '✅',why='💀 '+EN.get(kt,kt)+' = '+ko(f'stageLang/{{{KST[kt]}}}stageName',KST[kt])+(' 👀 플레이 확인' if kt in KOK else ' 🟡' if kt in KSTX else ''))
            else:add('',c='❓',why='❓ '+EN.get(kt,kt)+' 나오는 장 못 찾음')
        fw=u.get('foundWeaponType')
        if fw and not kt:
            W_=wkey(fw) or fw;evs=IT.get(W_,{}).get('ev',[]) or [];ev=next((e for e in evs if (wkey(e[1]) or e[1])==W_),None) or REV.get(W_) or REV.get(fw)
            if fw in NOWOK:return N,'👀',nt+['👀 플레이 확인 (처음부터 됨)']
            mats=ev[0] if (ev and re.search(r'Evolve|Union|Unite|진화|연합',p.get('description',''),re.I)) else [fw]
            for x in mats:
                o,c_=avail(x)
                if o is None:add('',c='❓',why='❓ '+wico(x)[1]+' 얻는 곳 못 찾음')
                elif c_=='🍬':nt.append('🍬 '+wico(x)[1]+' = 사탕 상자 · 레벨업')
                elif o:
                    for g_ in o:
                        zs=g_.split('|');add(g_,c=c_ if c_!='🍬' else '✅',why=('⚔️ ' if len(zs)==1 else '⚔️ (하나만) ')+wico(x)[1]+' ← '+' / '.join(('🗺️ '+ko(f'stageLang/{{{z[2:]}}}stageName',z[2:])) if z[0]=='s' else '🎁 #'+str(next(n_ for n_,p_ in enumerate(P,1) if p_['adventureUnlockData']['Type']==z[2:]))+' 보상' if z[0]=='u' else ('🧛 '+cname(z[2:])+('' if z[2:] in(STARTW.get(x),SWC.get(_nk(x))) else ' 🏪 바자회')) for z in zs))
        if t in AFTER:add('s:'+AFTER[t],c='👀',why='👀 '+ko(f'stageLang/{{{AFTER[t]}}}stageName',AFTER[t])+' 열린 뒤 (플레이 확인)')
        mn=u.get('requiredMinute')
        if mn and rst(p):
            tl=(S[rst(p)][0].get('mods') or {}).get('TimeLimit')
            if tl and int(tl)//60<int(mn):add('',c='❓',why=f'❌ 장 제한 {int(tl)//60}분 < {mn}분')
        if t in RND:nt.append('🎲 '+RND[t])
        if cf=='❓' and (t in AFTER or t in OVR or t in EARLY):cf='👀';nt=[x for x in nt if not x.startswith('❓')]+['👀 손으로 정한 공략 있음']
        uc_=p.get('characterToUnlock');bz=next((q_['stageToUnlock'] for q_ in P if 'BAZAAR' in (q_.get('stageToUnlock') or '')),'')   # 1/1 제이: 보상으로 합류하는 상인이 파는 재료 = 그 해금만으론 영영 안 뜸 (긴급회의 #16) → 바자회 열린 뒤
        if bz and uc_ and 'c:'+uc_ in N:
            N=[x for x in N if x!='c:'+(uc_ or '')]+['s:'+bz];nt.append('🏪 평면 바자회 열린 뒤 (레벨 80)')
        return N,cf,nt
    NEED={i:need(p_,i) for i,p_ in enumerate(P,1)}
    MAIN=set()
    PICK=''
    if key in CHARW:   # 1/2 제이: 👤 캐릭터 선택 v1 (캐슬) · ① 캐릭터 판 = 생존 + 시작 스킬 진화 ② 이 판에서 같이 ③ 🍬 사탕 = 생존 없는 스킬 · 패시브 되는 것만
        def _own(fw):   # 진화 → (시작 캐릭터, 패시브들, 본편 스킬?)
            ms=list((REV.get(fw) or REV.get(wkey(fw) or fw) or [[]])[0]);ps=[m for m in ms if wico(m)[3].startswith('패시브')];sk_=[m for m in ms if m not in ps]
            for m in list(sk_):
                if _nk(m) not in SWC:sk_+=[y for y in (REV.get(m) or REV.get(wkey(m) or m) or [[]])[0] if _nk(y) in SWC]
            c_=next((SWC[_nk(m)] for m in sk_ if _nk(m) in SWC),'')
            return c_,ps,not any(_nk(m).startswith('TP_') for m in sk_)
        sv_={};ev_={};cd_=[]
        for n_,p_ in enumerate(P,1):
            u_=p_['adventureUnlockData']
            if u_.get('requiredCharacter') and u_.get('requiredMinute'):sv_[u_['requiredCharacter']]=n_
        for n_,p_ in enumerate(P,1):
            u_=p_['adventureUnlockData'];fw_=u_.get('foundWeaponType')
            if not fw_ or not re.search('evolve',p_.get('description',''),re.I) or u_.get('requiredStage'):continue
            o_,ps_,base__=_own(fw_)
            if base__:continue   # 본편 스킬 = 얻기 쉬움 → ②에 그대로
            if o_:ev_[o_]=(n_,ps_)
            if o_ not in sv_:
                ME[0]=u_['Type'];cd_.append({'n':n_,'need':[t_ for x_ in ps_ for t_ in (avail(x_)[0] or [])],'p':[wico(x_)[1] for x_ in ps_]})
        ch_=[]
        for c_ in a['CHARACTER_DATA']:
            if c_ not in sv_ and c_ not in ev_:continue
            g_=P[sv_[c_]-1].get('weaponToUnlock') if c_ in sv_ else '';gi_=wico(g_) if g_ else None
            ch_.append({'c':c_,'nm':cname(c_),'s':'드라큘라' if c_=='TP_DRACULA' else cname(c_).split(' ')[0],'i':cimg(c_),'n':[x_ for x_ in (sv_.get(c_),ev_.get(c_,(None,))[0]) if x_]+PICKX.get(c_,[]),'sv':sv_.get(c_,0),'g':[gi_[0],gi_[1]] if gi_ and gi_[3].startswith('패시브') else None,
                        'p':{ev_[c_][0]:[wchip(x_) for x_ in ev_[c_][1]]} if c_ in ev_ else {}})
        cd_.sort(key=lambda d_:(d_['p'],d_['n']))
        # 1/2 제이 기준: 추천은 하되 강제 X · on = 그 캐릭터 아니면 절대 안 되는 해금 · st = ⭐ 다음 에피 여는 데 좋은 캐릭터
        on_={n_:c_ for c_,L_ in PICKX.items() for n_ in L_};star_=[]
        for n_,p_ in enumerate(P,1):
            u_=p_['adventureUnlockData']
            if p_.get('stageToUnlock') not in stages:continue
            if u_.get('requiredCharacter') and not u_.get('requiredMinute'):on_[n_]=u_['requiredCharacter'];star_.append([n_,u_['requiredCharacter']])
            else:star_+=[[n_,c_] for c_,e_ in ev_.items() if e_[0]==n_]
        for d_ in ch_:d_['n']+=[n_ for n_,c_ in on_.items() if c_==d_['c'] and n_ not in d_['n']]
        PICK='<script type="application/json" class="advpick">'+json.dumps({'ch':ch_,'cd':cd_,'on':on_,'st':star_},ensure_ascii=False).replace('</','<\\/')+'</script>'
    PREJ=''
    if 1:   # 1/2 제이: 전체 세계 · ☑️ 먼저 할 것 = 없는 재료 · 합류 전 · 안 열린 에피만 (assets/advchk.js fill)
        def _lab(i_,p_):
            t_=ko(f'progressLang/{{{p_["adventureUnlockData"]["Type"]}}}description',p_['description']).strip().rstrip('.')
            if (key,i_) in TFIX:
                a_,b_,_k=TFIX[(key,i_)];t_=t_.replace(a_,b_)
            for a_,b_ in [(r'타이머가 (\d+)분일 때, (.+?)에서 (.+?) 뱀파이어 킬러를 휘두르세요',r'\2에서 \3 뱀파이어 킬러 휘두르기 (\1분)'),(r'(\d+)분 만에 (.+?)[을를] 처치하세요',r'\2 처치 (\1분)'),(r'^(\d+)분에 (.+?)에서 (.+?)[을를] 물리치세요',r'\2에서 \3 처치 (\1분)'),(r'처치하세요$','처치'),(r'관을 찾아서? 여세요','관 열기'),(r'3000 몰리사니','몰리사니'),(r'관을 (?:여세요|찾으세요)|관을 엽니다','관 열기'),(r'분(?:간| 동안|)? (?:생존하세요|살아남으세요)','분 생존'),(r'에서 살아남으세요','에서 생존'),(r'[을를] 물리치세요',' 처치'),(r'[을를] 진화시킵니다',' 진화'),(r'[을를] (?:연합|통합)하세요',' 연합'),(r'[을를] 구출하세요',' 구출'),(r'[을를] 달성하세요',' 달성'),(r'[을를] 찾아 파괴하세요',' 파괴'),(r'[을를] 적발하세요',' 적발'),(r'[을를] 찾아보세요',' 찾기'),(r'[을를] 진화시키도록 도와주세요',' 진화'),(r'[을를] 굽습니다',' 굽기'),(r'[을를] 집어삼키세요',' 집어삼키기'),(r'500의 적을 처치하세요','적 500마리 처치'),(r'[을를] 완전히 진화시키세요',' 끝까지 진화'),(r'[을를] 진화시키세요',' 진화'),(r'[을를] 처치하세요',' 처치'),(r'[을를] (?:찾으세요|획득하세요)',' 얻기'),(r'에 도달하세요',' 달성'),(r'^레벨 ','레벨 ')]:t_=re.sub(a_,b_,t_)
            return re.sub(r'[을를] 처치$',' 처치',t_)
        by_={};it_j={}
        for i_,p_ in enumerate(P,1):
            u_=p_['adventureUnlockData'];ME[0]=u_['Type'];by_.setdefault('u:'+u_['Type'],[]).append(i_)
            if p_.get('stageToUnlock'):by_.setdefault('s:'+p_['stageToUnlock'],[]).append(i_)
            if p_.get('characterToUnlock'):by_.setdefault('c:'+p_['characterToUnlock'],[]).append(i_)
            fw=u_.get('foundWeaponType');mg=[];drop=set()
            if fw and not u_.get('requiredEnemyKillType') and fw not in NOWOK:
                W_=wkey(fw) or fw;ev=next((e for e in IT.get(W_,{}).get('ev',[]) or [] if (wkey(e[1]) or e[1])==W_),None) or REV.get(W_) or REV.get(fw)
                evo=ev and re.search('evolve',p_.get('description',''),re.I)
                for x in (ev[0] if evo else []):
                    o_=avail(x)[0] or [];drop|=set(o_);sk__=0 if wico(x)[3].startswith('스킬') else 1
                    if _nk(x) in BSW or not _nk(x).startswith('TP_') and key in CHARW and not o_:continue
                    if x in STARTW:
                        mg+=[[sk__,{'t':g_.split('|')}] for g_ in o_];continue
                    rwd=['u:'+t_ for _,t_ in RWU.get(_nk(x),[]) if t_!=u_['Type']]
                    own=rwd+(['c:'+SWC[_nk(x)]] if _nk(x) in SWC and _nk(x).startswith('TP_') else [])
                    T_=[z for g_ in o_ for z in g_.split('|')]
                    if own:
                        ms=sold.get(x,[])+([] if (wkey(x) or x)==x else sold.get(wkey(x),[]))
                        mg.append([sk__,{'t':own,'b':[z for z in T_ if z not in own and any(z=='c:'+m and m in rwd_ or z=='s:'+mstage.get(m,'-') for m in ms)],'m':'🛒 상인 '+' · '.join(mchip(m) for m in dict.fromkeys(ms)) if ms else ''}])
                    else:mg+=[[sk__,{'t':g_.split('|')}] for g_ in o_]
            me_='c:'+(p_.get('characterToUnlock') or '-')   # 자기 보상으로 오는 캐릭터한테 사는 재료 = 선행 아님 (긴급회의 단검 → 바자회)
            for z in mg:z[1]['t']=[t_ for t_ in z[1]['t'] if t_!=me_]
            mg=[z for z in mg if z[1]['t']]
            mg.sort(key=lambda z:z[0])
            oth=[{'t':z.split('|')} for z in NEED[i_][0] if z not in drop]
            rw_=(cchip(p_['characterToUnlock']) if p_.get('characterToUnlock') else '')
            if p_.get('stageToUnlock'):rw_='📜 '+esc(ko(f'stageLang/{{{p_["stageToUnlock"]}}}stageName','평면 바자회' if 'BAZAAR' in p_['stageToUnlock'] else p_['stageToUnlock']))
            if p_.get('weaponToUnlock') and not rw_:rw_=wchip(p_['weaponToUnlock'])
            it_j[i_]={'k':u_['Type'],'l':esc(_lab(i_,p_)),'r':rw_,'g':oth+[z[1] for z in mg]}
        rw_c={p_.get('characterToUnlock') for p_ in P}
        free={'s:'+c['startingStage']:1,**{'c:'+x:1 for x in a['CHARACTER_DATA'] if x not in rw_c}}
        PREJ=f'<script type="application/json" class="advprej" data-w="{key}">'+json.dumps({'it':it_j,'by':by_,'free':free},ensure_ascii=False).replace('</','<\\/')+'</script>'
    MSEC={}   # 지도 아래 = 다음 맵 여는 해금만 (갈림길이면 여는 것 다 · 장 조건 없으면 바로 앞 장에)
    for n_,sk_ in enumerate(stages):
        for i,p_ in enumerate(P,1):
            if rst(p_)==sk_ and p_.get('stageToUnlock') in stages and p_.get('stageToUnlock')!=sk_:MSEC.setdefault(sk_,[]).append(i);MAIN.add(i)
    for n_,sk_ in enumerate(stages[1:],1):
        if not any(P[i-1].get('stageToUnlock')==sk_ for i in MAIN):
            for i,p_ in enumerate(P,1):
                if p_.get('stageToUnlock')==sk_:MSEC.setdefault(stages[n_-1],[]).append(i);MAIN.add(i);break
    NOMAIN=set()   # 1/2 제이: 다음 에피를 안 여는 에피 (막다른 길 · 마지막) = 지도 아래에 그 에피에서 할 것 전부 (에클레시아 건너뛰던 것)
    for sk_ in stages:
        if MSEC.get(sk_):continue
        NOMAIN.add(sk_)
        for i,p_ in enumerate(P,1):
            if i not in MAIN and (rst(p_)==sk_ or 's:'+sk_ in NEED[i][0] and not p_['adventureUnlockData'].get('foundWeaponType') and not rst(p_)):MSEC.setdefault(sk_,[]).append(i);MAIN.add(i)
    for sk_ in stages:   # 올리기 전 자동 검사: 할 것이 안 보이는 에피가 있으면 멈춤
        if not MSEC.get(sk_):raise SystemExit(f'❌ {key} {sk_}: 이 에피에서 할 것이 하나도 안 보임')
    GRAPH[key]={'stages':stages,'items':{i:{'t':P[i-1]['adventureUnlockData']['Type'],'need':NEED[i][0],'cf':NEED[i][1],'why':NEED[i][2],'main':i in MAIN,'txt':ko(f'progressLang/{{{P[i-1]["adventureUnlockData"]["Type"]}}}description',P[i-1]['description']),'us':P[i-1].get('stageToUnlock',''),'uc':P[i-1].get('characterToUnlock','')} for i in NEED}}
    def row(p,i,cl=False):
        u=p['adventureUnlockData'];t=u['Type'];txt=ko(f'progressLang/{{{t}}}description',p['description'])
        rw=[]
        if p.get('characterToUnlock'):rw.append(cchip(p['characterToUnlock']))
        if p.get('stageToUnlock'):
            sk=p['stageToUnlock'];rw.append('📜 '+esc(ko(f'stageLang/{{{sk}}}stageName','평면 바자회' if 'BAZAAR' in sk else sk)))
        if p.get('weaponToUnlock'):
            ic,n,pk,_=wico(p['weaponToUnlock']);rw.append(chip(pk,ic,n))
        if p.get('goldPrize'):rw.append(f'💰 {p["goldPrize"]:,}')
        hi,ht=how(u,p.get('description','')+txt)
        pk=','.join(x for x in (ckey(p['characterToUnlock']) if p.get('characterToUnlock') else '',wico(p['weaponToUnlock'])[2] if p.get('weaponToUnlock') else '') if x)
        if cl or key in STORY:
            t2=esc(txt);WPM=[]
            _f0=u.get('foundWeaponType')   # 1/2 제이: #60 알루카드 창 = 무기 (이름 속 캐릭터 얼굴 X)
            if _f0:
                for w_ in [_f0]+list((REV.get(_f0) or REV.get(wkey(_f0) or _f0) or [[]])[0]):
                    ic_,wn_,wk_,_=wico(w_)
                    if wk_ and any(esc(cname(x_)) in esc(wn_) for x_ in a['CHARACTER_DATA']) and esc(wn_) in t2:t2=t2.replace(esc(wn_),f'\x03{len(WPM)}\x03',1);WPM.append(chip(wk_,ic_,wn_))
            for cc in sorted(a['CHARACTER_DATA'],key=lambda x:-len(cname(x))):
                nm_=esc(cname(cc))
                if nm_ and nm_ in t2:t2=t2.replace(nm_,'\x00'+cc+'\x00',1)
            t2=re.sub('\x00([^\x00]+)\x00',lambda m:cchip(m.group(1)),t2)
            t2=re.sub('\x03(\\d+)\x03',lambda m:WPM[int(m.group(1))],t2)
            fw=u.get('foundWeaponType')
            if fw:   # 12/28 제이: 문장 속 이름 = 진화 전 무기 · 띄어쓰기 다름 · 게임 원문 다른 이름(칼) → 문장은 그대로 두고 아이콘 · 카드만 연결
                cand=[fw]+[b for e in IT.get(wkey(fw),{}).get('ev',[]) if wkey(e[1])==wkey(fw) for b in e[0] if IT.get(wkey(b),{}).get('t','').startswith('스킬')]+[b for b in (REV.get(fw) or REV.get(wkey(fw)) or [[]])[0] if IT.get(wkey(b),{}).get('t','').startswith('스킬')]   # 12/28 DW_ 키 · '스킬 · 🦇 캐슬바니아'도
                for w in dict.fromkeys(cand):
                    ic,wn,wk,_=wico(w)
                    for nm_ in [wn]+WALIAS.get(w,[]):
                        if not nm_:continue
                        rx=re.compile(r'\s*'.join(map(re.escape,esc(nm_).replace(' ','').rstrip('!?'))))
                        m=rx.search(re.sub(r'<span class="pop.*?</span>',lambda z:'\x02'*len(z.group(0)),t2))   # 12/28 이미 칩인 이름은 다시 안 감쌈
                        if m:
                            t2=t2[:m.start()]+(f'<span class="pop" data-pop="{wk}">' if wk else '<span>')+(f'<img class="ic" src="{ic}" alt="">' if ic else '')+m.group(0)+'</span>'+t2[m.end():];break
            if not re.search('처치|물리치',txt):   # 12/28 제이: 해금 목록 속 스킬 · 패시브 이름에도 아이콘 + 카드
                for k_,nm2 in NMS:
                    if nm2 in SNMS:continue
                    rx2=re.compile(re.escape(esc(nm2)))
                    m2=rx2.search(re.sub(r'<span class="pop.*?</span>',lambda z:'\x02'*len(z.group(0)),t2))
                    if m2:
                        ic2=IT[k_].get('i');t2=t2[:m2.start()]+f'<span class="pop" data-pop="{k_}">'+(f'<img class="ic" src="{ic2}" alt="">' if ic2 else '')+m2.group(0)+'</span>'+t2[m2.end():]
            for cc_ in (u.get('requiredCharacter'),u.get('foundCoffin')):   # 1/1 짧은 이름 (멘야 · 마리아 · 존 · 암브로조) → 그 캐릭터 아이콘만 (문장 그대로)
                if not cc_ or f'data-pop="{ckey(cc_)}"' in t2:continue
                for w_ in cname(cc_).split():
                    m_=re.search(re.escape(esc(w_))+(r'(?=으로|로|의|와|과|를|을|,| |$)' if len(w_)>=2 else r'(?=으로|로)'),re.sub(r'<span class="pop.*?</span>',lambda z:'\x02'*len(z.group(0)),t2))
                    if m_:t2=t2[:m_.start()]+chip(ckey(cc_),cimg(cc_),m_.group(0))+t2[m_.end():];break
            if (key,i) in TFIX:
                a_,b_,k_=TFIX[(key,i)]
                if k_=='S:':c_='<b>'+esc(b_)+'</b>'   # 장 이름 (1/1 제이: 진입 회랑 = 캐슬 회랑)
                elif k_.startswith('C:'):c_=chip(ckey(k_[2:]),cimg(k_[2:]),b_)
                else:ic_,_,wk_,_=wico(k_);c_=(f'<span class="pop" data-pop="{wk_}">' if wk_ else '<span>')+(f'<img class="ic" src="{ic_}" alt="">' if ic_ else '')+esc(b_)+'</span>'
                jb_=(ord(b_[-1])-0xAC00)%28 if '가'<=b_[-1]<='힣' else 0   # 조사 맞추기 (파워업을 · 책을 · 랄프로)
                fx_=esc(txt).replace(esc(a_),'\x01',1)
                fx_=re.sub('\x01(을|를|이|가|은|는|으로|로|과|와)',lambda m:'\x01'+{'을':'을를','를':'을를','이':'이가','가':'이가','은':'은는','는':'은는','과':'과와','와':'과와'}.get(m.group(1),'으로로')[0 if jb_ else 1] if m.group(1) not in('으로','로') else '\x01'+('으로' if jb_ and jb_!=8 else '로'),fx_)
                t2+=f'<span class="tfix">↳ 🔤 바른 이름: '+fx_.replace('\x01',c_)+'</span>'
            if fw and not re.search(r'<img class="ic"',t2):MISS.append((key,i,txt,'무기',wico(fw)[1]))
            pl=f'<span class="bd">{hi} {esc(ht)}</span>' if ht else ''
            fw_=u.get('foundWeaponType')
            if hi=='🛒' and fw_ in sold:   # 12/28 제이: "상인 ○○에게서 구매 가능" · 이름 = 상인 카드
                pl='<span class="bd">🛒 상인 '+' · '.join(f'<span class="pop" data-pop="MER_{m}"><img class="ic" src="{cimg(m)}" alt="">{esc(cname(m))}</span>' for m in sold[fw_])+'</span>'
            if fw_ in STARTW:   # 12/30 제이: 시작 템으로 가진 캐릭터 → 맨 위 · 상인 줄은 그대로
                pl='<span class="bd">🧛 '+cchip(STARTW[fw_])+('으로' if (ord(cname(STARTW[fw_])[-1])-0xAC00)%28 not in (0,8) else '로')+' 시작하면 바로 해금</span>'+('<br>' if pl else '')+pl
            if key in GUIDE and fw_ not in STARTW:
                gl=guide(u,p.get('description','')+txt,rst(p))+([GRND[t]] if t in GRND else [])
                if gl:pl='<br>'.join(f'<span class="bd">{g}</span>' for g in gl)
            if t in EARLY:pl=f'<span class="bd">{EARLY[t]}</span>'
            if t in OVR:pl=f'<span class="bd">{esc(OVR[t])}</span>'
            if t in GPRE:pl=f'<span class="bd">{GPRE[t]()}</span>'+('<br>' if pl else '')+pl   # 1/1 제이: 같은 관 = 같이 풀림 (헷갈리는 문구 풀어 줌)
            uc_=p.get('characterToUnlock','')   # 1/1 제이: 보상으로 합류하는 상인이 파는 재료 = 맵엔 못 만남 → 🏪 시장(평면 바자회)
            if uc_ and f'🛒 상인 <span class="pop" data-pop="MER_{uc_}"' in pl:
                pl=pl.replace(f'🛒 상인 <span class="pop" data-pop="MER_{uc_}"',f'맵엔 안 나옴 → 🏪 시장(평면 바자회) 🛒 <span class="pop" data-pop="MER_{uc_}"')
                k_=pl.find(f'data-pop="MER_{uc_}"');e_=pl.find('</span>',k_)+7
                pl=pl[:e_]+' <small>(어드벤처에서 레벨 80 찍으면 바자회 열림)</small>'+pl[e_:]
            kt_=u.get('requiredEnemyKillType')   # 1/1 제이: 보스 처치 = 🗺️ 보스 자리 (필드 보스 · 소환 자리) + 확대 그림
            if kt_:
                for n__,k__ in enumerate(stages):
                    if rst(p) and rst(p)!=k__:continue
                    q__=next((x for x in AM.get(k__,{}).get('pins',[]) if x['k']=='boss' and x['t']==kt_),None)
                    if q__:
                        stq__=next((x for x in AM[k__]['pins'] if x['k']=='st'),None)
                        pl+=f'<span class="bd">🗺️ 보스 자리: '+('' if rst(p) else f'에피{n__+1} · ')+dist(q__,stq__)+BNOTE.get(kt_,'')+' (🗺️ 지도 💀)</span>'
                        if key in ZOOMW:
                            vb=zoomviz(k__,q__,'보스','<img class="ic" src="/assets/vs/cv/boss_skull.png" alt="">','/assets/vs/cv/boss_skull.png')
                            if vb:pl+=f'<span class="bd advzv">{vb}</span>'
                        break
            if key in ZOOMW:
                vz=''
                fc_=u.get('foundCoffin');fw_=u.get('foundWeaponType')
                if fc_ or (hi=='⚰️'):
                    for n__,k__ in enumerate(stages):
                        q__=next((x for x in AM.get(k__,{}).get('pins',[]) if x['k']=='cof' and ((rst(p)==k__) or (fc_ and x.get('t')==fc_))),None)
                        if q__:vz=zoomviz(k__,q__,'관','<i class="bcofi">⚰️</i>','/assets/vs/i/coffin.png');break
                elif fw_ and hi=='🗺️':
                    for k__ in stages:
                        q__=next((x for x in near(k__) if x['k'] in ('it','rel') and x['t'] and (x['t']==fw_ or wkey(x['t'])==wkey(fw_))),None)
                        if q__:
                            ic__=wico(q__['t'])[0];vz=zoomviz(k__,q__,wico(q__['t'])[1],f'<img class="ic" src="{ic__}" alt="">' if ic__ else '📍',ic__ or '');break
                if vz:pl+=f'<span class="bd advzv">{vz}</span>'
            return (f'<details class="ul aul" data-n="{i}" data-st="{rst(p)}" data-ch="{'' if t in EARLY else u.get("requiredCharacter","")}" data-min="{'' if t in EARLY else u.get("requiredMinute","")}" '
                f'data-us="{p.get("stageToUnlock","")}" data-uc="{p.get("characterToUnlock","")}" data-need="{" ".join(NEED[i][0])}"'+(' data-main="1"' if i in MAIN else '')+(f' data-af="{AFTER.get(t) or KAF(u,p)}"' if (t in AFTER or KAF(u,p)) else '')+(f' data-rnd="{RND[t]}"' if t in RND else '')+(f' data-acx="{STARTW[u.get("foundWeaponType")]}"' if u.get('foundWeaponType') in STARTW else '')+f'><summary><input type="checkbox" aria-label="해금 체크" data-k="{key}:{t}">'
                f'<span class="n">#{i}</span><span class="tt">{t2}</span><span class="k">{hi}</span></summary>'
                f'<div class="bdy">'+(f'<p>{pl}</p>' if pl else '')+(f'<div class="advpre" data-p="{key}:{i}" hidden></div>')+(f'<p class="arwd">🎁 보상 → {" · ".join(rw)}</p>' if rw else '')+GALX.get(t,'')+'</div></details>')
        return (f'<li data-n="{i}" data-st="{rst(p)}" data-ch="{u.get("requiredCharacter","")}" data-min="{u.get("requiredMinute","")}" '
                f'data-us="{p.get("stageToUnlock","")}" data-uc="{p.get("characterToUnlock","")}" data-pk="{pk}"><input type="checkbox" data-k="{key}:{t}"> '
                f'<span class="rt"{(" data-pop=" + chr(34) + pk + chr(34)) if pk else ""}><b>#{i}</b> <span class="advhow" title="{esc(ht)}">{hi}</span> {esc(txt)}</span><span class="arw">🎁 {" · ".join(rw)}'
                +(f' <small class="advht">{hi} {esc(ht)}</small>' if ht else '')+'</span></li>')
        return (f'<li data-n="{i}" data-st="{rst(p)}" data-ch="{u.get("requiredCharacter","")}" data-min="{u.get("requiredMinute","")}" '
                f'data-us="{p.get("stageToUnlock","")}" data-uc="{p.get("characterToUnlock","")}"><label><input type="checkbox" data-k="{key}:{t}"> '
                f'<b>#{i}</b> <span class="advhow" title="{esc(ht)}">{hi}</span> {esc(txt)}</label><span class="arw">🎁 {" · ".join(rw)}'
                +(f' <small class="advht">{hi} {esc(ht)}</small>' if ht else '')+'</span></li>')
    used=set();ch_html=[]
    for n,sk in enumerate(stages,1):
        for q_ in AM.get(sk,{}).get('pins',[]):
            if q_['k']=='mer':MST.setdefault(q_['t'],[]).append((key,n,ko(f'stageLang/{{{sk}}}stageName',S[sk][0].get('stageName'))))
        st=S[sk][0];nm=ko(f'stageLang/{{{sk}}}stageName',st.get('stageName'));ds=ko(f'stageLang/{{{sk}}}description',st.get('description'))
        tip=ko(f'stageLang/{{{sk}}}tips');mp=MAPS.get(st.get('tilesetStageType',''))
        tl=(st.get('mods') or {}).get('TimeLimit') if sk not in NOTL else 0;tlm=int(tl)//60 if tl else 0
        cofc=next((p.get('characterToUnlock','') for p in P if p['adventureUnlockData'].get('foundCoffin') and rst(p)==sk),'')
        mph=mapbox(sk,st,nm,cofc)
        todo=[(i,P[i-1]) for i in sorted(MSEC.get(sk,[]))] if key in STORY else [(i,p) for i,p in enumerate(P,1) if rst(p)==sk]   # 1/1 제이: 이야기 모드 = 지도 아래엔 다음 맵 해금만 · 나머지 원정 일지
        used|={i for i,_ in todo}
        join=[p['characterToUnlock'] for p in P if rst(p)==sk and p.get('characterToUnlock')]
        jh=''.join(f'<div class="advjoin"><img src="{cimg(j)}" alt=""><div><small>합류</small><b>{esc(cname(j))}</b><span>{esc(ko(f"characterLang/{{{j}}}description"))}</span></div></div>' for j in join)
        nt=''.join(f'<p class="advnote">{esc(x)}</p>' for x in NOTE.get(sk,[]))
        ch_html.append(f'''<section class="advch" id="ch{n}" data-sk="{sk}" data-nm="{esc(nm)}" data-tl="{tlm}"{(' data-bg="/assets/vs/adv/story/'+sk+'.svg" style="--sbg:url(/assets/vs/adv/story/'+sk+'.svg)"') if (R/'assets/vs/adv/story'/(sk+'.svg')).exists() else ''}>
{(f'<button type="button" class="advfold">📖 EPISODE {n} · {esc(nm)} <span class="fk">✅</span><span class="fr"></span></button>') if key in STORY else ''}<div class="advno">{('EPISODE '+str(n)) if key in STORY else esc(slabel(st))}{(' · 🏁 엔딩') if sk in ENDING else ((' · ⏱️ '+str(tlm)+'분') if tlm else '')}</div><h2>{esc(nm)}</h2>
<p class="advstory">{esc(ds)}</p>{nt}
{'' if sk in ENDING else '<details class="advmapw"><summary>🗺️ 지도</summary>'+mph+'</details>'}
'''+(f'<div class="advtodo"><b>{('🏁 엔딩 · 가는 곳이 없어서 🎲 랜덤 이벤트로만 해금 가능') if sk in ENDING else (('🎯 이 에피에서 할 것' if sk in NOMAIN else '🚪 다음 에피 열기') if key in STORY else ('🎯 이 장에서'+((" · "+esc(tip)) if tip else "")))}</b>{("<div>" if key in STORY else "<ul>")}{"".join(row(p,i) for i,p in todo)}{("</div>" if key in STORY else "</ul>")}</div>' if todo else '')+f'{jh}</section>')
    rest=[(i,p) for i,p in enumerate(P,1) if i not in used]
    sc=c.get('startingCharacter');sk0=(c.get('completionSkinsReward') or [{}])[0].get('skin','')
    skin=' '.join(x for x in (ko(f'skinLang/{{{sk0}}}prefix'),cname(sc)) if x)
    chars=''.join(f'<span class="pop advc" data-c="{x}" data-pop="{ckey(x)}"><img src="{cimg(x)}" alt=""><b>{esc(cname(x))}</b></span>' for x in a['CHARACTER_DATA'])
    mh=''
    if merch:
        mh='<details class="advcast"><summary>🛒 상인 '+str(len(merch))+'명 · 파는 물건</summary><p class="advsm">'+esc(ko('adventureLang/adv_adventureMerchantsPopup'))+'</p>'+''.join(
            f'<div class="advmer">{cchip(m)}<span>'+' '.join(chip(wico(w)[2],wico(w)[0],wico(w)[1]) for w in inv)+'</span></div>' for m,inv in merch.items())+'</details>'
    oy=f'<p class="advoy oyk">↳ 🔤 바른 이름: {esc(title.replace(tyo[0],tyo[1]))}</p>' if tyo else ''   # 1/1 제이: 오역 표기 통일
    # 1/1 제이: 🎒 처음부터 나오는 패시브 · 🛒 상인한테 사야 하는 패시브 (필요한 것만 사기)
    def _pc(w):
        i_,n_,k_,t_=wico(w);return f'<span class="pop" data-pop="{k_ or w}">'+(f'<img class="ic" src="{i_}" alt="">' if i_ else '')+esc(n_)+'</span>'
    _bp=[w for w in a.get('WEAPON_DATA',[]) if wico(w)[3].startswith('패시브')]
    _bk={wkey(w) or w for w in _bp}
    _sp={}
    for w_,ms_ in sold.items():
        if wico(w_)[3].startswith('패시브') and (wkey(w_) or w_) not in _bk:_sp[w_]=ms_
    pasv=(f'<div class="advpasv"><p>🎒 <b>처음부터 나오는 패시브 {len(_bp)}개</b> · '+' · '.join(_pc(w) for w in _bp)+'</p>'
          +('<p>🛒 <b>상인한테 사야 하는 패시브</b> · '+' · '.join(_pc(w)+' <small>('+', '.join(esc(cname(m)) for m in ms_)+')</small>' for w,ms_ in _sp.items())+'</p>' if _sp else '')+'</div>') if _bp else ''

    body=f'''title: 🧪 테스트 · {title} · 어드벤처
desc: 테스트 페이지 · 뱀파이어 서바이벌 어드벤처 {title}.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/test/adv.html">어드벤처 (테스트)</a></div>
<div class="advbook{" story" if key in STORY else ""}" data-adv="{key}" style="--adv:{color}">
<header class="advcover"><small>뱀파이어 서바이벌 · 어드벤처</small>{'<div class="advep">EPISODE <span>1</span></div>' if key in STORY else ''}<h1>{esc(title)}</h1>{oy}
<div class="advhero"><img src="{cimg(sc)}" alt=""><span>{"" if key in STORY else "주인공 · "}<b>{esc(cname(sc))}</b></span></div>
<p class="advmeta">{(f'📜 전체 Episode {len(stages)} · 🔓 해금 {len(P)}개 · 🛡️ 원정대 {len(a["CHARACTER_DATA"])}명') if key in STORY else (f'📜 {len(stages)}장 · 🔓 해금 {len(P)}개 · 🧛 캐릭터 {len(a["CHARACTER_DATA"])}명 · 💰 시작 {c["startingCoins"]:,}')}</p>
{'' if key in STORY else '<button type="button" class="advmode">📋 공략만 보기</button>'}{'<div class="advepn"></div>' if key in STORY else ''}</header>
<section class="advreco" data-s0="{c['startingStage']}" data-c0="{sc}" data-end="{esc(ENDTXT.get(key,''))}"{f' data-endbg="/assets/vs/adv/story/END_{key}.svg"' if (R/f'assets/vs/adv/story/END_{key}.svg').exists() else ''}{' data-hide1="1"' if key in HIDE1 else ''}><h2>{'🧭 원정 일지' if key in STORY else '🧭 이번 판 추천'}</h2>{PICK}{PREJ}<div class="advrl"></div>
<p class="advlg">🗺️ 맵에 있음 · 🟪 아르카나 상자 · 🍬 사탕 상자 (무기만) · ⬆️ 레벨업 · 🛒 상인 · ⚰️ 관 · 💀 처치 · ⏱️ 생존</p>{'<p class="advlg advnt">💡 게임 알림 중 <b>「어드벤처 진행 상황입니다!」</b>만 체크합니다 · 「신규 업적!」은 클래식 해금입니다</p>' if key in STORY else ''}{'<button type="button" class="advupd">🔄 갱신</button>' if key in STORY else ''}</section>
<details class="advcast advparty"><summary>{(f'🛡️ 원정대 <span class="advcnt">1 / {len(a["CHARACTER_DATA"])}</span>') if key in STORY else (f'🧛 등장인물 {len(a["CHARACTER_DATA"])}명')}</summary><div class="advcl">{chars}</div></details>{pasv}{mh}
{"".join(ch_html)}
'''+(f'<section class="advch advany" id="any"{" hidden" if key in STORY else ""}><h2>🎯 언제든 할 수 있는 해금</h2><div class="advtodo"><ul>{"".join(row(p,i) for i,p in rest)}</ul></div></section>' if rest else '')+f'''
<section class="advch advend"><div class="advno">에필로그</div><h2>🏆 어드벤처 완료</h2>
<p class="advstory">모든 해금을 마치면 이야기가 끝납니다.</p>
<p>🎁 기본 게임 금화 <b>{c["completionCoinReward"]:,}</b>{(" · 스킨 <b>"+esc(skin)+"</b> ("+esc(ko(f"skinLang/{{{sk0}}}description"))+")") if sk0 else ""}</p></section>
</div>
<script src="{imv("/assets/advchk.js")}"></script>
<script src="{imv("/assets/adv.js")}"></script>
'''
    (R/'_src/vs/test').mkdir(parents=True,exist_ok=True);(R/f'_src/vs/test/{slug}.html').write_text(body,encoding='utf-8')
    if key in PUB:   # 12/29 제이: 지도 검증 끝난 세계만 공개 페이지 /vs/adv/ (테스트는 그대로 작업용)
        pb=body.replace('title: 🧪 테스트 · ','title: ',1).replace('desc: 테스트 페이지 · ','desc: ',1).replace('<a href="/vs/test/adv.html">어드벤처 (테스트)</a>','<a href="/vs/adv/">🧭 어드벤처</a>',1)
        (R/'_src/vs/adv').mkdir(parents=True,exist_ok=True);(R/f'_src/vs/adv/{slug[4:]}.html').write_text(pb,encoding='utf-8')
        PUBT.append(f'<a class="advtile" href="/vs/adv/{slug[4:]}.html" style="--adv:{color}"><img src="{cimg(sc)}" alt=""><b>{esc(title)}</b><small>📜 Episode {len(stages)} · 🔓 {len(P)} · 🛡️ {len(a["CHARACTER_DATA"])}</small></a>')
    # 12/26 기본 페이지(클래식 방식): 🔓 해금 · 🧛 캐릭터 섹션
    ug=[]
    for n_,sk in enumerate(stages,1):
        st_=S[sk][0];nm_=ko(f'stageLang/{{{sk}}}stageName',st_.get('stageName'))
        rr=[(i,p) for i,p in enumerate(P,1) if rst(p)==sk]
        if rr:ug.append(f'<div class="sec"><h3>{esc(slabel(st_))} · {esc(nm_)} <small class="sc"></small></h3>'+''.join(row(p,i,True) for i,p in rr)+'</div>')
    rest_u=[(i,p) for i,p in enumerate(P,1) if not rst(p)]   # 1/1 진화로 다음 장 여는 해금(빛과 어둠 #5 · 캐슬 #8)이 빠지던 것   # 1/1 이야기 모드 rest = 장 해금도 포함 → 해금 페이지는 장 없는 것만
    if rest_u:ug.append('<div class="sec"><h3>🎯 언제든 <small class="sc"></small></h3>'+''.join(row(p,i,True) for i,p in rest_u)+'</div>')
    hdr=(f'<div class="awh" style="--adv:{color}"><img src="{cimg(sc)}" alt=""><div><h2>{esc(title)}</h2>{oy}'
         f'<p class="advmeta">📜 {len(stages)}장 · 🔓 해금 {len(P)}개 · 🧛 캐릭터 {len(a["CHARACTER_DATA"])}명 · 💰 시작 {c["startingCoins"]:,} · <a href="/vs/test/{slug}.html">📖 이야기로 보기</a></p></div><b class="awc"></b></div>')
    UNL.append((key,title,color,f'<section class="aw sec cpt" id="t-{slug[4:]}" data-tab="{slug[4:]}" data-lb="{WI[key][0]} {WI[key][1]}" style="--tc:{color};--adv:{color}" data-adv="{key}">{hdr}{PREJ}<div class="advbar"><label class="only"><input type="checkbox" class="advonly"> 미해금만 보기</label><button type="button" class="ulref aupd">🔄 갱신</button></div>{"".join(ug)}</section>'))
    how_={}
    for i,p in enumerate(P,1):
        if p.get('characterToUnlock'):how_.setdefault(p['characterToUnlock'],[]).append((i,p))
    cards=[]
    for x in a['CHARACTER_DATA']:
        if x==sc:hw='<span class="bd">⭐ 처음부터 · 주인공</span>'
        elif x in how_:
            hw=''.join(f'<span class="bd">#{i} {esc(ko(chr(112)+"rogressLang/{"+p["adventureUnlockData"]["Type"]+"}description",p["description"]))}</span>' for i,p in how_[x])
        else:hw='<span class="bd">🟡 합류 조건 데이터 없음</span>'
        mer=('<p class="acm">🛒 상인 · '+' '.join(chip(wico(w)[2],wico(w)[0],wico(w)[1]) for w in merch[x])+'</p>') if x in merch else ''
        cards.append(f'<div class="acard"><span class="pop" data-pop="{ckey(x)}"><img src="{cimg(x)}" alt=""></span><div><b class="pop" data-pop="{ckey(x)}">{esc(cname(x))}</b>'
                     f'<p class="acd">{esc(ko(f"characterLang/{{{x}}}description"))}</p><p>{hw}</p>{mer}</div></div>')
    CHR.append((key,title,color,f'<section class="aw sec cpt" id="t-{slug[4:]}" data-tab="{slug[4:]}" data-lb="{WI[key][0]} {WI[key][1]}" style="--tc:{color}">{hdr}<div class="acards">{"".join(cards)}</div></section>'))
    # 📦 컬렉션: 처음부터 · 해금 · 상인 · 판에서 찾기
    # 12/28 제이: 스킬 → 패시브 → 진화 순 · 스킬 · 패시브는 붙이고 진화만 박스 색 (금색)
    def wk_(w):
        t_=IT.get(wico(w)[2],{}).get('t','');return 2 if '진화' in t_ else 0 if t_.startswith('스킬') else 1 if t_=='패시브' else 3
    def gi(w,i=None):
        ic,wn,k_,_=wico(w)
        return f'<span class="pop agi{" agevo" if wk_(w)==2 else ""}" data-pop="{k_}" title="{esc(wn)}">'+(f'<img src="{ic}" alt="">' if ic else '')+f'<small>{esc(wn)}</small>'+(f'<em>#{i}</em>' if i else '')+'</span>'
    def grid(ws):
        return '<div class="agrid">'+''.join(gi(w) for w in sorted(ws,key=wk_) if wico(w)[2])+'</div>'
    def gridn(L):
        return '<div class="agrid">'+''.join(gi(w,i) for i,w in sorted(L,key=lambda x:(wk_(x[1]),x[0])) if wico(w)[2])+'</div>'
    # 12/28 제이: 컬렉션 = 그 세계에 나오는 무기 · 패시브 전부 (해금 여부 구분 X) · 스킬 / 패시브 / 진화로 정렬 · 진화만 금색 박스 · 상인은 🏪 시장 탭으로
    alls=list(dict.fromkeys(list(a.get('WEAPON_DATA',[]))+[p['weaponToUnlock'] for p in P if p.get('weaponToUnlock')]
        +[p['adventureUnlockData']['foundWeaponType'] for p in P if p['adventureUnlockData'].get('foundWeaponType')]+[w for inv in merch.values() for w in inv]))
    alls=[w for w in alls if wico(w)[2]];alls=[w for i,w in enumerate(alls) if wico(w)[2] not in {wico(x)[2] for x in alls[:i]}]
    for m,inv in merch.items():MER.setdefault(m,{'inv':inv,'w':[]})['w'].append(key)
    G_={0:[],1:[],2:[],3:[]}
    for w in alls:G_[wk_(w)].append(w)
    NM={0:'⚔️ 스킬',1:'🛡️ 패시브',2:'✨ 진화',3:'📦 기타'}
    cs=[f'<div class="sec{" agevobox" if g==2 else ""}"><h3>{NM[g]} <small>{len(G_[g])}</small></h3>'+grid(G_[g])+'</div>' for g in (0,1,2,3) if G_[g]]
    mps=[]
    for n_,sk in enumerate(stages,1):
        st_=S[sk][0];nm_=ko(f'stageLang/{{{sk}}}stageName',st_.get('stageName'))
        cofc_=next((p.get('characterToUnlock','') for p in P if p['adventureUnlockData'].get('foundCoffin') and rst(p)==sk),'')
        tl_=(st_.get('mods') or {}).get('TimeLimit') if sk not in NOTL else 0
        mps.append(f'<div class="sec amap"><h3>{esc(slabel(st_))} · {esc(nm_)}{(" · ⏱️ "+str(int(tl_)//60)+"분") if tl_ else ""}</h3>{mapbox(sk,st_,nm_,cofc_)}</div>')
    MAPP.append((key,title,color,f'<section class="aw sec cpt" id="t-{slug[4:]}" data-tab="{slug[4:]}" data-lb="{WI[key][0]} {WI[key][1]}" style="--tc:{color}">{hdr}{"".join(mps)}</section>'))
    COL.append((key,title,color,f'<section class="aw sec cpt" id="t-{slug[4:]}" data-tab="{slug[4:]}" data-lb="{WI[key][0]} {WI[key][1]}" style="--tc:{color}">{hdr}{"".join(cs)}</section>'))
    return f'<a class="advtile" href="/vs/test/{slug}.html" style="--adv:{color}"><img src="{cimg(sc)}" alt=""><b>{esc(title)}</b><small>📜 {len(stages)}장 · 🔓 {len(P)} · 🧛 {len(a["CHARACTER_DATA"])}</small></a>'
UNL=[];CHR=[];COL=[];MAPP=[];MER={};MST={}
tiles=[page(*w) for w in W]
(R/'_src/vs/adv/index.html').write_text(f'''title: 🧭 어드벤처 · 이야기로 보는 공략
desc: 뱀파이어 서바이벌 어드벤처 공략 · 에피소드별 이야기 · 해금 · 지도 · 원정 일지 · 빙하기 · 마늘 천국 · 빛과 어둠 · 블러드문 · 문스펠 · 포스카리 · 긴급회의 · 작전 총기 · 캐슬바니아.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 🧭 어드벤처</div>
<h1>🧭 어드벤처</h1>
<p class="advsm">동화책처럼 에피소드를 하나씩 넘기며 해금하는 공략입니다. 해금을 체크하고 🔄 갱신하면 다음 에피소드가 열립니다. 지도는 게임 화면과 맞춰 본 것만 올렸습니다.</p>
<p class="awnav"><a href="/vs/adv/unlocks.html">🔓 해금</a> <a href="/vs/adv/chars.html">🧛 캐릭터</a> <a href="/vs/adv/collection.html">📦 컬렉션</a> <a href="/vs/adv/maps.html">🗺️ 지도</a></p>
<div class="advtiles">{''.join(PUBT)}</div>
<p class="advtip">💡 <b>어드벤처도 할 생각이라면 DLC를 처음 시작할 때 먼저 하면 좋습니다.</b> 어드벤처를 하는 동안 진화 · 처치 수 · 생존 같은 <b>클래식 해금도 같이 풀립니다</b> (작전 총기 한 판에 29개). 관 찾기처럼 클래식 맵에서만 되는 해금은 따로 해야 합니다 · 어드벤처는 플레이 시간이 꽤 길어서 안 해도 괜찮습니다.</p>
''',encoding='utf-8')
(R/'_src/vs/test/adv.html').write_text(f'''title: 🧪 테스트 · 어드벤처
desc: 테스트 페이지 · 뱀파이어 서바이벌 어드벤처 9개.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 어드벤처 (테스트)</div>
<h1>📖 어드벤처</h1>
<p class="awnav"><a href="/vs/test/adv-unlocks.html">🔓 해금</a> <a href="/vs/test/adv-chars.html">🧛 캐릭터</a> <a href="/vs/test/adv-collection.html">📦 컬렉션</a> <a href="/vs/test/adv-maps.html">🗺️ 지도</a></p>
<h2>🧭 추천 해금 · 이야기로 보기</h2>
<p class="advsm">{esc(ko('adventureLang/adv_adventurePopup')).replace(chr(10),' ')}</p>
<div class="advtiles">{"".join(tiles)}</div>
<p class="advtip">💡 <b>어드벤처도 할 생각이라면 DLC를 처음 시작할 때 먼저 하면 좋습니다.</b> 어드벤처를 하는 동안 진화 · 처치 수 · 생존 같은 <b>클래식 해금도 같이 풀립니다</b> (작전 총기 한 판에 29개). 관 찾기처럼 클래식 맵에서만 되는 해금은 따로 해야 합니다 · 어드벤처는 플레이 시간이 꽤 길어서 안 해도 괜찮습니다.</p>
''',encoding='utf-8')
print('ok',len(tiles))

SLUG={w[0]:w[1][4:] for w in W}
# 🏪 시장 (컬렉션 페이지 왼쪽 탭 맨 아래) · 12/28 제이: 상인은 세계별 시장에 다 있고 판매 목록도 같음 → 한 명당 한 번 · 세계 아이콘만 (맵 상인은 지도 핀으로)
WI['MARKET']=('🏪','시장');SLUG['MARKET']='market'
def _gi(w):
    ic,wn,k_,_=wico(w);t_=IT.get(k_,{}).get('t','');ev='진화' in t_
    return f'<span class="pop agi{" agevo" if ev else ""}" data-pop="{k_}" title="{esc(wn)}">'+(f'<img src="{ic}" alt="">' if ic else '')+f'<small>{esc(wn)}</small></span>'
def _wk(w):
    t_=IT.get(wico(w)[2],{}).get('t','');return 2 if '진화' in t_ else 0 if t_.startswith('스킬') else 1 if t_=='패시브' else 3
_mk=''.join(f'<div class="mkn"><span class="pop" data-pop="MER_{m}"><img src="{cimg(m)}" alt=""><b>{esc(cname(m))}</b></span></div><div class="agrid">'+''.join(_gi(w) for w in sorted(v['inv'],key=_wk) if wico(w)[2])+'</div>' for m,v in MER.items())
# 12/28 제이: 🛒 상인 카드 (능력치 X) · 꼬리표(어드벤처 / 클래식) · 있는 세계 · 맵에서 나오는 장 · 대사
_IT=json.load(open(D/'items.json',encoding='utf-8'))
for k_ in [k for k in _IT if k.startswith('MER_')]:del _IT[k_]
for m,v in MER.items():
    x=['🏪 시장: '+' · '.join(WI[k][0]+' '+WI[k][1] for k in v['w'])]
    if m in MST:x.append('🗺️ 맵에서 만남: '+' · '.join(f'{WI[k][0]} {n}장 {nm}' for k,n,nm in MST[m]))
    _IT['MER_'+m]={'n':cname(m),'t':'🧭 어드벤처 상인','i':cimg(m),'d':'💬 '+ko(f'adventureLang/adv_merc_{m}',''),'x':x,'nl':1}
_IT['MER_COMMON']={'n':'마스터 사서 · 트라우저','t':'🏰 클래식 상인 · 어드벤처에도 나옴','i':'/assets/vs/cv/c/tp_librarian.png','d':'어드벤처 맵에선 시작 근처 같은 자리에 나오는 공통 상인 (지도 📚 핀)','x':['📚 마스터 사서 = 캐슬바니아(OTC) 해금 · 트라우저 = 본편 해금 · 둘이 같은 자리','🏰 클래식에선 판 안에서 만나는 상인'],'nl':1}
json.dump(GRAPH,open(D/'adv/graph.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
# 1/1 제이: 🧪 해금 순서도 (확인용 · 공개 X) · 맨 위 = 럭키가 볼 🟡 · ❓ 목록만
_CF={'✅':'데이터 확정','👀':'플레이 확인','🟡':'추론','❓':'못 찾음'}
_q=[];_sec=[]
for w_ in W:
    g_=GRAPH.get(w_[0]);ic_,nm_=WI[w_[0]]
    if not g_:continue
    rows_=[]
    for i_,x_ in sorted(g_['items'].items()):
        if x_['cf'] in('🟡','❓'):_q.append(f'<li>{ic_} {esc(nm_)} <b>#{i_}</b> {esc(x_["txt"])}<br><small>'+' · '.join(esc(z) for z in x_['why'] if z[0] in '🟡❓❌' or '🟡' in z)+'</small></li>')
        rows_.append(f'<tr class="{"gm" if x_["main"] else ""}"><td>#{i_}</td><td>{x_["cf"]}</td><td>{"🚪 " if x_["main"] else ""}{esc(x_["txt"])}</td><td><small>{"<br>".join(esc(z) for z in x_["why"]) or "처음부터"}</small></td></tr>')
    _sec.append(f'<details class="gw"><summary>{ic_} {esc(nm_)} · 해금 {len(g_["items"])}개</summary><table class="gt"><tr><th>#</th><th>확실도</th><th>해금</th><th>필요한 것 (다 갖추면 원정 일지에)</th></tr>{"".join(rows_)}</table></details>')
(R/'_src/vs/test/adv-graph.html').write_text(f"""title: 🧪 테스트 · 어드벤처 해금 순서도
desc: 테스트 페이지 · 어드벤처 해금 순서도 (확인용).
<div class="crumb"><a href="/">홈</a> › <a href="/vs/test/adv.html">어드벤처 (테스트)</a> › 해금 순서도</div>
<h1>🧭 해금 순서도</h1>
<p class="advsm">해금 하나 = 필요한 것(🗺️ 장 · 🧛 캐릭터 · ⚔️ 스킬/패시브 · 💀 적)의 묶음 · 다 갖춰지면 원정 일지에 나옵니다 · 🚪 = 지도 아래 (다음 맵 여는 해금) · 확실도 ✅ {_CF['✅']} · 👀 {_CF['👀']} · 🟡 {_CF['🟡']} · ❓ {_CF['❓']}</p>
<h2>👀 확인할 것 ({len(_q)})</h2><ul class="gq">{''.join(_q)}</ul>
<h2>🗺️ 세계별</h2>{''.join(_sec)}
""",encoding='utf-8')
json.dump(_IT,open(D/'items.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
COL.append(('MARKET','시장','#e8c25a',f'<section class="aw sec cpt" id="t-market" data-tab="market" data-lb="🏪 시장" style="--tc:#e8c25a"><div class="sec"><h3>🏪 시장 <small>상인 {len(MER)}명</small></h3><p class="advsm">모든 상인은 세계별 시장에 있고, 판매 목록은 어디서 만나도 같습니다. 이름 옆 아이콘 = 그 상인이 있는 세계 · 맵에서 만나는 상인은 🗺️ 지도에서 확인하세요.</p>{_mk}</div></section>'))
def tabs(L):   # 12/28 제이: 클래식 해금 페이지 DLC 탭과 같은 모양(.cp · .cpside · .cpt-b) · 탭 기억 = ll_tabadv
    return '<nav class="cpside" aria-label="어드벤처">'+''.join(f'<a class="cpt-b" href="#{SLUG[k]}" data-tab="{SLUG[k]}" style="--tc:{co}"><i>{WI[k][0]}</i><b>{WI[k][1]}</b><small class="acn"></small></a>' for k,t,co,_ in L)+'</nav>'
def cp(ic,h1,sub,L):return f'<div class="cp" data-tk="adv"><div class="cphead"><span class="cpi">{ic}</span><h1>{h1}</h1><span class="cpn"></span><span class="cpc"></span></div><p class="sub cpsub">{sub}</p><div class="cpw">{tabs(L)}<div class="cpbody">{"".join(h for *_,h in L)}</div></div></div>'
(R/'_src/vs/test/adv-unlocks.html').write_text(f'''title: 🧪 테스트 · 어드벤처 해금
desc: 테스트 페이지 · 뱀파이어 서바이벌 어드벤처 해금 224개.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/test/adv.html">어드벤처 (테스트)</a> › 해금</div>
{cp("🔓","어드벤처 해금","9개 어드벤처 · 해금 224개 · 체크는 📖 이야기 페이지와 같이 저장됩니다. 줄을 누르면 보상 · 방법이 펼쳐집니다.",UNL)}
<script src="{imv('/assets/advchk.js')}"></script>
<script src="{imv('/assets/advbase.js')}"></script>
''',encoding='utf-8')
(R/'_src/vs/test/adv-chars.html').write_text(f'''title: 🧪 테스트 · 어드벤처 캐릭터
desc: 테스트 페이지 · 뱀파이어 서바이벌 어드벤처 캐릭터와 합류 조건.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/test/adv.html">어드벤처 (테스트)</a> › 캐릭터</div>
{cp("🧛","어드벤처 캐릭터","어드벤처마다 따로 모으는 캐릭터와 합류 조건 · 🛒 상인으로 나오는 캐릭터는 파는 물건까지.",CHR)}
<script src="{imv('/assets/advchk.js')}"></script>
<script src="{imv('/assets/advbase.js')}"></script>
''',encoding='utf-8')
print('base pages ok')

(R/'_src/vs/test/adv-collection.html').write_text(f'''title: 🧪 테스트 · 어드벤처 컬렉션
desc: 테스트 페이지 · 뱀파이어 서바이벌 어드벤처별 사용 가능 무기 · 상인 구매.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/test/adv.html">어드벤처 (테스트)</a> › 컬렉션</div>
{cp("📦","어드벤처 컬렉션","어드벤처마다 쓸 수 있는 무기 · 패시브가 따로 정해져 있습니다. 처음부터 · 해금 · 상인 · 판에서 찾기로 나눴습니다.",COL)}
<script src="{imv('/assets/advchk.js')}"></script>
<script src="{imv('/assets/advbase.js')}"></script>
''',encoding='utf-8')

(R/'_src/vs/test/adv-maps.html').write_text(f'''title: 🧪 테스트 · 어드벤처 지도
desc: 테스트 페이지 · 뱀파이어 서바이벌 어드벤처 스테이지 지도.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/test/adv.html">어드벤처 (테스트)</a> › 지도</div>
{cp("🗺️","어드벤처 지도","어드벤처 전용 맵은 게임 파일에서 직접 그렸고, 본편 맵을 다시 쓰는 장은 본편 지도에 핀만 얹었습니다. ⭐ 시작 · ⚰️ 관 · 🛒 상인 · 📚 공통 상인 · 장비 (어드벤처에선 유물이 안 나와서 뺌).",MAPP)}
<script src="{imv('/assets/advchk.js')}"></script>
<script src="{imv('/assets/advbase.js')}"></script>
''',encoding='utf-8')
# 12/30 제이: 메뉴 🧭 Adv = 이야기 · 해금 · 캐릭터 · 컬렉션 · 지도 (공개된 세계만 탭)
import re as _re
def _pf(x):
    for k in PUB:x=x.replace(f'/vs/test/adv-{SLUG[k]}.html',f'/vs/adv/{SLUG[k]}.html')
    return x
def _pl(L):return [e for e in L if e[0] in PUB or e[0]=='MARKET']
for fn,ic,h1,sub,L,ds in [('unlocks','🔓','어드벤처 해금','공개된 어드벤처 해금 · 체크는 📖 이야기 페이지와 같이 저장됩니다. 줄을 누르면 보상 · 방법이 펼쳐집니다.',UNL,'뱀파이어 서바이벌 어드벤처 해금 목록 · 보상 · 공략.'),
    ('chars','🧛','어드벤처 캐릭터','어드벤처마다 따로 모으는 캐릭터와 합류 조건 · 🛒 상인으로 나오는 캐릭터는 파는 물건까지.',CHR,'뱀파이어 서바이벌 어드벤처 캐릭터와 합류 조건.'),
    ('collection','📦','어드벤처 컬렉션','어드벤처마다 쓸 수 있는 무기 · 패시브가 따로 정해져 있습니다. 🏪 시장 탭엔 상인별 파는 물건.',COL,'뱀파이어 서바이벌 어드벤처별 무기 · 패시브 · 시장 상인.'),
    ('maps','🗺️','어드벤처 지도','게임 화면과 맞춰 본 지도만 올렸습니다. ⭐ 시작 · ⚰️ 관 · 🛒 상인 · 📚 공통 상인 · 🟪 아르카나 상자 · 장비 (100% 나오는 것만).',MAPP,'뱀파이어 서바이벌 어드벤처 스테이지 지도 · 관 · 상인 · 장비 위치.')]:
    (R/f'_src/vs/adv/{fn}.html').write_text(_pf(f'''title: 🧭 {h1}
desc: {ds}
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › <a href="/vs/adv/">🧭 어드벤처</a> › {h1[5:]}</div>
{cp(ic,h1,sub,_pl(L))}
<script src="{imv('/assets/advchk.js')}"></script>
<script src="{imv('/assets/advbase.js')}"></script>
'''),encoding='utf-8')


import sys
if '--miss' in sys.argv:
    for m in MISS:print(*m,sep=' | ')
