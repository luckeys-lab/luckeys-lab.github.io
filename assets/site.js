/* LucKey's Lab · 공통 기능 (메뉴 레이어 · 위로 가기 · 광고 설정) */
(function(){
  var root=document.documentElement;
  // ☰ 메뉴
  var mb=document.getElementById('menuBtn');
  function close(){root.classList.remove('menu-open');if(mb)mb.setAttribute('aria-expanded','false')}
  if(mb){
    mb.addEventListener('click',function(){
      var o=root.classList.toggle('menu-open');mb.setAttribute('aria-expanded',o?'true':'false');
    });
  }
  var dim=document.querySelector('.dim');if(dim)dim.addEventListener('click',close);
  var lx=document.querySelector('.layer .lx');if(lx)lx.addEventListener('click',close);
  document.addEventListener('keydown',function(e){if(e.key==='Escape')close()});
  // 메뉴 묶음 펼치기
  document.querySelectorAll('.grp>button').forEach(function(b){
    b.addEventListener('click',function(){b.parentNode.classList.toggle('open')});
  });
  // 🔍 (2차에서 검색 붙임)
  var sb=document.getElementById('searchBtn');
  if(sb)sb.addEventListener('click',function(){root.classList.add('menu-open');});
  // 위로 가기
  var t=document.createElement('button');t.className='totop';t.type='button';t.setAttribute('aria-label','맨 위로');t.textContent='▲';
  var dk=document.getElementById('dock');(dk||document.body).appendChild(t);   // 오른쪽 아래 한 곳: ☰ → 🧭 → (빈 칸) → ▲
  t.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})});
  addEventListener('scroll',function(){t.classList.toggle('show',scrollY>500)},{passive:true});
  // 광고 설정 표 (data/ads.json) · 꺼져 있으면 아무것도 안 함
  fetch('/data/ads.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).then(function(c){
    if(!c||!c.enabled)return;
    document.querySelectorAll('.ad[data-slot]').forEach(function(el){
      var code=c.slots&&c.slots[el.dataset.slot];
      if(code){el.innerHTML=code;el.classList.add('on')}
    });
  }).catch(function(){});
})();

