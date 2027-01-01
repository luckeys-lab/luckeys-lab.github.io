import re,json,sys
import pathlib;R=str(pathlib.Path(__file__).resolve().parents[2])+'/'   # 12/28 ADV 해금 자동 검사: python3 tools/proto/advcheck.py
A=json.load(open(R+'data/vs/adv/AdventureData.json'));IT=json.load(open(R+'data/vs/items.json'));K=json.load(open(R+'data/vs/adv/ko.json'));S=json.load(open(R+'data/vs/adv/AdventureStages.json'))
stage_names={K.get('stageLang/{%s}stageName'%k,'') for k in S}|{'시계탑','무한 회랑'}
names={v['n']:k for k,v in IT.items() if v.get('n') and len(v['n'])>=3 and not k.startswith('MER_') and v.get('t','').split(' ')[0] in('스킬','패시브','진화')}
P={}
for wk,a in A.items():
  for p in a['PROGRESS_DATA']:P[(wk,p['adventureUnlockData']['Type'])]=p
s=open(R+'vs/test/adv-unlocks.html').read()
rows=re.findall(r'<details class="ul aul"[^>]*>.*?data-k="([^"]+)">\s*<span class="n">#(\d+)</span><span class="tt">(.*?)</span><span class="k">(.*?)</span></summary><div class="bdy">(.*?)</div></details>',s,re.S)
print('rows',len(rows))
iss={}
def add(k,msg):iss.setdefault(k,[]).append(msg)
for dk,n,tt,k,bdy in rows:
  wk,t=dk.split(':',1);p=P.get((wk,t));u=p['adventureUnlockData'] if p else {}
  txt=re.sub('<[^>]+>','',tt);tag=f'{wk[4:]} #{n} {txt[:40]}'
  if re.search(r'<span class="pop"[^>]*>(<img[^>]*>)?<span class="pop"',tt+bdy):add('1 칩 겹침',tag)
  kill=u.get('requiredEnemyKillType');fw=u.get('foundWeaponType')
  exp='💀' if kill else '⚰️' if u.get('foundCoffin') else None
  if exp and exp not in k:add('2 공략 아이콘 ↔ 조건 불일치',f'{tag} | 조건 {exp} · 표시 {re.sub("<[^>]+>","",k)}')
  if u.get('requiredMinute') and not kill and not u.get('foundCoffin') and not fw and '⏱' not in k:add('2 공략 아이콘 ↔ 조건 불일치',f'{tag} | 생존인데 {k}')
  plain=re.sub(r'<span class="pop.*?</span>','',tt,flags=re.S);plain=re.sub('<[^>]+>','',plain)
  if not re.search('처치|물리치',txt):
    for nm in names:
      if nm in plain and nm not in stage_names:add('3 이름 칩 없음',f'{tag} | {nm}')
  if fw and not kill and re.search(r'Evolve|Union|진화|연합',p.get('description','')+txt) and '✨ 진화:' not in bdy:add('4 진화 공식 못 찾음',tag)
  if u.get('foundCoffin') and '관 위치' not in bdy:add('5 관 위치 없음 (지도 없음/관 핀 없음)',tag)
  if kill and not re.search('나오는 시간|나오는 곳|보스 자리|만날 수 있음|💀 [^<]*=',bdy):add('6 처치 대상 시간 없음 (이벤트 보스?)',f'{tag} | {kill}')
  for w in (p or {}).get('weaponToUnlock') and [p['weaponToUnlock']] or []:
    pass
  if fw and not kill and '<img' not in tt and 'tfix' not in tt:add('9 제목 아이콘 누락 (오역? → adv_test TFIX)',f'{tag} | {fw}')   # 1/1 제이: 오역 = 원문 + 🔤 바른 이름
  for cc in (u.get('requiredCharacter'),u.get('foundCoffin')):
    nm=(K.get('characterLang/{%s}charName'%cc) or '').split(' ')[0]
    if cc and nm and nm in txt and '<img' not in tt:add('9 제목 아이콘 누락 (오역? → adv_test TFIX)',f'{tag} | {cc}')
  b2=re.sub(r'<span class="pop.*?</span>','',bdy,flags=re.S)
  if re.search(r'🛒 상인 [가-힣]',b2):add('7 상인 이름 칩 없음',tag)
  rw=re.search(r'🎁 보상 →(.*)',bdy,re.S)
  if rw and p:
    if p.get('weaponToUnlock') and 'data-pop' not in rw.group(1):add('8 보상 칩 없음',tag)
for k in sorted(iss):
  print(f'\n== {k}: {len(iss[k])}')
  for m in iss[k][:40]:print('  ',m)
