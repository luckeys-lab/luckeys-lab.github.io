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
IC='/home/claude/dlcicons/'   # resources.assets(무기 아이콘) · DLC 번들 아틀라스(캐릭터) · 12/6
def ico(t,cd,kind,k):
    if t=='cv' and kind=='c':return otc('c',k.lower()+'.png')
    src=IC+cd+'/'+kind+'_'+k.lower()+'.png'
    if not os.path.exists(src):return None
    os.makedirs(R+'assets/vs/dlc/'+t,exist_ok=True);dst=R+'assets/vs/dlc/'+t+'/'+kind+'_'+k.lower()+'.png';shutil.copy(src,dst);return '/assets/vs/dlc/'+t+'/'+kind+'_'+k.lower()+'.png'
for t,cd in TAB:
    J=lambda f:json.load(open(C+cd+'/'+f)) if os.path.exists(C+cd+'/'+f) else {}
    CH=J('character.json');W=J('weapon.json')
    wn=lambda w:(W.get(w,{}).get('ko') or {}).get('name') or (I.get(w) or {}).get('n') or w
    up={v['raw']['evoInto']:k for k,v in W.items() if v['raw'].get('evoInto')}
    for c,v in CH.items():
        ko=v.get('ko') or {};nm=' '.join(x for x in (ko.get('charName'),ko.get('surname')) if x) or c
        if nm==c:continue
        sw=(v.get('raw') or {}).get('startingWeapon')
        I['DC_'+c]={'n':nm,'t':'캐릭터 · '+DU[t]['name'],'d':ko.get('description') or '','s':wn(sw) if sw else '','si':((I.get('DW_'+sw) or {}).get('i') or ico(t,cd,'w',sw) or (I.get(sw) or {}).get('i')) if sw else None,
                    'i':ico(t,cd,'c',c),'g':t,'nl':1};n+=1
        _sk=[];_seen={sw}   # 12/7 럭키: 스킨마다 시작 스킬 다름 (OTC) → 팝업 카드에 [스킬 이름, 아이콘]
        for _s in (v.get('raw') or {}).get('skins') or []:
            _w=_s.get('startingWeapon')
            if _w and _w not in _seen:_seen.add(_w);_sk.append([wn(_w),ico(t,cd,'w',_w) or (I.get(_w) or {}).get('i')])
        if _sk:I['DC_'+c]['skw']=_sk
    for w,v in W.items():
        ko=v.get('ko') or {};r=v['raw']
        it={'n':ko.get('name') or w,'t':'스킬 · '+DU[t]['name'],'d':ko.get('description') or '','i':ico(t,cd,'w',w),'g':t,'nl':1}
        if r.get('evoInto'):it['e']=wn(r['evoInto'])+' ('+' + '.join(wn(x) for x in r.get('evoSynergy') or [])+')' if r.get('evoSynergy') else wn(r['evoInto'])
        if w in up:it['f']=[wn(up[w])+''.join(' + '+wn(x) for x in W[up[w]]['raw'].get('evoSynergy') or [])]
        I['DW_'+w]=it;n+=1
    for w,v in J('item.json').items():   # 유물 · 줍는 것 (하트 리프레시 등)
        if 'DW_'+w in I:continue
        ko=v.get('ko') or {};I['DW_'+w]={'n':ko.get('name') or w,'t':'아이템 · '+DU[t]['name'],'d':ko.get('description') or '','i':ico(t,cd,'w',w),'g':t,'nl':1};n+=1
json.dump(I,open(R+'data/vs/items.json','w'),ensure_ascii=False,separators=(',',':'))
print('added',n)
