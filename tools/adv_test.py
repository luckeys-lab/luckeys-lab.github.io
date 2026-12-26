#!/usr/bin/env python3
"""12/26 제이: ADV 테스트 페이지 (숨은 페이지 · 메뉴 X) · 한 권의 책처럼 · 첫 시험 = 빙하기의 종말
데이터 = 게임 resources.assets (AdventureData · AdventureStages · I2Languages 한글)"""
import json,html,pathlib
R=pathlib.Path(__file__).resolve().parent.parent;D=R/'data/vs'
A=json.load(open(D/'adv/AdventureData.json',encoding='utf-8-sig'));S=json.load(open(D/'adv/AdventureStages.json',encoding='utf-8-sig'))
KO=json.load(open(D/'adv/ko.json',encoding='utf-8'));IT=json.load(open(D/'items.json',encoding='utf-8'))
esc=lambda s:html.escape(str(s or ''))
def ko(k,d=''):return KO.get(k) or d
def cname(c):
    p,n,s=ko(f'characterLang/{{{c}}}prefix'),ko(f'characterLang/{{{c}}}charName',c),ko(f'characterLang/{{{c}}}surname')
    return ' '.join(x for x in (p,n,s) if x)
def cimg(c):
    it=IT.get('CH_'+c) or {};return it.get('i') or f'/assets/vs/c/{c.lower()}.png'
def wico(w):
    it=IT.get(w) or IT.get('DW_'+w) or {};return it.get('i'),it.get('n',w),('DW_'+w if 'DW_'+w in IT else w)