/* ---- 2차: 미리보기 · 해금 체크 · 거르기 · 검색 ---- */
(function(){
  var ITEMS=null,loading=null;
  var VER=(function(){var c=document.querySelector('script[src*="site.js?v="]');return c?c.src.split('v=')[1]:''})();
  function load(){if(ITEMS)return Promise.resolve(ITEMS);if(!loading)loading=fetch('/data/vs/items.json?v='+VER).then(function(r){return r.json()}).then(function(j){ITEMS=j;mkrx(j);return j});return loading}
  function esc(s){return String(s||'').replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  // 미리보기
  var box=document.createElement('div');box.id='popbox';document.body.appendChild(box);var cur=null;
  // 카드 안 이름 자동 링크 (3글자 이상 · 자기 자신 제외)
  var NRX=null,NMAP={};
  function mkrx(I){Object.keys(I).forEach(function(k){var n=I[k].n;if(!n||n.length<3||NMAP[n]||n.charAt(0)==='⚰'||I[k].nl)return;NMAP[n]=k});
    var a=Object.keys(NMAP).sort(function(x,y){return y.length-x.length}).map(function(n){return esc(n).replace(/[.*+?^${}()|[\]\\]/g,'\\$&')});NRX=a.length?new RegExp(a.join('|'),'g'):null}
  function lk(t,self){t=esc(t);if(!NRX)return t;return t.replace(NRX,function(w){var k=NMAP[w];return (k&&k!==self)?'<span class="pop in" data-pop="'+k+'">'+w+'</span>':w})}
  function hasG(g){try{var X=JSON.parse(localStorage.getItem('ll_extra')||'null');return !!X&&!!ITEMS&&X.cw.concat(X.uc||[]).some(function(k){var a=ITEMS['DW_'+k]||ITEMS['DC_'+k];return a&&a.g===g})}catch(e){return false}}
  function hasCV(){try{var X=JSON.parse(localStorage.getItem('ll_extra')||'null');return !!X&&(X.cw.concat(X.uc||[])).some(function(k){return /^TP_/i.test(k)})}catch(e){return false}}
  function cvFlag(){document.documentElement.classList.toggle('hascv',hasCV())}cvFlag();addEventListener('storage',cvFlag);document.addEventListener('llchk',cvFlag);
  function unl(it){var c='';if(it.u0)c='기본';else if(it.ux)c=(it.ux[1]?'<a href="'+it.ux[1]+'">':'')+esc(it.ux[0].replace(/^[^\uAC00-\uD7A3#A-Za-z0-9]+/,'').replace(/하면 해금$/,''))+(it.ux[1]?'</a>':'');
    if(it.ul&&it.ul.length)c+=(c?'<br>':'')+it.ul.map(function(u){return '<a href="'+u[1]+'">'+esc(u[0])+'</a>'}).join('<br>');return c?'<tr><th>해금 방법</th><td>'+c+'</td></tr>':''}
  // 12/12 제이: 통합 카드 = 스킬 · 시작 캐릭터 · 진화 한 장
  function chip(k){var x=ITEMS&&ITEMS[k];if(!x)return '';return '<span class="pop in" data-pop="'+k+'">'+(x.i?'<img class="ic" src="'+x.i+'" alt="">':'')+esc(x.n)+'</span>'}
  function evRows(w){var x=ITEMS&&ITEMS[w];if(!x||!x.ev)return '';var DE={ms:'🌙',fs:'🌊',em:'🚀',og:'🔫',cv:'🦇',ac:'🏛️',bm:'🌕'};return x.ev.filter(function(r){return !r[2]||hasG(r[2])}).map(function(r){return '<div class="er">'+(r[2]?DE[r[2]]+' ':'')+r[0].map(chip).join(' + ')+' = '+chip(r[1])+'</div>'}).join('')}
  function scsRow(it){return (it.scs&&it.scs.length)?'<tr><th>시작 캐릭터</th><td>'+it.scs.map(chip).join(' ')+'</td></tr>':''}
  function card(it,self){
    var h='<span class="ty">'+esc(it.t)+'</span><b>'+(it.i?'<img class="ic big" src="'+it.i+'" alt="">':'')+esc(it.n)+'</b>'+(it.fn?'<div class="fn">'+esc(it.fn)+'</div>':'')+'<div class="dsc">'+lk(it.d,self)+'</div>';
    if(it.cbx){   // 12/9 제이: 캐슬 지도 보스 = 드랍템 · 해금만
      var cb=it.cbx,t='',dl=(cb.dr||[]).filter(function(k){return ITEMS[k]});
      t+='<tr><th>드랍</th><td>'+(dl.length?dl.map(function(k){var d=ITEMS[k];return '<span class="pop in" data-pop="'+k+'">'+(d.i?'<img class="ic" src="'+d.i+'" alt="">':'')+esc(d.n)+'</span>'}).join('<br>'):'없음')+'</td></tr>';
      t+='<tr><th>해금</th><td>'+(cb.ul.length?cb.ul.map(function(u){return '<a href="'+u[1]+'">'+esc(u[0])+'</a>'}).join('<br>'):'없음')+'</td></tr>';
      return h.replace(/<div class="dsc">[\s\S]*?<\/div>/,'')+'<table class="evt">'+t+'</table>'}
    if(it.evx){h+='<table class="evt"><tr><th>진화</th><td>'+it.evx.map(function(x){return '<div class="er">'+x+'</div>'}).join('')+'</td></tr>'+scsRow(it)+unl(it)+'</table>';return h}   // 12/9 손으로 적은 진화 (알루카드 쉴드)
    if(it.hx&&!it.ev){h+='<table class="evt">'+scsRow(it)+unl(it)+'</table>';return h}
    if(it.ev){   // 12/8 럭키: 진화 템 = 설명 + 아래 표(진화 · 해금 방법)만
      var ic=function(k){var x=ITEMS&&ITEMS[k];if(!x)return esc(k);return '<span class="pop in" data-pop="'+k+'">'+(x.i?'<img class="ic" src="'+x.i+'" alt="">':'')+esc(x.n)+'</span>'};
      var DE={ms:'🌙',fs:'🌊',em:'🚀',og:'🔫',cv:'🦇',ac:'🏛️',bm:'🌕'},rows=it.ev.filter(function(r){return !r[2]||hasG(r[2])}).map(function(r){return '<div class="er">'+(r[2]?DE[r[2]]+' ':'')+r[0].map(ic).join(' + ')+' = '+ic(r[1])+'</div>'}).join('');
      
      h+='<table class="evt"><tr><th>진화</th><td>'+rows+'</td></tr>'+scsRow(it)+unl(it)+'</table>';return h}
    if(it.p)h+='<div class="tip">'+lk(it.p,self)+'</div>';
    if(it.sw&&ITEMS[it.sw]){var er=evRows(it.sw);h+='<table class="evt"><tr><th>시작 스킬</th><td>'+chip(it.sw)+'</td></tr>'+(er?'<tr><th>진화</th><td>'+er+'</td></tr>':'')+'</table>'}
    else if(it.s)h+='<div class="ev">'+(it.si?'<img class="ic" src="'+it.si+'" alt="">':'🗡️ ')+'시작 스킬: '+lk(it.s,self)+'</div>';
    if(!it.sw&&it.scs&&it.scs.length)h+='<table class="evt">'+scsRow(it)+'</table>';
    if(it.e)h+='<div class="ev">✨ 진화: '+lk(it.e,self)+'</div>';
    if(it.f)h+='<div class="ev">⬅ 재료: '+it.f.map(function(x){return lk(x,self)}).join(' / ')+'</div>';
    var uu=(it.u||[]).filter(function(x){return !(it.e&&it.e.indexOf(x)>=0)});if(uu.length)h+='<div class="ev">🔗 이걸로 진화: '+uu.map(function(x){return lk(x,self)}).join(' · ')+'</div>';
    if(it.sk&&it.sk.length)h+='<div class="ev">👕 스킨: '+it.sk.map(esc).join(' · ')+'</div>';
    if(it.skw&&it.skw.length)h+='<div class="ev">👕 스킨별 시작 스킬: '+it.skw.map(function(x){return (x[1]?'<img class="ic" src="'+x[1]+'" alt="">':'')+esc(x[0])}).join(' · ')+'</div>';
    if(it.x)it.x.forEach(function(t){h+='<div class="ev">'+esc(t)+'</div>'});
    if(it.ux)h+='<div class="uls">'+(it.ux[1]?'<a href="'+it.ux[1]+'">'+esc(it.ux[0])+'</a>':'<span>'+esc(it.ux[0])+'</span>')+'</div>';
    if(it.u0)h+='<div class="uls"><span>🔓 기본 해금</span></div>';
    if(it.ul&&it.ul.length)h+='<div class="uls">'+it.ul.map(function(u){return '<a href="'+u[1]+'">'+(u[0].charAt(0)==='#'?'🔓 ':'')+esc(u[0])+'</a>'}).join('')+'</div>';
    if(it.l)h+='<a class="go" href="'+it.l+'">자세히 →</a>';
    return h}
  // 여러 카드(가까운 핀 묶음) + 우화집 옆 카드 · PC는 나란히, 폰은 위아래(우화집 접힘)
  var hover=matchMedia('(hover:hover)').matches,tShow=null,tHide=null;
  function side(it){return it.bd?'<div class="side"><span class="ty">📖 우화집</span><b>'+esc(it.bn||it.n)+'</b>'+esc(it.bd)+'</div>':''}
  function show(el,keys){var inBox=box.contains(el),keep=inBox?{l:box.style.left,t:box.style.top}:null;load().then(function(I){var ks=keys.split(','),main='',sd='';
      ks.forEach(function(k,i){var it=I[k];if(!it)return;main+=(main?'<hr>':'')+card(it,k);sd+=side(it)});
      if(!main)return;var wide=hover&&innerWidth>=640&&sd;main='<button type="button" class="pbx" aria-label="닫기">✕</button>'+main;
      box.className=wide?'two':'';
      box.innerHTML=wide?'<div class="col">'+main+'</div><div class="col sidecol">'+sd+'</div>':main+(sd?'<details class="bdx"><summary>📖 우화집 보기</summary>'+sd+'</details>':'');
      box.style.display='flex';
      if(keep){box.style.left=keep.l;box.style.top=keep.t;cur=box;return}
      var r=el.getBoundingClientRect(),w=box.offsetWidth,h=box.offsetHeight,x,y,pin=el.classList.contains('pin');
      if(pin){x=r.right+10;if(x+w>innerWidth-8)x=r.left-w-10;if(x<8){x=Math.max(8,Math.min(r.left,innerWidth-w-8));y=r.bottom+22}else y=r.top+r.height/2-h/2}
      else{x=Math.max(8,Math.min(r.left,innerWidth-w-8));y=r.bottom+6;if(y+h>innerHeight-8)y=r.top-h-6}
      y=Math.max(8,Math.min(y,innerHeight-h-8));box.style.left=x+'px';box.style.top=y+'px';cur=el})}
  function hide(){clearTimeout(tShow);box.style.display='none';cur=null}
  document.addEventListener('keydown',function(e){if(e.key==='Escape')hide()});
  box.addEventListener('click',function(e){if(e.target.closest('.pbx')){e.stopPropagation();hide()}});
  document.addEventListener('click',function(e){var el=e.target.closest('[data-pop]');
    if(el){e.preventDefault();e.stopPropagation();if(cur===el)hide();else show(el,el.dataset.pop);return}
    if(!box.contains(e.target))hide()});
  if(hover){
    document.addEventListener('mouseover',function(e){var el=e.target.closest('[data-pop]');
      if(box.contains(e.target)){clearTimeout(tHide);return}
      if(!el)return;clearTimeout(tHide);if(el===cur)return;clearTimeout(tShow);tShow=setTimeout(function(){show(el,el.dataset.pop)},150)});
    document.addEventListener('mouseout',function(e){var to=e.relatedTarget;
      if(to&&(box.contains(to)||(cur&&cur.contains(to))))return;
      var el=e.target.closest('[data-pop]');if(el&&!cur){clearTimeout(tShow);return}
      if(el||box.contains(e.target)){clearTimeout(tHide);tHide=setTimeout(function(){if(!box.matches(':hover')&&!(cur&&cur.matches(':hover')))hide()},220)}});}
  addEventListener('scroll',hide,{passive:true});
  // 🎁 이번주 무료게임: 지금 시각으로 지금/곧/지난 분류 + 남은 시간 (11/26)
  var KST=function(d){return new Date(d).toLocaleString('ko-KR',{timeZone:'Asia/Seoul',month:'numeric',day:'numeric',weekday:'short',hour:'numeric',minute:'2-digit'})};
  var left=function(ms){var m=Math.max(0,Math.floor(ms/60000)),d=Math.floor(m/1440),h=Math.floor(m%1440/60),mi=m%60;return d?d+'일 '+h+'시간':h?h+'시간 '+mi+'분':mi+'분'};
  var fb=document.getElementById('freebox');
  if(fb){var put=function(){var now=Date.now(),L={};['now','next','past'].forEach(function(k){L[k]=fb.querySelector('.fgl[data-k="'+k+'"]')});
      [].forEach.call(fb.querySelectorAll('.fg'),function(c){var s=Date.parse(c.dataset.start),e=Date.parse(c.dataset.end),k=now<s?'next':now<e?'now':'past';L[k].appendChild(c);
        c.className='fg '+k;var t=c.querySelector('.fgt'),d=c.querySelector('.fgd');
        if(k==='now'){t.textContent='⏰ '+left(e-now)+' 남음';d.innerHTML='🟢 <b>'+KST(e)+'</b>까지 무료'}
        else if(k==='next'){t.textContent='⏳ '+left(s-now)+' 뒤 시작';d.innerHTML='⏳ <b>'+KST(s)+'</b>부터 <b>'+KST(e)+'</b>까지'}
        else{t.textContent='종료';d.textContent='📜 '+KST(s)+' ~ '+KST(e)}});
      ['now','next'].forEach(function(k){var h=fb.querySelector('.fh[data-k="'+k+'"]');if(h)h.style.display=L[k].children.length?'':'none'});
      var p=fb.querySelector('.fpast');if(p)p.style.display=L.past.children.length?'':'none'};
    put();setInterval(put,60000);var u=document.querySelector('.fupd');if(u)u.textContent=KST(u.dataset.t)}
  var f1=document.getElementById('freeone');
  if(f1)fetch('/data/free.json?v='+VER).then(function(r){return r.json()}).then(function(j){var now=Date.now(),g=j.games.filter(function(x){return Date.parse(x.start)<=now&&now<Date.parse(x.end)});
    if(g.length)f1.textContent=g[0].title+(g.length>1?' 외 '+(g.length-1)+'개':'')+' · '+left(Date.parse(g[0].end)-now)+' 남음'}).catch(function(){});
  // 🧭 추천 범위 ON/OFF (11/27) · ll_rgrp · 처음엔 본편만
  var GRPN={base:'🧛 본편 + 추가',ed:'💎 디오라마',ms:'🌙 문스펠',fs:'🌊 포스카리',em:'🚀 긴급회의',og:'🔫 작전 총기',cv:'🦇 캐슬바니아',ac:'🏛️ 안테 챔버',bm:'🌕 블러드문'};
  var getG=function(){try{var g=JSON.parse(localStorage.getItem('ll_rgrp')||'null');if(g)return g}catch(e){}return {base:1}};
  var setG=function(g){try{localStorage.setItem('ll_rgrp',JSON.stringify(g))}catch(e){}try{document.dispatchEvent(new CustomEvent('llchk',{detail:'grp'}))}catch(e){}};
  var swDraw=function(){var G=getG();[].forEach.call(document.querySelectorAll('.rsw[data-grp]'),function(r){var on=!!G[r.dataset.grp];r.classList.toggle('on',on);var b=r.querySelector('.sw');b.setAttribute('aria-checked',on?'true':'false')})};
  document.addEventListener('click',function(e){var b=e.target.closest('.rsw .sw');if(!b)return;var k=b.closest('.rsw').dataset.grp,G=getG();if(G[k])delete G[k];else G[k]=1;setG(G);swDraw()});
  swDraw();document.addEventListener('llchk',function(e){if(e.detail==='grp'||e.detail==='save')swDraw()});
  // 🗂 콘텐츠 틀: 왼쪽 DLC 탭 (11/26) · #base #ed … · 다른 콘텐츠로 가도 같은 탭(ll_tab)
  var CP=document.querySelector('.cp');
  function cpCount(){if(!CP)return;var X=null,C=false;try{X=JSON.parse(localStorage.getItem('ll_extra')||'null');C=localStorage.getItem('ll_chk')&&localStorage.getItem('ll_chk')!=='{}'}catch(e){}
    [].forEach.call(CP.querySelectorAll('.cpt'),function(p){var b=CP.querySelector('.cpt-b[data-tab="'+p.dataset.tab+'"] .cn'),t='',its=p.querySelectorAll('[data-col],[data-kill],[data-ch],[data-evo]');
      if(its.length){var kl=p.querySelector('[data-kill]');t=(X||(C&&!kl))?p.querySelectorAll('.sok').length+' / '+its.length:''+its.length}
      else{var a=0,n=0;[].forEach.call(p.querySelectorAll('.ul'),function(r){if(r.classList.contains('lock'))return;n++;if(r.classList.contains('done'))a++});if(n)t=a+' / '+n}
      if(b)b.textContent=t;if(p.classList.contains('on')){var c=CP.querySelector('.cpc'),pb=CP.querySelector('#pbar');
        if(pb){   // 12/6 럭키: 해금 페이지 = 위 제목 줄엔 전체(작게) · 막대는 지금 칸
          var pt=CP.querySelector('#ptxt'),m=/(\d+) \/ (\d+)/.exec(t);if(pt)pt.textContent=t;if(m)pb.style.width=(+m[1]/(+m[2]||1)*100)+'%';
          if(c){c.classList.add('all');c.textContent=window.LLALL?'전체 '+window.LLALL:''}
          var sb=CP.querySelector('.cpsub');if(sb&&p.dataset.intro)sb.innerHTML=p.dataset.intro}
        else if(c)c.textContent=t}})}
  if(CP){var tabs=[].slice.call(CP.querySelectorAll('.cpt-b[data-tab]')),pans=[].slice.call(CP.querySelectorAll('.cpt'));
    var act=function(k,save){var b=tabs.filter(function(x){return x.dataset.tab===k})[0];if(!b)return false;
      tabs.forEach(function(x){x.classList.toggle('on',x===b)});pans.forEach(function(p){p.classList.toggle('on',p.dataset.tab===k)});
      var p=CP.querySelector('.cpt[data-tab="'+k+'"]');CP.querySelector('.cpn').textContent=p?'· '+p.dataset.lb:'';CP.style.setProperty('--tc',b.style.getPropertyValue('--tc'));
      var sd=b.parentNode;if(sd.scrollWidth>sd.clientWidth)sd.scrollLeft=b.offsetLeft-sd.clientWidth/2+b.offsetWidth/2;
      if(save){try{localStorage.setItem('ll_tab',k)}catch(e){}}cpCount();return true};
    var fromHash=function(){var h=decodeURIComponent(location.hash.slice(1)).replace(/^sec-/,'');if(!h)return false;if(act(h,true))return true;
      var el=document.getElementById(h)||document.querySelector('[data-id="'+h+'"]'),p=el&&el.closest('.cpt');if(p){act(p.dataset.tab,true);return true}return false};
    if(!fromHash()){var st=null;try{st=localStorage.getItem('ll_tab')}catch(e){}if(!(st&&act(st)))act(tabs[0].dataset.tab)}
    addEventListener('hashchange',fromHash);
    tabs.forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();act(b.dataset.tab,true);try{history.replaceState(null,'','#'+b.dataset.tab)}catch(x){}
      var r=CP.getBoundingClientRect();if(r.top<0)scrollTo({top:scrollY+r.top-56})})});
    document.addEventListener('llchk',function(){setTimeout(cpCount,0)})}
  // 해금 체크 + 진행률 + 거르기
  var list=document.getElementById('ulist');
  if(list){
    var KEY='ll_chk',S={};try{S=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
    var rows=[].slice.call(list.querySelectorAll('.ul'));var fT='',fG='',fS='',only=false,LOCK=list.dataset.lock==='1',showL=false,lb=null;
    if(LOCK){lb=document.createElement('button');lb.type='button';lb.className='lockbtn';list.parentNode.insertBefore(lb,list.nextSibling);
      lb.addEventListener('click',function(){showL=!showL;apply()})}
    // 게임처럼: 먼저 필요한 해금(캐릭터·스테이지·유물)이 체크돼야 줄이 보임 · need = "a|b;c" (|는 또는, ;는 그리고)
    function locked(r){var nd=r.dataset.need;if(!LOCK||!nd)return false;return nd.split(';').some(function(g){return !g.split('|').some(function(k){return S[k]})})}
    function apply(){var n=0,nl=0;rows.forEach(function(r){var d=!!S[r.dataset.id];if(d)n++;r.classList.toggle('done',d);
        var lk=locked(r)&&!d;if(lk)nl++;r.classList.toggle('lock',lk);
        var h=(fT&&r.dataset.type!==fT)||(fG&&r.dataset.grp&&r.dataset.grp!==fG)||(fS&&r.dataset.scope!==fS)||(only&&d)||(lk&&!showL);r.classList.toggle('hide',h)});
      [].forEach.call(list.querySelectorAll('.sec'),function(sec){var a=0,b=0;[].forEach.call(sec.querySelectorAll('.ul'),function(r){if(!r.classList.contains('lock'))b++;if(r.classList.contains('done'))a++});
        var sc=sec.querySelector('.sc');if(sc)sc.textContent=a+' / '+b});cpCount();
      try{document.dispatchEvent(new CustomEvent('llchk',{detail:'list'}))}catch(e){}
      if(lb){lb.style.display=nl?'':'none';lb.textContent=showL?'🔓 숨은 해금 다시 접기':'🔒 아직 숨은 해금 '+nl+'개 · 게임처럼 먼저 필요한 해금을 체크하면 나타나요 (눌러서 미리 보기)'}
      var pt=document.getElementById('ptxt'),pb=document.getElementById('pbar');window.LLALL=n+' / '+rows.length;
      if(pb&&pb.closest('.cp')){var cc=document.querySelector('.cp .cpc');if(cc){cc.classList.add('all');cc.textContent='전체 '+window.LLALL}}
      else{if(pt)pt.textContent=n+' / '+rows.length;if(pb)pb.style.width=(n/rows.length*100)+'%'}
      var y=document.getElementById('yay');if(!y&&pb){y=document.createElement('div');y.id='yay';y.className='yay';y.innerHTML='<img src="/assets/mascot_yay.svg" alt=""><div><b>전부 해금! 🎉</b><br>축하합니다. 다음 열쇠도 같이 찾아봐요.</div>';var pr=pb.closest('.prog');pr.parentNode.insertBefore(y,pr)}
      if(y)y.classList.toggle('show',rows.length>0&&n===rows.length)}
    rows.forEach(function(r){var c=r.querySelector('summary input');c.checked=!!S[r.dataset.id];
      c.addEventListener('click',function(e){e.stopPropagation()});
      c.addEventListener('change',function(){if(c.checked)S[r.dataset.id]=1;else delete S[r.dataset.id];try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}apply()})});
    function bar(id,attr,set){var b=document.getElementById(id);if(!b)return;b.addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;
      [].forEach.call(b.querySelectorAll('button'),function(x){x.classList.toggle('on',x===t)});set(t.dataset[attr]);apply()})}
    bar('fType','f',function(v){fT=v});bar('fGrp','g',function(v){fG=v;[].forEach.call(list.querySelectorAll('.secblk'),function(x){x.style.display=(!v||v==='secret')?'':'none'});[].forEach.call(list.querySelectorAll('.lhd:not(.sh)'),function(x){x.classList.toggle('gh',v==='main'||v==='secret')});var sp=list.querySelector('.secblk details.spells');if(sp&&v==='secret')sp.open=true});bar('fScope','s',function(v){fS=v});
    var oo=[].slice.call(document.querySelectorAll('#onlyLeft, .onlyLeft'));if(oo.length){try{only=localStorage.getItem('ll_only')==='1'}catch(e){}oo.forEach(function(o){o.checked=only;   // 12/6: DLC 칸마다 같은 체크 (하나 바꾸면 전부)
      o.addEventListener('change',function(){only=o.checked;oo.forEach(function(x){x.checked=only});try{localStorage.setItem('ll_only',only?'1':'0')}catch(e){}apply()})})}
    document.addEventListener('click',function(e){var b=e.target.closest('.fgx button');if(!b)return;[].forEach.call(b.parentNode.querySelectorAll('button'),function(x){x.classList.toggle('on',x===b)});var sc=b.closest('.sec');if(sc)sc.setAttribute('data-gx',b.dataset.gx||'')});   // 12/9 🤫 비밀 칩
    apply();
    document.addEventListener('llchk',function(e){if(e.detail!=='bar'&&e.detail!=='save')return;try{S=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(x){}
      rows.forEach(function(rw){rw.querySelector('summary input').checked=!!S[rw.dataset.id]});apply()});
    // 🧭 추천 순서 ↔ 📜 게임 순서 (본편 줄만 · 번호는 게임 순서 그대로)
    // 정렬: 🎮 게임 순서(기본) / 🧭 추천 순서 · 칸마다 추천 스위치 바로 아래 (11/27 럭키)
    var om='game';try{om=localStorage.getItem('ll_order')||'game'}catch(e){}
    var reord=function(){[].forEach.call(list.querySelectorAll('.sec'),function(sec){var rs=[].slice.call(sec.querySelectorAll(':scope > .ul[data-gi], :scope > .lhd'));if(!rs.length)return;[].forEach.call(sec.querySelectorAll(':scope > .lhd'),function(h){h.style.display=om==='game'?'':'none'});
        rs.sort(function(a,b){return om==='game'?(a.dataset.gi-b.dataset.gi):(a.dataset.ord-b.dataset.ord)});rs.forEach(function(r){sec.appendChild(r)});[].forEach.call(sec.querySelectorAll(':scope > .secblk'),function(x){sec.appendChild(x)})});
      [].forEach.call(document.querySelectorAll('.lord [data-o]'),function(b){b.classList.toggle('on',b.dataset.o===om)})};
    document.addEventListener('click',function(e){var b=e.target.closest('.lord [data-o]');if(!b)return;om=b.dataset.o;try{localStorage.setItem('ll_order',om)}catch(x){}reord()});
    if(document.querySelector('.lord'))reord();
    // 🧭 지금 추천 줄을 그 칸 맨 위로 (11/27 럭키: 추천이랑 목록 정렬 맞추기)
    rows.forEach(function(r,i){r.dataset.oi=i});
    document.addEventListener('llreco',function(e){[].forEach.call(list.querySelectorAll('.rpinh'),function(x){x.remove()});[].forEach.call(list.querySelectorAll('.ul.rpin'),function(x){x.classList.remove('rpin')});
      [].forEach.call(list.querySelectorAll('.sec'),function(sec){[].slice.call(sec.querySelectorAll(':scope > .ul')).sort(function(a,b){return a.dataset.oi-b.dataset.oi}).forEach(function(r){sec.appendChild(r)})});reord();return;   // 11/30 럭키: 목록 맨 위 추천 묶음 뺌 · 추천은 🧭 버튼에서만
      e.detail.slice().reverse().forEach(function(g){var by={};g.ids.forEach(function(id){var r=list.querySelector('.ul[data-id="'+id+'"]');if(!r)return;var sec=r.closest('.sec');(by[sec.id]=by[sec.id]||{sec:sec,rows:[]}).rows.push(r)});
        Object.keys(by).forEach(function(k){var sec=by[k].sec,anc=sec.querySelector('.lctl');anc=anc?anc.nextSibling:sec.firstChild;var h=document.createElement('div');h.className='rpinh';h.innerHTML='🧭 지금 추천 · <b>'+esc(g.lb)+'</b>';
          sec.insertBefore(h,anc);var at=h.nextSibling;by[k].rows.forEach(function(r){r.classList.add('rpin');sec.insertBefore(r,at)})})})});
    // 🔍 번호·이름으로 찾기 (그 칸 안에서) · 숫자면 번호 그대로, 글자면 이름에 들어간 줄
    document.addEventListener('input',function(e){var q=e.target.closest('.lfind');if(!q)return;var sec=q.closest('.sec'),v=q.value.trim().replace(/^[#💎]+/,'');
      [].forEach.call(sec.querySelectorAll('.ul'),function(r){var hit=!v||(/^\d+$/.test(v)?(r.querySelector('.n')||{}).textContent.replace(/\D/g,'')===v:r.textContent.indexOf(v)>=0);r.classList.toggle('qhide',!hit);if(v&&hit)r.classList.remove('hide')});
      if(!v)apply()});
    function goHash(){var h=location.hash.replace('#','');if(!h)return;var t=document.querySelector('[data-id="'+h+'"]');if(!t)return;
      if(t.classList.contains('hide')){showL=true;fT='';fG='';fS='';only=false;var sb=t.closest('.secblk');if(sb)sb.style.display='';apply()}var spd=t.closest('details.spells');if(spd)spd.open=true;t.open=true;var sc=t.closest('.sec');if(sc)sc.open=true;t.scrollIntoView({block:'center'})}
    goHash();window.addEventListener('hashchange',goHash);
  }
  // 💾 세이브 → 체크 (공통) · 파일 핸들 연결(크롬·엣지)이면 다시 고르지 않고 최신 세이브를 다시 읽음
  var SAVE={
    apply:function(txt){var o=JSON.parse(txt),A=o.Achievements||[];
      return Promise.all([fetch('/data/vs/ach_keys.json?v='+VER).then(function(x){return x.json()}),fetch('/data/vs/secret_keys.json?v='+VER).then(function(x){return x.json()}),fetch('/data/vs/secret_reward.json?v='+VER).then(function(x){return x.json()}).catch(function(){return {}})]).then(function(KK){
        var K=KK[0],SK=KK[1],AL={},SL={};A.forEach(function(a){AL[String(a).toLowerCase()]=1});(o.Secrets||[]).forEach(function(a){SL[String(a).toLowerCase()]=1});   // 대소문자 무시 (GetMagiStoneToLevel7)
        var S={};try{S=JSON.parse(localStorage.getItem('ll_chk')||'{}')}catch(e){}
        var r={nb:0,tb:0,ne:0,te:0,nd:0,td:0,ns:0,ts:SK.length,name:o.saveName||''};
        Object.keys(K).forEach(function(a){var k=K[a],ok=!!AL[a.toLowerCase()];if(/^b-/.test(k)){r.tb++;if(ok)r.nb++}else if(/^ed-/.test(k)){r.te++;if(ok)r.ne++}else{r.td++;if(ok)r.nd++}if(ok)S[k]=1;else delete S[k]});
        var RW=KK[2]||{},has=function(p){if(p[0]==='SKIN'){var c=p[1].split('/');return ((o.UnlockedSkinsV2||{})[c[0]]||[]).indexOf(c[1])>=0}return (o[p[0]]||[]).indexOf(p[1])>=0};   // 12/5 게임처럼: 보상이 이미 열려 있어도 찾은 비밀
        SK.forEach(function(id){if(SL[id.toLowerCase()]||(RW[id]||[]).some(has)){S['s-'+id]=1;r.ns++}else delete S['s-'+id]});
        try{localStorage.setItem('ll_chk',JSON.stringify(S));localStorage.setItem('ll_saveinfo',JSON.stringify({t:Date.now(),name:r.name}))}catch(e){}
        var X={cw:(o.CollectedWeapons||[]).concat(o.CollectedItems||[]).concat((o.UnlockedArcanas||[]).map(function(a){return 'ARCANA_'+a})).concat(Object.keys(o.PickupCount||{}).filter(function(k){return o.PickupCount[k]>0})),kc:{},uc:o.UnlockedCharacters||[],bc:o.BoughtCharacters||[]};
        var KC=o.KillCount||{};Object.keys(KC).forEach(function(k){if(/^EME_/.test(k))X.kc[k]=KC[k]});   // 지금은 디오라마 몹만 (본편은 우화집 만들 때)
        try{localStorage.setItem('ll_extra',JSON.stringify(X))}catch(e){}
        try{document.dispatchEvent(new CustomEvent('llchk',{detail:'save'}))}catch(e){}return r})},
    db:function(){return new Promise(function(ok,no){if(!window.indexedDB)return no();var q=indexedDB.open('ll',1);q.onupgradeneeded=function(){q.result.createObjectStore('h')};q.onsuccess=function(){ok(q.result)};q.onerror=no})},
    getH:function(){return SAVE.db().then(function(d){return new Promise(function(ok){var t=d.transaction('h').objectStore('h').get('save');t.onsuccess=function(){ok(t.result||null)};t.onerror=function(){ok(null)}})}).catch(function(){return null})},
    setH:function(h){return SAVE.db().then(function(d){d.transaction('h','readwrite').objectStore('h').put(h,'save')})},
    // ask=true면 권한을 물어봄(버튼 클릭 때만) · last보다 새 파일일 때만 반영(force면 항상)
    reread:function(ask,force){return SAVE.getH().then(function(h){if(!h)return null;
      var go=function(){return h.getFile().then(function(f){var last=+(localStorage.getItem('ll_savemod')||0);if(!force&&f.lastModified<=last)return {same:true};
        return f.text().then(SAVE.apply).then(function(r){try{localStorage.setItem('ll_savemod',f.lastModified)}catch(e){}r.mod=f.lastModified;return r})})};
      return h.queryPermission({mode:'read'}).then(function(p){if(p==='granted')return go();if(!ask)return {need:true};
        return h.requestPermission({mode:'read'}).then(function(p2){return p2==='granted'?go():{need:true}})})})}};
  var hhmm=function(t){var d=new Date(t);return ('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2)};
  var stool=document.getElementById('savetool');
  if(stool){var msg=stool.querySelector('.msg');
    var show=function(r){msg.innerHTML='✅ '+(r.name?'「'+esc(r.name)+'」 ':'')+'세이브를 읽어 체크했어요'+(r.mod?' · 게임 저장 '+hhmm(r.mod):'')+'<br>🔓 <a href="/vs/unlocks.html">본편 해금 '+r.nb+' / '+r.tb+'</a> · 💎 <a href="/vs/unlocks.html#sec-ed">디오라마 해금 '+r.ne+' / '+r.te+'</a> · 🌙 <a href="/vs/unlocks.html#ms">다른 DLC 해금 '+r.nd+' / '+r.td+'</a> · 🤫 <a href="/vs/secrets.html">비밀 '+r.ns+' / '+r.ts+'</a><br><button type="button" class="tqr fgbtn">🔖 저장 · 폰으로 보내기</button> <small>링크·QR로 저장 · 폰 카메라로 찍으면 폰에서도 같은 체크</small>'};
    var fail=function(){msg.textContent='⚠ 세이브 파일을 못 읽었어요. SaveData 파일이 맞는지 확인해 주세요.'};
    var rd=function(f){if(!f)return;f.text().then(SAVE.apply).then(show).catch(fail)};
    stool.querySelector('input').addEventListener('change',function(e){rd(e.target.files[0]);e.target.value=''});   // 같은 파일을 다시 골라도 읽히게
    stool.addEventListener('dragover',function(e){e.preventDefault();stool.classList.add('over')});
    stool.addEventListener('dragleave',function(){stool.classList.remove('over')});
    stool.addEventListener('drop',function(e){e.preventDefault();stool.classList.remove('over');rd(e.dataTransfer.files[0])});
    var cb=document.getElementById('saveconn');
    if(cb){if(!window.showOpenFilePicker){cb.disabled=true;cb.textContent='📌 연결은 크롬·엣지(PC)에서만 돼요'}
      cb.addEventListener('click',function(){window.showOpenFilePicker({multiple:false}).then(function(hs){var h=hs[0];return SAVE.setH(h).then(function(){return h.getFile()})})
        .then(function(f){return f.text().then(SAVE.apply).then(function(r){try{localStorage.setItem('ll_savemod',f.lastModified)}catch(e){}r.mod=f.lastModified;show(r);msg.innerHTML+='<br>📌 연결했어요. 이제 위쪽 띠의 🔄 버튼이나, 사이트로 돌아올 때 자동으로 최신 세이브를 읽어요.'})}).catch(function(e){if(e&&e.name!=='AbortError')fail()})});
      SAVE.getH().then(function(h){if(h){var i=document.getElementById('saveinfo');if(i)i.textContent='📌 연결된 세이브: '+h.name}})}}
  // 사이트로 돌아올 때(탭 다시 보기) 연결된 세이브가 바뀌었으면 자동으로 다시 읽기
  // 🔄 세이브 버튼 (버튼 모음 빈 칸) · 연결된 세이브가 있을 때만 · 크롬이 다시 허락을 원하면 "!" 표시
  var sbtn=null,gap=document.querySelector('.dock .dk-gap');
  var sflash=function(t){if(!sbtn)return;sbtn.querySelector('i').textContent=t;sbtn.classList.add('msg');clearTimeout(sbtn._t);sbtn._t=setTimeout(function(){sbtn.classList.remove('msg')},3500)};
  var loadFile=function(f){if(!f)return;sflash('⏳');f.text().then(SAVE.apply).then(function(r){sflash('✅ 세이브 로드 · 본편 '+r.nb+'/'+r.tb+' · 💎 '+r.ne+'/'+r.te+' · 다른 DLC '+r.nd+'/'+r.td);toast('✅ 세이브 로드 완료 · <button type="button" class="tqr">🔖 저장 · 폰으로 보내기</button>')}).catch(function(){sflash('⚠ 세이브 파일이 아니에요')})};
  var isPC=matchMedia('(hover:hover) and (pointer:fine)').matches;   // 폰·태블릿엔 세이브 로드 안 보이게 (11/26 럭키)
  if(gap&&isPC&&/^\/vs\//.test(location.pathname)){
    sbtn=document.createElement('button');sbtn.type='button';sbtn.className='dk dk-save';sbtn.title='💾 세이브 파일 로드';sbtn.innerHTML='💾<i></i><input type="file" hidden>';gap.parentNode.replaceChild(sbtn,gap);
    var fin=sbtn.querySelector('input');fin.addEventListener('change',function(e){loadFile(e.target.files[0]);e.target.value=''});
    // 처음 💾 누를 때만 사용 방법 안내 (💾 옆 ? 로 다시 보기)
    var PATH='C:\\Program Files (x86)\\Steam\\userdata';
    var guide=function(){var g=document.createElement('div');g.className='sguide';
      g.innerHTML='<div class="sgc"><button type="button" class="sgx" aria-label="닫기">✕</button><h3>💾 세이브 파일 로드</h3><p>게임 세이브를 넣으면 해금 체크가 한 번에 채워져요.</p>'+
        '<h4>① 세이브 위치</h4><p><code>'+PATH+'</code> <button type="button" class="sgcp">📋 복사</button><br>→ 숫자 폴더 → <b>1794680</b> → <b>remote</b> → <b>SaveData</b> (슬롯 번호: SaveData, SaveData2 …)</p>'+
        '<h4>② 빠르게 가기</h4><p>파일 열기 창 아래 <b>"파일 이름"</b> 칸에 붙여넣고 <b>엔터</b>를 치면 그 폴더로 바로 가요.</p>'+
        '<h4>③ 알아두기</h4><p>· 지금 체크는 <b>세이브 기준으로 바뀌어요</b><br>· 다음부터는 창이 마지막 폴더를 기억해서 더 빨라요<br>· 파일은 이 브라우저 안에서만 읽어요</p>'+
        '<button type="button" class="sggo">📂 파일 고르기</button></div>';
      document.body.appendChild(g);var cl=function(){g.remove()};
      g.addEventListener('click',function(e){if(e.target===g||e.target.closest('.sgx'))cl();
        if(e.target.closest('.sgcp')){var b=e.target.closest('.sgcp');(navigator.clipboard?navigator.clipboard.writeText(PATH):Promise.reject()).then(function(){b.textContent='✅ 복사됨'}).catch(function(){b.textContent='복사 실패 · 직접 선택'})}
        if(e.target.closest('.sggo')){cl();fin.click()}});
      try{localStorage.setItem('ll_saveguide','1')}catch(e){}};
    var q=document.createElement('span');q.className='sq';q.textContent='?';q.title='사용 방법';sbtn.appendChild(q);
    sbtn.addEventListener('click',function(e){if(e.target===fin)return;if(e.target.closest('.sq')){guide();return}
      if(sbtn.classList.contains('linked')){sflash('⏳');SAVE.reread(true,true).then(function(r){sbtn.classList.remove('need');sflash(r&&r.need?'🔒 허락 필요':'✅ '+(r&&r.mod?hhmm(r.mod)+' 저장분 반영':'반영'))}).catch(function(){sflash('⚠ 못 읽음')});return}
      var seen=false;try{seen=localStorage.getItem('ll_saveguide')==='1'}catch(x){}if(!seen){guide();return}
      fin.click()});
    SAVE.getH().then(function(h){if(h){sbtn.classList.add('linked');sbtn.firstChild.textContent='🔄';sbtn.title='연결된 세이브 다시 읽기'}});
    // 페이지 아무 데나 끌어다 놓기
    var dz=document.createElement('div');dz.className='dropzone';dz.textContent='💾 여기에 놓으면 세이브 파일 로드';document.body.appendChild(dz);
    var dc=0;document.addEventListener('dragenter',function(e){if(e.dataTransfer&&[].indexOf.call(e.dataTransfer.types||[],'Files')>=0){dc++;dz.classList.add('on')}});
    document.addEventListener('dragleave',function(){if(--dc<=0){dc=0;dz.classList.remove('on')}});
    document.addEventListener('dragover',function(e){if(dz.classList.contains('on'))e.preventDefault()});
    document.addEventListener('drop',function(e){if(!dz.classList.contains('on'))return;e.preventDefault();dc=0;dz.classList.remove('on');loadFile(e.dataTransfer.files[0])})}
  var autoRe=function(){if(document.visibilityState!=='visible')return;SAVE.reread(false,false).then(function(r){if(r&&r.need&&sbtn)sbtn.classList.add('need');else if(r&&r.mod)sflash('✅ '+hhmm(r.mod)+' 저장분 반영')}).catch(function(){})};
  document.addEventListener('visibilitychange',autoRe);window.addEventListener('focus',autoRe);setTimeout(autoRe,800);
  document.addEventListener('click',function(e){var sp=e.target.closest('.spoil');if(sp){e.preventDefault();sp.classList.add('show')}});
  // 📌 상단 고정 추천 띠 · ll_chk로 계산 · 띠 안에서 펼치기/체크
  if(/^\/vs\//.test(location.pathname)){
    var HAS=false,BR=null,PEND={},TIER=[['쉬움','🟢',2,3,false],['보통','🟡',4,8,true],['지옥','🔥',999,999,true]],RB=null,RC=null,bar=null,curT=0,mode='min',openRow=null,FZ=null;   // 12/9 FZ = 창 열려 있는 동안 추천 고정 (닫으면 새로)
    var first=false;try{mode=localStorage.getItem('ll_rbar');if(!mode){mode='min';first=true}if(mode==='off')mode='min';curT=+(localStorage.getItem('ll_rtier')||0)}catch(e){}
    var getS=function(){try{return JSON.parse(localStorage.getItem('ll_chk')||'{}')}catch(e){return {}}};
    var EDROP={EME_SPEAR:1,EME_GREATSWORD:1,EME_KNIFE:1,EME_AXE:1,EME_WAVE:1};   // 디오라마 보스 드랍 (ed_playnotes 럭키 정리표)
    function calcEd(S){var has=function(k){return !!S[k]},inv=[].concat(RC.inv).every(has),T=TIER[curT],res=[];
      var vis=Object.keys(RB).filter(function(k){return !S[k]&&RB[k].need.every(function(g){return g.some(has)})&&RC.rows[k]});
      RC.opts.forEach(function(o){if(!o.need.every(has))return;[0,1].forEach(function(md){if(md&&!inv)return;var L=[];
        vis.forEach(function(id){var R=RC.rows[id];if(R.inv&&!md)return;if(R.ch.length&&R.ch.indexOf(o.c)<0)return;
          var sc=R.sc,lk=false,st=false,bd=0;if(R.f){if(R.f===o.w)st=true;else if(RC.wun[R.f]&&!has(RC.wun[R.f])){if(!EDROP[R.f])return;bd=1;sc+=2}else{lk=true;sc+=1}}   // 12/8 럭키: 디오라마 보스 드랍 무기는 해금 전이어도 얻음 → 🔥 지옥
          L.push({id:id,sc:sc,lk:lk,bd:bd,st:st,sp:(R.ch.length||R.inv||R.k==='coffin'||R.k==='boss')?0:1})});
        L.sort(function(a,b){return (b.st-a.st)||(a.sp-b.sp)||(a.sc-b.sc)});var pk=[],tot=0;
        L.forEach(function(x){if(pk.length>=T[2]||tot+x.sc>T[3]||(x.lk&&!T[4])||(x.bd&&curT<2))return;pk.push(x);tot+=x.sc});
        if(pk.length)res.push({o:o,md:md,pk:pk,tot:tot,ns:pk.filter(function(x){return x.st}).length})})});
      return res}
    // 🧛 본편 v1: 캐릭터 1 + 스테이지 1 조합마다 한 판에 되는 해금 묶기 (11/27)
    function calcBase(S,G){var has=function(k){return !!S[k]},T=TIER[curT],res=[],B=BR,ok=function(nd){return !nd.length||nd.some(has)};
      var n=Object.keys(S).length,early=n<40;
      var vis=Object.keys(B.rows).filter(function(k){var R=B.rows[k];return G[R.g]&&!S[k]&&RB[k]&&RB[k].need.every(function(g){return g.some(has)})});
      var CH=B.chars.filter(function(c){return ok(c.need)}),ST=B.stages.filter(function(x){return ok(x.need)}),inv=has(B.invk);
      CH.forEach(function(c){ST.forEach(function(st){var L=[];
        vis.forEach(function(id){var R=B.rows[id];if(R.nl||R.add||R.solo)return;if(R.ch.length&&R.ch.indexOf(c.c)<0)return;if(R.st.length&&R.st.indexOf(st.s)<0)return;if(R.inv&&!inv)return;if(st.s==='SINKING'&&(R.sec||0)>900)return;
          var sc=R.sc+(early&&R.sec>=1800?2:0),lk=false,stt=false,bad=false,DR=(B.drop||{})[R.g],fd=0,bd=0,bw=[];   // 12/8 럭키: 캐슬 필드·보스 드랍 무기는 해금 전이어도 얻음
          R.w.forEach(function(w){if(c.w.indexOf(w)>=0)stt=true;else if(DR&&DR.f[w]&&DR.f[w].every(has)){fd=1;sc+=1}else if(DR&&DR.b.indexOf(w)>=0&&!(DR.bn&&DR.bn[w]&&!DR.bn[w].every(has))){bd=1;sc+=2;bw.push(w)}else{var l=B.lock[w];if(l&&!l.some(has))bad=true;lk=true;sc+=1}});
          R.it.forEach(function(w){var l=B.lock[w];if(l&&l.indexOf(id)<0&&!l.some(has))bad=true});if(bad)return;
          var rw0=(RB&&RB[id]&&RB[id].rw)||'';rw0=Array.isArray(rw0)?rw0.join(' '):String(rw0);
          L.push({id:id,sc:sc,lk:lk,fd:fd,bd:bd,bw:bw,dg:R.g,crk:/캐릭터/.test(rw0)?1:0,st:stt,rk:R.rk||0,ak:R.ak||0,sp:(R.ch.length||R.st.length)?0:1,cs:R.ch.length?1:0,ss:R.st.length?1:0})});
        L.sort(function(a,b){return (b.st-a.st)||(b.crk-a.crk)||(a.sp-b.sp)||(b.ak-a.ak)||(b.rk-a.rk)||(a.sc-b.sc)});var pk=[],tot=0,cap=st.s==='SINKING'?Math.min(3,T[2]):T[2];   // 11/30 럭키: 스킬·패시브 보상 먼저 · 달빛 15분에 3개
        var tok=function(x){return !(x.lk&&!T[4])&&!(x.fd&&curT<1)&&!(x.bd&&curT<2)};
        L.forEach(function(x){if(pk.length>=cap||tot+x.sc>T[3]||!tok(x))return;pk.push(x);tot+=x.sc});
        if(!pk.length)return;var more=L.filter(function(x){return pk.indexOf(x)<0&&tok(x)});   // 12/7 럭키: 같은 판에 더 할 수 있는 것 (➕ 펼치기)
        var ncs=pk.filter(function(x){return !x.sp}).length,ns=pk.filter(function(x){return x.st}).length,gc=!pk.some(function(x){return x.cs})&&!ns,gs=!pk.some(function(x){return x.ss});
        // 12/1 럭키: 전용 해금 없는 카드 = 🧛 아무 캐릭터 (이속은 참고만) · 스테이지 전용 없으면 아무 스테이지 (달빛 15분 묶음은 그대로)
        var o=gc?{st:st.s,c:'B_ANY',cn:'🧛 아무 캐릭터',sk:(gs&&st.s!=='SINKING')?'📍 아무 스테이지':'📍 '+st.sn,ms:1,gen:1}:{st:st.s,c:'B_'+c.c,cn:c.cn,sk:(gs&&st.s!=='SINKING')?'📍 아무 스테이지':'📍 '+st.sn,wn:c.wn,ci:c.ci,wi:c.wi,ms:c.ms||1};
        res.push({o:o,md:0,pk:pk,more:more,tot:tot,ncs:ncs,ns:ns,nak:pk.reduce(function(t,x){return t+x.ak},0),nr:pk.filter(function(x){return x.rk}).length,mo:st.s==='SINKING'?1:0,b:1})})});
      // 12/7 럭키: 혼자 하는 판(무기 없이 30분 등) = 그 해금만 카드 한 장
      vis.forEach(function(id){var R=B.rows[id];if(!R.solo||(R.inv&&!inv))return;var st=ST.filter(function(x){return R.st.indexOf(x.s)>=0})[0];if(!st)return;
        res.push({o:{st:st.s,c:'B_SOLO_'+id,cn:'🧛 아무 캐릭터',sk:'📍 '+st.sn,ms:1,gen:1,hint:'💡 이 해금은 혼자 하는 판이에요'},md:0,pk:[{id:id,sc:R.sc,lk:false,st:false,rk:0,ak:R.ak||0,sp:0}],more:[],tot:R.sc,ncs:1,ns:0,nak:R.ak||0,nr:0,mo:0,b:1})});
      // 12/12 제이: 해금 가능한 건 전부 추천 (누적 · 특수도 같은 카드에 🔁/⭐ 표시만) · 따로 떨어진 ➕ 칸 없음
      if(B.dx)Object.keys(B.dx).forEach(function(g){if(!G[g])return;
        var cok=function(ck){return CH.some(function(c){return c.c===ck})},wok=function(w){var l=B.lock[w];return !l||l.some(has)};
        var base=res.filter(function(r){return r.pk.some(function(x){return x.id.indexOf(g+'-')===0})})[0],gst=null;
        if(!base)Object.keys(B.rows).some(function(k){var R=B.rows[k];if(R.g!==g||!R.st.length)return false;gst=ST.filter(function(s){return R.st.indexOf(s.s)>=0})[0];return !!gst});
        var bst=base?base.o.st:gst&&gst.s,bsk=base?base.o.sk:gst?'📍 '+gst.sn:'',bmd=base?base.md:0,bmo=base?base.mo:0,gen=null;if(!bst)return;
        B.dx[g].forEach(function(x){if(has(x.id)||x.adv||x.ln)return;var rb=RB[x.id];if(!rb||!rb.need.every(function(gg){return gg.some(has)}))return;if(x.ri&&!wok(x.ri))return;
          var hh=x.hint||'',chs=(x.ch||[]).slice();
          if(x.nd&&!x.nd.every(has)){if(x.alt&&cok(x.alt.ch)){chs=[x.alt.ch];hh=x.alt.t}else return}
          if(chs.some(function(c){return !cok(c)}))return;
          var tg=x.k==='cum'?'🔁 여러 판':x.k==='spc'?'⭐ 특수':'',it={id:x.id,sc:1,lk:false,st:false,rk:0,ak:0,sp:1,cs:0,tg:tg,hh:hh};
          var who=chs.length===1?chs:[];   // 12/12 제이: 여러 캐릭터 "함께"는 문구에 이미 칩으로 나옴 → 👤 표시 X
          if(x.w&&!wok(x.w)){who=CH.filter(function(c){return c.w.indexOf(x.w)>=0}).map(function(c){return c.c});if(!who.length)return}   // 12/10 제이: 시작 캐릭터로 해야 하는 줄 = 👤 캐릭터 고르기
          if(who.length){who.forEach(function(ck){var c=CH.filter(function(c){return c.c===ck})[0],i2=Object.assign({},it,{st:!!(x.w&&!wok(x.w)),cs:1,sp:0});
              var r=res.filter(function(r){return r.o.c==='B_'+c.c&&r.o.st===bst&&r.md===bmd})[0];
              if(r){if(!r.pk.some(function(y){return y.id===x.id}))r.pk.push(i2)}
              else res.push({o:{st:bst,c:'B_'+c.c,cn:c.cn,sk:bsk,wn:c.wn,ci:c.ci,wi:c.wi,ms:c.ms||1},md:bmd,pk:[i2],more:[],tot:1,ncs:1,ns:1,nak:0,nr:0,mo:bmo,b:1})});return}
          var tg2=res.filter(function(r){return r.o.st===bst&&r.md===bmd});   // 누구로 해도 됨 = 같은 판 카드 전부에 (✅ 공통으로 모임)
          if(!tg2.length){gen={o:{st:bst,c:'B_ANY',cn:'🧛 아무 캐릭터',sk:bsk,ms:1,gen:1},md:bmd,pk:[],more:[],tot:0,ncs:0,ns:0,nak:0,nr:0,mo:bmo,b:1};res.push(gen);tg2=[gen]}
          tg2.forEach(function(r){if(!r.pk.concat(r.more).some(function(y){return y.id===x.id})){if(r.pk.length<T[2])r.pk.push(it);else r.more.push(it)}})})});
      if(B.cum&&(G.base||G.extra)){var fb=res.filter(function(r){return r.pk.some(function(x){return x.id.indexOf('b-')===0})})[0];   // 12/12 제이: 본편 누적도 같이 (🔁)
        if(fb)B.cum.forEach(function(k){if(has(k)||!RB[k]||!RB[k].need.every(function(gg){return gg.some(has)}))return;if(!fb.pk.concat(fb.more).some(function(y){return y.id===k}))fb.more.push({id:k,sc:1,lk:false,st:false,rk:0,ak:0,sp:1,cs:0,tg:'🔁 여러 판'})})}
      var fast=CH.slice().sort(function(a,b){return (b.ms||1)-(a.ms||1)})[0];res.forEach(function(r){if(r.o.gen&&fast&&(fast.ms||1)>1)r.o.hint='💡 이속 빠른 캐릭터면 편함 · 예: '+fast.cn+' 👟 +'+Math.round(((fast.ms||1)-1)*100)+'%'});
      return res}
    // 12/8 럭키: 같은 판(스테이지)에서 캐릭터만 바뀌는 카드 → 한 장으로 · ✅ 공통 + 👤 캐릭터 한 명 고르기
    var RSEL={},SHOWN=6;
    function grpBase(res){var M={},out=[];
      res.forEach(function(r){if(r.o.c.indexOf('B_SOLO_')===0){out.push(r);return}var any=r.o.sk==='📍 아무 스테이지',k=(any?'ANY':r.o.st)+'|'+r.md;(M[k]=M[k]||{k:k,st:r.o.st,sk:r.o.sk,md:r.md,mo:r.mo,L:[]}).L.push(r)});
      Object.keys(M).forEach(function(k){var g=M[k],L=g.L,cnt={},cm={},common=[];
        L.forEach(function(r){var u={};r.pk.forEach(function(x){if(!u[x.id]){u[x.id]=1;cnt[x.id]=(cnt[x.id]||0)+1}})});
        L.forEach(function(r){r.pk.forEach(function(x){if(cnt[x.id]===L.length&&!x.cs&&!cm[x.id]){cm[x.id]=1;common.push(x.st?Object.assign({},x,{st:false}):x)}})});
        var opts=[],sig={},ex={};
        L.forEach(function(r){var ext=r.pk.filter(function(x){return !cm[x.id]});if(!ext.length)return;var s=ext.map(function(x){return x.id}).sort().join(',');ext.forEach(function(x){ex[x.id]=1});
          if(sig[s]!==undefined){var o0=opts[sig[s]];if(!r.o.gen&&o0.cs.length<3&&o0.cs.every(function(o){return o.c!==r.o.c}))o0.cs.push(r.o);return}
          sig[s]=opts.length;opts.push({ext:ext,cs:r.o.gen?[]:[r.o],ms:r.o.ms||1,sc:ext.reduce(function(t,x){return t+x.sc},0)})});
        var gx=[];if(opts.some(function(p){return p.cs.length})){opts=opts.filter(function(p){if(p.cs.length)return true;gx=gx.concat(p.ext);return false})}   // 캐릭터 없는 칸은 공통 더보기로
        opts.sort(function(a,b){return (b.ext.length-a.ext.length)||(a.sc-b.sc)||(b.ms-a.ms)});
        var mu={},more=[];gx.forEach(function(x){if(!mu[x.id]&&!cm[x.id]){mu[x.id]=1;more.push(x)}});L.forEach(function(r){(r.more||[]).forEach(function(x){if(!x.cs&&!cm[x.id]&&!ex[x.id]&&!mu[x.id]){mu[x.id]=1;more.push(x)}})});
        // 12/12 제이: 🎁 캐릭터 보상 → 유물 → 스킬 순 (캐릭터 해금이 늘 위에 · 더보기에 묻힌 캐릭터도 꺼냄)
        var rkR=function(x){var w=(RB&&RB[x.id]&&RB[x.id].rw)||'';w=Array.isArray(w)?w.join(' '):String(w);return /캐릭터/.test(w)?0:/유물/.test(w)?1:2},srk=function(L){return L.map(function(x,i){return [x,i]}).sort(function(a,b){return (rkR(a[0])-rkR(b[0]))||(a[1]-b[1])}).map(function(a){return a[0]})};
        common=srk(common.concat(more.filter(function(x){return rkR(x)===0})));more=more.filter(function(x){return rkR(x)!==0});
        opts.forEach(function(p){p.ext=srk(p.ext);p.hc=p.ext.some(function(x){return rkR(x)===0})?1:0});opts.sort(function(a,b){return (b.hc-a.hc)||(b.ext.length-a.ext.length)||(a.sc-b.sc)||(b.ms-a.ms)});
        // 12/12 제이: 카드 = 목록 하나 (공통 · 캐릭터 고르기 칸 나누기 X) · 우선순위대로 · 캐릭터 보상은 전부 위 · 나머지는 SHOWN개 넘으면 더보기 · 캐릭터 필요한 줄은 👤 표시만
        var FL=[],FI={};var addF=function(x,who){var f=FI[x.id];if(!f){f=FI[x.id]=Object.assign({},x,{who:[],ns:!who});FL.push(f)}else if(!who&&!f.ns){f.ns=1;f.who=[];Object.assign(f,{st:x.st,lk:x.lk,fd:x.fd,bd:x.bd})}if(who&&!f.ns&&who.cn&&f.who.indexOf(who.cn)<0)f.who.push(who.cn)};
        var src=[];L.forEach(function(r){r.pk.concat(r.more||[]).forEach(function(x){src.push([x,(x.cs||x.st)&&!r.o.gen?r.o:null])})});
        src.filter(function(a){return !a[1]}).forEach(function(a){addF(a[0])});src.filter(function(a){return a[1]}).forEach(function(a){addF(a[0],a[1])});   // 누구로 해도 되는 줄은 👤 X
        FL=srk(FL);var nch=FL.filter(function(x){return rkR(x)===0}).length,cut=Math.max(SHOWN,nch);
        out.push({grp:1,flat:1,key:k,o:{st:g.st,c:'G_'+k,cn:'📍 '+g.sk.replace('📍 ',''),sk:'',gen:1,nohint:1},md:g.md,mo:g.mo,b:1,common:FL,opts:[],sel:0,pk:FL.slice(0,cut),more:FL.slice(cut),all:FL,tot:FL.reduce(function(t,x){return t+x.sc},0),
          ncs:FL.filter(function(x){return !x.sp}).length,ns:FL.filter(function(x){return x.st}).length,nak:FL.reduce(function(t,x){return t+(x.ak||0)},0),nr:FL.filter(function(x){return x.rk}).length});return;
        var sel=Math.min(RSEL[k]||0,Math.max(opts.length-1,0)),best=opts[sel],all=common.concat(best?best.ext:[]);
        var stn=g.sk.replace('📍 ','');
        out.push({grp:1,key:k,o:{st:g.st,c:'G_'+k,cn:'📍 '+stn,sk:'',gen:1,hint:!common.length?'👤 아래에서 캐릭터를 한 명 고르세요':opts.length?'✅ 공통 · 누구로 해도 됩니다':'✅ 공통 · 어떤 캐릭터로 해도 됩니다'},md:g.md,mo:g.mo,b:1,
          common:common,opts:opts,sel:sel,pk:common.slice(0,SHOWN),more:common.slice(SHOWN).concat(more),all:all,tot:all.reduce(function(t,x){return t+x.sc},0),
          ncs:all.filter(function(x){return !x.sp}).length,ns:all.filter(function(x){return x.st}).length,nak:all.reduce(function(t,x){return t+(x.ak||0)},0),nr:all.filter(function(x){return x.rk}).length})});
      // 다른 카드에 다 들어 있는 카드는 뺌 (예: 아무 스테이지 카드 ⊂ 웨스트우드 카드)
      var ids=function(r){var u={};(r.common||r.pk).concat(r.more||[]).forEach(function(x){u[x.id]=1});(r.opts||[]).forEach(function(p){p.ext.forEach(function(x){u[x.id]=1})});return u};
      var U=out.map(ids);return out.filter(function(r,i){var a=Object.keys(U[i]);return !out.some(function(q,j){if(j===i||!q.grp||q.md!==r.md)return false;var b=U[j],nb=Object.keys(b).length;return nb>=a.length&&a.every(function(k){return b[k]})&&(nb>a.length||j<i)})})}
    function calc(){var S=getS(),G=getG(),parts=[];
      if(G.ed)parts.push(calcEd(S));if(BR&&Object.keys(G).some(function(k){return G[k]&&k!=='ed'}))parts.push(grpBase(calcBase(S,G)));
      var srt=function(a,b){return ((b.ncs||0)-(a.ncs||0))||((b.nak||0)-(a.nak||0))||((b.nr||0)-(a.nr||0))||((b.all||b.pk).length-(a.all||a.pk).length)||((b.mo||0)-(a.mo||0))||(b.ns-a.ns)||(a.tot-b.tot)||((b.o.ms||1)-(a.o.ms||1))},seen={},top=[];
      parts.forEach(function(p){p.sort(srt)});
      parts.forEach(function(p){for(var i=0;i<p.length;i++){if(!seen[p[i].o.c]){seen[p[i].o.c]=1;top.push(p[i]);break}}});   // 켠 칸마다 1장씩
      parts.forEach(function(p){p.forEach(function(r){if(top.length>=3||seen[r.o.c])return;seen[r.o.c]=1;top.push(r)})});
      return {top:top,S:S}}
    function head(r){var o=r.o;return '<b>'+esc(o.cn)+'</b>'+(o.ms>1?' <em class="spd">👟 +'+Math.round((o.ms-1)*100)+'%</em>':'')+((o.c==='ANY'||!o.sk)?'':' · '+esc(o.sk))+' · '+(r.md?'<span class="binv">🔄 인버스 모드</span>':'🌍 일반')}
    function draw(){if(!bar)return;var c=(mode==='open'&&FZ)?FZ:calc(),top=c.top,S=c.S,SN=getS();FZ=mode==='open'?c:null;   // S = 고정 시점 체크 (추천 계산) · SN = 지금 체크 (박스 표시)pinRec(top);
      var one=top.length?head(top[0])+' → '+top[0].pk.map(function(x){return ({b:'#',ms:'🌙',fs:'🌊',em:'🚀',og:'🔫',cv:'🦇',ac:'🏛️',bm:'🌕'}[x.id.charAt(0)==='b'?'b':x.id.split('-')[0]]||'💎')+RB[x.id].n}).join(' · '):'추천할 판이 없어요',cnt=top.length?top[0].pk.length:0;
      // 접힘 = 왼쪽 아래 둥근 버튼 (11/26 럭키: 화면엔 페이지 내용만)
      if(mode!=='open'){bar.className='rbar fab'+(first?' hint':'');bar.innerHTML='<button type="button" class="rfab" data-m="open" title="추천 해금">🧭<span class="rlab">추천 해금</span>'+(cnt?'<i class="rcnt">'+cnt+'</i>':'')+'</button>';return}
      var h='<div class="rl"><span class="rtag">🧭 추천 해금</span><span class="rone">다음 판: '+one+'</span>'+(HAS?'<button type="button" class="rs" title="연결된 세이브를 다시 읽기">🔄 세이브</button>':'')+'<a class="rhelp" href="/vs/howto.html">❓ 사용법</a><button type="button" class="rx" data-m="min">닫기 ✕</button></div>';
      if(mode==='open'){h+='<div class="rbody"><p class="rintro">체크한 해금을 보고 <b>지금 노릴 수 있는 해금</b>을 우선순위대로 추천합니다. 줄을 누르면 공략과 ☑ 체크가 펼쳐집니다.</p><div class="rtabs">'+TIER.map(function(t,i){return '<button type="button" data-t="'+i+'" class="'+(i===curT?'on':'')+'">'+t[1]+' '+t[0]+'</button>'}).join('')+'</div>';
        var G=getG(),gl=Object.keys(GRPN).filter(function(k){return G[k]});
        h+='<p class="rscope">추천 범위: '+(gl.length?gl.map(function(k){return '<b>'+GRPN[k]+'</b>'}).join(' · '):'<b>없음</b>')+' · <a href="/vs/unlocks.html">해금 페이지 맨 위에서 켜기/끄기</a></p>';
        if((G.base||G.extra)&&BR){var nc=BR.cum.filter(function(k){return !S[k]&&RB[k]&&RB[k].need.every(function(g){return g.some(function(x){return S[x]})})}).length;var nlc=Object.keys(BR.rows).filter(function(k){var R=BR.rows[k];return R.nl&&G[R.g]&&!S[k]&&RB[k]&&RB[k].need.every(function(g){return g.some(function(x){return S[x]})})}).length;if(nlc)h+='<p class="rn">📍 위치를 알아야 하는 유물 찾기 '+nlc+'개는 위치 공략을 채우는 중이라 추천에서 뺐어요</p>'}
        if(!top.length&&gl.length)h+='<p class="rn">지금 체크 상태로는 추천할 해금이 없습니다.</p>';
        if(!gl.length)h+='<p class="rn">켜진 칸이 없어요 · 해금 페이지 각 칸 맨 위 🧭 스위치를 켜 주세요</p>';
        // 🟣 12/2: 지금 할 수 있는 비밀 = 같은 스테이지 카드에 덤 (전제조건 체크 · 한 번만)
        if(BR&&BR.dsecs){Object.keys(BR.dsecs).forEach(function(g){if(!G[g])return;var c=top.filter(function(r){return r.pk&&r.pk.some(function(x){return x.id.indexOf(g+'-')===0})})[0];if(!c)return;   // 12/9 DLC 비밀 = 그 칸 첫 카드에 덤
          c.dsec=c.sec=(c.sec||[]).concat(BR.dsecs[g].filter(function(x){return !S[x.id]&&x.need.every(function(gg){return gg.some(function(k){return S[k]})})}).map(function(x){return {id:x.id,t:x.t,rw:x.rw,dl:1}}))})}
        if(BR&&BR.secs&&(G.base||G.extra)){var su={};top.forEach(function(r){if(!r.b||!r.o.st)return;r.sec=(r.dsec||[]).concat(BR.secs.filter(function(x){return !S[x.id]&&!su[x.id]&&x.st.indexOf(r.o.st)>=0&&x.need.every(function(g){return g.some(function(k){return S[k]})})}));r.sec.forEach(function(x){su[x.id]=1})});
          var hs=function(k){return !!S[k]},vok=function(k){return G[BR.rows[k].g]&&!S[k]&&RB[k]};
          var ad=Object.keys(BR.rows).filter(function(k){return BR.rows[k].add&&vok(k)&&RB[k].need.every(function(g){return g.some(hs)})}),fb=top.filter(function(r){return r.b})[0];if(fb&&ad.length)fb.add=ad;   // 12/7 어느 판에서나 같이 → 첫 본편 카드에 한 번
          if(BR.bsec){var BS={},blk=0,need={};BR.bsec.forEach(function(k){BS[k]=1});   // 12/7 럭키: 먼저 필요한 게 비밀뿐인 해금 → 비밀만 풀면 열림
            var walk=function(k){if(need[k]||S[k]||!RB[k])return;need[k]=1;RB[k].need.forEach(function(g){if(!g.some(hs)){var x=g.filter(function(y){return BS[y]})[0];if(x)walk(x)}})};
            Object.keys(BR.rows).forEach(function(k){if(BS[k]||!vok(k))return;var un=RB[k].need.filter(function(g){return !g.some(hs)});if(!un.length||!un.every(function(g){return g.some(function(y){return BS[y]})}))return;
              var sub=un.map(function(g){return g.filter(function(y){return BS[y]})[0]});if(!sub.every(function(x){return RB[x].need.every(function(g){return g.some(hs)||g.some(function(y){return BS[y]})})}))return;blk++;sub.forEach(walk)});
            var nk=Object.keys(need).sort(function(a,b){return RB[a].n-RB[b].n});if(blk&&nk.length)h+='<p class="rn">🤫 비밀 '+nk.length+'개만 풀면 해금 '+blk+'개가 더 열려요 (눌러서 보기) · '+nk.map(function(k){return '<span class="spoil">#'+RB[k].n+' '+esc(RB[k].t)+'</span>'}).join(' → ')+'</p>'}
          if(S['b-FindForbiddenScroll']&&BR.spells){var ns=BR.spells.filter(function(k){return !S[k]}).length;if(ns)h+='<p class="rn">🔑 주문만 넣으면 열리는 비밀 '+ns+'개 · <a href="/vs/secrets.html#base">비밀 페이지</a></p>'}}
        var MBX={};if(BR&&BR.dx){if(!ITEMS)load().then(function(){draw()});var hs2=function(k){return !!S[k]},wOK2=function(w){var l=BR.lock[w];return !l||l.some(hs2)},CX2={};try{var X2=JSON.parse(localStorage.getItem('ll_extra')||'null');(X2&&X2.cw||[]).forEach(function(k){CX2[k]=1})}catch(e){}
          Object.keys(BR.dx).forEach(function(g){var M=BR.dx[g].filter(function(x){return x.ln&&!S[x.id]});if(!M.length)return;   // 12/9 제이: ⭐ 강추 📦 무기 모으기 = 그 DLC 카드 공통 맨 위 · 모든 난이도
            var wic=function(w,cls){var it=ITEMS&&(ITEMS['DW_'+w]||ITEMS[w]);return '<span class="pop dxw '+cls+'" data-pop="'+(ITEMS&&ITEMS['DW_'+w]?'DW_'+w:w)+'" title="'+esc(it?it.n:w)+'">'+(it&&it.i?'<img class="ic" src="'+it.i+'" alt="">':esc(it?it.n:w))+'</span>'};
            MBX[g]='<li class="rmbx"><details class="rdx" open><summary>⭐ 강추 · 📦 무기 모으기 '+M.length+'개 · 판마다 하나씩 진화</summary><ul class="rli">'+M.map(function(x){var n=0,ic=x.ln.map(function(w){var ev=x.ev&&x.ev[w],done=ev?CX2[ev]:CX2[w];if(done)n++;return wic(w,done?'dxok':(wOK2(w)?'':'dxlock'))}).join('');
              return '<li><input type="checkbox" class="rq" data-q="'+x.id+'"'+(SN[x.id]?' checked':'')+' aria-label="해금 완료"><a href="/vs/unlocks.html#'+x.id+'">'+x.n+'. '+x.t+'</a>'+(x.rw?' <em class="rwi">→ 🎁 '+x.rw+'</em>':'')+'<div class="dxl">'+ic+' <b>'+n+'/'+x.ln.length+'</b></div></li>'}).join('')+'<li class="dxh"><small>✅ = 세이브에 진화형 기록 · 흐림 = 아직 잠긴 무기 (누르면 해금 방법)</small></li></ul></details></li>'})}
        var MUSED={};
        top.forEach(function(r){var o=r.o,rg=(((r.pk||[]).concat(r.all||[],((r.opts||[])[0]||{}).ext||[])[0]||{}).id||'').split('-')[0],mb=(MBX[rg]&&!MUSED[rg])?(MUSED[rg]=1,MBX[rg]):'';h+='<div class="rc">'+(o.ci?'<img class="sp" src="'+o.ci+'" alt="">':'')+'<div class="rcb"><div class="rh2">'+head(r)+'</div>'+(o.c==='ANY'?'<div class="rw">본편 캐릭터도 OK</div>':o.nohint?'':o.gen?'<div class="rw">'+(o.hint||'💡 어떤 캐릭터로 해도 됨')+'</div>':'<div class="rw">'+(o.wi?'<img class="ic" src="'+o.wi+'" alt="">':'🗡️ ')+'시작 스킬 '+esc(o.wn)+'</div>')+(r.mo?'<div class="rw">💡 달빛 15분 · 시작 주변 패시브를 바로 줍기 · 👑 왕관 · 🧲 매혹구 · 💀 미치광이의 두개골 먼저</div>':'')+'<ul>'+mb+
          r.pk.map(LI=function(x){var it=RB[x.id],op=openRow===x.id;return '<li><input type="checkbox" class="rq" data-q="'+x.id+'"'+(SN[x.id]?' checked':'')+' aria-label="해금 완료"><a class="ri" data-r="'+x.id+'">'+({b:'#',ms:'🌙',fs:'🌊',em:'🚀',og:'🔫',cv:'🦇',ac:'🏛️',bm:'🌕'}[x.id.charAt(0)==='b'?'b':x.id.split('-')[0]]||'💎')+it.n+' '+(it.th||esc(it.t))+'</a>'+(it.rw&&it.rw.length?' <em class="rwi">→ 🎁 '+(it.rwh||esc(Array.isArray(it.rw)?it.rw.join(' · '):it.rw))+'</em>':'')+(x.st?' <em class="st">🗡️ 시작 스킬</em>':'')+((x.who&&x.who.length)?' <em class="who">👤 '+(x.who.length===1?roK(x.who[0]):esc(x.who.join(' · '))+' 중 한 명')+'</em>':'')+(x.tg?' <em class="lk">'+x.tg+'</em>':'')+(x.hh?' <em class="lk">'+x.hh+'</em>':'')+(x.lk?' <em class="lk">🎲 상자 운</em>':'')+(x.fd?' <em class="lk">📍 필드</em>':'')+(x.bd?' <em class="lk">🎁 보스 드랍'+((x.bw||[]).map(function(w){var bb=(((BR||{}).drop||{})[x.dg]||{}).bb||{};return bb[w]?' · '+esc(bb[w]):''}).join(''))+'</em>':'')+
            (op?'<div class="rdet"><label class="rck"><input type="checkbox" data-c="'+x.id+'"'+(SN[x.id]?' checked':'')+'> 해금 완료</label><p class="rw2">🎁 보상 → '+(it.rwh||esc(it.rw))+'</p>'+it.g+'<a class="go" href="/vs/unlocks.html#'+x.id+'">목록에서 보기 →</a></div>':'')+'</li>'}).join('')+((r.add&&r.add.length)?'<li class="raddh">➕ 어느 판에서나 같이 할 수 있는 것</li>'+r.add.map(function(k){return LI({id:k}).replace('<li>','<li class="radd">')}).join(''):'')+(r.sec||[]).map(function(x){return '<li class="rsec"><input type="checkbox" class="rq" data-q="'+x.id+'"'+(SN[x.id]?' checked':'')+' aria-label="해금 완료"><a href="'+(x.dl?'/vs/unlocks.html#':'/vs/secrets.html#')+x.id+'">🟣 비밀 · '+esc(x.t)+'</a>'+(x.rw?' <em class="st">🎁 '+esc(x.rw)+'</em>':'')+'</li>'}).join('')+'</ul>'+((r.more&&r.more.length)?(function(){var mk=r.o.c+'@'+r.o.st,op=!!MOREOPEN[mk];   // 12/7: 새 창 아님 · 카드 안에서 펼치기 (겹치는 층 없음)
            return '<div class="rmore'+(op?' on':'')+'"><button type="button" class="rmb" data-mk="'+esc(mk)+'">'+(op?'➖ 접기':(r.flat?'➕ '+r.more.length+'개 더보기':r.grp?'➕ 공통 '+r.more.length+'개 더보기':'➕ 이 판에서 같이 할 수 있는 것 '+r.more.length+'개 더'))+'</button>'+(op?'<ul>'+r.more.map(LI).join('')+'</ul>':'')+'</div>'})():'')+(r.grp&&r.opts.length?chSel(r):'')+'</div></div>'});
        if(top.length)h+='<div class="rqbar"><small>☐ 를 누르면 해금 목록에 바로 체크됩니다 · 추천은 창을 닫으면 새로 고칩니다</small></div>';
        h+='</div>'}
      bar.className='rbar '+mode;bar.innerHTML=h}
    var MOREOPEN={},LI,roK=function(n){var c=n.charCodeAt(n.length-1)-0xAC00;return esc(n)+((c>=0&&c<11172&&c%28&&c%28!==8)?'으로':'로')};
    // 12/8 럭키: 폰에서 추천 창 = 전체화면 · 뒤 페이지 스크롤 잠금 · 뒤로가기로 닫기 (PC는 그대로)
    var MOB=function(){return window.matchMedia&&matchMedia('(max-width:640px)').matches},HST=false;
    function rlock(on){document.documentElement.classList.toggle('rlock',!!on)}
    function setMode(v,fromPop){mode=v;try{localStorage.setItem('ll_rbar',mode)}catch(x){}
      if(mode==='open'&&MOB()){rlock(1);if(!HST){try{history.pushState({rbar:1},'');HST=true}catch(x){}}}
      else{rlock(0);if(HST){HST=false;if(!fromPop)try{history.back()}catch(x){}}}
      draw()}
    window.addEventListener('popstate',function(){if(HST&&mode==='open'){HST=false;setMode('min',true)}else HST=false});
    function chSel(r){var mk='CH@'+r.key,op=!!MOREOPEN[mk],sh=op?r.opts:r.opts.slice(0,SHOWN),b=r.opts[r.sel];
      return '<div class="rch"><p class="rchh">👤 캐릭터 한 명 고르기 <small>고른 캐릭터 해금이 공통에 더해집니다</small></p>'+sh.map(function(p,i){var on=i===r.sel,c0=p.cs[0];
        return '<label class="rco'+(on?' on':'')+'"><input type="radio" name="rc_'+esc(r.key)+'" data-rk="'+esc(r.key)+'" value="'+i+'"'+(on?' checked':'')+'>'+(c0&&c0.ci?'<img class="sp" src="'+c0.ci+'" alt="">':'')+'<span>'+(p.cs.length?p.cs.map(function(o){return esc(o.cn)}).join(' · '):'아무 캐릭터')+'</span><em>+'+p.ext.length+'</em></label>'}).join('')+
        (r.opts.length>SHOWN?'<button type="button" class="rmb" data-mk="'+esc(mk)+'">'+(op?'➖ 접기':'➕ 캐릭터 '+(r.opts.length-SHOWN)+'명 더보기')+'</button>':'')+
        (b?'<ul class="rchl">'+(b.cs[0]&&b.cs[0].wn?'<li class="raddh">'+(b.cs[0].wi?'<img class="ic" src="'+b.cs[0].wi+'" alt="">':'🗡️ ')+esc(b.cs[0].cn||'')+' 시작 스킬 · '+esc(b.cs[0].wn)+'</li>':'')+b.ext.map(LI).join('')+'</ul>':'')+'</div>'}
    document.addEventListener('change',function(e){var t=e.target;if(!t||!t.matches||!t.matches('.rbar input[data-rk]'))return;RSEL[t.getAttribute('data-rk')]=+t.value;FZ=null;draw()},true);   // 12/9 캐릭터 고르면 바로 새 추천
    document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.rbar .rmb');if(!b)return;e.preventDefault();e.stopPropagation();var k=b.getAttribute('data-mk');MOREOPEN[k]=!MOREOPEN[k];draw()},true);
    var _rp='';function pinRec(top){var sig=top.map(function(r){return r.o.c+':'+r.pk.map(function(x){return x.id}).join(',')}).join('|');if(sig===_rp)return;_rp=sig;try{document.dispatchEvent(new CustomEvent('llreco',{detail:top.map(function(r){return {lb:r.o.cn+(r.o.c==='ANY'?'':' · '+r.o.sk),ids:r.pk.map(function(x){return x.id})}})}))}catch(e){}}
    Promise.all([fetch('/data/vs/ed/rbar.json?v='+VER).then(function(r){return r.json()}),fetch('/data/vs/ed/reco.json?v='+VER).then(function(r){return r.json()}),fetch('/data/vs/breco.json?v='+VER).then(function(r){return r.json()}).catch(function(){return null})]).then(function(j){RB=j[0];RC=j[1];BR=j[2];
      bar=document.createElement('div');(document.getElementById('dkReco')||document.body).appendChild(bar);if(mode==='open'&&MOB()){rlock(1);try{history.pushState({rbar:1},'');HST=true}catch(x){}}
      bar.addEventListener('click',function(e){var q=e.target.closest('.rq');if(q){var S0=getS();if(q.checked)S0[q.dataset.q]=1;else delete S0[q.dataset.q];try{localStorage.setItem('ll_chk',JSON.stringify(S0))}catch(x){}draw();try{document.dispatchEvent(new CustomEvent('llchk',{detail:'bar'}))}catch(x){}return}   // 12/9 바로 반영
        if(e.target.closest('.rqgo')){var S2=getS();Object.keys(PEND).forEach(function(k){S2[k]=1});PEND={};try{localStorage.setItem('ll_chk',JSON.stringify(S2))}catch(x){}draw();try{document.dispatchEvent(new CustomEvent('llchk',{detail:'bar'}))}catch(x){}return}
        var m=e.target.closest('[data-m]'),t=e.target.closest('[data-t]'),ri=e.target.closest('.ri'),ck=e.target.closest('[data-c]');
        if(e.target.closest('.rs')){var b=e.target.closest('.rs');b.textContent='⏳';SAVE.reread(true,true).then(function(r){b.textContent=r&&r.need?'🔒 허락 필요':'✅ '+(r&&r.mod?hhmm(r.mod):'');setTimeout(draw,1500)}).catch(function(){b.textContent='⚠'});return}
        if(m){setMode(m.dataset.m);return}
        if(t){curT=+t.dataset.t;try{localStorage.setItem('ll_rtier',curT)}catch(x){}FZ=null;draw();return}
        if(ri){openRow=openRow===ri.dataset.r?null:ri.dataset.r;draw();return}
        if(ck){var S=getS();if(ck.checked)S[ck.dataset.c]=1;else delete S[ck.dataset.c];try{localStorage.setItem('ll_chk',JSON.stringify(S))}catch(x){}
          if(ck.checked)openRow=null;draw();try{document.dispatchEvent(new CustomEvent('llchk',{detail:'bar'}))}catch(x){}}});
      if(first){try{localStorage.setItem('ll_rbar','min')}catch(x){}setTimeout(function(){first=false;draw()},6000)}
      // 띠 밖을 누르거나 ESC → 접기 (펼친 채 남아 화면을 가리지 않게)
      document.addEventListener('click',function(e){if(!e.target.isConnected)return;   // 띠를 다시 그리면서 사라진 버튼 클릭 = 띠 안 클릭
        if(mode==='open'&&!bar.contains(e.target)&&!e.target.closest('#popbox')){setMode('min')}});
      document.addEventListener('keydown',function(e){if(e.key==='Escape'&&mode==='open'){setMode('min')}});
      // 카드 머리(캐릭터 이름·그림)를 눌러도 접기
      bar.addEventListener('click',function(e){if(e.target.closest('.rh2')||e.target.closest('.rc img.sp')){setMode('min')}});
      document.addEventListener('llchk',function(e){if(e.detail==='list'||e.detail==='save'||e.detail==='grp'){FZ=null;draw()}});   // 12/9 범위·세이브·목록 바뀌면 새 추천
      SAVE.getH().then(function(h){HAS=!!h;draw()});draw()})}
  // 🔒 해금 표시 (11/26): ☑ 체크(모바일 OK) → 해금/미해금 · 💾 세이브 → 모음(금테)/아직(흐림) · 아무것도 없으면 전부 원래 색
  var LM=null,LMing=false;
  var showExtra=function(){var X=null,S={};try{X=JSON.parse(localStorage.getItem('ll_extra')||'null');S=JSON.parse(localStorage.getItem('ll_chk')||'{}')}catch(e){}
    var C=Object.keys(S).length>0,els=document.querySelectorAll('[data-col],[data-kill],[data-ch],[data-evo],[data-ek]');if(!els.length)return;
    if(C&&!LM){if(!LMing){LMing=true;fetch('/data/vs/lockmap.json?v='+VER).then(function(r){return r.json()}).then(function(j){LM=j;showExtra()}).catch(function(){})}if(!X)return}
    var U=function(k){return String(k).toUpperCase().replace(/^ED_/,'')},cw={},uc={},bc={};
    if(X){X.cw.forEach(function(k){cw[U(k)]=1});X.uc.forEach(function(k){uc[k]=1});X.bc.forEach(function(k){bc[k]=1})}
    var lk=function(k){var a=C&&LM&&LM[k];return !!a&&!a.some(function(x){return S[x]})};
    var T=function(el,c,v){el.classList.toggle(c,!!v)};
    [].forEach.call(document.querySelectorAll('[data-col]'),function(el){var L=lk(el.dataset.lk||('ED_'+el.dataset.col)),g=X&&cw[U(el.dataset.col)];T(el,'locked',L&&!g);T(el,'got',g);T(el,'miss',X&&!g&&!L);T(el,'sok',X?g:!L)});
    [].forEach.call(document.querySelectorAll('[data-kill]'),function(el){var n=X?(X.kc[el.dataset.kill]||0):0;T(el,'miss',X&&!n);T(el,'sok',n);var b=el.querySelector('.bkill');if(b)b.textContent=!X?'':n>0?'처치 '+n.toLocaleString():n<0?'처치함':'아직 못 잡음'});
    [].forEach.call(document.querySelectorAll('[data-ch]'),function(el){var id=el.dataset.ch,L=lk('CH_'+id)||(X&&!uc[id]);T(el,'locked',L);T(el,'unbought',X&&!L&&!bc[id]);T(el,'sok',(X||C)&&!L)});
    [].forEach.call(document.querySelectorAll('[data-ek]'),function(el){T(el,'locked',lk(el.dataset.ek))});
    [].forEach.call(document.querySelectorAll('[data-evo]'),function(el){var g=X&&cw[U(el.dataset.evo)],L=!g&&el.dataset.parts.split(',').some(function(p){return lk(p)||(X&&!cw[U(p)])});
      T(el,'got',g);T(el,'locked',L);T(el,'miss',X&&!g&&!L);T(el,'sok',X?g:!L)});
    cpCount()};
  showExtra();document.addEventListener('llchk',function(){setTimeout(showExtra,0)});
  // 📲 폰으로 보내기 (11/26): PC 체크·세이브 표시를 QR/코드 한 줄로 → 폰 카메라로 찍으면 사이트가 열리며 그대로 들어감 (게임 진행을 옮기는 게 아님)
  var SYNC={
    keys:function(){return SYNC._k||(SYNC._k=fetch('/data/vs/sync_keys.json?v='+VER).then(function(r){return r.json()}))},
    b64:function(u8){var s='';u8.forEach(function(b){s+=String.fromCharCode(b)});return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')},
    unb64:function(t){t=t.replace(/-/g,'+').replace(/_/g,'/');var s=atob(t),u=new Uint8Array(s.length);for(var i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u},
    make:function(){return SYNC.keys().then(function(K){var S={},X=null;try{S=JSON.parse(localStorage.getItem('ll_chk')||'{}');X=JSON.parse(localStorage.getItem('ll_extra')||'null')}catch(e){}
      var U=function(k){return String(k).toUpperCase().replace(/^ED_/,'')},cw={},uc={},bc={};if(X){X.cw.forEach(function(k){cw[U(k)]=1});X.uc.forEach(function(k){uc[k]=1});X.bc.forEach(function(k){bc[k]=1})}
      var u8=new Uint8Array(Math.ceil(K.length/8)),n=0;
      K.forEach(function(k,i){var v=false,p=k.indexOf(':'),t=p>0?k.slice(0,p):'',id=p>0?k.slice(p+1):k;
        if(!t)v=!!S[k];else if(t==='rg')v=!!getG()[id];else if(X){if(t==='cw')v=!!cw[U(id)];else if(t==='uc')v=!!uc[id];else if(t==='bc')v=!!bc[id];else if(t==='kc')v=!!X.kc[id]}
        if(v){u8[i>>3]|=1<<(i&7);n++}});
      var end=u8.length;while(end>0&&!u8[end-1])end--;return {code:(X?'2':'1')+SYNC.b64(u8.slice(0,end)),n:n}})},
    take:function(code){code=String(code).trim();var m=code.match(/[#&]s=([A-Za-z0-9_-]+)/);if(m)code=m[1];
      return SYNC.keys().then(function(K){var hx=code.charAt(0)==='2',u8=SYNC.unb64(code.slice(1)),S={},RG={},X=hx?{cw:[],kc:{},uc:[],bc:[]}:null,nb=0;
        K.forEach(function(k,i){if(!(u8[i>>3]&(1<<(i&7))))return;var p=k.indexOf(':'),t=p>0?k.slice(0,p):'',id=p>0?k.slice(p+1):k;
          if(!t){S[k]=1;nb++}else if(t==='rg')RG[id]=1;else if(X){if(t==='cw')X.cw.push(id.replace(/^ED_/,''));else if(t==='uc')X.uc.push(id);else if(t==='bc')X.bc.push(id);else if(t==='kc')X.kc[id]=-1}});
        try{localStorage.setItem('ll_chk',JSON.stringify(S));if(Object.keys(RG).length)localStorage.setItem('ll_rgrp',JSON.stringify(RG));if(X)localStorage.setItem('ll_extra',JSON.stringify(X));localStorage.setItem('ll_sync',String(Date.now()))}catch(e){}
        try{document.dispatchEvent(new CustomEvent('llchk',{detail:'save'}))}catch(e){}return nb})}};
  var modal=function(html){var g=document.createElement('div');g.className='sguide';g.innerHTML='<div class="sgc"><button type="button" class="sgx" aria-label="닫기">✕</button>'+html+'</div>';document.body.appendChild(g);
    g.addEventListener('click',function(e){if(e.target===g||e.target.closest('.sgx'))g.remove()});return g};
  var toast=function(t){var d=document.createElement('div');d.className='lltoast';d.innerHTML=t;document.body.appendChild(d);setTimeout(function(){d.classList.add('out')},3800);setTimeout(function(){d.remove()},4400)};
  document.addEventListener('click',function(e){if(e.target.closest('.tqr')){e.preventDefault();sendQR()}});
  // 🔖 독 버튼 (뱀서 페이지 · PC·폰 모두) · 저장 뒤로 체크가 바뀌면 작은 숫자로 "다시 저장" 알림
  var bkb=null,bkBadge=function(){if(!bkb)return;var n=nChk(),bk=null;try{bk=JSON.parse(localStorage.getItem('ll_bk')||'null')}catch(e){}
    var d=bk?n-bk.n:(n>=10?n:0),i=bkb.querySelector('b');i.textContent=d?(d>0?'+'+d:d):'';bkb.title=d?'🔖 저장한 뒤로 체크가 바뀌었어요 · 다시 저장':'🔖 내 체크 저장 · 불러오기'};
  var rs=document.getElementById('dkReco');
  if(rs&&/^\/vs\//.test(location.pathname)){bkb=document.createElement('button');bkb.type='button';bkb.className='dk dk-bk';bkb.innerHTML='🔖<b></b>';rs.parentNode.insertBefore(bkb,rs.nextSibling);
    bkb.addEventListener('click',function(){bookmark()});setTimeout(bkBadge,0);document.addEventListener('llchk',function(){setTimeout(bkBadge,0)})}
  // 📱 폰: 스크롤하는 동안 독을 흐리게 (글자 가림 줄이기 · 11/27 럭키)
  if(matchMedia('(max-width:720px)').matches){var dsT=null;addEventListener('scroll',function(){document.documentElement.classList.add('dscroll');clearTimeout(dsT);dsT=setTimeout(function(){document.documentElement.classList.remove('dscroll')},700)},{passive:true})}
  // 🎁 이번주 무료게임 독 버튼 (11/27 · 사이트 전체 · 새 게임을 아직 안 봤으면 빨간 점 · 누르면 작은 창)
  var mb2=document.getElementById('menuBtn');
  if(mb2&&!document.getElementById('freebox')){var fbB=document.createElement('button');fbB.type='button';fbB.className='dk dk-free';fbB.title='🎁 이번주 무료게임';fbB.innerHTML='🎁<b></b>';mb2.parentNode.insertBefore(fbB,mb2.nextSibling);
    var FJ=null,fload=function(){return FJ?Promise.resolve(FJ):fetch('/data/free.json?v='+VER).then(function(r){return r.json()}).then(function(j){FJ=j;return j})};
    var fstate=function(j){var now=Date.now(),cur=j.games.filter(function(g){return Date.parse(g.start)<=now&&now<Date.parse(g.end)}),nx=j.games.filter(function(g){return now<Date.parse(g.start)});return {now:now,cur:cur,nx:nx}};
    var fdot=function(){fload().then(function(j){var st=fstate(j),seen=+(localStorage.getItem('ll_freeseen')||0),nw=st.cur.some(function(g){return Date.parse(g.start)>seen});fbB.classList.toggle('new',nw)}).catch(function(){})};
    fdot();
    fbB.addEventListener('click',function(){fload().then(function(j){var st=fstate(j);
      var card=function(g,k){var t=k==='cur'?'⏰ '+left(Date.parse(g.end)-st.now)+' 남음':'⏳ '+KST(g.start)+'부터';
        return '<a class="fmini" href="'+g.url+'" target="_blank" rel="noopener"><img src="'+g.img+'" alt="" referrerpolicy="no-referrer"><span><b>'+esc(g.title)+'</b><small>'+t+'</small></span><i>받기 ›</i></a>'};
      modal('<h3>🎁 이번주 무료게임</h3>'+(st.cur.length?'<p class="fmh">🟢 지금 무료 · 받으면 계속 내 것</p>'+st.cur.map(function(g){return card(g,'cur')}).join(''):'<p>지금 무료인 게임이 없어요</p>')+
        (st.nx.length?'<p class="fmh">⏳ 곧 무료</p>'+st.nx.map(function(g){return card(g,'nx')}).join(''):'')+'<p><a class="fgbtn" href="/review/free.html">전체 보기 ›</a></p>');
      try{localStorage.setItem('ll_freeseen',String(Date.now()))}catch(e){}fbB.classList.remove('new')})})}
  // 받는 쪽: 주소에 #s=코드 → 바로 반영 후 주소에서 지움
  if(/[#&]s=/.test(location.hash)){var hc=location.hash;try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
    SYNC.take(hc).then(function(n){toast('📥 저장한 체크를 불러왔어요 · ☑ '+n+'개')}).catch(function(){toast('⚠ 코드가 잘못됐어요')})}
  // 🔖 내 체크 저장 · 불러오기 (11/26 럭키: 모바일 유저가 링크·QR 이미지로 백업 → 링크 누르기 / QR 사진 고르기 / 코드 붙여넣기로 복구)
  var nChk=function(){try{return Object.keys(JSON.parse(localStorage.getItem('ll_chk')||'{}')).length}catch(e){return 0}};
  var loadJS=function(src,name){return window[name]?Promise.resolve(window[name]):new Promise(function(ok,no){var sc=document.createElement('script');sc.src=src+'?v='+VER;sc.onload=function(){ok(window[name])};sc.onerror=no;document.head.appendChild(sc)})};
  var bookmark=function(tab){
    var g=modal('<h3>🔖 내 체크 저장 · 불러오기</h3><div class="bktabs"><button type="button" data-bt="save">💾 저장</button><button type="button" data-bt="load">📥 불러오기</button></div><div class="bkp" data-bt="save"></div><div class="bkp" data-bt="load"></div>');
    var ps=g.querySelector('.bkp[data-bt="save"]'),pl=g.querySelector('.bkp[data-bt="load"]');
    var show=function(t){[].forEach.call(g.querySelectorAll('[data-bt]'),function(e){e.classList.toggle('on',e.dataset.bt===t)})};
    g.querySelector('.bktabs').addEventListener('click',function(e){var b=e.target.closest('[data-bt]');if(b)show(b.dataset.bt)});
    var n=nChk(),bk=null;try{bk=JSON.parse(localStorage.getItem('ll_bk')||'null')}catch(e){}
    if(!n){ps.innerHTML='<p>아직 ☑ 체크한 게 없어요. <a href="/vs/unlocks.html">🔓 해금</a>에서 체크하고 오세요.</p>'}
    else SYNC.make().then(function(r){var url=location.origin+'/vs/unlocks.html#s='+r.code;
      var share=!isPC&&!!navigator.share;
      var qrb='<div class="qrbox"><img alt="체크 저장 QR"></div><div class="bkbtn"><button type="button" class="fgbtn bkcp">🔗 링크 복사</button><button type="button" class="fgbtn bkimg">🖼️ QR 이미지 저장</button></div><p class="note">아이폰은 QR 그림을 꾹 눌러 <b>사진에 저장</b> · 이미지는 다운로드 폴더(갤러리)에 저장</p>';
      // 11/30 럭키: 코드가 주인공 (폰 → 폰은 QR이 헷갈림) · QR · 링크는 접어 두기
      ps.innerHTML='<p>지금 체크 <b>☑ '+r.n+'개</b> 저장 · 폰을 바꾸거나 기록을 지워도 되살릴 수 있음</p>'+
        '<div class="bkcode"><code class="sccode"></code><button type="button" class="fgbtn bkcc">📋 코드 복사</button></div>'+
        '<p class="note">복사한 코드를 <b>메모장</b>이나 카톡 <b>나와의 채팅</b>에 붙여 두기 → 불러올 땐 📥 불러오기 탭에 붙여넣기 · 체크를 더 하면 다시 복사</p>'+
        '<details class="bkmore"><summary>📱 PC ↔ 폰으로 옮길 때 (QR · 링크) ▾</summary>'+(share?'<button type="button" class="bkshare">📤 링크 보내기 <small>카톡 → 나와의 채팅</small></button>':'')+qrb+'<p class="note">PC 화면의 QR은 폰 기본 카메라로 찍으면 바로 들어감 · 링크는 누르기만 하면 불러와짐</p></details>';
      ps.querySelector('.bkcc').onclick=function(e){var bt=e.target;(navigator.clipboard?navigator.clipboard.writeText(r.code):Promise.reject()).then(function(){bt.textContent='✅ 복사됨';done();toast('📋 코드 복사 · 메모장이나 카톡에 붙여 두기')}).catch(function(){bt.textContent='코드를 길게 눌러 복사';var rg=document.createRange();rg.selectNodeContents(ps.querySelector('.sccode'));var sl=getSelection();sl.removeAllRanges();sl.addRange(rg)})};
      if(share)ps.querySelector('.bkshare').onclick=function(){navigator.share({title:"LucKey's Lab 체크 저장",text:"🔖 뱀서 체크 저장 ("+KST(Date.now())+" · ☑ "+r.n+"개) · 누르면 불러와져요",url:url}).then(function(){done();toast('📤 보냈어요')}).catch(function(){})};
      ps.querySelector('.sccode').textContent=r.code;
      var done=function(){try{localStorage.setItem('ll_bk',JSON.stringify({t:Date.now(),n:r.n}))}catch(e){}bkBadge()};
      loadJS('/assets/qrcode.min.js','qrcode').then(function(qrcode){var q=qrcode(0,'M');q.addData(url);q.make();
        var im=new Image();im.onload=function(){var c=document.createElement('canvas'),W=im.width+40,H=im.height+112,dn=new Date(),ds=dn.getFullYear()+'. '+(dn.getMonth()+1)+'. '+dn.getDate()+'.',fn='luckeys-lab-check-'+dn.getFullYear()+'-'+('0'+(dn.getMonth()+1)).slice(-2)+'-'+('0'+dn.getDate()).slice(-2)+'.png';c.width=W;c.height=H;var x=c.getContext('2d');
          x.fillStyle='#fff';x.fillRect(0,0,W,H);x.fillStyle='#1E2346';x.fillRect(0,0,W,46);x.fillStyle='#E6B84F';x.font='bold 17px sans-serif';x.textAlign='center';x.fillText("🔖 LucKey's Lab 체크 저장",W/2,29);
          x.drawImage(im,20,56);x.fillStyle='#1E2346';x.font='bold 22px sans-serif';x.fillText('📅 '+ds,W/2,H-36);x.font='14px sans-serif';x.fillText(KST(Date.now())+' · ☑ '+r.n+'개',W/2,H-12);
          var png=c.toDataURL('image/png');ps.querySelector('.qrbox img').src=png;
          ps.querySelector('.bkimg').onclick=function(){c.toBlob(function(bl){var f=new File([bl],fn,{type:'image/png'});
            var a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download=fn;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(a.href)},4000);done();toast('🖼️ '+fn+' 저장')})}};
        im.src=q.createDataURL(6,2)});
      ps.querySelector('.bkcp').onclick=function(e){var b=e.target;(navigator.clipboard?navigator.clipboard.writeText(url):Promise.reject()).then(function(){b.textContent='✅ 복사됨 · 카톡 나에게 붙여넣기';done()}).catch(function(){b.textContent='코드를 길게 눌러 복사'})}});
    var last=+(localStorage.getItem('ll_sync')||0);
    pl.innerHTML='<p>저장해 둔 코드로 불러오기 · <b>지금 체크는 불러온 걸로 바뀜</b></p><div class="bkcode"><input class="scin" placeholder="📋 코드 붙여넣기 (링크도 OK)" autocomplete="off"><button type="button" class="fgbtn scgo">📥 불러오기</button></div>'+'<details class="bkmore"><summary>📱 QR 이미지 · 링크로 저장했으면 ▾</summary><ol class="bkol"><li><b>🔗 링크</b> → 그 링크를 누르면 끝</li><li><b>🖼️ QR 이미지</b> → <label class="fgbtn bkpick">QR 사진 고르기<input type="file" accept="image/*" hidden></label><br><small>갤러리에서 저장한 QR 사진 고르기 · 카메라는 안 씀</small></li></ol></details>'+
      '<p class="note">'+(last?'마지막으로 불러온 때: '+KST(last):'아직 불러온 적 없어요')+(bk?' · 마지막 저장: '+KST(bk.t)+' (☑ '+bk.n+'개)':'')+'</p><p class="bkmsg"></p>'+'<div class="bkrst"><button type="button" class="bkrb">🗑️ 내 체크 초기화</button><small>체크 · 세이브 표시 · 추천 범위를 처음 상태로 · 지우기 전에 💾 저장 탭에서 링크를 보내 두면 되살릴 수 있어요</small></div>';
    var msg=pl.querySelector('.bkmsg'),take=function(v){SYNC.take(v).then(function(n){g.remove();toast('📥 불러왔어요 · ☑ '+n+'개');bkBadge()}).catch(function(){msg.textContent='⚠ 코드를 못 읽었어요'})};
    pl.querySelector('.scgo').onclick=function(){var v=pl.querySelector('.scin').value;if(v)take(v)};
    var rb=pl.querySelector('.bkrb');rb.onclick=function(){if(!rb.classList.contains('arm')){rb.classList.add('arm');rb.textContent='⚠ 정말 지울까요? 한 번 더 누르면 지워져요';setTimeout(function(){if(rb.isConnected){rb.classList.remove('arm');rb.textContent='🗑️ 내 체크 초기화'}},5000);return}
      ['ll_chk','ll_extra','ll_bk','ll_sync','ll_saveinfo','ll_savemod','ll_rgrp'].forEach(function(k){try{localStorage.removeItem(k)}catch(e){}});
      g.remove();toast('🗑️ 초기화했어요 · 처음 상태예요');try{document.dispatchEvent(new CustomEvent('llchk',{detail:'save'}))}catch(e){}setTimeout(function(){location.reload()},900)};
    pl.querySelector('.bkpick input').onchange=function(e){var f=e.target.files[0];e.target.value='';if(!f)return;msg.textContent='⏳ 사진 읽는 중…';
      loadJS('/assets/jsqr.min.js','jsQR').then(function(jsQR){var im=new Image();im.onload=function(){var sc=Math.min(1,1600/Math.max(im.width,im.height)),c=document.createElement('canvas');c.width=im.width*sc;c.height=im.height*sc;
        var x=c.getContext('2d');x.drawImage(im,0,0,c.width,c.height);var d=x.getImageData(0,0,c.width,c.height),q=jsQR(d.data,c.width,c.height);URL.revokeObjectURL(im.src);
        if(q&&/[#&]s=/.test(q.data))take(q.data);else msg.textContent='⚠ 이 사진에서 저장 QR을 못 찾았어요'};im.src=URL.createObjectURL(f)}).catch(function(){msg.textContent='⚠ 읽기 실패'})};
    show(tab||(n?'save':'load'))};
  var sendQR=function(){bookmark('save')};
  // 🔄 지도 일반/인버스 토글 (인버스 = 180° 회전) · ?inv=1 로 들어오면 인버스로
  var isw=document.querySelector('.invsw');
  if(isw){var setInv=function(v){document.documentElement.classList.toggle('inv',v);[].forEach.call(isw.querySelectorAll('[data-inv]'),function(b){b.classList.toggle('on',(b.dataset.inv==='1')===v)});try{localStorage.setItem('ll_inv',v?'1':'0')}catch(e){}};
    var q=/[?&]inv=1/.test(location.search),st=false;try{st=localStorage.getItem('ll_inv')==='1'}catch(e){}
    setInv(q||st);isw.addEventListener('click',function(e){var b=e.target.closest('[data-inv]');if(b)setInv(b.dataset.inv==='1')})}
  // 지도 크게 보기 (⛶ 또는 빈 곳 탭)
  [].forEach.call(document.querySelectorAll('.map'),function(m){
    function tog(on){m.classList.toggle('full',on);document.body.classList.toggle('noscroll',on)}
    m.querySelector('.mfull').addEventListener('click',function(e){e.stopPropagation();tog(!m.classList.contains('full'))});
    m.addEventListener('click',function(e){if(e.target.closest('.pin'))return;if(m.classList.contains('full')&&!e.target.closest('.mi'))tog(false);else if(!m.classList.contains('full')&&e.target.tagName==='IMG')tog(true)});
    document.addEventListener('keydown',function(e){if(e.key==='Escape')tog(false)});
    m.querySelectorAll('a.pin').forEach(function(a){a.addEventListener('click',function(){tog(false)})});
  });
  // 검색
  var q=document.getElementById('sq'),res=document.getElementById('sres');
  var PAGES=[['해금 (본편 + DLC)','/vs/unlocks.html'],['비밀 (본편 + DLC)','/vs/secrets.html'],['디오라마 캐릭터','/vs/ed/chars.html'],['에메랄드 디오라마','/vs/ed/'],['에메랄드 디오라마 지도','/vs/ed/map.html'],['본편 진화 조합','/vs/evo.html'],['뱀파이어 서바이벌','/vs/'],['전체 글','/all.html']];
  var sb=document.getElementById('searchBtn');if(sb&&q)sb.addEventListener('click',function(){setTimeout(function(){q.focus()},150)});
  if(q)q.addEventListener('input',function(){var v=q.value.trim().replace(/\s/g,'');if(!v){res.innerHTML='';return}
    load().then(function(I){var out=[];PAGES.forEach(function(p){if(p[0].replace(/\s/g,'').indexOf(v)>=0)out.push('<a href="'+p[1]+'">📄 '+esc(p[0])+'</a>')});
      Object.keys(I).forEach(function(k){var it=I[k];if(out.length<30&&it.n.replace(/\s/g,'').indexOf(v)>=0)out.push('<span class="pop" data-pop="'+k+'">'+(it.i?'<img class="ic" src="'+it.i+'" alt="">':'')+esc(it.n)+'<small>'+esc(it.t)+'</small></span>')});
      res.innerHTML=out.join('')||'<span>찾는 게 없어요</span>'})});
})();

// 🗺️ 본편 지도 크게 보기 (11/29)
document.addEventListener('click',function(e){var b=e.target.closest('.bmfull');if(!b)return;var w=b.closest('.bmw');var on=!w.classList.contains('full');w.classList.toggle('full',on);b.textContent=on?'✕':'⛶';document.documentElement.style.overflow=on?'hidden':''});

// 🧭 형태 있는 맵: 아이콘 누르면 시작→목표 길 (11/29)
document.addEventListener('click',function(e){var p=e.target.closest('.bpin[data-r]');if(!p)return;var w=p.closest('.bmin'),id='r-'+p.dataset.r,on=w.querySelector('polyline.on');[].forEach.call(w.querySelectorAll('polyline.on'),function(x){x.classList.remove('on')});var t=document.getElementById(id);if(t&&(!on||on.id!==id))t.classList.add('on')});

// 🗺️ #m-맵 으로 들어오면 그 지도를 화면 가운데로 · 위쪽 지도가 늦게 떠도 다시 맞춤 (11/29)
(function(){var go=function(){var h=location.hash.slice(1);if(h.indexOf('m-')!==0)return;var el=document.getElementById(h);if(!el)return;var dt=el.closest('details');if(dt)dt.open=true;
  var t=el.querySelector('.bmbg');if(t)t.loading='eager';var stop=false,fit=function(){if(!stop)(el.querySelector('.bmw')||el).scrollIntoView({block:'center'})};
  ['wheel','touchstart','keydown','mousedown'].forEach(function(e){addEventListener(e,function(){stop=true},{once:true,passive:true})});
  setTimeout(fit,50);[].forEach.call(document.querySelectorAll('.bmbg'),function(i){if(!i.complete)i.addEventListener('load',fit)});setTimeout(function(){stop=true},6000)};
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',go);else go();addEventListener('hashchange',go)})();

// 🔄 반전 지도 = 180도 회전 (11/29 · 기본은 늘 기본 방향 · 누르면 반전 · 반전 상태에선 ⬆️ 기본)
document.addEventListener('click',function(e){var b=e.target.closest('.bminv');if(!b)return;var w=b.closest('.bmw')||b.closest('.zone')||b.closest('.map'),on=!w.classList.contains('inv');w.classList.toggle('inv',on);b.textContent=on?'⬆️ 기본':'🔄 반전'});
// 🦇 캐슬바니아 지도 단계 버튼 (11/30)
document.addEventListener('click',function(e){var b=e.target.closest('.cvf');if(!b)return;var m=b.closest('.cvm');m.dataset.f=b.dataset.f;[].forEach.call(m.querySelectorAll('.cvf'),function(x){x.classList.toggle('on',x===b)})});
// 🔍 지도 확대 · 끌어서 이동 (11/30 · 전체 지도 공통) · 아이콘 크기는 그대로
(function(){
  var MAX=6;
  function setup(o){
    var inner=o.querySelector(':scope > .bmin, :scope > .mi');if(!inner||o.dataset.pz)return;o.dataset.pz=1;
    var pz=document.createElement('div');pz.className='pz';o.insertBefore(pz,inner);pz.appendChild(inner);
    var bar=document.createElement('div');bar.className='pzb';bar.innerHTML='<button type="button" data-z="in" aria-label="확대">➕</button><button type="button" data-z="out" aria-label="축소">➖</button><button type="button" data-z="0" aria-label="원래 크기">⟲</button>';o.appendChild(bar);
    var z=1,tx=0,ty=0,P={},moved=0,last=null;
    function clamp(){var w=pz.offsetWidth,h=pz.offsetHeight;tx=Math.min(0,Math.max(w-w*z,tx));ty=Math.min(0,Math.max(h-h*z,ty))}
    function apply(){clamp();pz.style.transform=z>1?'translate('+tx+'px,'+ty+'px) scale('+z+')':'';pz.style.setProperty('--ipz',Math.min(1+0.35*(z-1),1.8)/z);o.classList.toggle('pzon',z>1)}
    function zoomAt(nz,cx,cy){nz=Math.max(1,Math.min(MAX,nz));var r=pz.getBoundingClientRect(),px=cx-r.left+0,py=cy-r.top;   // 화면 점 기준 확대
      var lx=(px)/z,ly=(py)/z;tx=tx+lx*z-lx*nz;ty=ty+ly*z-ly*nz;z=nz;if(z===1){tx=ty=0}apply()}
    function ctr(){var r=pz.getBoundingClientRect();return [r.left+r.width/2,r.top+r.height/2]}
    bar.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;e.stopPropagation();var c=ctr(),v=b.dataset.z;
      if(v==='0'){z=1;tx=ty=0;apply()}else zoomAt(v==='in'?z*1.6:z/1.6,c[0],c[1])});
    o.addEventListener('wheel',function(e){if(!(e.ctrlKey||o.classList.contains('full')||z>1))return;e.preventDefault();zoomAt(z*(e.deltaY<0?1.25:0.8),e.clientX,e.clientY)},{passive:false});
    pz.addEventListener('pointerdown',function(e){P[e.pointerId]=[e.clientX,e.clientY];moved=0;last=null});pz.addEventListener('dragstart',function(e){e.preventDefault()});
    pz.addEventListener('pointermove',function(e){if(!P[e.pointerId])return;var ids=Object.keys(P),prev=P[e.pointerId];P[e.pointerId]=[e.clientX,e.clientY];
      if(ids.length===2){var a=P[ids[0]],b=P[ids[1]],d=Math.hypot(a[0]-b[0],a[1]-b[1]),mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2;
        if(last){zoomAt(z*d/last.d,mx,my);tx+=mx-last.mx;ty+=my-last.my;apply()}last={d:d,mx:mx,my:my};moved=99;e.preventDefault()}
      else if(ids.length===1&&z>1){var dx=e.clientX-prev[0],dy=e.clientY-prev[1];moved+=Math.abs(dx)+Math.abs(dy);if(moved>6&&!pz.hasPointerCapture(e.pointerId)){try{pz.setPointerCapture(e.pointerId)}catch(x){}}tx+=dx;ty+=dy;apply();e.preventDefault()}});
    function up(e){delete P[e.pointerId];last=null}
    pz.addEventListener('pointerup',up);pz.addEventListener('pointercancel',up);
    pz.addEventListener('click',function(e){if(moved>6){e.stopPropagation();e.preventDefault();moved=0}},true);   // 끌다가 아이콘 눌리는 것 막기
    pz.addEventListener('dblclick',function(e){if(z>1){z=1;tx=ty=0;apply()}else zoomAt(2.5,e.clientX,e.clientY)});
    window.addEventListener('resize',function(){z=1;tx=ty=0;apply()});
    apply();
  }
  function all(){[].forEach.call(document.querySelectorAll('.bmw,.map'),setup)}
  if(document.readyState!=='loading')all();else document.addEventListener('DOMContentLoaded',all);
})();
// 🧭 캐슬바니아 길 안내 (11/30) · ◀▶ 또는 보스 목록 번호
(function(){
  function show(m,n){var bar=m.querySelector('.cvr');if(!bar)return;var rs=[].map.call(m.querySelectorAll('.brt polyline'),function(p){return +p.id.replace('r-cv-','')});var mx=Math.max.apply(null,rs);
    n=Math.max(0,Math.min(mx,n));bar.dataset.n=n;[].forEach.call(m.querySelectorAll('.brt polyline'),function(p){p.classList.toggle('on',+p.id.replace('r-cv-','')===n)});
    [].forEach.call(m.querySelectorAll('.cboss'),function(b){var k=+(b.querySelector('b')||{}).textContent;b.classList.toggle('rgo',k===n)});
    var li=m.querySelector('.cvb li[data-rt="'+n+'"]'),nm=li?li.querySelector('.pop').textContent:'';
    var pl=m.querySelector('#r-cv-'+n);bar.querySelector('.cvrl').textContent=n?('🌀 '+(pl&&pl.dataset.from||'')+' → #'+n+' '+nm):'🧭 길 안내 · ▶를 누르면 #1부터'}
  document.addEventListener('click',function(e){var b=e.target.closest('.cvrp,.cvrn');if(b){var m=b.closest('.cvm'),n=+m.querySelector('.cvr').dataset.n;show(m,n+(b.classList.contains('cvrn')?1:-1));return}
    var c=e.target.closest('.cvb li[data-rt] .cbn');if(c){var m2=c.closest('.cvm');show(m2,+c.closest('li').dataset.rt);m2.querySelector('.bmw').scrollIntoView({behavior:'smooth',block:'center'})}});
})();
