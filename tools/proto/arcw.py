# 12/18 제이: 컬렉션 아르카나에 "적용 스킬" 아이콘 줄 (게임 ARCANA_DATA weapons + items)
# 다시 돌리기: python3 -I tools/proto/arcw.py  → data/vs/arcana_w.json · 새 다크아나 그림 i 채우기
import json,json5,pathlib
R=pathlib.Path(__file__).resolve().parents[2];D=R/'data/vs'
T='/mnt/user-data/uploads/F:--yuhwa/rip/rip_Unity/AssetRipper_export_20261217_105308/ExportedProject/Assets/TextAsset/'
A=json5.loads(open(T+'ARCANA_DATA.txt',encoding='utf-8').read())
out={'ARCANA_'+k:{'w':v.get('weapons',[]),'it':v.get('items',[])} for k,v in A.items()}
(D/'arcana_w.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
items=json.loads((D/'items.json').read_text(encoding='utf-8'));n=0
for k,v in items.items():
    if k.startswith('ARCANA_') and not v.get('i'):
        p=f'/assets/vs/i/arc_{int(k[7:]):02d}.png'
        if (R/p.lstrip('/')).exists():v['i']=p;n+=1
(D/'items.json').write_text(json.dumps(items,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('arcana',len(out),'icons fixed',n)
