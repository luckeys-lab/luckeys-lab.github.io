# 12/5 secrets.py 뒤에 돌리기 · 게임 데이터에 설명 없는 비밀 보충
#  스킨 3개 = I2 skinLang prefix/description (게임 한글) · 모드 9개 = 데이터에 효과 설명 없음 → ❓
import json
p='/home/claude/luckeys-lab.github.io/data/vs/secrets.json';S=json.load(open(p))
SKIN={'UnblindImelda':('스킨 블라인드 해제 이멜다','레벨 5 빈 고서로 시작'),
      'RetirePoe':('스킨 은퇴함 포','레벨 5 붉은 심장으로 시작'),
      'RebirdShemoon':('스킨 재탄생 쉬문','레벨 5 날개 + 숨겨진 발키리 터너로 시작')}
for r in S[0]['rows']:
  if r['id'] in SKIN:r['rw']=[SKIN[r['id']][0]];r['d']=r['d'] or SKIN[r['id']][1]
  elif r['kind']=='mod' and not r['d']:r['d']='❓ 게임 데이터에 효과 설명이 없음 (주문 넣으면 바로 켜지는 모드)'
json.dump(S,open(p,'w'),ensure_ascii=False,indent=0)
print('ok')
