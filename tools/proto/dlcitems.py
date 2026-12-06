# 12/6 럭키: 해금 줄 아이콘 팝업 카드용 · DLC 캐릭터(DC_) · 스킬(DW_) → data/vs/items.json (python3 -I)
# nl=1 = 다른 글의 이름 자동 링크에서 빼기 (본편 이름과 겹치지 않게) · g = DLC 칸 키
import json,os,shutil
R='/home/claude/luckeys-lab.github.io/';C='/tmp/cards/cards/'
I=json.load(open(R+'data/vs/items.json'))
for k in [k for k in I if k.startswith(('DC_','DW_'))]:del I[k]
TAB=[('ms','moonspell'),('fs','foscari'),('em','chalcedony'),('og','firstblood'),('cv','thosepeople'),('ac','lemon'),('bm','bloodmoon')]
DU=json.load(open(R+'data/vs/dlc/unlocks.json'))
def otc(sub,fn):
    s='/tmp/otc/out/'+sub+'/'+fn
    if not os.path.exists(s):return None
    os.makedirs(R+'assets/vs/cv/'+sub,exist_ok=True);shutil.copy(s,R+'assets/vs/cv/'+sub+'/'+fn);return '/assets/vs/cv/'+sub+'/'+fn
n=0
for t,cd in TAB:
    J=lambda f:json.load(open(C+cd+'/'+f)) if os.path.exists(C+cd+'/'+f) else {}
    CH=J('character.json');W=J('weapon.json');A=J('achievement.json')
    wn=lambda w:(W.get(w,{}).get('ko') or {}).get('name') or (I.get(w) or {}).get('n') or w
    use_c=set();use_w=set()
    for u in DU[t]['rows']:
        r=A[u['id']]['raw']
        for c in r.get('UnlockConditions') or []:
            x=c.get('RequiredCharacterType');use_c|=set([x] if isinstance(x,str) else x or [])
        if r.get('weaponToUnlock'):use_w.add(r['weaponToUnlock'])
        use_w|=set(r.get('weaponListToUnlock') or [])
    for c in sorted(use_c):
        if c not in CH:continue
        ko=CH[c].get('ko') or {};nm=' '.join(x for x in (ko.get('charName'),ko.get('surname')) if x) or c
        sw=(CH[c].get('raw') or {}).get('startingWeapon')
        I['DC_'+c]={'n':nm,'t':'캐릭터 · '+DU[t]['name'],'d':ko.get('description') or '','s':wn(sw) if sw else '','si':(otc('i',sw.lower()+'.png') if t=='cv' else (I.get(sw) or {}).get('i')) if sw else None,
                    'i':otc('c',c.lower()+'.png') if t=='cv' else None,'g':t,'nl':1};n+=1
    for w in sorted(use_w):
        if w not in W:continue
        ko=W[w].get('ko') or {}
        I['DW_'+w]={'n':ko.get('name') or w,'t':'스킬 · '+DU[t]['name'],'d':ko.get('description') or '','i':otc('i',w.lower()+'.png') if t=='cv' else None,'g':t,'nl':1};n+=1
json.dump(I,open(R+'data/vs/items.json','w'),ensure_ascii=False,separators=(',',':'))
print('added',n)
