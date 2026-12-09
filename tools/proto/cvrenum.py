# 🦇 12/10 제이: 캐슬 보스 번호 = 우리 추천 라운드에서 처음 잡는 순서 (위키 번호 버림) · 한 번만 돌리는 이사 스크립트
#  data/vs/cv/bossno.json {옛:새} 기록 · map/zones/zones7/zmap/ref json · proto 상수 · gen.py 상수 고침
import json,re
from pathlib import Path
R=Path(__file__).resolve().parents[2];D=R/'data/vs/cv'
NEW=['STONEROSE','BEHEMOTH','GIANTBAT','GIANTMEDUSAHEAD','SLOGRA','DOPPLEGANGER','PUPPETMASTER','GERGOTH','PARANOIA','BLACKMORE','ZEPHYR','ABBADON','BRACHYURA','DEATH',
     'JIANGSHI','ELIGOR','KEREMET','BEELZEBUB','CREATURE','MENACE','STELLA','CARMILLA','MUMMY','GALAMOTH','LEGION','SUCCUBUS','OLROX','WALTER','JOACHIM','TREANT','SOLEIL']
M=json.loads((D/'map.json').read_text(encoding='utf-8'))
MP={b['no']:NEW.index(b['t'][4:])+1 for b in M['bosses']}
assert sorted(MP.values())==list(range(1,32))
if (D/'bossno.json').exists():raise SystemExit('이미 바꿈')
(D/'bossno.json').write_text(json.dumps({'_doc':'12/10 제이: 옛 위키 번호 → 새 번호 (추천 라운드 순)','map':{str(k):v for k,v in MP.items()}},ensure_ascii=False,indent=0),encoding='utf-8')
m=lambda n:MP[n]
def save(f,d):(D/f).write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
for b in M['bosses']:b['no']=m(b['no'])
M['bosses'].sort(key=lambda b:b['no'])
for r in M.get('routes',[]):r['to']=m(r['to'])
save('map.json',M)
Z=json.loads((D/'zones.json').read_text(encoding='utf-8'))
for z in Z['zones']:z['bosses']=sorted(m(n) for n in z['bosses'])
Z['bcls']={str(m(int(k))):v for k,v in Z['bcls'].items()}
save('zones.json',Z)
Z7=json.loads((D/'zones7.json').read_text(encoding='utf-8'))
for z in Z7['zones']:z['bosses']=sorted(m(n) for n in z['bosses'])
save('zones7.json',Z7)
ZM=json.loads((D/'zmap.json').read_text(encoding='utf-8'))
for z in ZM['zones']:
    for b in z['bosses']:b['no']=m(b['no'])
    z['bosses'].sort(key=lambda b:b['no'])
    z['order']=[[k,m(v) if k=='b' else v] for k,v in z.get('order',[])]
save('zmap.json',ZM)
RF=json.loads((D/'ref.json').read_text(encoding='utf-8'))
for b in RF['boss']:b['no']=m(b['no'])
RF['boss'].sort(key=lambda b:b['no'])
save('ref.json',RF)
# 코드 상수
def sub_dict(src,name):
    def f(mo):
        body=re.sub(r'(\d+)\s*:\s*(\(|\[)',lambda x:f'{m(int(x.group(1)))}:{x.group(2)}',mo.group(2))
        return mo.group(1)+body+mo.group(3)
    return re.sub(r'(^'+name+r'=\{)(.*?)(\})',f,src,count=1,flags=re.M|re.S)
p=R/'tools/proto/cvzones7.py';s=p.read_text(encoding='utf-8')
s=sub_dict(s,'WK');s=re.sub(r'^(ZB=)(\{.*?\})$',lambda mo:mo.group(1)+repr({k:sorted(m(n) for n in v) for k,v in eval(mo.group(2)).items()}).replace(' ',''),s,count=1,flags=re.M)
p.write_text(s,encoding='utf-8')
p=R/'tools/proto/cvzonemap.py';s=p.read_text(encoding='utf-8')
s=re.sub(r'^UB=\{([\d,]+)\}',lambda mo:'UB={'+','.join(str(x) for x in sorted(m(int(n)) for n in mo.group(1).split(',')))+'}',s,count=1,flags=re.M)
p.write_text(s,encoding='utf-8')
p=R/'tools/gen.py';s=p.read_text(encoding='utf-8')
s=re.sub(r'^_BUL=\{([^}]*)\}',lambda mo:'_BUL={'+','.join(f'{a}:{m(int(b))}' for a,b in re.findall(r'(\d+):(\d+)',mo.group(1)))+'}',s,count=1,flags=re.M)
s=re.sub(r"^(CVBDROP=\{)([^}]*)(\})",lambda mo:mo.group(1)+re.sub(r"(':)(\d+)",lambda x:x.group(1)+str(m(int(x.group(2)))),mo.group(2))+mo.group(3),s,count=1,flags=re.M)
p.write_text(s,encoding='utf-8')
print(MP)
