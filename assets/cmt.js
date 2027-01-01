/* 1/2 제이: 💬 댓글 — 세계마다 하나 (클래식 9 · 어드벤처 9) · 해금 페이지 탭을 따라감 · 저장 = 워커 luckeys-comments (tools/cf_comments.js) */
(function(){
  var P=location.pathname,ADV=/^\/vs\/adv\/unlocks\.html/.test(P);if(!ADV&&!/^\/vs\/unlocks\.html/.test(P))return;
  var W='https://luckeys-comments.puhahah.workers.dev',KEY='0x4AAAAAAHNCLCifoWNCF3OX',H=document.documentElement,D=document;
  function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}catch(e){return null}}
  function el(t,c,x){var e=D.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;if(t==='button')e.type='button';return e}
  var adm=ls('ll_me')&&ls('ll_cadm')||'',CNT={},sort='new',w='',off=0,tag=null,reply=0,open=false,pushed=false,seq=0;
  function world(){var b=D.querySelector('.cpt-b.on[data-tab]')||D.querySelector('.cpt-b[data-tab]');var i=b&&b.querySelector('i');return b?{i:i&&i.cloneNode(true),k:(ADV?'a-':'')+b.dataset.tab,n:(b.querySelector('b')||b).textContent.trim(),c:getComputedStyle(b).getPropertyValue('--tc')}:null}
  function api(p,b){var h={};if(b)h['Content-Type']='application/json';if(b&&adm)h.Authorization='Bearer '+adm;
    return fetch(W+p,{method:b?'POST':'GET',headers:h,body:b?JSON.stringify(b):undefined}).then(function(r){return r.json()}).catch(function(){return {err:'연결이 안 됩니다. 잠시 뒤에 다시 해 주세요'}}).then(function(r){if(r.out&&adm){adm='';ls('ll_cadm',null);paint()}return r})}
  var paint=function(){};
  function ago(t){var s=(Date.now()-t)/1e3;if(s<60)return '방금';if(s<3600)return Math.floor(s/60)+'분 전';if(s<86400)return Math.floor(s/3600)+'시간 전';if(s<86400*7)return Math.floor(s/86400)+'일 전';var d=new Date(t);return (d.getFullYear()===new Date().getFullYear()?'':d.getFullYear()+'. ')+(d.getMonth()+1)+'. '+d.getDate()+'.'}

  // 떠 있는 💬
  var fab=el('button','cmfab');fab.setAttribute('aria-label','댓글');fab.appendChild(el('i','','💬'));var fn=el('span','','댓글');fab.appendChild(fn);D.body.appendChild(fab);H.classList.add('hascm');
  function lab(){var n=CNT[w]||0;fn.textContent=n?n:'첫 댓글';if(ttl)ttl.textContent='댓글'+(n?' '+n:'')}

  // 댓글창
  var dim=el('div','cmdim'),box=el('section','cmbox');box.setAttribute('aria-label','댓글');
  box.innerHTML='<div class="cmh"><b class="cmw"></b><small class="cmt"></small><button type="button" class="cmk" hidden title="관리자">🔑</button><button type="button" class="cmx" aria-label="닫기">✕</button></div>'
    +'<div class="cml"><details class="cmnt" hidden><summary></summary><p></p></details><div class="cmn"><b>📌 댓글 규칙</b><ol><li>욕설 · 비난 금지</li><li>광고 · 링크 금지</li><li>공략이 틀렸으면 해금 번호와 함께 꼭 알려 주세요!</li></ol><small>규칙을 어긴 글은 지워지고, 반복되면 글쓰기가 막힙니다.</small></div>'
    +'<div class="cms"><button type="button" data-s="new" class="on">최신순</button><button type="button" data-s="top">인기순</button></div><div class="cmi"></div><button type="button" class="cmm" hidden>더보기</button></div>'
    +'<form class="cmf"><div class="cmto" hidden></div><textarea rows="1" maxlength="500" placeholder="댓글 달기…" aria-label="댓글"></textarea><div class="cmf2"><input class="cmnk" maxlength="12" placeholder="별명" aria-label="별명" autocomplete="off"><input class="cmpw" type="text" inputmode="numeric" maxlength="8" placeholder="숫자 비밀번호" aria-label="숫자 비밀번호 (글을 지울 때 씀)" autocomplete="off"><button type="submit">올리기</button></div><div class="cmts"></div><p class="cme" role="alert" hidden></p></form>';
  D.body.appendChild(dim);D.body.appendChild(box);
  var $=function(s){return box.querySelector(s)},ttl=$('.cmt'),list=$('.cmi'),more=$('.cmm'),form=$('.cmf'),ta=$('textarea'),nk=$('.cmnk'),pw=$('.cmpw'),er=$('.cme'),to=$('.cmto'),ky=$('.cmk');
  nk.value=ls('ll_cnick')||'';
  function err(m){er.textContent=m||'';er.hidden=!m}
  function show(on,pop){if(on===open)return;open=on;H.classList.toggle('cmo',on);
    if(on){sync(true);if(matchMedia('(max-width:640px)').matches){try{history.pushState({cm:1},'');pushed=true}catch(e){}}}
    else{ta.blur();if(pushed){pushed=false;if(!pop)try{history.back()}catch(e){}}}}
  addEventListener('popstate',function(){if(open&&pushed){pushed=false;show(false,true)}});
  function ctop(){var n=D.querySelector('.nbar');if(n)H.style.setProperty('--ct',Math.max(0,n.getBoundingClientRect().bottom)+'px')}ctop();addEventListener('scroll',ctop,{passive:true});addEventListener('resize',ctop);
  fab.onclick=function(){ctop();show(true)};dim.onclick=$('.cmx').onclick=function(){show(false)};
  D.addEventListener('keydown',function(e){if(e.key==='Escape'&&open&&!H.classList.contains('srlock'))show(false)});
  // 폰 자판이 올라오면 그 위로
  if(window.visualViewport){var vv=visualViewport,kb=function(){H.style.setProperty('--kb',Math.max(0,innerHeight-vv.height-vv.offsetTop)+'px')};vv.addEventListener('resize',kb);vv.addEventListener('scroll',kb)}

  function sync(force){var x=world();if(!x)return;var ch=x.k!==w;if(ch){w=x.k;box.style.setProperty('--tc',x.c);var cw=$('.cmw');cw.textContent=(ADV?'⚔️ ':'');if(x.i)cw.appendChild(x.i);cw.appendChild(D.createTextNode(x.n));ta.placeholder=x.n+'에 댓글 달기…';setTag(null);setRe(0)}lab();if(open&&(ch||force))load(0)}
  // 📢 공지: 첫 줄 = 제목 · 처음 볼 때만 펼침, 그다음엔 한 줄
  var nts=0;function note(x){var d=$('.cmnt');d.hidden=!x;if(!x||x.ts===nts)return;nts=x.ts;var i=x.t.indexOf('\n');d.querySelector('summary').textContent='📢 '+(i<0?x.t:x.t.slice(0,i));d.querySelector('p').textContent=i<0?'':x.t.slice(i+1).trim();d.classList.toggle('one',i<0);d.open=ls('ll_cnt')!==String(x.ts);ls('ll_cnt',String(x.ts))}
  function load(o){var my=++seq;off=o;if(!o){list.innerHTML='';list.appendChild(el('p','cmz','불러오는 중…'))}more.hidden=true;
    api('/list?w='+w+'&sort='+sort+'&off='+o).then(function(r){if(my!==seq)return;if(!o)list.innerHTML='';
      if(r.err){list.appendChild(el('p','cmz',r.err));return}
      CNT[w]=r.n;lab();if(!o)note(r.nt);r.c.forEach(function(c){list.appendChild(item(c))});more.hidden=!r.more;
      if(!o&&!r.c.length)list.appendChild(el('p','cmz','아직 댓글이 없습니다 · 첫 댓글을 남겨 보세요 🗝️'))})}
  more.onclick=function(){load(off+30)};
  [].forEach.call(box.querySelectorAll('.cms button'),function(b){b.onclick=function(){sort=b.dataset.s;[].forEach.call(b.parentNode.children,function(x){x.classList.toggle('on',x===b)});load(0)}});

  function rowEl(k){return [].filter.call(D.querySelectorAll(ADV?'details.ul input[data-k]':'details.ul[data-id]'),function(e){return (ADV?e.dataset.k:e.dataset.id)===k}).map(function(e){return e.closest('details')})[0]}
  function go(k){var d=rowEl(k);if(!d)return;if(!d.offsetParent){flash('아직 숨은 해금입니다 (먼저 할 해금이 있습니다)');return}if(innerWidth<1200)show(false);
    setTimeout(function(){d.open=true;d.scrollIntoView({block:'center',behavior:'smooth'});d.classList.add('cmhit');setTimeout(function(){d.classList.remove('cmhit')},1800)},80)}
  var ft;function flash(m){err(m);clearTimeout(ft);ft=setTimeout(function(){err('')},3500)}

  function item(c){var d=el('article','cmc'+(c.a?' cma':''));d.dataset.id=c.id;
    if(!c.t){d.appendChild(el('p','cmz','지운 댓글입니다'))}
    else{var h=el('div','cmhd');h.appendChild(el('b','',(c.a?'🔑 ':'')+c.n));h.appendChild(el('small','',ago(c.ts)));d.appendChild(h);
      if(c.row){var t=el('button','cmtag',c.rt||'해금 줄');t.onclick=function(){go(c.row)};d.appendChild(t)}
      d.appendChild(el('p','cmb',c.t));
      var a=el('div','cmac'),l=el('button','cmlk'+(c.lk?' on':''),'👍'+(c.l?' '+c.l:''));l.setAttribute('aria-pressed',!!c.lk);
      l.onclick=function(){if(l.disabled)return;l.disabled=true;api('/like',{id:c.id}).then(function(r){l.disabled=false;if(r.err)return flash(r.err);l.classList.toggle('on',r.on);l.setAttribute('aria-pressed',!!r.on);l.textContent='👍'+(r.l?' '+r.l:'')})};a.appendChild(l);
      var re=el('button','','답글');re.onclick=function(){setRe(c.p||c.id,c.n);ta.focus()};a.appendChild(re);
      var m=el('button','cmdt','⋯');m.setAttribute('aria-label','더 보기');m.onclick=function(){menu(d,c)};a.appendChild(m);d.appendChild(a)}
    (c.r||[]).forEach(function(r){var x=item(r);x.classList.add('cmr');d.appendChild(x)});return d}
  function menu(d,c){var o=d.querySelector(':scope>.cmmn');if(o){o.remove();return}o=el('div','cmmn');
    function btn(t,f){var b=el('button','',t);b.onclick=function(){f(b)};o.appendChild(b)}
    function done(r){if(r.err)return flash(r.err);load(0)}
    if(adm){btn('🗑️ 삭제',function(b){if(!b.dataset.y){b.dataset.y=1;b.textContent='🗑️ 한 번 더 누르면 삭제';return}api('/adm',{act:'del',id:c.id}).then(done)});btn('🙈 가리기',function(){api('/adm',{act:'hide',id:c.id}).then(done)});btn('⛔ 7일 글쓰기 막기',function(b){if(!b.dataset.y){b.dataset.y=1;b.textContent='⛔ 한 번 더 누르면 막기';return}api('/adm',{act:'block',id:c.id,days:7}).then(function(r){b.textContent=r.err||'⛔ 막았습니다'})})}
    else{if(!c.a){var i=el('input');i.inputMode='numeric';i.maxLength=8;i.placeholder='숫자 비밀번호';i.setAttribute('aria-label','글 비밀번호');i.autocomplete='off';o.appendChild(i);btn('🗑️ 내 글 지우기',function(){if(!/^\d{4,8}$/.test(i.value)){i.focus();return flash('글 쓸 때 적은 숫자 비밀번호를 적어 주세요')}api('/del',{id:c.id,pw:i.value}).then(done)});
      btn('🚨 신고',function(b){b.disabled=true;api('/report',{id:c.id}).then(function(r){b.textContent=r.err||'🚨 신고했습니다'})})}else o.appendChild(el('small','','럭키가 쓴 글입니다'))}
    d.insertBefore(o,d.querySelector(':scope>.cmac').nextSibling)}

  // 쓰기 · 사람 확인은 글칸을 눌렀을 때만 불러옴
  function setTo(){to.innerHTML='';to.hidden=!(tag||reply);if(!tag&&!reply)return;to.appendChild(el('span','',reply?'↳ '+reply.n+' 님에게 답글':'💬 '+tag.t));var x=el('button','','✕');x.setAttribute('aria-label','빼기');x.onclick=function(){reply=0;tag=null;setTo()};to.appendChild(x)}
  function setTag(t){tag=t;if(t)reply=0;setTo()}function setRe(id,n){reply=id?{id:id,n:n}:0;if(id)tag=null;setTo()}
  var wid=null,tok='',wait=null,lod=0;
  function ts(){if(adm||lod)return;lod=1;window.cmTs=function(){wid=turnstile.render($('.cmts'),{sitekey:KEY,action:'comment',appearance:'interaction-only',language:'ko',callback:function(t){tok=t;if(wait){var f=wait;wait=null;f()}},'expired-callback':function(){tok='';turnstile.reset(wid)},'error-callback':function(){tok='';if(wait){wait=null;busy(false);err('사람 확인이 안 됐습니다. 새로고침 뒤에 다시 해 주세요')}return true}})};
    var s=el('script');s.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=cmTs';s.async=true;s.onerror=function(){lod=0;if(wait){wait=null;busy(false);err('사람 확인을 불러오지 못했습니다')}};D.head.appendChild(s)}
  function busy(b){var s=$('.cmf2 button');s.disabled=b;s.textContent=b?'올리는 중…':'올리기'}
  function grow(){ta.style.height='auto';ta.style.height=Math.min(140,ta.scrollHeight+2)+'px'}
  ta.addEventListener('focus',function(){form.classList.add('on');ts()});ta.addEventListener('input',grow);
  pw.addEventListener('input',function(){pw.value=pw.value.replace(/\D/g,'')});
  form.addEventListener('submit',function(e){e.preventDefault();err('');var t=ta.value.trim();if(!t){ta.focus();return}
    if(!adm){if(!nk.value.trim()){nk.focus();return err('별명을 적어 주세요')}if(!/^\d{4,8}$/.test(pw.value)){pw.focus();return err('비밀번호는 숫자 4~8자리입니다 (글을 지울 때 씁니다)')}}
    busy(true);var send=function(){var k=tok;tok='';
      api('/add',{w:w,nick:nk.value.trim(),pw:pw.value,body:t,token:k,parent:reply?reply.id:0,row:tag?tag.k:'',rt:tag?tag.t:''}).then(function(r){busy(false);if(wid!==null)turnstile.reset(wid);if(r.err)return err(r.err);
        ls('ll_cnick',nk.value.trim());ta.value='';grow();setTag(null);setRe(0);form.classList.remove('on');ta.blur();sort='new';[].forEach.call(box.querySelectorAll('.cms button'),function(b){b.classList.toggle('on',b.dataset.s==='new')});load(0);$('.cml').scrollTop=0})};
    if(adm||tok)send();else{wait=send;ts();setTimeout(function(){if(wait===send){wait=null;busy(false);err('사람 확인이 늦어집니다. 다시 눌러 주세요')}},20000)}});

  // 해금 줄 안 "💬 이 줄 얘기"
  D.addEventListener('toggle',function(e){var d=e.target;if(!d.open||!d.matches||!d.matches('details.ul'))return;var b=d.querySelector('.bdy');if(!b||b.querySelector('.cmrow'))return;
    var i=d.querySelector('input[data-k]'),k=ADV?(i&&i.dataset.k):d.dataset.id;if(!k)return;
    var r=el('button','cmrow','💬 이 줄 얘기');r.onclick=function(){var n=(d.querySelector('summary .n')||{}).textContent||'',t=d.querySelector('summary .tt'),c=t?t.cloneNode(true):null;if(c)[].forEach.call(c.querySelectorAll('.oy,.lkw,small'),function(x){x.remove()});
      t=(n.replace(/^(\d)/,'#$1')+' '+(c?c.textContent:'')).replace(/\s+/g,' ').trim();show(true);setTag({k:k,t:t.length>34?t.slice(0,33)+'…':t});setTimeout(function(){ta.focus()},60)};b.appendChild(r)},true);

  // 탭 따라가기
  var side=D.querySelector('.cpside')||D.body;new MutationObserver(function(){sync()}).observe(side,{subtree:true,attributes:true,attributeFilter:['class']});

  // 관리자 (?me=1 로 들어온 브라우저에서만 🔑 보임) = 비밀번호 없이 이 기기를 등록 · 열쇠는 이 브라우저에만 · 숫자 네 자리를 유화가 승인
  if(ls('ll_me')){ky.hidden=false;paint=function(){ky.classList.toggle('on',!!adm);box.classList.toggle('isadm',!!adm);if(adm)form.classList.remove('on')};paint();
    var poll,wd=ls('ll_cdev');
    function okd(k){clearInterval(poll);adm=k;ls('ll_cadm',k);ls('ll_cdev',null);wd=null;var o=$('.cmad');if(o)o.remove();paint();if(open)load(0)}
    function ask(){return api('/dev',{act:'st',k:wd}).then(function(r){if(r.ok)okd(wd);return r})}
    if(!adm&&wd)ask();
    function reg(o){o.innerHTML='';o.appendChild(el('b','','📱 이 기기를 관리자로 등록'));
      var show1=function(r){if(r.ok)return okd(wd);if(r.err)return flash(r.err);if(!r.code){ls('ll_cdev',null);wd=null;return reg(o)}o.innerHTML='';o.appendChild(el('b','','📱 등록 숫자'));o.appendChild(el('div','cmcd',r.code));o.appendChild(el('p','','이 숫자를 유화에게 알려 주세요 · 승인되면 저절로 켜집니다 (1시간 안에)'));
        clearInterval(poll);poll=setInterval(function(){if(!o.isConnected)return clearInterval(poll);if(!D.hidden)ask()},5000)};
      if(wd)return ask().then(show1);
      var b=el('button','','이 기기 등록');b.onclick=function(){b.disabled=true;var a=crypto.getRandomValues(new Uint8Array(32)),k=[].map.call(a,function(x){return ('0'+x.toString(16)).slice(-2)}).join('');api('/dev',{act:'new',k:k}).then(function(r){b.disabled=false;if(!r.err){wd=k;ls('ll_cdev',k)}show1(r)})};o.appendChild(el('p','','한 번만 하면 다음부터는 저절로 들어갑니다'));o.appendChild(b)}
    ky.onclick=function(){var o=$('.cmad');if(o){o.remove();return}o=el('div','cmad');$('.cml').insertBefore(o,$('.cml').firstChild);$('.cml').scrollTop=0;
      if(!adm)return reg(o);
      o.appendChild(el('b','','🔑 살펴볼 글'));var out=el('button','','이 기기 로그아웃');out.onclick=function(){adm='';ls('ll_cadm',null);paint();o.remove();load(0)};
      api('/adm',{act:'list'}).then(function(r){if(r.err){o.appendChild(el('p','',r.err));o.appendChild(out);return}var n=0;
        r.c.forEach(function(c){if(!(c.st||c.flag||c.rep))return;n++;var p=el('div','cmq');p.appendChild(el('small','',c.w+' · '+c.n+(c.st?' · 🙈 가려짐':'')+(c.rep?' · 🚨 '+c.rep:'')+(c.flag?' · ⚠️ 낱말':'')));p.appendChild(el('p','',c.t));
          var y=el('button','','✅ 괜찮음'),x=el('button','','🗑️ 삭제');y.onclick=function(){api('/adm',{act:'show',id:c.id}).then(function(){p.remove();load(0)})};x.onclick=function(){api('/adm',{act:'del',id:c.id}).then(function(){p.remove();load(0)})};p.appendChild(y);p.appendChild(x);o.appendChild(p)});
        if(!n)o.appendChild(el('p','','살펴볼 글이 없습니다'));o.appendChild(out)})}}

  // 주소 끝 #cmt = 댓글창 바로 열기 (알림 띠 · 진행 현황)
  function hopen(){if(location.hash!=='#cmt')return;try{history.replaceState(history.state,'',location.pathname+location.search)}catch(e){}ctop();show(true)}addEventListener('hashchange',hopen);
  sync();hopen();fetch(W+'/counts').then(function(r){return r.json()}).then(function(r){if(!r.err)CNT=r;lab()}).catch(function(){});
})();
