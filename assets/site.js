/* 1/2 제이: 🔄 따라다니는 갱신 버튼 (해금 페이지) · 체크하면 나타남 · 누르면 정리하고 사라짐 · 보던 자리 그대로 */
window.LLREF=function(rowSel,run){var P={},b=document.createElement('button');b.type='button';b.className='reffab';b.hidden=true;document.body.appendChild(b);
  function draw(){var n=Object.keys(P).length;b.hidden=!n;b.innerHTML='🔄 갱신 <b>'+n+'</b>'}
  function go(){var R=[].slice.call(document.querySelectorAll(rowSel)).filter(function(r){return r.getClientRects().length&&r.getBoundingClientRect().bottom>90}),T=R.map(function(r){return r.getBoundingClientRect().top});
    run();P={};draw();for(var i=0;i<R.length;i++)if(R[i].getClientRects().length){scrollBy(0,R[i].getBoundingClientRect().top-T[i]);break}}
  b.addEventListener('click',function(e){e.stopPropagation();go()});
  return {tick:function(k){if(P[k])delete P[k];else P[k]=1;draw()},clear:function(){P={};draw()},go:go}};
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
    if(it.b25){var B=it.b25;   /* ⏱ 12/25 제이: 25분 보스 카드 */
      return '<div class="b25k"><span class="ty">'+esc(it.t)+'</span><img class="b25i" src="'+it.i+'" alt=""><b class="b25n">'+esc(it.n)+'</b>'+(B.tm===''?'':'<div class="b25t">'+(B.tm||'⏱ 25:00 등장')+'</div>')+'<table class="evt">'+
        '<tr><th>📍 스테이지</th><td>'+esc(B.st)+'</td></tr>'+(B.hp?'<tr><th>❤️ 체력</th><td>'+esc(B.hp)+'</td></tr>':'')+(B.im.length?'<tr><th>🛡️ 안 통함</th><td>'+B.im.map(esc).join(' · ')+'</td></tr>':'')+(B.tip?'<tr><th>💡 공략</th><td>'+esc(B.tip)+'</td></tr>':'')+
        '</table><a class="go" href="'+B.l+'">우화집 →</a></div>'}
    var h='<span class="ty">'+esc(it.t)+'</span><b>'+(it.i?'<img class="ic big" src="'+it.i+'" alt="">':'')+esc(it.n)+'</b>'+(it.fn?'<div class="fn">'+esc(it.fn)+'</div>':'')+'<div class="dsc">'+lk(it.d,self)+'</div>';
    if(it.cbx){   // 12/9 제이: 캐슬 지도 보스 = 드랍템 · 해금만
      var cb=it.cbx,t='',dl=(cb.dr||[]).filter(function(k){return ITEMS[k]});
      t+='<tr><th>드랍</th><td>'+(dl.length?dl.map(function(k){var d=ITEMS[k];return '<span class="pop in" data-pop="'+k+'">'+(d.i?'<img class="ic" src="'+d.i+'" alt="">':'')+esc(d.n)+'</span>'}).join('<br>'):'없음')+'</td></tr>';
      t+='<tr><th>해금</th><td>'+(cb.ul.length?cb.ul.map(function(u){return '<a href="'+u[1]+'">'+esc(u[0])+'</a>'}).join('<br>'):'없음')+'</td></tr>';
      return h.replace(/<div class="dsc">[\s\S]*?<\/div>/,'')+'<table class="evt">'+t+'</table>'+(it.mi&&!/\/map\.html/.test(location.pathname)/* 12/20 제이: 지도 페이지에선 가는 길 X (중복) */?'<div class="mi">📍 '+(it.mz!=null?it.mz+'구역 · ':'')+'가는 길 (가까운 포탈에서)<img src="'+it.mi+'" alt="가는 길" onload="var b=document.getElementById(\'popbox\'),r=b&&b.getBoundingClientRect();if(r&&r.bottom>innerHeight-8)b.style.top=Math.max(8,innerHeight-8-r.height)+\'px\'"></div>':'')}   // 12/19 제이: 보스 팝업에 가는 길 그림
    if(it.evx){   /* 12/21 제이: 디오라마 스킬도 캐슬 표 (진화 · 시작 캐릭터 · 얻는 법 · 해금 방법) */
      if(it.p&&it.g==='ED'&&!/요구|학습|최대치/.test(it.p))h+='<div class="tip">'+lk(it.p,self)+'</div>';
      h+='<table class="evt">'+(it.evx.length?'<tr><th>진화</th><td>'+it.evx.map(function(x){return '<div class="er">'+x+'</div>'}).join('')+'</td></tr>':'')+(it.scx?'<tr><th>시작 캐릭터</th><td>'+it.scx+'</td></tr>':scsRow(it))/* 12/21 제이: 시작 캐릭터 칸 하나만 */+(it.dro?'<tr><th>얻는 법</th><td>'+it.dro.join('<br>')+'</td></tr>':'')+unl(it)+'</table>';return h}   // 12/9 손으로 적은 진화 (알루카드 쉴드)
    if(it.hx&&!it.ev){h+='<table class="evt">'+scsRow(it)+unl(it)+'</table>';return h}
    if(it.ev){   // 12/8 럭키: 진화 템 = 설명 + 아래 표(진화 · 해금 방법)만
      var ic=function(k){var x=ITEMS&&ITEMS[k];if(!x)return esc(k);return '<span class="pop in" data-pop="'+k+'">'+(x.i?'<img class="ic" src="'+x.i+'" alt="">':'')+esc(x.n)+'</span>'};
      var DE={ms:'🌙',fs:'🌊',em:'🚀',og:'🔫',cv:'🦇',ac:'🏛️',bm:'🌕'},rows=it.ev.filter(function(r){return !r[2]||hasG(r[2])}).map(function(r){return '<div class="er">'+(r[2]?DE[r[2]]+' ':'')+r[0].map(ic).join(' + ')+' = '+ic(r[1])+'</div>'}).join('');
      
      if(it.tipx)h+='<div class="tip">'+esc(it.tipx)+'</div>';   /* 12/26 제이: 외부 방해자 만렙 */
      h+='<table class="evt"><tr><th>진화</th><td>'+rows+'</td></tr>'+scsRow(it)+unl(it)+'</table>';return h}
    if(it.cs){   // 12/17 제이: 캐릭터 카드 능력치 (본편 + DLC · 기본값과 다른 것만)
      var CSN={maxHp:['❤️','체력'],armor:['🛡️','방어력'],regen:['💗','회복'],moveSpeed:['👟','이동 속도'],power:['💪','힘'],area:['📐','범위'],speed:['💨','투사체 속도'],duration:['⏳','지속시간'],amount:['🔢','투사체 수'],cooldown:['⏱️','쿨타임'],luck:['🍀','행운'],growth:['📈','성장'],greed:['💰','탐욕'],curse:['💀','저주'],magnet:['🧲','자석'],revivals:['💫','부활'],rerolls:['🔄','새로고침'],skips:['⏭️','건너뛰기'],banish:['🚫','추방'],charm:['💘','매혹'],shields:['🛡','보호막'],defang:['🦷','무력화']};
      var PCT={moveSpeed:1,power:1,area:1,speed:1,duration:1,cooldown:1,luck:1,growth:1,greed:1,curse:1};
      var fm=function(f,v){if(PCT[f]){var d=Math.round((v-1)*100);return f==='moveSpeed'&&!d?'100%':(d>0?'+':'')+d+'%'}if(f==='magnet')return '+'+v;if(f==='regen')return '+'+v;return (f==='maxHp'?'':(v>0?'+':''))+v};
      var cs=Object.keys(CSN).filter(function(f){return f in it.cs}).map(function(f){return '<span class="cst">'+CSN[f][0]+' '+CSN[f][1]+' <b>'+fm(f,it.cs[f])+'</b></span>'});
      if(it.d)h=h.replace('<div class="dsc">','<div class="dsc"><b class="cab">⭐ 고유 능력</b> ');if(cs.length)h+='<div class="csl">'+cs.join('')+'</div>'}
    if(it.p)h+='<div class="tip">'+lk(it.p,self)+'</div>';
    if(it.skx){   /* 12/21 제이: 시작 스킬 = 스킨 그림 → 스킬 아이콘 · 👥 같이 다님 · 🧍 솔로 가능 */
      var tr='<tr><th>시작 스킬</th><td>'+it.skx.map(function(x){return '<div class="skx"><img class="skimg" src="'+x[0]+'" alt="'+esc(x[1])+'" title="'+esc(x[1])+'"><span class="skn">'+esc(x[1])+'</span> → '+chip(x[2])+'</div>'}).join('')+'</td></tr>';
      if(it.tmx&&ITEMS[it.tmx[0]])tr+='<tr><th>👥 같이 다님</th><td><div class="skx">'+chip(it.tmx[0])+(it.tmx[1]?' → '+chip(it.tmx[1]):'')+'</div></td></tr>';
      h+='<table class="evt">'+tr+'</table>'+(it.solo?'<div class="solo">🧍 솔로 가능</div>':'')}
    else     if(it.sw&&ITEMS[it.sw]){var er=evRows(it.sw);h+='<table class="evt"><tr><th>시작 스킬</th><td>'+chip(it.sw)+'</td></tr>'+(er?'<tr><th>진화</th><td>'+er+'</td></tr>':'')+'</table>'}
    else if(it.s)h+='<div class="ev">'+(it.si?'<img class="ic" src="'+it.si+'" alt="">':'🗡️ ')+'시작 스킬: '+lk(it.s,self)+'</div>';
    if(!it.sw&&it.scs&&it.scs.length)h+='<table class="evt">'+scsRow(it)+'</table>';
    if(it.e)h+='<div class="ev">✨ 진화: '+lk(it.e,self)+'</div>';
    if(it.f)h+='<div class="ev">⬅ 재료: '+it.f.map(function(x){return lk(x,self)}).join(' / ')+'</div>';
    var uu=(it.u||[]).filter(function(x){return !(it.e&&it.e.indexOf(x)>=0)});if(uu.length)h+='<div class="ev">🔗 이걸로 진화: '+uu.map(function(x){return lk(x,self)}).join(' · ')+'</div>';
    if(it.aw&&it.aw.length)h+='<div class="aw"><span class="awl">적용 스킬 '+it.aw.length+'</span>'+it.aw.map(function(k){var x=ITEMS[k];return x?'<span class="pop" data-pop="'+k+'" title="'+esc(x.n)+'">'+(x.i?'<img class="ic" src="'+x.i+'" alt="'+esc(x.n)+'">':esc(x.n))+'</span>':''}).join('')+'</div>';   // 12/18 제이: 아르카나 적용 스킬 (게임처럼 아이콘 줄)
    if(it.sk&&it.sk.length&&!it.skx)h+='<div class="ev">👕 스킨: '+it.sk.map(esc).join(' · ')+'</div>';
    if(it.skw&&it.skw.length&&!it.skx)h+='<div class="ev">👕 스킨별 시작 스킬: '+it.skw.map(function(x){return (x[1]?'<img class="ic" src="'+x[1]+'" alt="">':'')+esc(x[0])}).join(' · ')+'</div>';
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
      ks.forEach(function(k,i){if(I['DW_'+k])k='DW_'+k;/* 12/20 제이: 아이템 하나에 카드 하나 (옛 간단 카드 X) */var it=I[k];if(!it)return;main+=(main?'<hr>':'')+card(it,k);sd+=side(it)});
      if(!main)return;var wide=hover&&innerWidth>=640&&sd;main='<button type="button" class="pbx" aria-label="닫기">✕</button>'+main;
      box.className=wide?'two':'';
      box.innerHTML=wide?'<div class="col">'+main+'</div><div class="col sidecol">'+sd+'</div>':main+(sd?'<details class="bdx"><summary>📖 우화집 보기</summary>'+sd+'</details>':'');
      box.style.display='flex';
      if(keep){box.style.left=keep.l;box.style.top=keep.t;cur=box;return}
      var r=el.getBoundingClientRect(),w=box.offsetWidth,h=box.offsetHeight,x,y,pin=el.classList.contains('pin');
      if(pin){x=r.right+10;if(x+w>innerWidth-8)x=r.left-w-10;if(x<8){x=Math.max(8,Math.min(r.left,innerWidth-w-8));y=r.bottom+22}else y=r.top+r.height/2-h/2}
      else{x=Math.max(8,Math.min(r.left,innerWidth-w-8));y=r.bottom+6;if(y+h>innerHeight-8)y=r.top-h-6}
      y=Math.max(8,Math.min(y,innerHeight-h-8));box.style.left=x+'px';box.style.top=y+'px';cur=el})}
  var pin=false;   // 12/17 제이: 눌러서 연 팝업은 마우스가 지나가도 안 바뀜 (✕ · 바깥 누르기 · Esc로 닫기)
  function hide(){clearTimeout(tShow);box.style.display='none';cur=null;pin=false}
  document.addEventListener('keydown',function(e){if(e.key==='Escape')hide()});
  box.addEventListener('click',function(e){if(e.target.closest('.pbx')){e.stopPropagation();hide()}});
  document.addEventListener('click',function(e){var pc=e.target.closest('[data-popc]');   // 12/17 제이: 캐릭터 타일 = 팝업 먼저 (자세히 → 페이지)
    var _ia=e.target.closest('a');if(pc&&_ia&&_ia!==pc&&pc.contains(_ia))pc=null;   // 타일 안 해금 링크는 그대로 이동
    if(pc&&!e.target.closest('[data-pop]')&&!box.contains(e.target)){e.preventDefault();e.stopPropagation();if(cur===pc){hide();return}clearTimeout(tShow);clearTimeout(tHide);load().then(function(I){if(I[pc.dataset.popc]){show(pc,pc.dataset.popc);pin=true}else location.href=pc.href});return}
    var el=e.target.closest('[data-pop]');
    if(el){e.preventDefault();e.stopPropagation();if(cur===el&&pin)hide();else{clearTimeout(tShow);clearTimeout(tHide);show(el,el.dataset.pop);pin=true}return}
    if(!box.contains(e.target))hide()});
  if(hover){
    document.addEventListener('mouseover',function(e){var el=e.target.closest('[data-pop]');
      if(box.contains(e.target)){clearTimeout(tHide);return}
      if(pin||!el)return;clearTimeout(tHide);if(el===cur)return;clearTimeout(tShow);tShow=setTimeout(function(){show(el,el.dataset.pop)},150)});
    document.addEventListener('mouseout',function(e){var to=e.relatedTarget;if(pin)return;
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
    [].forEach.call(CP.querySelectorAll('.cpt'),function(p){var b=CP.querySelector('.cpt-b[data-tab="'+p.dataset.tab+'"] .cn'),t='',its=p.querySelector('details.ul')?[]:p.querySelectorAll('[data-col],[data-kill],[data-ch],[data-evo]');
      if(its.length){var kl=p.querySelector('[data-kill]');t=(X||(C&&!kl))?p.querySelectorAll('.sok').length+' / '+its.length:''+its.length}
      else{var a=0,n=0;[].forEach.call(p.querySelectorAll('.ul'),function(r){if(r.classList.contains('lock'))return;n++;if(r.classList.contains('done'))a++});if(n)t=a+' / '+n}
      if(b)b.textContent=t;if(p.classList.contains('on')){var c=CP.querySelector('.cpc'),pb=CP.querySelector('#pbar');
        if(pb){   // 12/6 럭키: 해금 페이지 = 위 제목 줄엔 전체(작게) · 막대는 지금 칸
          var pt=CP.querySelector('#ptxt'),m=/(\d+) \/ (\d+)/.exec(t);if(pt)pt.textContent=t;if(m)pb.style.width=(+m[1]/(+m[2]||1)*100)+'%';
          if(c){c.classList.add('all');c.textContent=window.LLALL?'전체 '+window.LLALL:''}
          }
        else if(c)c.textContent=t}})}
  if(CP){var tabs=[].slice.call(CP.querySelectorAll('.cpt-b[data-tab]')),pans=[].slice.call(CP.querySelectorAll('.cpt'));
    var act=function(k,save){var b=tabs.filter(function(x){return x.dataset.tab===k})[0];if(!b)return false;
      tabs.forEach(function(x){x.classList.toggle('on',x===b)});pans.forEach(function(p){p.classList.toggle('on',p.dataset.tab===k)});
      var p=CP.querySelector('.cpt[data-tab="'+k+'"]');CP.querySelector('.cpn').textContent=p?'· '+p.dataset.lb:'';CP.style.setProperty('--tc',b.style.getPropertyValue('--tc'));
      var sd=b.parentNode;if(sd.scrollWidth>sd.clientWidth)sd.scrollLeft=b.offsetLeft-sd.clientWidth/2+b.offsetWidth/2;
      if(save){try{localStorage.setItem(('ll_tab'+((CP&&CP.dataset.tk)||'')),k)}catch(e){}}cpCount();return true};
    var fromHash=function(){var h=decodeURIComponent(location.hash.slice(1)).replace(/^(sec|sp)-/,'');if(!h)return false;if(act(h,true))return true;
      var el=document.getElementById(h)||document.querySelector('[data-id="'+h+'"]'),p=el&&el.closest('.cpt');if(p){act(p.dataset.tab,true);return true}return false};
    if(!fromHash()){var st=null;try{st=localStorage.getItem(('ll_tab'+((CP&&CP.dataset.tk)||'')))}catch(e){}if(!(st&&act(st)))act(tabs[0].dataset.tab)}
    addEventListener('hashchange',fromHash);
    tabs.forEach(function(b){b.addEventListener('click',function(e){e.preventDefault();act(b.dataset.tab,true);try{history.replaceState(null,'','#'+b.dataset.tab)}catch(x){}
      var r=CP.getBoundingClientRect();if(r.top<0)scrollTo({top:scrollY+r.top-56})})});
    document.addEventListener('llchk',function(){setTimeout(cpCount,0)});document.addEventListener('advmark',function(){setTimeout(cpCount,0)})}
  // 해금 체크 + 진행률 + 거르기
  var list=document.getElementById('ulist');
  if(list){
    var KEY='ll_chk',S={};try{S=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
    var rows=[].slice.call(list.querySelectorAll('.ul'));var fT='',fG='',fS='',only=false,LOCK=list.dataset.lock==='1',showL=false,lb=null;
    if(LOCK){lb=document.createElement('button');lb.type='button';lb.className='lockbtn';list.appendChild(lb);   /* 1/2 제이: PC에서 왼쪽 탭 밑에 찌그러져 있던 것 → 목록 바로 아래 · 지금 보는 칸 것만 셈 */
      lb.addEventListener('click',function(){showL=!showL;apply();if(showL){var f=cursec();f=f&&[].filter.call(f.querySelectorAll('.ul.lock'),function(x){return x.getClientRects().length})[0];if(f)f.scrollIntoView({block:'center'})}});
      addEventListener('hashchange',function(){setTimeout(lbl,0)});document.addEventListener('click',function(e){if(e.target.closest('.cpt-b,.fbar button'))setTimeout(lbl,0)})}
    function cursec(){return list.querySelector('.sec.cpt.on')||list}
    function lbl(){if(!lb)return;var n=[].filter.call(cursec().querySelectorAll('.ul.lock'),function(x){return !fG||!x.dataset.grp||x.dataset.grp===fG}).length;lb.style.display=n?'':'none';lb.innerHTML=showL?'🔓 숨은 해금 다시 접기':'🔒 <b>아직 안 열린 해금 '+n+'개</b> · 눌러서 보기<small>먼저 할 해금을 체크하면 저절로 나타납니다</small>'}
    /* 잠긴 줄 = 먼저 할 것 한 줄 (펼쳐 봤을 때만) */
    function lkw(){[].forEach.call(list.querySelectorAll('.ul .lkw'),function(x){x.remove()});if(!showL)return;[].forEach.call(list.querySelectorAll('.ul.lock'),function(r){var g=(r.dataset.need||'').split(';').filter(function(g){return !g.split('|').some(function(k){return S[k]})})[0];if(!g)return;var q=list.querySelector('.ul[data-id="'+g.split('|')[0]+'"]'),tt=q&&q.querySelector('.tt'),h=r.querySelector('.tt');if(!tt||!h)return;
      var c=tt.cloneNode(true);[].forEach.call(c.querySelectorAll('.lkw,.oyk,.tfix,.nbadge'),function(x){x.remove()});var s=document.createElement('small');s.className='lkw';s.textContent='↳ 먼저: '+c.textContent.trim();h.appendChild(s)})}
    // 게임처럼: 먼저 필요한 해금(캐릭터·스테이지·유물)이 체크돼야 줄이 보임 · need = "a|b;c" (|는 또는, ;는 그리고)
    function locked(r){var nd=r.dataset.need;if(!LOCK||!nd)return false;return nd.split(';').some(function(g){return !g.split('|').some(function(k){return S[k]})})}
    function apply(soft){var n=0,nl=0;/* 1/2 제이: soft = 체크만 (저장 · 숫자) · 숨기기 · 정리는 🔄 갱신 */rows.forEach(function(r){var d=!!S[r.dataset.id];if(d)n++;r.classList.toggle('done',d);if(soft===true)return;
        var lk=locked(r)&&!d;if(lk)nl++;r.classList.toggle('lock',lk);
        var h=(fT&&r.dataset.type!==fT)||(fG&&r.dataset.grp&&r.dataset.grp!==fG)||(fS&&r.dataset.scope!==fS)||(only&&d)||(lk&&!showL);r.classList.toggle('hide',h)});
      [].forEach.call(list.querySelectorAll('.sec'),function(sec){var a=0,b=0;[].forEach.call(sec.querySelectorAll('.ul'),function(r){if(!r.classList.contains('lock'))b++;if(r.classList.contains('done'))a++});
        var sc=sec.querySelector('.sc');if(sc)sc.textContent=a+' / '+b});cpCount();
      try{document.dispatchEvent(new CustomEvent('llchk',{detail:soft===true?'mark':'list'}))}catch(e){}
      if(lb&&soft!==true){lbl();lkw()}
      var pt=document.getElementById('ptxt'),pb=document.getElementById('pbar');window.LLALL=n+' / '+rows.length;
      if(pb&&pb.closest('.cp')){var cc=document.querySelector('.cp .cpc');if(cc){cc.classList.add('all');cc.textContent='전체 '+window.LLALL}}
      else{if(pt)pt.textContent=n+' / '+rows.length;if(pb)pb.style.width=(n/rows.length*100)+'%'}
      var y=document.getElementById('yay');if(!y&&pb){y=document.createElement('div');y.id='yay';y.className='yay';y.innerHTML='<img src="/assets/mascot_yay.svg" alt=""><div><b>전부 해금! 🎉</b><br>축하합니다. 다음 열쇠도 같이 찾아봐요.</div>';var pr=pb.closest('.prog');pr.parentNode.insertBefore(y,pr)}
      if(y)y.classList.toggle('show',rows.length>0&&n===rows.length)}
    rows.forEach(function(r){var c=r.querySelector('summary input');c.checked=!!S[r.dataset.id];
      c.addEventListener('click',function(e){e.stopPropagation()});
      c.addEventListener('change',function(){if(c.checked&&window.LLBUY)LLBUY.ask(r.dataset.id,c);try{S=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}FAB.tick(r.dataset.id);/* 1/2 창 여러 개: 최신 목록 다시 읽고 이 줄만 */if(c.checked)S[r.dataset.id]=1;else delete S[r.dataset.id];try{localStorage.setItem(KEY,JSON.stringify(S))}catch(e){}apply(true)})});
    /* 1/2 제이: ☑️ 먼저 할 것 (클래식 본편) · 안 깬 선행 중 제일 먼저 할 것 하나만 · 체크 = 원래 줄과 같음 · 정리는 🔄 갱신 */
    var CPJ=document.getElementById('clprej'),CP0=CPJ?JSON.parse(CPJ.textContent):null;
    /* 🌳 조합식 나무 (1/2 제이 · 롤 아이템 조합식처럼) · 네모 = 체크 · 금색 = 지금 할 것 · 초록 = 가짐 · PC = 위아래 나무 / 좁으면 옆으로 가지 */
    var TR={E:function(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})},
      sat:function(z){if(z.f)return true;if(z.k)return z.k.every(TR.sat);if(z.h)return z.r.filter(function(t){return S[t]}).length>=z.h;
        return (z.r||[]).some(function(t){return S[t]})||(z.s||[]).some(function(q){return q[1].some(function(t){return S[t]})})},
      cost:function(k,seen){if(S[k])return 0;if(seen[k]||!CP0[k])return 99;var s2={};for(var x in seen)s2[x]=1;s2[k]=1;return CP0[k].c.reduce(function(a,z){return Math.max(a,TR.zc(z,s2))},0)+1},
      zc:function(z,seen){if(TR.sat(z))return 0;if(z.k)return z.k.reduce(function(a,y){return Math.max(a,TR.zc(y,seen))},0);var b=TR.pick(z,seen);return b?b.d:99},
      pick:function(z,seen){var b=null;(z.r||[]).forEach(function(t){if(S[t])return;var d=TR.cost(t,seen);if(!b||d<b.d)b={k:t,d:d}});(z.s||[]).forEach(function(q){q[1].forEach(function(t){if(S[t])return;var d=TR.cost(t,seen)+.5;if(!b||d<b.d)b={k:t,d:d,by:q[0],tx:q[2]}})});return b},
      row:function(k,seen,nm,im){var q=CP0[k],o={n:nm||q.n,i:nm?im:q.i,t:q.l===(nm||q.n)?'':q.l,ck:k,ok:!!S[k],k:[]};if(o.ok)return o;if(seen[k])return null;
        if(TR.dup[k]){o.same=1;return o}TR.dup[k]=1;var s2={};for(var x in seen)s2[x]=1;s2[k]=1;o.k=TR.kids(q.c,s2);return o},
      kids:function(c,seen){var R=[];c.forEach(function(z){var y=TR.node(z,seen);if(y&&!R.some(function(r){return r.ck&&r.ck===y.ck}))R.push(y)});return R},
      node:function(z,seen){if(z.f)return {n:z.n,i:z.i,t:z.t,ok:true,k:[]};
        if(z.k){var ok=TR.sat(z);return {n:z.n,i:z.i,t:z.t,ok:ok,k:ok?[]:TR.kids(z.k,seen)}}
        if(z.h){var n=z.r.filter(function(t){return S[t]}).length;return {n:z.n,i:z.i,t:Math.min(n,z.h)+' / '+z.h,ok:n>=z.h,k:n>=z.h?[]:z.r.map(function(t){return TR.row(t,seen)}).filter(Boolean)}}
        if(TR.sat(z)){if(z.n)return {n:z.n,i:z.i,t:'',ok:true,k:[],ck:(z.r||[]).filter(function(t){return S[t]})[0]};return null}
        var b=TR.pick(z,seen);if(!b||b.d>=99)return null;
        if(b.by!=null){var c=TR.row(b.k,seen);return {n:z.n,i:z.i,t:z.tt||b.tx||b.by.split(' ')[0]+(function(s){var h=(s.charCodeAt(s.length-1)-0xAC00)%28;return h&&h!==8?'으로':'로'})(b.by.split(' ')[0])+' 시작',ok:false,k:c?[c]:[]}}
        return TR.row(b.k,seen,z.n,z.i)},
      leaf:function(o){return o.k.length?o.k.reduce(function(a,y){return a+TR.leaf(y)},0):1},
      size:function(o){return o.k.reduce(function(a,y){return a+TR.size(y)},1)},
      html:function(o,big){var now=!o.ok&&!o.same&&o.ck&&!o.k.some(function(y){return !y.ok}),c=o.ok?'ok':now?'now':'no';
        var h='<div class="tb"><div class="tn '+c+(o.same?' same':'')+(o.root?' root':'')+'">'+(o.ck&&!o.root?'<input type="checkbox" data-ck="'+o.ck+'"'+(o.ok?' checked':'')+' aria-label="'+TR.E(o.n)+' 체크">':'')+(o.i&&!/yellowsign/.test(o.i)?'<img src="'+o.i+'" alt="">':'<span class="tq">'+(/하이퍼/.test(o.n)?'⚡':/노란색 신호/.test(o.n)?'🟡':/^파워업/.test(o.n)?'⬆️':'🎯')+'</span>')+'<span class="tx"><b>'+TR.E(o.n)+'</b><small>'+(o.ok&&!o.ck?'✓ ':'')+TR.E(o.t||(o.ok?'가짐':''))+(o.same?' · 위와 같음':'')+'</small></span></div>';
        var ks=o.k;if(ks.length){   // 긴 외길은 가운데를 접음 (지금 할 것은 늘 보임)
          if(big&&ks.length===1){var mid=[],e=ks[0];while(e.k.length===1&&!e.ok){mid.push(e);e=e.k[0]}if(mid.length>=3){var full='';full=TR.html(ks[0],false);return h+'<div class="tk one"><div class="tb"><button type="button" class="tm">⋯ '+mid.length+'단계 더 보기</button><div class="tk one">'+TR.html(e,big)+'</div></div></div><template>'+full+'</template></div>'}}
          h+='<div class="tk'+(ks.length===1?' one':'')+'">'+ks.map(function(y){return TR.html(y,big)}).join('')+'</div>'}
        return h+'</div>'}};
    function clfill(bx,keep){if(!CP0)return;var me=bx.dataset.c,q=CP0[me];if(!q)return;
      var st=bx.querySelector('.tw'),y=st?st.scrollTop:0;if(S[me]||!q.c.some(function(z){return !TR.sat(z)})){if(!keep||!st){bx.innerHTML='';bx.hidden=true;return}}
      TR.dup={};var sn={};sn[me]=1;var o={n:q.n,i:q.i,t:q.l===q.n?'':q.l,ck:me,root:1,ok:!!S[me],k:TR.kids(q.c,sn)},L=TR.leaf(o);
      bx.hidden=false;var wd=bx.clientWidth||(bx.parentNode.clientWidth-20),tree=wd>=480&&L*128<=wd;
      bx.innerHTML='<div class="advqh">🌳 먼저 할 것 <small><i class="tg now"></i> 지금 할 것 <i class="tg ok"></i> 가짐</small></div><div class="tw '+(tree?'up':'side')+'">'+TR.html(o,TR.size(o)>6)+'</div>';
      var w=bx.querySelector('.tw'),n=w.querySelector('.tn.now');function sh(){w.classList.toggle('more',w.scrollHeight-w.clientHeight-w.scrollTop>6)}
      if(w.scrollHeight>w.clientHeight+4){if(keep)w.scrollTop=y;else if(n)w.scrollTop=Math.max(0,n.getBoundingClientRect().top-w.getBoundingClientRect().top-w.clientHeight/2)}w.addEventListener('scroll',sh);sh()}
    list.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.tm');if(!b)return;var k=b.closest('.tk'),t=k.nextElementSibling;k.innerHTML=t.innerHTML;t.remove()});
    function clopen(){if(CP0)[].forEach.call(list.querySelectorAll('.ul[open] .clpre'),function(b){clfill(b)})}
    list.addEventListener('toggle',function(e){var d=e.target;if(d.open&&d.classList&&d.classList.contains('ul')){var b=d.querySelector('.clpre');if(b)clfill(b)}},true);
    list.addEventListener('change',function(e){var i=e.target;if(!i.dataset||!i.dataset.ck)return;var k=i.dataset.ck,rw=list.querySelector('.ul[data-id="'+k+'"]'),m=rw&&rw.querySelector('summary input'),bx=i.closest('.clpre');
      if(m){m.checked=i.checked;m.dispatchEvent(new Event('change'))}if(bx)clfill(bx,true)});
    var FAB=LLREF('#ulist .ul',function(){reread();apply();clopen()});
    function reread(){try{S=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(x){}rows.forEach(function(rw){rw.querySelector('summary input').checked=!!S[rw.dataset.id]})}
    addEventListener('storage',function(e){if(e.key===KEY){reread();apply(true)}});
    [].forEach.call(document.querySelectorAll('.onlyLeft, #onlyLeft'),function(o){var l=o.closest('label');if(!l)return;var b=document.createElement('button');b.type='button';b.className='ulref';b.textContent='🔄 갱신';b.title='체크한 것 정리 · 다시 계산';l.after(b);b.addEventListener('click',function(e){e.stopPropagation();/* 거르기 칩으로 잡히지 않게 */FAB.go()})});
    function bar(id,attr,set){var b=document.getElementById(id);if(!b)return;b.addEventListener('click',function(e){var t=e.target.closest('button');if(!t)return;
      [].forEach.call(b.querySelectorAll('button'),function(x){x.classList.toggle('on',x===t)});set(t.dataset[attr]);apply()})}
    bar('fType','f',function(v){fT=v});bar('fGrp','g',function(v){fG=v;[].forEach.call(list.querySelectorAll('.secblk'),function(x){x.style.display=(!v||v==='secret')?'':'none'});[].forEach.call(list.querySelectorAll('.lhd:not(.sh)'),function(x){x.classList.toggle('gh',v==='main'||v==='secret')});var sp=list.querySelector('.secblk details.spells');if(sp&&v==='secret')sp.open=true});bar('fScope','s',function(v){fS=v});
    var oo=[].slice.call(document.querySelectorAll('#onlyLeft, .onlyLeft'));if(oo.length){try{only=localStorage.getItem('ll_only')==='1'}catch(e){}oo.forEach(function(o){o.checked=only;   // 12/6: DLC 칸마다 같은 체크 (하나 바꾸면 전부)
      o.addEventListener('change',function(){only=o.checked;oo.forEach(function(x){x.checked=only});try{localStorage.setItem('ll_only',only?'1':'0')}catch(e){}apply()})})}
    document.addEventListener('click',function(e){var b=e.target.closest('.fgx button');if(!b)return;[].forEach.call(b.parentNode.querySelectorAll('button'),function(x){x.classList.toggle('on',x===b)});var sc=b.closest('.sec');if(sc)sc.setAttribute('data-gx',b.dataset.gx||'')});   // 12/9 🤫 비밀 칩
    apply();
    document.addEventListener('llchk',function(e){if(e.detail!=='bar'&&e.detail!=='save'&&e.detail!=='reco2')return;/* 12/22 제이: 추천 창 체크 → 목록에도 바로 */try{S=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(x){}
      rows.forEach(function(rw){rw.querySelector('summary input').checked=!!S[rw.dataset.id]});window.__r2q=e.detail==='reco2';try{apply(e.detail==='reco2')}finally{window.__r2q=false}});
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
        SK.forEach(function(id){var rw=RW[id]||[];if(SL[id.toLowerCase()]||(/^tp_/.test(id)?(rw.length&&rw.every(has)):rw.some(has)))/* 12/14 성 비밀 = 보상 전부 있어야 (게임 화면 기준) */{S['s-'+id]=1;r.ns++}else delete S['s-'+id]});
        var UW={};(o.UnlockedWeapons||[]).forEach(function(w){UW[w]=1});Object.keys(RW).forEach(function(id){var ws=(RW[id]||[]).filter(function(p){return p[0]==='UnlockedWeapons'});if(!/^tp_/.test(id)||ws.length<2)return;ws.forEach(function(p){if(UW[p[1]])S['sw:'+p[1]]=1;else delete S['sw:'+p[1]]})});Object.keys(S).forEach(function(k){if(k.indexOf('ev:')===0)delete S[k]});(o.CollectedWeapons||[]).concat(o.UnlockedWeapons||[]).forEach(function(w){S['ev:'+w]=1});   /* 12/16 라인 진화 체크 */   /* 12/14 보상 체크 목록 */
        try{localStorage.setItem('ll_chk',JSON.stringify(S));localStorage.setItem('ll_saveinfo',JSON.stringify({t:Date.now(),name:r.name}))}catch(e){}
        var X={cw:(o.CollectedWeapons||[]).concat(o.CollectedItems||[]).concat((o.UnlockedArcanas||[]).map(function(a){return 'ARCANA_'+a})).concat(Object.keys(o.PickupCount||{}).filter(function(k){return o.PickupCount[k]>0})),kc:{},uc:(o.UnlockedCharacters||[]).concat(o.OpenedCoffins||[]),oc:o.OpenedCoffins||[]/* 12/20 제이: 관으로 연 캐릭터(로즈 등)는 OpenedCoffins 에만 있음 */,bc:o.BoughtCharacters||[],uw:o.UnlockedWeapons||[]};   /* 12/14 진화: 해금(UnlockedWeapons)도 봄 */
        var KC=o.KillCount||{};Object.keys(KC).forEach(function(k){if(KC[k]>0)X.kc[k]=KC[k]});   // 12/17 제이: 우화집 전부 (본편 · DLC · 디오라마)
        try{localStorage.setItem('ll_extra',JSON.stringify(X))}catch(e){}
        // 1/1 제이: 어드벤처 해금도 세이브로 체크 · 더하기만 (폰에서 깬 건 PC 세이브에 없음 → 지우지 않음)
        r.na=0;r.aa=0;try{var AC=JSON.parse(localStorage.getItem('ll_adv_chk')||'{}'),AD=o.AdventuresSaveData||{};Object.keys(AD).forEach(function(w){((AD[w]||{}).ADV_AdventureProgress||[]).forEach(function(t){var k=w+':'+t;r.na++;if(!AC[k]){AC[k]=1;r.aa++}})});if(r.aa)localStorage.setItem('ll_adv_chk',JSON.stringify(AC))}catch(e){}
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
    var show=function(r){msg.innerHTML='✅ '+(r.name?'「'+esc(r.name)+'」 ':'')+'세이브를 읽어 체크했습니다'+(r.mod?' · 게임 저장 '+hhmm(r.mod):'')+'<br>🔓 <a href="/vs/unlocks.html">본편 해금 '+r.nb+' / '+r.tb+'</a> · 💎 <a href="/vs/unlocks.html#sec-ed">디오라마 해금 '+r.ne+' / '+r.te+'</a> · 🌙 <a href="/vs/unlocks.html#ms">다른 DLC 해금 '+r.nd+' / '+r.td+'</a>'+(r.na?' · 🧭 <a href="/vs/adv/unlocks.html">Adventure 해금 '+r.na+'개</a>':'')+' · 🤫 <a href="/vs/unlocks.html#base">비밀 '+r.ns+' / '+r.ts+'</a><br><button type="button" class="tqr fgbtn">🔖 저장 · 폰으로 보내기</button> <small>링크·QR로 저장 · 폰 카메라로 찍으면 폰에서도 같은 체크</small>'};
    var fail=function(){msg.textContent='⚠ 세이브 파일을 못 읽었습니다. SaveData 파일이 맞는지 확인해 주세요.'};
    var rd=function(f){if(!f)return;f.text().then(SAVE.apply).then(show).catch(fail)};
    stool.querySelector('input').addEventListener('change',function(e){rd(e.target.files[0]);e.target.value=''});   // 같은 파일을 다시 골라도 읽히게
    stool.addEventListener('dragover',function(e){e.preventDefault();stool.classList.add('over')});
    stool.addEventListener('dragleave',function(){stool.classList.remove('over')});
    stool.addEventListener('drop',function(e){e.preventDefault();stool.classList.remove('over');rd(e.dataTransfer.files[0])});
    var cb=document.getElementById('saveconn');
    if(cb){if(!window.showOpenFilePicker){cb.disabled=true;cb.textContent='📌 연결은 크롬·엣지(PC)에서만 됩니다'}
      cb.addEventListener('click',function(){window.showOpenFilePicker({multiple:false}).then(function(hs){var h=hs[0];return SAVE.setH(h).then(function(){return h.getFile()})})
        .then(function(f){return f.text().then(SAVE.apply).then(function(r){try{localStorage.setItem('ll_savemod',f.lastModified)}catch(e){}r.mod=f.lastModified;show(r);msg.innerHTML+='<br>📌 연결했습니다. 이제 위쪽 띠의 🔄 버튼이나, 사이트로 돌아올 때 자동으로 최신 세이브를 읽습니다.'})}).catch(function(e){if(e&&e.name!=='AbortError')fail()})});
      SAVE.getH().then(function(h){if(h){var i=document.getElementById('saveinfo');if(i)i.textContent='📌 연결된 세이브: '+h.name}})}}
  // 사이트로 돌아올 때(탭 다시 보기) 연결된 세이브가 바뀌었으면 자동으로 다시 읽기
  // 🔄 세이브 버튼 (버튼 모음 빈 칸) · 연결된 세이브가 있을 때만 · 크롬이 다시 허락을 원하면 "!" 표시
  var sbtn=null,gap=document.querySelector('.dk-gap');
  var sflash=function(t){if(!sbtn)return;sbtn.querySelector('i').textContent=t;sbtn.classList.add('msg');clearTimeout(sbtn._t);sbtn._t=setTimeout(function(){sbtn.classList.remove('msg')},3500)};
  var loadFile=function(f){if(!f)return;sflash('⏳');f.text().then(SAVE.apply).then(function(r){sflash('✅ 세이브 로드 · 본편 '+r.nb+'/'+r.tb+' · 💎 '+r.ne+'/'+r.te+' · 다른 DLC '+r.nd+'/'+r.td+(r.na?' · ⚔️ Adventure '+r.na:''));toast('✅ 세이브 로드 완료 · <button type="button" class="tqr">🔖 저장 · 폰으로 보내기</button>')}).catch(function(){sflash('⚠ 세이브 파일이 아닙니다')})};
  var isPC=matchMedia('(hover:hover) and (pointer:fine)').matches;   // 폰·태블릿엔 세이브 로드 안 보이게 (11/26 럭키)
  if(gap&&isPC&&/^\/vs\//.test(location.pathname)){
    sbtn=document.createElement('button');sbtn.type='button';sbtn.className='dk dk-save';sbtn.title='💾 세이브 파일 로드';sbtn.innerHTML='💾<i></i><input type="file" hidden>';gap.parentNode.replaceChild(sbtn,gap);
    var fin=sbtn.querySelector('input');fin.addEventListener('change',function(e){loadFile(e.target.files[0]);e.target.value=''});
    // 처음 💾 누를 때만 사용 방법 안내 (💾 옆 ? 로 다시 보기)
    var PATH='C:\\Program Files (x86)\\Steam\\userdata';
    var guide=function(){var g=document.createElement('div');g.className='sguide';
      g.innerHTML='<div class="sgc"><button type="button" class="sgx" aria-label="닫기">✕</button><h3>💾 세이브 파일 로드</h3><p>게임 세이브를 넣으면 해금 체크가 한 번에 채워집니다.</p>'+
        '<h4>① 세이브 위치</h4><p><code>'+PATH+'</code> <button type="button" class="sgcp">📋 복사</button><br>→ 숫자 폴더 → <b>1794680</b> → <b>remote</b> → <b>SaveData</b> (슬롯 번호: SaveData, SaveData2 …)</p>'+
        '<h4>② 빠르게 가기</h4><p>파일 열기 창 아래 <b>"파일 이름"</b> 칸에 붙여넣고 <b>엔터</b>를 치면 그 폴더로 바로 가요.</p>'+
        '<h4>③ 알아두기</h4><p>· 지금 체크는 <b>세이브 기준으로 바뀝니다</b><br>· ⚔️ Adventure 체크는 더하기만 (폰에서 깬 체크는 그대로)<br>· 다음부터는 창이 마지막 폴더를 기억해서 더 빨라요<br>· 파일은 이 브라우저 안에서만 읽습니다</p>'+
        '<button type="button" class="sggo">📂 파일 고르기</button></div>';
      document.body.appendChild(g);var cl=function(){g.remove()};
      g.addEventListener('click',function(e){if(e.target===g||e.target.closest('.sgx'))cl();
        if(e.target.closest('.sgcp')){var b=e.target.closest('.sgcp');(navigator.clipboard?navigator.clipboard.writeText(PATH):Promise.reject()).then(function(){b.textContent='✅ 복사됨'}).catch(function(){b.textContent='복사 실패 · 직접 선택'})}
        if(e.target.closest('.sggo')){cl();fin.click()}});
      try{localStorage.setItem('ll_saveguide','1')}catch(e){}};
    var q=document.createElement('span');q.className='sq';q.textContent='?';q.title='사용 방법';sbtn.appendChild(q);if(document.getElementById('mtools'))sbtn.insertAdjacentHTML('beforeend','<span class="ml">세이브 파일 로드</span>');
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
  if(document.documentElement.dataset.side==='cls'){   // 1/2 제이: 추천은 Classic 안에서만
    // 12/12 제이 최적화: 추천 창 = v2 (assets/reco2.js · 설계도 claude/reco_design.md) · 예전 계산(calcBase · grpBase · 난이도)은 지움
    var bar=null,mode='min',first=false;try{mode=localStorage.getItem('ll_rbar');if(!mode){mode='min';first=true}if(mode==='off')mode='min'}catch(e){}
    // 12/8 럭키: 폰에서 추천 창 = 전체화면 · 뒤 페이지 스크롤 잠금 · 뒤로가기로 닫기 (PC는 그대로)
    var MOB=function(){return window.matchMedia&&matchMedia('(max-width:640px)').matches},HST=false;
    function rlock(on){document.documentElement.classList.toggle('rlock',!!on)}
    function setMode(v,fromPop){mode=v;try{localStorage.setItem('ll_rbar',mode)}catch(x){}
      if(mode==='open'&&MOB()){rlock(1);if(!HST){try{history.pushState({rbar:1},'');HST=true}catch(x){}}}
      else{rlock(0);if(HST){HST=false;if(!fromPop)try{history.back()}catch(x){}}}
      draw()}
    window.addEventListener('popstate',function(){if(HST&&mode==='open'){HST=false;setMode('min',true)}else HST=false});
    function draw(){if(!bar)return;
      if(mode!=='open'){bar.className='rbar fab'+(first?' hint':'');bar.innerHTML='<button type="button" class="rfab" data-m="open" title="추천 해금">🧭<span class="rlab">'+(document.querySelector('.nbar')?'추천':'추천 해금')+'</span></button>';return}
      bar.className='rbar open';bar.innerHTML='<div class="rbody r2wrap"></div>';if(window.RECO2)RECO2.mount(bar.querySelector('.r2wrap'),{close:function(){setMode('min')}})}
    var rs2=document.createElement('script');rs2.src='/assets/reco2.js?v='+VER;rs2.onload=function(){
      bar=document.createElement('div');(document.getElementById('dkReco')||document.body).appendChild(bar);if(mode==='open'&&MOB()){rlock(1);try{history.pushState({rbar:1},'');HST=true}catch(x){}}
      bar.addEventListener('click',function(e){var m=e.target.closest('[data-m]');if(m){setMode(m.dataset.m)}});
      if(first){try{localStorage.setItem('ll_rbar','min')}catch(x){}setTimeout(function(){first=false;draw()},6000)}
      // 창 밖을 누르거나 ESC → 접기
      document.addEventListener('click',function(e){if(!e.target.isConnected)return;if(mode==='open'&&!bar.contains(e.target)&&!e.target.closest('#popbox')){setMode('min')}});
      document.addEventListener('keydown',function(e){if(e.key==='Escape'&&mode==='open'){setMode('min')}});
      document.addEventListener('llchk',function(e){if(e.detail==='mark'&&mode==='open'&&!window.__r2q){var S1={};try{S1=JSON.parse(localStorage.getItem('ll_chk')||'{}')}catch(x){}[].forEach.call(bar.querySelectorAll('.rq'),function(t){if(!t.dataset.q)return;t.checked=t.dataset.q.split(',').every(function(q){return S1[q]});var li=t.closest('li');if(li)li.classList.toggle('done',t.checked)})}   /* 1/2 목록 체크 → 추천 창엔 ✅ 표시만 */
        if(window.__r2q)return;/* 12/22 제이: 추천 창에서 체크 → 목록만 바뀌고 추천 창은 그대로 (🔄 눌러야 다시 계산) */if(mode==='open'&&(e.detail==='list'||e.detail==='save'||e.detail==='grp'))draw()});   // 범위·세이브·목록 바뀌면 새로 계산
      draw()};document.head.appendChild(rs2)}
  // 🔒 해금 표시 (11/26): ☑ 체크(모바일 OK) → 해금/미해금 · 💾 세이브 → 모음(금테)/아직(흐림) · 아무것도 없으면 전부 원래 색
  var LM=null,LMing=false;
  var showExtra=function(){var X=null,S={};try{X=JSON.parse(localStorage.getItem('ll_extra')||'null');S=JSON.parse(localStorage.getItem('ll_chk')||'{}')}catch(e){}
    var C=Object.keys(S).length>0,els=document.querySelectorAll('[data-col],[data-kill],[data-ch],[data-evo],[data-ek]');if(!els.length)return;
    if(C&&!LM){if(!LMing){LMing=true;fetch('/data/vs/lockmap.json?v='+VER).then(function(r){return r.json()}).then(function(j){LM=j;showExtra()}).catch(function(){})}if(!X)return}
    var U=function(k){return String(k).toUpperCase().replace(/^(ED_|DW_)/,'')},cw={},uc={},bc={};
    var uw={};if(X){X.cw.forEach(function(k){cw[U(k)]=1});X.uc.forEach(function(k){uc[k]=1});X.bc.forEach(function(k){bc[k]=1});(X.uw||[]).forEach(function(k){uw[U(k)]=1})}
    var lk=function(k){var a=C&&LM&&LM[k];return !!a&&!a.some(function(x){return S[x]})};
    var T=function(el,c,v){el.classList.toggle(c,!!v)};
    [].forEach.call(document.querySelectorAll('[data-col]'),function(el){var L=lk(el.dataset.lk||('ED_'+el.dataset.col)),g=X&&cw[U(el.dataset.col)];T(el,'locked',L&&!g);T(el,'got',g);T(el,'miss',X&&!g&&!L);T(el,'sok',X?g:!L)});
    [].forEach.call(document.querySelectorAll('[data-kill]'),function(el){T(el,'miss',0);T(el,'sok',1);var b=el.querySelector('.bkill');if(b)b.textContent=''});   /* 12/22 제이: 우화집 = 다 찾았다고 치고 · 처치 수 X · 생김새만 */
    [].forEach.call(document.querySelectorAll('[data-ch]'),function(el){var id=el.dataset.ch,L=lk('CH_'+id)||(X&&!uc[id]);T(el,'locked',L);T(el,'unbought',X&&!L&&!bc[id]);T(el,'sok',(X||C)&&!L)});
    [].forEach.call(document.querySelectorAll('[data-ek]'),function(el){T(el,'locked',lk(el.dataset.ek))});
    [].forEach.call(document.querySelectorAll('[data-evo]'),function(el){var g=X&&cw[U(el.dataset.evo)],L=!g&&!(X&&uw[U(el.dataset.evo)])&&el.dataset.parts.split(',').some(function(p){return lk(p)||(X&&!cw[U(p)]&&!uw[U(p)])});   /* 12/14 제이: 세이브에 해금된 진화 = 🔒 말고 회색 */
      T(el,'got',g);T(el,'locked',L);T(el,'miss',X&&!g&&!L);T(el,'sok',X?g:!L)});
    cpCount()};
  showExtra();document.addEventListener('llchk',function(){setTimeout(showExtra,0)});
  // 📲 폰으로 보내기 (11/26): PC 체크·세이브 표시를 QR/코드 한 줄로 → 폰 카메라로 찍으면 사이트가 열리며 그대로 들어감 (게임 진행을 옮기는 게 아님)
  var SYNC={
    keys:function(){return SYNC._k||(SYNC._k=fetch('/data/vs/sync_keys.json?v='+VER).then(function(r){return r.json()}))},
    b64:function(u8){var s='';u8.forEach(function(b){s+=String.fromCharCode(b)});return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')},
    unb64:function(t){t=t.replace(/-/g,'+').replace(/_/g,'/');var s=atob(t),u=new Uint8Array(s.length);for(var i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u},
    make:function(){return SYNC.keys().then(function(K){var S={},X=null;try{S=JSON.parse(localStorage.getItem('ll_chk')||'{}');X=JSON.parse(localStorage.getItem('ll_extra')||'null')}catch(e){}
      var U=function(k){return String(k).toUpperCase().replace(/^(ED_|DW_)/,'')},cw={},uc={},bc={};if(X){X.cw.forEach(function(k){cw[U(k)]=1});X.uc.forEach(function(k){uc[k]=1});X.bc.forEach(function(k){bc[k]=1})}
      var u8=new Uint8Array(Math.ceil(K.length/8)),n=0;
      K.forEach(function(k,i){var v=false,p=k.indexOf(':'),t=p>0?k.slice(0,p):'',id=p>0?k.slice(p+1):k;
        if(!t)v=!!S[k];else if(t==='rg')v=!!getG()[id];else if(X){if(t==='cw')v=!!cw[U(id)];else if(t==='uc')v=!!uc[id];else if(t==='bc')v=!!bc[id];else if(t==='kc')v=!!X.kc[id]}
        if(v){u8[i>>3]|=1<<(i&7);n++}});
      var end=u8.length;while(end>0&&!u8[end-1])end--;var raw=u8.slice(0,end),old={code:(X?'2':'1')+SYNC.b64(raw),n:n};   /* 12/20 제이: 코드 줄이기 = 압축(deflate) · 3/4 = 압축본 · 1/2 = 예전 코드 (계속 읽힘) */
      return SYNC.z(raw,'compress').then(function(z){var c=(X?'4':'3')+SYNC.b64(z);return c.length<old.code.length?{code:c,n:n,old:old.code.length}:old}).catch(function(){return old})})},
    z:function(u8,mode){if(typeof CompressionStream==='undefined')return Promise.reject('nz');var st=new Blob([u8]).stream().pipeThrough(mode==='compress'?new CompressionStream('deflate-raw'):new DecompressionStream('deflate-raw'));return new Response(st).arrayBuffer().then(function(b){return new Uint8Array(b)})},
    take:function(code){code=String(code).trim();var m=code.match(/[#&]s=([A-Za-z0-9_-]+)/);if(m)code=m[1];
      var c0=code.charAt(0),zz=c0==='3'||c0==='4';return SYNC.keys().then(function(K){return (zz?SYNC.z(SYNC.unb64(code.slice(1)),'decompress'):Promise.resolve(SYNC.unb64(code.slice(1)))).then(function(u8){var hx=c0==='2'||c0==='4',S={},RG={},X=hx?{cw:[],kc:{},uc:[],bc:[]}:null,nb=0;
        K.forEach(function(k,i){if(!(u8[i>>3]&(1<<(i&7))))return;var p=k.indexOf(':'),t=p>0?k.slice(0,p):'',id=p>0?k.slice(p+1):k;
          if(!t){S[k]=1;nb++}else if(t==='rg')RG[id]=1;else if(X){if(t==='cw')X.cw.push(id.replace(/^(ED_|DW_)/,''));else if(t==='uc')X.uc.push(id);else if(t==='bc')X.bc.push(id);else if(t==='kc')X.kc[id]=-1}});
        try{localStorage.setItem('ll_chk',JSON.stringify(S));if(Object.keys(RG).length)localStorage.setItem('ll_rgrp',JSON.stringify(RG));if(X)localStorage.setItem('ll_extra',JSON.stringify(X));localStorage.setItem('ll_sync',String(Date.now()))}catch(e){}
        try{document.dispatchEvent(new CustomEvent('llchk',{detail:'save'}))}catch(e){}return nb})})}};
  var modal=function(html){var g=document.createElement('div');g.className='sguide';g.innerHTML='<div class="sgc"><button type="button" class="sgx" aria-label="닫기">✕</button>'+html+'</div>';document.body.appendChild(g);
    g.addEventListener('click',function(e){if(e.target===g||e.target.closest('.sgx'))g.remove()});return g};
  var toast=function(t){var d=document.createElement('div');d.className='lltoast';d.innerHTML=t;document.body.appendChild(d);setTimeout(function(){d.classList.add('out')},3800);setTimeout(function(){d.remove()},4400)};
  document.addEventListener('click',function(e){if(e.target.closest('.tqr')){e.preventDefault();sendQR()}});
  // 🔖 독 버튼 (뱀서 페이지 · PC·폰 모두) · 저장 뒤로 체크가 바뀌면 작은 숫자로 "다시 저장" 알림
  var bkb=null,bkBadge=function(){if(!bkb)return;var n=nChk(),bk=null;try{bk=JSON.parse(localStorage.getItem('ll_bk')||'null')}catch(e){}
    var d=bk?n-bk.n:(n>=10?n:0),i=bkb.querySelector('b');i.textContent=d?(d>0?'+'+d:d):'';bkb.title=d?'🔖 저장한 뒤로 체크가 바뀌었습니다 · 다시 저장':'🔖 내 체크 저장 · 불러오기'};
  // 💰 12/21 제이: 캐릭터 구입 체크 (사야 하는 캐릭터만 · ll_buy · 세이브 BoughtCharacters 도 산 걸로)
  (function(){var K='ll_buy';function get(){try{return JSON.parse(localStorage.getItem(K)||'{}')}catch(e){return {}}}
    function has(id){var g=get();if(id in g)return !!g[id];/* 12/25 제이: 손으로 누른 게 세이브보다 우선 (0 = 안 샀음) */try{var X=JSON.parse(localStorage.getItem('ll_extra')||'null');return !!(X&&((X.bc&&X.bc.indexOf(id)>=0)||(X.oc&&X.oc.indexOf(id)>=0)))}catch(e){return false}}
    function set(id,v){var b=get();b[id]=v?1:0;try{localStorage.setItem(K,JSON.stringify(b))}catch(e){}[].forEach.call(document.querySelectorAll('[data-buy="'+id+'"]'),function(x){if(x.type==='checkbox')x.checked=v;x.classList&&x.classList.toggle('on',v)})}
    var NBP=null;function nb(){return NBP||(NBP=fetch('/data/vs/buy.json').then(function(r){return r.json()}))}
    function ask(ids,anchor){nb().then(function(B){var id=null;String(ids).split(',').some(function(r){if(B.r[r]&&!has(B.r[r])){id=B.r[r];return true}});if(!id)return;
      var o=document.getElementById('buyask');if(o)o.remove();o=document.createElement('div');o.id='buyask';o.className='buyask';
      o.innerHTML='<p>💰 <b>'+(B.n[id]||id).replace(/[<>&]/g,'')+'</b>도 샀나요? <small>'+B.p[id].toLocaleString()+' 골드</small></p><button type="button" class="y">샀어요</button><button type="button" class="n">아직</button>';
      document.body.appendChild(o);var r=anchor&&anchor.getBoundingClientRect?anchor.getBoundingClientRect():null;
      o.style.top=Math.min(innerHeight-o.offsetHeight-8,Math.max(8,(r?r.bottom+6:innerHeight/2)))+'px';o.style.left=Math.max(8,Math.min(innerWidth-o.offsetWidth-8,(r?r.left:20)))+'px';
      o.querySelector('.y').onclick=function(){set(id,true);o.remove();document.dispatchEvent(new CustomEvent('llbuy'))};o.querySelector('.n').onclick=function(){o.remove()}})}
    window.LLBUY={has:has,set:set,ask:ask};
    var rows=document.querySelectorAll('details.ul'),tiles=document.querySelectorAll('[data-ch]');if(!rows.length&&!tiles.length)return;
    nb().then(function(B){var NB=B.p;
      [].forEach.call(rows,function(r){var rw=r.querySelector('.rw');if(!rw||rw.textContent.indexOf('캐릭터')<0)return;var p=rw.querySelector('.pop[data-pop^="CH_"],.pop[data-pop^="DC_"]');if(!p)return;var id=p.dataset.pop.slice(3);if(!NB[id])return;
        var s=r.querySelector('summary');if(!s||s.querySelector('.buyck'))return;var l=document.createElement('label');l.className='buyck';l.title='게임에서 샀으면 체크 · '+NB[id]+' 골드';
        l.innerHTML='<input type="checkbox" data-buy="'+id+'">💰 구입';var c=l.firstChild;c.checked=has(id);l.addEventListener('click',function(e){e.stopPropagation()});c.addEventListener('change',function(){set(id,c.checked)});s.insertBefore(l,s.querySelector('.k')||null)});
      [].forEach.call(tiles,function(t){var id=t.dataset.ch;if(!NB[id]||t.querySelector('.buyt'))return;var b=document.createElement('button');b.type='button';b.className='buyt'+(has(id)?' on':'');b.dataset.buy=id;b.title='구입 체크 · '+NB[id]+' 골드';b.textContent='💰';
        b.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();set(id,!has(id))});t.appendChild(b)})}).catch(function(){})})();
  // 📢 알림 띠 = 사이트에 하나만 · 제일 새 소식 (1/2 제이 · 바꿀 때 NID 도 같이 바꾸기 · ✕ 누르면 다음 소식까지 안 뜸)
  (function(){var NID='n0102b',GO=(/^\/vs\/adv\//.test(location.pathname)?'/vs/adv/':'/vs/')+'unlocks.html#cmt',TX='<b>🎍 새해 복 많이 받으세요!</b> 💬 댓글창을 열었습니다';if(!/^\/vs\//.test(location.pathname))return;try{if(localStorage.getItem('ll_notice')===NID)return}catch(e){}
    var b=document.createElement('div');b.className='ntc';b.innerHTML='<a class="ntc-h" href="'+GO+'"><span class="ntc-i">📢</span><span class="ntc-t">'+TX+'</span><span class="ntc-m">›</span></a><button type="button" class="ntc-x" aria-label="알림 닫기">✕</button>';
    document.body.appendChild(b);document.documentElement.classList.add('hasntc');var x=function(){try{localStorage.setItem('ll_notice',NID)}catch(e){}};
    b.querySelector('.ntc-x').addEventListener('click',function(){b.remove();document.documentElement.classList.remove('hasntc');x()});b.querySelector('a').addEventListener('click',function(e){x();var f=document.querySelector('.cmfab');if(f){e.preventDefault();b.remove();document.documentElement.classList.remove('hasntc');f.click()}})})();
  // 🆕 12/17 제이: 새 업데이트 표시 (data/vs/new.json) · 페이지 위 "새것만 보기"
  (function(){if(!/^\/vs\//.test(location.pathname))return;fetch('/data/vs/new.json?v='+VER).then(function(r){return r.json()}).then(function(N){
    var K={};N.keys.forEach(function(k){K[k]=1});var n=0;
    [].forEach.call(document.querySelectorAll('[data-id],[data-ch],[data-evo],[data-col],[data-kill]'),function(el){var k=el.dataset.id||el.dataset.ch||el.dataset.evo||el.dataset.col||el.dataset.kill;if(!K[k]||el.classList.contains('isnew'))return;
      el.classList.add('isnew');n++;var b=document.createElement('span');b.className='nbadge';b.textContent='🆕 '+N.ver;var t=el.querySelector('summary .tt,b,.n')||el;t.appendChild(b)});
    var bt=document.querySelector('.tprow .onlynew');if(!bt)return;
    var dr=function(){var on=document.body.classList.contains('shownew'),k=document.querySelectorAll((document.querySelector('.cpt.on')?'.cpt.on ':'main ')+'.isnew').length;bt.classList.toggle('on',on);bt.disabled=!k&&!on;bt.innerHTML=on?'✕ 전부 보기':'🆕 '+N.ver+' 새것만 <b>'+k+'</b>'};
    bt.addEventListener('click',function(){document.body.classList.toggle('shownew');dr()});var sd=document.querySelector('.cpside');if(sd)new MutationObserver(dr).observe(sd,{subtree:true,attributes:true,attributeFilter:['class']});dr()}).catch(function(){})})();
  // 1/2 07:57 제이: 모두 해금 작은 창 — 지금 탭에서 보고 있는 것 (거르기 · 새것만 · 찾기 따라감 · 비밀 포함) · 되돌리기 = 직전 1번만 (새로고침해도 남음 · 이 버튼이 바꾼 것만)
  (function(){var bt=document.querySelector('.allchk');if(!bt)return;var ADV=/\/vs\/adv\//.test(location.pathname),K=ADV?'ll_adv_chk':'ll_chk',UK='ll_allundo'+(ADV?'_a':'');
    function J(k){try{return JSON.parse(localStorage.getItem(k)||'null')}catch(e){return null}}
    function rows(){var c=document.querySelector('.cpt.on');if(!c)return [];var g=c.querySelector('#fGrp button.on,.fgx button.on,.agx button.on'),f=g?(g.dataset.g||g.dataset.gx||g.dataset.ag||''):'',nw=document.body.classList.contains('shownew');
      return [].filter.call(c.querySelectorAll('details.ul'),function(r){var sec=r.dataset.grp==='secret';if(r.classList.contains('qhide')||(nw&&!r.classList.contains('isnew')))return false;
        if(!f)return true;if(ADV)return !!r.dataset.main;if(f==='k'||f==='m')return r.dataset.type===(f==='k'?'주문':'모드');return f==='secret'||f==='s'?sec:f==='1'?!sec:r.dataset.grp===f})}
    function key(r){return ADV?(r.querySelector('input[data-k]')||{dataset:{}}).dataset.k:r.dataset.id}
    function save(S){try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}if(ADV&&window.ADVCHK)ADVCHK.marks();document.dispatchEvent(new CustomEvent('llchk',{detail:'save'}))}
    bt.addEventListener('click',function(){var o=document.createElement('div');o.className='gdov';var tb=document.querySelector('.cpt-b.on'),R=rows(),nm=tb?(tb.querySelector('i')||{}).textContent+' '+tb.querySelector('b').textContent:'';
      o.innerHTML='<div class="gdbx allbx" role="dialog" aria-label="모두 해금"><button type="button" class="gdx" aria-label="닫기">✕</button><b class="gdt"></b><p class="alln"></p><div class="allb"><button type="button" data-a="1">☑ 모두 해금</button><button type="button" data-a="0">☐ 모두 미해금</button></div><button type="button" class="allu" data-a="u">↩ 되돌리기</button></div>';
      o.querySelector('.gdt').textContent=nm;var n=o.querySelector('.alln'),ub=o.querySelector('.allu');
      function draw(){var S=J(K)||{},d=R.filter(function(r){return S[key(r)]}).length,U=J(UK);n.textContent=d+' / '+R.length;ub.disabled=!U;ub.textContent='↩ 되돌리기'+(U?' · '+U.t:'')}draw();
      function bye(){o.remove();document.removeEventListener('keydown',esc);bt.focus()}function esc(e){if(e.key==='Escape')bye()}document.addEventListener('keydown',esc);
      o.addEventListener('click',function(e){if(e.target===o||e.target.closest('.gdx'))return bye();var b=e.target.closest('[data-a]');if(!b)return;var S=J(K)||{},a=b.dataset.a;
        if(a==='u'){var U=J(UK);if(!U)return;U.k.forEach(function(k){if(U.on)delete S[k];else S[k]=1});try{localStorage.removeItem(UK)}catch(x){}save(S);return draw()}
        var on=a==='1',ch=[];R.forEach(function(r){var k=key(r);if(!k)return;if(on?!S[k]:S[k]){ch.push(k);if(on)S[k]=1;else delete S[k]}if(!on&&!ADV)[].forEach.call(r.querySelectorAll('input.swk'),function(x){if(S[x.dataset.k]){ch.push(x.dataset.k);delete S[x.dataset.k]}})});
        if(!ch.length)return;try{localStorage.setItem(UK,JSON.stringify({k:ch,on:on,t:nm.replace(/^\S+ /,'')+' '+(on?'해금 ':'미해금 ')+ch.length+'개'}))}catch(x){}save(S);draw()});
      document.body.appendChild(o);o.querySelector('.gdx').focus()})})();
  var rs=document.getElementById('dkReco')||document.getElementById('mtools');
  if(rs&&/^\/vs\//.test(location.pathname)){bkb=document.createElement('button');bkb.type='button';bkb.className='dk dk-bk';bkb.innerHTML='🔖<b></b>';var mt=document.getElementById('mtools');if(mt){bkb.insertAdjacentHTML('beforeend','<span class="ml">내 체크 저장 · 불러오기</span>');mt.appendChild(bkb)}else rs.parentNode.insertBefore(bkb,rs.nextSibling);
    bkb.addEventListener('click',function(){bookmark()});setTimeout(bkBadge,0);document.addEventListener('llchk',function(){setTimeout(bkBadge,0)})}
  // 📱 폰: 스크롤하는 동안 독을 흐리게 (글자 가림 줄이기 · 11/27 럭키)
  if(matchMedia('(max-width:720px)').matches){var dsT=null;addEventListener('scroll',function(){document.documentElement.classList.add('dscroll');clearTimeout(dsT);dsT=setTimeout(function(){document.documentElement.classList.remove('dscroll')},700)},{passive:true})}
  // 🎁 이번주 무료게임 독 버튼 (11/27 · 사이트 전체 · 새 게임을 아직 안 봤으면 빨간 점 · 누르면 작은 창)
  var mb2=document.getElementById('menuBtn');
  if(mb2&&!document.getElementById('freebox')){var fbB=document.createElement('button');fbB.type='button';fbB.className='dk dk-free';fbB.title='🎁 이번주 무료게임';fbB.innerHTML='🎁<b></b>';var mt2=document.getElementById('mtools');if(mt2){fbB.insertAdjacentHTML('beforeend','<span class="ml">이번주 무료게임</span>');mt2.appendChild(fbB)}else mb2.parentNode.insertBefore(fbB,mb2.nextSibling);
    var FJ=null,fload=function(){return FJ?Promise.resolve(FJ):fetch('/data/free.json?v='+VER).then(function(r){return r.json()}).then(function(j){FJ=j;return j})};
    var fstate=function(j){var now=Date.now(),cur=j.games.filter(function(g){return Date.parse(g.start)<=now&&now<Date.parse(g.end)}),nx=j.games.filter(function(g){return now<Date.parse(g.start)});return {now:now,cur:cur,nx:nx}};
    var fdot=function(){fload().then(function(j){var st=fstate(j),seen=+(localStorage.getItem('ll_freeseen')||0),nw=st.cur.some(function(g){return Date.parse(g.start)>seen});fbB.classList.toggle('new',nw)}).catch(function(){})};
    fdot();
    fbB.addEventListener('click',function(){fload().then(function(j){var st=fstate(j);
      var card=function(g,k){var t=k==='cur'?'⏰ '+left(Date.parse(g.end)-st.now)+' 남음':'⏳ '+KST(g.start)+'부터';
        return '<a class="fmini" href="'+g.url+'" target="_blank" rel="noopener"><img src="'+g.img+'" alt="" referrerpolicy="no-referrer"><span><b>'+esc(g.title)+'</b><small>'+t+'</small></span><i>받기 ›</i></a>'};
      modal('<h3>🎁 이번주 무료게임</h3>'+(st.cur.length?'<p class="fmh">🟢 지금 무료 · 받으면 계속 내 것</p>'+st.cur.map(function(g){return card(g,'cur')}).join(''):'<p>지금 무료인 게임이 없습니다</p>')+
        (st.nx.length?'<p class="fmh">⏳ 곧 무료</p>'+st.nx.map(function(g){return card(g,'nx')}).join(''):'')+'<p><a class="fgbtn" href="/review/free.html">전체 보기 ›</a></p>');
      try{localStorage.setItem('ll_freeseen',String(Date.now()))}catch(e){}fbB.classList.remove('new')})})}
  // 받는 쪽: 주소에 #s=코드 → 바로 반영 후 주소에서 지움
  if(/[#&]s=/.test(location.hash)){var hc=location.hash;try{history.replaceState(null,'',location.pathname+location.search)}catch(e){}
    SYNC.take(hc).then(function(n){toast('📥 저장한 체크를 불러왔습니다 · ☑ '+n+'개')}).catch(function(){toast('⚠ 코드가 잘못됐습니다')})}
  // 🔖 내 체크 저장 · 불러오기 (11/26 럭키: 모바일 유저가 링크·QR 이미지로 백업 → 링크 누르기 / QR 사진 고르기 / 코드 붙여넣기로 복구)
  var nChk=function(){try{return Object.keys(JSON.parse(localStorage.getItem('ll_chk')||'{}')).length}catch(e){return 0}};
  var loadJS=function(src,name){return window[name]?Promise.resolve(window[name]):new Promise(function(ok,no){var sc=document.createElement('script');sc.src=src+'?v='+VER;sc.onload=function(){ok(window[name])};sc.onerror=no;document.head.appendChild(sc)})};
  var bookmark=function(tab){
    var g=modal('<h3>🔖 내 체크 저장 · 불러오기</h3><div class="bktabs"><button type="button" data-bt="save">💾 저장</button><button type="button" data-bt="load">📥 불러오기</button></div><div class="bkp" data-bt="save"></div><div class="bkp" data-bt="load"></div>');
    var ps=g.querySelector('.bkp[data-bt="save"]'),pl=g.querySelector('.bkp[data-bt="load"]');
    var show=function(t){[].forEach.call(g.querySelectorAll('[data-bt]'),function(e){e.classList.toggle('on',e.dataset.bt===t)})};
    g.querySelector('.bktabs').addEventListener('click',function(e){var b=e.target.closest('[data-bt]');if(b)show(b.dataset.bt)});
    var n=nChk(),bk=null;try{bk=JSON.parse(localStorage.getItem('ll_bk')||'null')}catch(e){}
    if(!n){ps.innerHTML='<p>아직 ☑ 체크한 게 없습니다. <a href="/vs/unlocks.html">🔓 해금</a>에서 체크하고 오세요.</p>'}
    else SYNC.make().then(function(r){var url=location.origin+'/vs/unlocks.html#s='+r.code;
      var share=!isPC&&!!navigator.share;
      var qrb='<div class="qrbox"><img alt="체크 저장 QR"></div><div class="bkbtn"><button type="button" class="fgbtn bkcp">🔗 링크 복사</button><button type="button" class="fgbtn bkimg">🖼️ QR 이미지 저장</button></div><p class="note">아이폰은 QR 그림을 꾹 눌러 <b>사진에 저장</b> · 이미지는 다운로드 폴더(갤러리)에 저장</p>';
      // 11/30 럭키: 코드가 주인공 (폰 → 폰은 QR이 헷갈림) · QR · 링크는 접어 두기
      ps.innerHTML='<p>지금 체크 <b>☑ '+r.n+'개</b> 저장 · 폰을 바꾸거나 기록을 지워도 되살릴 수 있음</p>'+
        '<div class="bkcode"><code class="sccode"></code><button type="button" class="fgbtn bkcc">📋 코드 복사</button></div>'+
        '<p class="note">복사한 코드를 <b>메모장</b>이나 카톡 <b>나와의 채팅</b>에 붙여 두기 → 불러올 땐 📥 불러오기 탭에 붙여넣기 · 체크를 더 하면 다시 복사</p>'+
        '<details class="bkmore"><summary>📱 PC ↔ 폰으로 옮길 때 (QR · 링크) ▾</summary>'+(share?'<button type="button" class="bkshare">📤 링크 보내기 <small>카톡 → 나와의 채팅</small></button>':'')+qrb+'<p class="note">PC 화면의 QR은 폰 기본 카메라로 찍으면 바로 들어감 · 링크는 누르기만 하면 불러와짐</p></details>';
      ps.querySelector('.bkcc').onclick=function(e){var bt=e.target;(navigator.clipboard?navigator.clipboard.writeText(r.code):Promise.reject()).then(function(){bt.textContent='✅ 복사됨';done();toast('📋 코드 복사 · 메모장이나 카톡에 붙여 두기')}).catch(function(){bt.textContent='코드를 길게 눌러 복사';var rg=document.createRange();rg.selectNodeContents(ps.querySelector('.sccode'));var sl=getSelection();sl.removeAllRanges();sl.addRange(rg)})};
      if(share)ps.querySelector('.bkshare').onclick=function(){navigator.share({title:"LucKey's Lab 체크 저장",text:"🔖 뱀서 체크 저장 ("+KST(Date.now())+" · ☑ "+r.n+"개) · 누르면 불러옵니다",url:url}).then(function(){done();toast('📤 보냈습니다')}).catch(function(){})};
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
      '<p class="note">'+(last?'마지막으로 불러온 때: '+KST(last):'아직 불러온 적 없습니다')+(bk?' · 마지막 저장: '+KST(bk.t)+' (☑ '+bk.n+'개)':'')+'</p><p class="bkmsg"></p>'+'<div class="bkrst"><button type="button" class="bkrb">🗑️ 내 체크 초기화</button><small>체크 · 세이브 표시 · 추천 범위를 처음 상태로 · 지우기 전에 💾 저장 탭에서 링크를 보내 두면 되살릴 수 있습니다</small></div>';
    var msg=pl.querySelector('.bkmsg'),take=function(v){SYNC.take(v).then(function(n){g.remove();toast('📥 불러왔습니다 · ☑ '+n+'개');bkBadge()}).catch(function(){msg.textContent='⚠ 코드를 못 읽었습니다'})};
    pl.querySelector('.scgo').onclick=function(){var v=pl.querySelector('.scin').value;if(v)take(v)};
    var rb=pl.querySelector('.bkrb');rb.onclick=function(){if(!rb.classList.contains('arm')){rb.classList.add('arm');rb.textContent='⚠ 정말 지울까요? 한 번 더 누르면 지워집니다';setTimeout(function(){if(rb.isConnected){rb.classList.remove('arm');rb.textContent='🗑️ 내 체크 초기화'}},5000);return}
      ['ll_chk','ll_extra','ll_bk','ll_sync','ll_saveinfo','ll_savemod','ll_rgrp'].forEach(function(k){try{localStorage.removeItem(k)}catch(e){}});
      g.remove();toast('🗑️ 초기화했습니다 · 처음 상태예요');try{document.dispatchEvent(new CustomEvent('llchk',{detail:'save'}))}catch(e){}setTimeout(function(){location.reload()},900)};
    pl.querySelector('.bkpick input').onchange=function(e){var f=e.target.files[0];e.target.value='';if(!f)return;msg.textContent='⏳ 사진 읽는 중…';
      loadJS('/assets/jsqr.min.js','jsQR').then(function(jsQR){var im=new Image();im.onload=function(){var sc=Math.min(1,1600/Math.max(im.width,im.height)),c=document.createElement('canvas');c.width=im.width*sc;c.height=im.height*sc;
        var x=c.getContext('2d');x.drawImage(im,0,0,c.width,c.height);var d=x.getImageData(0,0,c.width,c.height),q=jsQR(d.data,c.width,c.height);URL.revokeObjectURL(im.src);
        if(q&&/[#&]s=/.test(q.data))take(q.data);else msg.textContent='⚠ 이 사진에서 저장 QR을 못 찾았습니다'};im.src=URL.createObjectURL(f)}).catch(function(){msg.textContent='⚠ 읽기 실패'})};
    show(tab||(n?'save':'load'))};
  var sendQR=function(){bookmark('save')};
  // 🔄 지도 일반/인버스 토글 (인버스 = 180° 회전) · ?inv=1 로 들어오면 인버스로
  var isw=document.querySelector('.invsw');
  if(isw){var setInv=function(v){document.documentElement.classList.toggle('inv',v);[].forEach.call(isw.querySelectorAll('[data-inv]'),function(b){b.classList.toggle('on',(b.dataset.inv==='1')===v)});try{localStorage.setItem('ll_inv',v?'1':'0')}catch(e){}};
    var q=/[?&]inv=1/.test(location.search),st=false;try{st=localStorage.getItem('ll_inv')==='1'}catch(e){}
    setInv(q||st);isw.addEventListener('click',function(e){var b=e.target.closest('[data-inv]');if(b)setInv(b.dataset.inv==='1')})}
  // 지도 크게 보기 (⛶ 또는 빈 곳 탭)
  [].forEach.call(document.querySelectorAll('.map'),function(m){
    if(!m.querySelector('.mfull'))return;
    function tog(on){m.classList.toggle('full',on);document.body.classList.toggle('noscroll',on)}
    m.querySelector('.mfull').addEventListener('click',function(e){e.stopPropagation();tog(!m.classList.contains('full'))});
    m.addEventListener('click',function(e){if(e.target.closest('.pin'))return;if(m.classList.contains('full')&&!e.target.closest('.mi'))tog(false);else if(!m.classList.contains('full')&&e.target.tagName==='IMG')tog(true)});
    document.addEventListener('keydown',function(e){if(e.key==='Escape')tog(false)});
    m.querySelectorAll('a.pin').forEach(function(a){a.addEventListener('click',function(){tog(false)})});
  });
  // 검색
  var q=document.getElementById('sq'),res=document.getElementById('sres');
  var PAGES=[];[].forEach.call(document.querySelectorAll('.mvs .chips a'),function(a){var g=a.parentNode.previousElementSibling.textContent,n=a.textContent.replace('↗','').trim();if(!PAGES.some(function(p){return p[1]===a.getAttribute('href')}))PAGES.push([n,a.getAttribute('href'),n.indexOf('진화')>=0?'공용 · 새 창':g])});PAGES.push(['📚 전체 글','/all.html',''])   // 1/2 제이: 목록 = ☰ 메뉴와 같음
  var sb=document.getElementById('searchBtn');if(sb&&q)sb.addEventListener('click',function(){setTimeout(function(){q.focus()},150)});
  if(q)q.addEventListener('input',function(){var v=q.value.trim().replace(/\s/g,'');if(!v){res.innerHTML='';return}
    load().then(function(I){var out=[];PAGES.forEach(function(p){if(p[0].replace(/\s/g,'').indexOf(v)>=0)out.push('<a href="'+p[1]+'">'+esc(p[0])+(p[2]?'<small>'+esc(p[2])+'</small>':'')+'</a>')});
      Object.keys(I).forEach(function(k){var it=I[k];if(out.length<30&&it.n.replace(/\s/g,'').indexOf(v)>=0)out.push('<span class="pop" data-pop="'+k+'">'+(it.i?'<img class="ic" src="'+it.i+'" alt="">':'')+esc(it.n)+'<small>'+esc(it.t)+'</small></span>')});
      res.innerHTML=out.join('')||'<span>찾는 게 없습니다</span>'})});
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

/* 12/14 제이: 비밀 보상 체크 목록 (.swl · 키 sw:무기 · ll_chk) */
(function(){
  function L(){try{return JSON.parse(localStorage.getItem('ll_chk')||'{}')}catch(e){return {}}}
  function sync(root){var S=L();(root||document).querySelectorAll('.swl').forEach(function(b){var n=0,t=0;b.querySelectorAll('input.swk').forEach(function(i){i.checked=!!S[i.dataset.k];t++;if(i.checked)n++});var c=b.querySelector('.swc');if(c)c.textContent=n+' / '+t;b.classList.toggle('swdone',n===t&&t>0)})}
  document.addEventListener('change',function(e){var i=e.target;if(!i.classList||!i.classList.contains('swk'))return;var S=L();if(i.checked)S[i.dataset.k]=1;else delete S[i.dataset.k];try{localStorage.setItem('ll_chk',JSON.stringify(S))}catch(_){}sync()});
  window.addEventListener('llchk',function(){sync()});
  new MutationObserver(function(ms){if(ms.some(function(m){return [].some.call(m.addedNodes,function(n){return n.querySelector&&n.querySelector('.swl')})}))sync()}).observe(document.documentElement,{childList:true,subtree:true});
  if(document.readyState!=='loading')sync();else document.addEventListener('DOMContentLoaded',function(){sync()});
})();
/* 1/2 제이: 새 위쪽 바 — 🔍 누르면 뜨는 검색 · ☰ 안에 도구 모음 · 폰 체크칸 글자 (전체 페이지 · 1/2 06:46 ㄱㄱ) */
(function(){
  if(!document.querySelector('.nbar'))return;
  var H=document.documentElement,mb=document.getElementById('menuBtn'),mt=document.getElementById('mtools'),ov=document.getElementById('srov'),q=document.getElementById('sq'),res=document.getElementById('sres'),rec=document.getElementById('srec');
  function mclose(){if(H.classList.contains('menu-open'))mb.click()}
  mb.addEventListener('click',function(){H.style.setProperty('--hb',document.querySelector('.nbar').getBoundingClientRect().bottom+'px');if(H.classList.contains('menu-open')){var l=document.querySelector('.layer');l.scrollTop=0}},true);
  // ☰ 빨간 점 = 새 무료게임 · 세이브 다시 허락
  function dot(){mb.classList.toggle('new',!!mt.querySelector('.new,.need'))}
  new MutationObserver(dot).observe(mt,{subtree:true,childList:true,attributes:true,attributeFilter:['class']});dot();
  mt.addEventListener('click',function(e){if(e.target.closest('.dk-free,.dk-bk'))mclose()});
  [].forEach.call(document.querySelectorAll('.layer a[href],.nbl a'),function(a){if(a.pathname===location.pathname)a.classList.add('on')});
  // 🔍 검색
  function esc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function getR(){try{return JSON.parse(localStorage.getItem('ll_srch')||'[]')}catch(e){return []}}
  function drawR(){var a=q.value.trim()?[]:getR();rec.innerHTML=a.length?'<small>최근 찾은 것</small>'+a.map(function(w){return '<button type="button">'+esc(w)+'</button>'}).join(''):''}
  function keep(){var v=q.value.trim();if(!v)return;var a=getR().filter(function(x){return x!==v});a.unshift(v);try{localStorage.setItem('ll_srch',JSON.stringify(a.slice(0,6)))}catch(e){}}
  function open(){mclose();ov.hidden=false;H.classList.add('srlock');drawR();q.focus();q.select()}
  function shut(){if(ov.hidden)return;ov.hidden=true;H.classList.remove('srlock');q.blur();q.value='';res.innerHTML='';var p=document.getElementById('popbox');if(p)p.style.display='none'}
  document.getElementById('srBtn').addEventListener('click',open);
  ov.addEventListener('click',function(e){if(e.target===ov||e.target.closest('.srx')){shut();return}
    var b=e.target.closest('#srec button');if(b){q.value=b.textContent;q.dispatchEvent(new Event('input'));drawR();return}
    if(e.target.closest('#sres a,#sres .pop'))keep();if(e.target.closest('#sres a'))shut()});
  q.addEventListener('input',drawR);
  document.addEventListener('click',function(e){if(!ov.hidden&&e.target.closest('#popbox a'))shut()});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')shut();
    else if(e.key==='/'&&ov.hidden&&!/^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement||{}).tagName||'')){e.preventDefault();open()}});
  // 폰: 체크칸 옆 "해금" 글자 (글자를 눌러도 체크)
  [].forEach.call(document.querySelectorAll('details.ul>summary>input[type=checkbox]'),function(i){i.insertAdjacentHTML('afterend','<span class="cklb">해금</span>')});
  document.addEventListener('click',function(e){var c=e.target.closest&&e.target.closest('.cklb');if(!c)return;e.preventDefault();e.stopPropagation();c.previousElementSibling.click()},true);
  // 처음 한 번: 메뉴가 옮겨졌다는 안내
  var S={},seen=1;try{S=JSON.parse(localStorage.getItem('ll_chk')||'{}');seen=localStorage.getItem('ll_nbseen')}catch(e){}
  if(!seen&&Object.keys(S).length){var d=document.createElement('button');d.type='button';d.className='nbtip';d.innerHTML='☰ 메뉴가 위로 이사했습니다<small>🎁 무료게임 · 🔖 저장 · 💾 세이브도 이 안에 있습니다</small>';document.querySelector('.nbr').appendChild(d);
    var bye=function(){d.remove();try{localStorage.setItem('ll_nbseen','1')}catch(e){}};d.addEventListener('click',bye);mb.addEventListener('click',bye)}
})();

/* 1/2 제이: 사이트 틀 — ✨ 진화 새 창 · Classic ↔ Adventure 전환 · 처음 안내 · 뱀서 대문 내 진행 (기준 claude/site_frame.md) */
(function(){
  var D=document,EV='/vs/evo.html';
  // ✨ 진화 = 공용 → 새 창 (열려 있던 진화 창을 다시 씀)
  D.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href]');if(!a||a.pathname!==EV||location.pathname===EV||a.host!==location.host||e.ctrlKey||e.metaKey||e.shiftKey||e.button)return;
    var w=window.open(a.href,'ll_evo');if(w){e.preventDefault();try{w.focus()}catch(x){}}});
  var ex=D.querySelector('.evx');if(ex&&(window.name==='ll_evo'||window.opener)){ex.hidden=false;ex.onclick=function(){window.close();setTimeout(function(){if(history.length>1)history.back();else location.href='/vs/'},250)}}
  // Classic ↔ Adventure: 보던 세계를 따라감
  var sw=D.querySelector('.sdsw a');if(sw){var C2A={ms:'moonspell',fs:'foscari',em:'emergency',og:'guns',cv:'otc',bm:'bloodmoon'},A2C={garlic:'base',lightdark:'base',iceage:'base'};Object.keys(C2A).forEach(function(k){A2C[C2A[k]]=k});
    sw.addEventListener('click',function(){var b=D.querySelector('.cpside .cpt-b.on[data-tab]'),k=b?b.dataset.tab:(location.pathname.match(/\/vs\/adv\/(\w+)\.html/)||[])[1],t=(D.documentElement.dataset.side==='cls'?C2A:A2C)[k];if(t&&!/\/adv\/$/.test(sw.pathname))sw.hash=t;try{sessionStorage.setItem('ll_sw',scrollY+'|'+Date.now())}catch(e){}});
    var pf=function(){if(sw.dataset.pf)return;sw.dataset.pf=1;var l=D.createElement('link');l.rel='prefetch';l.href=sw.pathname;D.head.appendChild(l)};sw.addEventListener('pointerenter',pf);sw.addEventListener('pointerdown',pf);
    try{var z=(sessionStorage.getItem('ll_sw')||'').split('|');sessionStorage.removeItem('ll_sw');if(z[1]&&Date.now()-z[1]<15000){var y=+z[0];scrollTo(0,y);setTimeout(function(){scrollTo(0,y)},60)}}catch(e){}}
  // 처음 안내 (❓)
  var gd=D.querySelector('.gd');if(gd)gd.addEventListener('click',function(){var o=D.createElement('div');o.className='gdov';
    o.innerHTML='<div class="gdbx" role="dialog" aria-label="사용법"><button type="button" class="gdx" aria-label="닫기">✕</button><b class="gdt">이렇게 씁니다</b>'
      +'<div class="gds"><div class="gdp"><span class="gdk on">✓</span><span>레벨 5에 도달</span></div><p><b>① 깬 것만 체크</b>목록에서 이미 깬 해금을 누릅니다. PC 스팀판은 ☰ 메뉴의 💾로 세이브를 넣으면 한 번에 됩니다.</p></div>'
      +'<div class="gds"><div class="gdp"><span>🧭</span><span>추천: 광기의 숲</span></div><p><b>② 🧭 추천 누르기</b>지금 할 수 있는 해금만 골라서 한 판에 같이 할 것끼리 묶어 줍니다.</p></div>'
      +'<div class="gds"><div class="gdp"><span>🌳</span><span>먼저: 날개 얻기</span></div><p><b>③ 막히면 줄 펼치기</b>그 해금을 하려면 먼저 해야 할 것이 나무로 나옵니다.</p></div>'
      +'<div class="gdb"><a class="gdgo" href="/vs/unlocks.html">🏰 Classic 시작하기</a><a href="/vs/howto.html">사용법 더 보기 ›</a></div></div>';
    D.body.appendChild(o);var bye=function(){o.remove();D.removeEventListener('keydown',k);gd.focus()},k=function(e){if(e.key==='Escape')bye()};D.addEventListener('keydown',k);o.addEventListener('click',function(e){if(e.target===o||e.target.closest('.gdx'))bye()});o.querySelector('.gdx').focus()});
  // 뱀서 대문: 내 진행
  [].forEach.call(D.querySelectorAll('.hubp'),function(p){var a=p.dataset.hub==='adv',S={};try{S=JSON.parse(localStorage.getItem(a?'ll_adv_chk':'ll_chk')||'{}')}catch(e){}
    var t=+p.dataset.n,n=Object.keys(S).filter(function(k){return S[k]&&(a?/^ADV_/.test(k):/^(b|ms|fs|em|og|cv|ed|ac|bm|s)-/.test(k))}).length;if(!n)return;n=Math.min(n,t);p.hidden=false;p.querySelector('i').style.width=(n/t*100)+'%';p.querySelector('small').textContent='내 진행 '+n+' / '+t});
})();
