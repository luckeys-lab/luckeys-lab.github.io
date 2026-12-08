# 12/8 럭키: 진화 조합 → data/vs/evo_recipes.json [[재료 키...], 결과 키] (python3 -I · /tmp/cards = PC yuhwa\vs_cards.zip)
import json
from pathlib import Path
R=Path(__file__).resolve().parents[2];C=Path('/tmp/cards/cards')
I=json.loads((R/'data/vs/items.json').read_text(encoding='utf-8'))
raw=lambda v:(v.get('raw')[0] if isinstance(v.get('raw'),list) else v.get('raw')) or {}
out={};PAR={}
for d in sorted(C.iterdir()):
    f=d/'weapon.json'
    if not f.exists():continue
    W=json.loads(f.read_text(encoding='utf-8'))
    def K(k):
        for c in (k,'DW_'+k) if d.name=='base' else ('DW_'+k,k):
            if c in I:return c
    for k,v in W.items():
        x=raw(v);kk=K(k)
        if not kk:continue
        fr=[K(p) for p in x.get('evolvesFrom') or []]
        if fr and all(fr):
            ps=fr+[K(p) for p in x.get('requires') or [] if K(p) and K(p) not in fr]
            out[(kk,tuple(sorted(ps)))]=ps
        if x.get('isEvolution') and not fr and x.get('requires'):   # 12/8 합체 (대학 = 볼 루미나시오 + 볼 움브라 들고 레벨 업)
            ps=[K(p) for p in x['requires'] if K(p)]
            if ps:out[(kk,tuple(sorted(ps)))]=ps;PAR.setdefault(kk,set()).update(ps)
        for a,b in zip(x.get('evolutionLine') or [],(x.get('evolutionLine') or [])[1:]):   # 12/8 3단 (알루카드 검 → 쉴드)
            if K(a) and K(b):out.setdefault((K(b),(K(a),)),[K(a)]);PAR.setdefault(K(b),set()).add(K(a))
        t=x.get('evoInto')
        if t and K(t):
            ps=[kk]+[K(p) for p in x.get('evoSynergy') or [] if K(p)]
            key=(K(t),tuple(sorted(ps)))
            if not any(r==K(t) and set(p)<=set(ps) or r==K(t) and set(ps)<=set(p) for (r,p) in out):out[key]=ps
rec=[[ps,r] for (r,_),ps in out.items()]
rec=[x for x in rec if not any(y[1]==x[1] and set(x[0])<set(y[0]) for y in rec)]
EP=json.loads((R/'data/vs/evo_parent.json').read_text(encoding='utf-8'))
for k,v in PAR.items():EP[k]=sorted(set(EP.get(k,[]))|v)
(R/'data/vs/evo_parent.json').write_text(json.dumps(EP,ensure_ascii=False),encoding='utf-8')
(R/'data/vs/evo_recipes.json').write_text(json.dumps(rec,ensure_ascii=False),encoding='utf-8')
print(len(rec),[ [[I[p]['n'] for p in a],I[b]['n']] for a,b in rec if b in('VAMPIRICA','ROSARY_VINE','SOLES') or 'WHIP' in b][:8])
