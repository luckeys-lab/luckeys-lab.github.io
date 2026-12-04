# 12/5 secrets.py 뒤에 돌리기 · 게임 데이터에 설명 없는 비밀 보충
#  스킨 3개 = I2 skinLang prefix/description (게임 한글) · 모드 9개 = 데이터에 효과 설명 없음 → ❓
import json
p='/home/claude/luckeys-lab.github.io/data/vs/secrets.json';S=json.load(open(p))
SKIN={'UnblindImelda':('스킨 블라인드 해제 이멜다','레벨 5 빈 고서로 시작'),
      'RetirePoe':('스킨 은퇴함 포','레벨 5 붉은 심장으로 시작'),
      'RebirdShemoon':('스킨 재탄생 쉬문','레벨 5 날개 + 숨겨진 발키리 터너로 시작')}
MODW={'ForbiddenBox':'1665호실 스테이지로 들어감',
 'Spinnn':'화면(UI)이 잠깐 빙글빙글 돎 · 다른 효과 없음',
 'PopTheCorn':'옥수수가 잔뜩 깔린 푸른 초원으로 들어감',
 'SkipOneDay':'타이머가 1440:00(하루)인 상태로 일 몰리제에 들어감',
 'IWantToSeeItAgain':'Holy Forbidden(마지막 스테이지)에 다시 들어감',
 'Festival':"오'솔레 미오로 달빛 플레이 · 천상의 꽃 · 위대한 기념제 · 체리폭탄 · 클로버를 들고 시작, 작은 클로버 10개를 끌어당김",
 'Jupiter':'중력이 세져서 빛·아이템이 아래로 미끄러짐 · 투사체 속도 −40% · 이동 속도 +25% · 자석 범위 2배',
 'Mars':'중력이 약해져서 빛·아이템이 위로 떠오름 · 투사체 속도 −40% · 이동 속도 +25% · 자석 범위 2배',
 'Halloween':'모르타치오 · 카발로 · 람바 · 오\'솔레 미오와 그 무기가 할로윈 모습으로 바뀜'}
for r in S[0]['rows']:
  if r['id'] in SKIN:r['rw']=[SKIN[r['id']][0]];r['d']=r['d'] or SKIN[r['id']][1]
  elif r['id'] in MODW:r['d']=MODW[r['id']]+' (게임 데이터엔 설명 없음 · 위키 참고)'
  elif r['kind']=='mod' and not r['d']:r['d']='❓ 게임 데이터에 효과 설명이 없음 (주문 넣으면 바로 켜지는 모드)'
json.dump(S,open(p,'w'),ensure_ascii=False,indent=0)
print('ok')
