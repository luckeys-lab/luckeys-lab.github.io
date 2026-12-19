# 12/18 제이: 아미믹은 능력치 대신 레벨별 효과 (게임 I2 description2/3) → items.json 'x' 줄
# 다시 돌리기: python3 -I tools/proto/amimic.py
import json,pathlib
exec(open('/tmp/sub/ko.py').read())
R=pathlib.Path(__file__).resolve().parents[2];P=R/'data/vs/items.json'
it=json.loads(P.read_text(encoding='utf-8'))
for i in range(1,6):
    k=f'EX_AMIMIC{i}';d1=it[k]['d'];l2=T('weaponLang',k,'description2');l3=T('weaponLang',k,'description3')
    x=[]
    if l2==d1 and l3==d1:x.append('Lv2 · Lv3: 1레벨과 같은 효과 (방패 선택기가 다시 나옴)')
    else:x+=['Lv2: '+l2,'Lv3: '+l3]
    x.append('얻는 곳: 비거스 디스커스 탐욕의 벽 오른쪽 데인저 존 문지기 체스텔로 처치 (럭키 확인)' if i==1 else '얻는 곳: 아미믹 3레벨 이후 레벨업 선택지 (아미믹으로만 획득)')
    it[k]['x']=x
P.write_text(json.dumps(it,ensure_ascii=False,separators=(',',':')),encoding='utf-8');print('ok')
