# 12/8 럭키: DLC 7개 진화 · 컬렉션 · 캐릭터 · 비밀 데이터 → data/vs/dlc/pages.json (python3 -I)
# 입력: PC yuhwa\vs_cards.zip → /tmp/cards/cards/<폴더>/{weapon,item,character,secret}.json · 이름·아이콘 = data/vs/items.json (DW_ 스킬 · DC_ 캐릭터)
import json
from pathlib import Path
R=Path(__file__).resolve().parents[2];C=Path('/tmp/cards/cards')
I=json.loads((R/'data/vs/items.json').read_text(encoding='utf-8'))
U=json.loads((R/'data/vs/dlc/unlocks.json').read_text(encoding='utf-8'))
DL={'ms':'moonspell','fs':'foscari','em':'chalcedony','og':'firstblood','cv':'thosepeople','ac':'lemon','bm':'bloodmoon'}
def raw(v):r=v.get('raw');return r[0] if isinstance(r,list) else (r or {})
def ik(k,pre='DW_'):return pre+k if pre+k in I else (k if k in I else None)
out={}
BN={}
for f in ('weapon','item','character'):
    for k,v in json.loads((C/'base'/f'{f}.json').read_text(encoding='utf-8')).items():BN[k]=(v.get('ko') or {}).get('name') or ' '.join(x for x in ((v.get('ko') or {}).get('charName'),(v.get('ko') or {}).get('surname')) if x) or k
for g,fd in DL.items():
    W=json.loads((C/fd/'weapon.json').read_text(encoding='utf-8'));IT=json.loads((C/fd/'item.json').read_text(encoding='utf-8')) if (C/fd/'item.json').exists() else {}
    CH=json.loads((C/fd/'character.json').read_text(encoding='utf-8'));SE=json.loads((C/fd/'secret.json').read_text(encoding='utf-8')) if (C/fd/'secret.json').exists() else {}
    nm={}
    for k,v in list(W.items())+list(IT.items()):nm[k]=(v.get('ko') or {}).get('name') or BN.get(k) or k
    for k,v in CH.items():nm[k]=' '.join(x for x in ((v.get('ko') or {}).get('charName'),(v.get('ko') or {}).get('surname')) if x) or k
    # 해금 보상 → 해금 줄
    rows=U[g]['rows'];byrw={}
    for u in rows:
        for x in u['rw']:byrw.setdefault(x.split(' ',1)[-1],[]).append(u['k'])
    # ✨ 진화
    evo=[]
    for k,v in W.items():
        r=raw(v);to=r.get('evoInto')
        if not to or to not in W:continue
        parts=[k]+[s for s in (r.get('evoSynergy') or [])]
        ks=[ik(x) or ik(x,'') for x in parts];tk=ik(to)
        if tk and all(ks):evo.append({'parts':ks,'to':tk})
    # 📦 컬렉션 (그 DLC 스킬·패시브·유물 = items.json DW_ 중 그 DLC)
    col=[];seen=set()   # 12/8 순서 = 게임 데이터(카드 weapon → item) 순서 그대로
    for k in list(W)+list(IT)+[k for k,v in I.items() if k.startswith('DW_') and v.get('g')==g]:
        kk=k if k.startswith('DW_') else 'DW_'+k
        v=I.get(kk)
        if not v or v.get('g')!=g or kk in seen:continue
        _src=IT.get(k[3:] if k.startswith('DW_') else k)
        if _src and raw(_src).get('hidden'):continue   # 12/13 제이: 게임 내부용(hidden) 아이템은 컬렉션에서 뺌 (TP_ENEMYSOUL 등)
        seen.add(kk);col.append({'k':kk,'t':v['t'].split(' · ')[0],'ul':byrw.get(v['n'],[])})
    # 🧛 캐릭터
    chs=[]
    for k,v in I.items():
        if not k.startswith('DC_') or v.get('g')!=g:continue
        chs.append({'k':k,'ul':byrw.get(v['n'],[])})
    # 🤫 비밀
    sec=[]
    for k,v in SE.items():
        r=raw(v);d=((v.get('ko') or {}).get('description') or '').replace('\\n',' ').strip()
        rw=[]
        if r.get('characterToUnlock'):rw.append('캐릭터 '+nm.get(r['characterToUnlock'],r['characterToUnlock']))
        for f in ('relicToUnlock','weaponToUnlock'):
            if r.get(f):rw.append(('유물 ' if f[0]=='r' else '스킬 ')+nm.get(r[f],r[f]))
        for w in r.get('weaponListToUnlock') or []:rw.append('스킬 '+nm.get(w,w))
        if r.get('stageToUnlock'):rw.append('스테이지 '+r['stageToUnlock'])
        if r.get('isModifier'):rw.append('게임 효과(모드)')
        kind='riddle' if not r.get('isSpell') else ('mod' if r.get('isModifier') else 'spell')
        if kind=='riddle' and not d:continue
        sec.append({'id':k,'kind':kind,'d':d,'rw':rw,'spell':r.get('spell') or '','pile':r.get('requiresRelic')=='TP_RELIC_PILEOFSECRETS'})
    out[g]={'evo':evo,'col':col,'chars':chs,'sec':sec}
    import collections
    print(g,'evo',len(evo),'col',len(col),collections.Counter(c['t'] for c in col),'chars',len(chs),'sec',collections.Counter(s['kind'] for s in sec))
(R/'data/vs/dlc/pages.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf-8')