MAPS={'WHITEOUT':'whiteout','CHAPEL':'chapel','COOP':'coop'}
def page(key,slug,color):
    a=A[key];c=a['coreAdventureData'];P=a['PROGRESS_DATA']
    stages=[k for k in S if S[k][0].get('stageNumber','').startswith('Chapter') and any(p.get('stageToUnlock')==k for p in P) or k==c['startingStage']]
    stages=sorted(set(stages),key=lambda k:S[k][0].get('order',99))
    title=ko(f'adventureLang/{{{key}}}header',c['name'])
    def row(p,i):
        t=p['adventureUnlockData']['Type'];txt=ko(f'progressLang/{{{t}}}description',p['description'])
        rw=[]
        if p.get('characterToUnlock'):ch=p['characterToUnlock'];rw.append(f'<span class="pop" data-pop="CH_{ch}"><img class="ic" src="{cimg(ch)}" alt="">{esc(cname(ch))}</span>')
        if p.get('stageToUnlock'):
            sk=p['stageToUnlock'];rw.append('📜 '+esc(ko(f'stageLang/{{{sk}}}stageName','평면 바자회' if 'BAZAAR' in sk else sk)))
        if p.get('weaponToUnlock'):
            ic,n,pk=wico(p['weaponToUnlock']);rw.append(f'<span class="pop" data-pop="{pk}">'+(f'<img class="ic" src="{ic}" alt="">' if ic else '')+esc(n)+'</span>')
        if p.get('goldPrize'):rw.append(f'💰 {p["goldPrize"]:,}')
        u=p['adventureUnlockData']
        return f'<li data-n="{i}" data-st="{u.get("requiredStage","")}" data-ch="{u.get("requiredCharacter","")}" data-min="{u.get("requiredMinute","")}" data-us="{p.get("stageToUnlock","")}" data-uc="{p.get("characterToUnlock","")}"><label><input type="checkbox" data-k="{key}:{t}"> <b>#{i}</b> {esc(txt)}</label><span class="arw">🎁 {" · ".join(rw)}</span></li>'
    used=set();ch_html=[]
    for n,sk in enumerate(stages,1):
        st=S[sk][0];nm=ko(f'stageLang/{{{sk}}}stageName',st.get('stageName'));ds=ko(f'stageLang/{{{sk}}}description',st.get('description'))
        tip=ko(f'stageLang/{{{sk}}}tips');tl=st.get('tilesetStageType','');mp=MAPS.get(tl)
        mph=f'<img class="advmap" src="/assets/vs/map/b/{mp}.png" alt="{esc(nm)} 지도" loading="lazy">' if mp else '<div class="advmap ph">🗺️ 어드벤처 전용 맵 · 그리는 중</div>'
        todo=[(i,p) for i,p in enumerate(P,1) if p['adventureUnlockData'].get('requiredStage')==sk]
        used|={i for i,_ in todo}
        join=[p['characterToUnlock'] for _,p in todo if p.get('characterToUnlock')]
        jh=''.join(f'<div class="advjoin"><img src="{cimg(j)}" alt=""><div><small>합류</small><b>{esc(cname(j))}</b><span>{esc(ko(f"characterLang/{{{j}}}description"))}</span></div></div>' for j in join)
        ch_html.append(f'''<section class="advch" id="ch{n}">
<div class="advno">{esc(st.get("stageNumber","").replace("Chapter","제"))}장</div><h2>{esc(nm)}</h2>
<p class="advstory">{esc(ds)}</p>
<details class="advmapw"><summary>🗺️ 지도</summary>{mph}</details>
<div class="advtodo"><b>🎯 이 장에서{(" · "+esc(tip)) if tip else ""}</b><ul>{"".join(row(p,i) for i,p in todo)}</ul></div>{jh}</section>''')
    rest=[(i,p) for i,p in enumerate(P,1) if i not in used]
    sc=c.get('startingCharacter');sk0=(c.get('completionSkinsReward') or [{}])[0].get('skin','')
    skin=' '.join(x for x in (ko(f'skinLang/{{{sk0}}}prefix'),cname(sc)) if x)
    chars=''.join(f'<span class="pop advc" data-pop="CH_{x}"><img src="{cimg(x)}" alt=""><b>{esc(cname(x))}</b></span>' for x in a['CHARACTER_DATA'])
    body=f'''title: 🧪 테스트 · {title} · 어드벤처
desc: 테스트 페이지 · 뱀파이어 서바이벌 어드벤처 {title}.
<div class="crumb"><a href="/">홈</a> › <a href="/vs/">뱀파이어 서바이벌</a> › 어드벤처 (테스트)</div>
<div class="advbook" style="--adv:{color}">
<header class="advcover"><small>뱀파이어 서바이벌 · 어드벤처</small><h1>{esc(title)}</h1>
<div class="advhero"><img src="{cimg(sc)}" alt=""><span>주인공 · <b>{esc(cname(sc))}</b></span></div>
<p class="advmeta">📜 {len(stages)}장 · 🔓 해금 {len(P)}개 · 🧛 캐릭터 {len(a["CHARACTER_DATA"])}명 · 💰 시작 {c["startingCoins"]:,}</p>
<button type="button" class="advmode">📋 공략만 보기</button></header>
<section class="advreco" data-s0="{c['startingStage']}" data-c0="{sc}"><h2>🧭 지금 할 수 있는 해금</h2><div class="advrl"></div></section>
<details class="advcast"><summary>🧛 등장인물 {len(a["CHARACTER_DATA"])}명</summary><div class="advcl">{chars}</div></details>
{"".join(ch_html)}
<section class="advch advany" id="any"><h2>🎯 언제든 할 수 있는 해금</h2><div class="advtodo"><ul>{"".join(row(p,i) for i,p in rest)}</ul></div></section>
<section class="advch advend"><div class="advno">에필로그</div><h2>🏆 어드벤처 완료</h2>
<p class="advstory">모든 해금을 마치면 이야기가 끝납니다.</p>
<p>🎁 기본 게임 금화 <b>{c["completionCoinReward"]:,}</b>{(" · 스킨 <b>"+esc(skin)+"</b> ("+esc(ko(f"skinLang/{{{sk0}}}description"))+")") if sk0 else ""}</p></section>
</div>
<script>(function(){{var K='ll_adv_chk',S={{}};try{{S=JSON.parse(localStorage.getItem(K)||'{{}}')}}catch(e){{}}
document.querySelectorAll('.advbook input[data-k]').forEach(function(i){{i.checked=!!S[i.dataset.k];i.closest('li').classList.toggle('done',i.checked);i.addEventListener('change',function(){{if(i.checked)S[i.dataset.k]=1;else delete S[i.dataset.k];i.closest('li').classList.toggle('done',i.checked);try{{localStorage.setItem(K,JSON.stringify(S))}}catch(e){{}}}})}});
function reco(){{var bx=document.querySelector('.advreco');if(!bx)return;var st={{}},ch={{}};st[bx.dataset.s0]=1;ch[bx.dataset.c0]=1;
var L=[].slice.call(document.querySelectorAll('.advch li[data-n]'));
L.forEach(function(li){{if(li.querySelector('input').checked){{if(li.dataset.us)st[li.dataset.us]=1;if(li.dataset.uc)ch[li.dataset.uc]=1}}}});
var ok=[];L.forEach(function(li){{var done=li.querySelector('input').checked,can=(!li.dataset.st||st[li.dataset.st])&&(!li.dataset.ch||ch[li.dataset.ch]);li.classList.toggle('lock',!done&&!can);li.classList.toggle('now',!done&&can);if(!done&&can)ok.push(li)}});
var grp={{}};ok.forEach(function(li){{if(li.dataset.ch&&li.dataset.min){{(grp[li.dataset.ch]=grp[li.dataset.ch]||[]).push(li)}}}});
var h=ok.length?'':'<p>🏆 다 끝났습니다!</p>';
Object.keys(grp).forEach(function(c){{var g=grp[c];if(g.length>1){{var mx=Math.max.apply(null,g.map(function(x){{return +x.dataset.min}}));var nm=g[0].querySelector('label').textContent.replace(/^\s*#\d+\s*/,'').replace(/\d+분.*$/,'');h+='<p class="advtip">⚡ '+nm+mx+'분 생존하면 '+g.map(function(x){{return '#'+x.dataset.n}}).join(' · ')+' 한 판에 끝</p>'}}}});
h+='<ul>'+ok.map(function(li){{return '<li><a href="#'+(li.closest('.advch').id||'')+'">'+li.querySelector('label').innerHTML.replace(/<input[^>]*>/,'')+'</a></li>'}}).join('')+'</ul>';
bx.querySelector('.advrl').innerHTML=h}}
reco();document.querySelectorAll('.advbook input[data-k]').forEach(function(i){{i.addEventListener('change',reco)}});
var b=document.querySelector('.advmode'),bk=document.querySelector('.advbook');b.addEventListener('click',function(){{var on=bk.classList.toggle('guide');b.textContent=on?'📖 이야기로 보기':'📋 공략만 보기'}})}})()</script>
'''
    (R/'_src/vs/test').mkdir(parents=True,exist_ok=True);(R/f'_src/vs/test/{slug}.html').write_text(body,encoding='utf-8')
page('ADV_SHEMOON_001','adv-iceage','#7fd8d0')
