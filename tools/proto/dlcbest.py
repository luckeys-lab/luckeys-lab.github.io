# 12/8 럭키: DLC 우화집 → data/vs/dlc/bestiary.json (python3 -I)
# 입력: 새 추출본 BundledAssets/dlc/<폴더>/persistent/data/json/enemyData_*.json · Resources/I2Languages.asset (한글 = 11번째)
# 그림: 캐슬바니아 = otc_out.zip e/*.png · 나머지 = yuhwa\vs_unit\Assets\dlc\<폴더>.zip 스프라이트 잘라냄 (/home/claude/tools2/dsprite.py 방식 · assets/vs/<g>/e)
import json,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[2]
X=Path('/mnt/user-data/uploads/vs_rip/AssetRipper_export_20261127_110646/ExportedProject/Assets')
I2={};cur=None;inl=False
for line in open(X/'Resources/I2Languages.asset',encoding='utf-8'):
    if line.startswith('    - Term: '):cur=line[12:].strip();I2[cur]=[];inl=False;continue
    if cur is None:continue
    if line.startswith('      Languages:'):inl=True;continue
    if inl:
        if line.startswith('      - '):
            v=line[8:].rstrip('\n')
            if len(v)>1 and v[0]==v[-1] and v[0] in "'\"":v=v[1:-1].replace("''","'")
            I2[cur].append(v)
        else:inl=False
I2L={k.lower():v for k,v in I2.items()}
def ko(t,l=11):v=I2.get(t) or I2L.get(t.lower());return v[l] if v and len(v)>l and v[l] else ''
DL={'ms':('moonspell','Moonspell'),'fs':('foscari','Foscari'),'em':('chalcedony','Chalcedony'),'og':('firstblood','FirstBlood'),'cv':('thosepeople','ThosePeople'),'ac':('lemon','Lemon'),'bm':('bloodmoon','Bloodmoon')}
OTC=Path('/tmp/otcout/e');(R/'assets/vs/cv/e').mkdir(parents=True,exist_ok=True)
out={}
for g,(fd,nm) in DL.items():
    p=X/f'BundledAssets/dlc/{fd}/persistent/data/json/enemyData_{nm}.json'
    if not p.exists():p=Path(f'/mnt/user-data/uploads/vs_rip/AssetRipper_export_20261127_110646/ExportedProject/Assets/BundledAssets/dlc/{fd}/persistent/data/json/enemyData_{nm}.json')
    E=json.loads(p.read_text(encoding='utf-8-sig'));rows=[]
    for k,v in E.items():
        v=v[0] if isinstance(v,list) else v
        if not v.get('bInclude'):continue
        im=None
        f2=R/f'assets/vs/{g}/e/{k.lower()}.png'
        if g!='cv' and f2.exists():im=f'/assets/vs/{g}/e/{k.lower()}.png'
        if g=='cv':
            f=OTC/f'{k.lower()}.png'
            if f.exists():
                dst=R/f'assets/vs/cv/e/{k.lower()}.png'
                if not dst.exists():shutil.copy(f,dst)
                im=f'/assets/vs/cv/e/{k.lower()}.png'
        en=v.get('bName') or k
        rows.append({'id':k,'i':im,'n':ko(f'enemiesLang/{{{k}}}bName') or en,'en':ko(f'enemiesLang/{{{k}}}bName',0) or en,
          'd':ko(f'enemiesLang/{{{k}}}bDesc').replace('\\n',' ').strip(),'hp':v.get('maxHp'),'pw':v.get('power'),'sp':v.get('speed'),'xp':v.get('xp'),
          'boss':'BOSS' in k,'hpxlv':'HP_x_Level' in (v.get('skills') or []),'idx':v.get('bIndex',999) if isinstance(v.get('bIndex'),(int,float)) else 999,
          'res':{x[4:]:v[x] for x in ('res_Freeze','res_Rosary','res_Debuffs','res_Defang') if v.get(x)},'where':v.get('bPlaces') or []})
    rows.sort(key=lambda x:x['idx']);out[g]=rows
    print(g,len(rows),'ko',sum(1 for r in rows if r['n']!=r['en']),'img',sum(1 for r in rows if r['i']),'desc',sum(1 for r in rows if r['d']))
(R/'data/vs/dlc/bestiary.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf-8')
