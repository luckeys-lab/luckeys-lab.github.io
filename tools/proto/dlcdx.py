# 12/9 럭키: 🔥 지옥 ➕ 칸(카드 밖 DLC 해금) 보조 데이터 → data/vs/dlc/dx_meta.json (python3 -I · /tmp/cards = PC yuhwa\vs_cards.zip)
#  · wpn: 그 무기로 피해 누적처럼 "보상 무기 = 필요한 무기" → 시작 캐릭터로 해야 함
#  · line: 캐슬 98~102 = 라인 무기 전부 (판마다 하나씩 모으기) · 데이터 키 cv-TP_Weapon_{WHIP|WEAPON|SPELL|GLYPH|PROJECTILE}_n 의 weaponToUnlock
import json,re
from pathlib import Path
R=Path(__file__).resolve().parents[2];C=Path('/tmp/cards/cards')
U=json.loads((R/'data/vs/dlc/unlocks.json').read_text(encoding='utf-8'))
FD={'ms':'moonspell','fs':'foscari','em':'chalcedony','og':'firstblood','cv':'thosepeople','ac':'lemon','bm':'bloodmoon'}
out={'wpn':{},'line':{}}
for g,fd in FD.items():
    AC=json.loads((C/fd/'achievement.json').read_text(encoding='utf-8'))
    for u in U[g]['rows']:
        x=AC.get(u['id'],{}).get('raw',{})
        w=x.get('weaponToUnlock')
        if w and ('피해' in u['text'] or '처치' in u['text']):out['wpn'][u['k']]=w
        if w:out.setdefault('rwd',{})[u['k']]=w
        if x.get('requiresChar') or x.get('requiresItem'):out.setdefault('req',{})[u['k']]=[x.get('requiresChar'),x.get('requiresItem')]
        if 'adventure' in (x.get('description') or '').lower() or '모험' in u['text']:out.setdefault('adv',[]).append(u['k'])
    if g=='cv':
        cat={}
        for u in U[g]['rows']:
            m=re.match(r'cv-TP_Weapon_(WHIP|WEAPON|SPELL|GLYPH|PROJECTILE)_(\d+)$',u['k'])
            w=AC.get(u['id'],{}).get('raw',{}).get('weaponToUnlock')
            if m and w:cat.setdefault(m.group(1),[]).append((int(m.group(2)),w))
        L={k:[w for _,w in sorted(v)] for k,v in cat.items()}
        for n,c in ((98,'WHIP'),(99,'WEAPON'),(100,'SPELL'),(101,'GLYPH'),(102,'PROJECTILE')):
            k=next(u['k'] for u in U[g]['rows'] if u['n']==n);out['line'][k]=L.get(c,[])
        k103=next(u['k'] for u in U[g]['rows'] if u['n']==103)   # 103 = 98~102 보상 셀렉터 5개
        out['line'][k103]=[AC[u['id']]['raw'].get('weaponToUnlock') for u in U[g]['rows'] if u['n'] in (98,99,100,101,102) and AC[u['id']]['raw'].get('weaponToUnlock')]
(R/'data/vs/dlc/dx_meta.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf-8')
print(len(out['wpn']),{k:len(v) for k,v in out['line'].items()})
