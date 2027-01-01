// 12/26 ADV 책 페이지: 체크 저장 · 🧭 이번 판 추천(묶음) · 공략만 보기
(function(){
var bk=document.querySelector('.advbook');if(!bk)return;var STORY=bk.classList.contains('story');
var IN=[].slice.call(bk.querySelectorAll('input[data-k]'));
IN.forEach(function(i){i.addEventListener('click',function(e){e.stopPropagation()});
 i.addEventListener('change',function(){ADVCHK.set(i.dataset.k,i.checked);if(!STORY)reco()})});ADVCHK.marks();   // 1/2 체크 = 저장만 (advchk.js) · 정리는 🔄 갱신
var SEC={};[].forEach.call(bk.querySelectorAll('.advch[data-sk]'),function(s){SEC[s.dataset.sk]=s});
function lab(li){return (li.querySelector('label')||li.querySelector('.rt')).innerHTML.replace(/<input[^>]*>/,'')}
function lk(li){var s=li.closest('.advch'),k=li.querySelector('input').dataset.k;if(STORY)return li.outerHTML.replace(' data-n=',' data-jn=').replace('data-k=','data-rk=').replace(' open=""','');return '<li><a href="#'+(s&&s.id||'')+'">'+lab(li)+'</a></li>'}
// 12/28 제이: 에피소드가 열릴 때 이야기 전용 화면 → 글이 아래에서 위로 천천히(크레딧처럼) → 다 올라가면 점점 흐려지며 책 페이지
// ONCE=false = 테스트 중엔 페이지 열 때마다 · 공개할 때 true (에피소드마다 1번)
var ONCE=!/^\/vs\/test\//.test(location.pathname),SEEN={};try{SEEN=JSON.parse(localStorage.getItem('ll_adv_seen')||'{}')}catch(e){}
var RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches,PLAYED={};
function typeOnce(sec){
 var k=sec.dataset.sk;if(!k||PLAYED[k]||(ONCE&&SEEN[k]))return;PLAYED[k]=1;
 Object.keys(SEC).forEach(function(x){if(!SEC[x].hidden)SEEN[x]=1});try{localStorage.setItem('ll_adv_seen',JSON.stringify(SEEN))}catch(e){}
 var p=sec.querySelector('.advstory');if(!p)return;   // 1/1: 애니메이션 줄이기 켠 PC도 인트로 보여 줌 (움직임 없이 전체 글)
 var no=sec.querySelector('.advno'),h=sec.querySelector('h2'),ov=document.createElement('div');ov.className='advov';
 ov.style.setProperty('--adv',getComputedStyle(bk).getPropertyValue('--adv'));
 if(sec.dataset.bg){ov.classList.add('hasbg');ov.style.setProperty('--bg','url("'+sec.dataset.bg+'")')}   // 12/28 제이: 이야기에 맞는 동화책 그림 배경
 // 12/28 제이: 공백 줄이기 → 가운데 박스 · 박스 높이 = 글 길이 (최대 화면 60%) · 짧으면 나타나서 머물기 · 길면 넘치는 만큼만 올라감
 ov.innerHTML='<div class="advovb"><small>'+(no?no.textContent.split(' · ')[0]:'')+'</small><h2>'+(h?h.textContent:'')+'</h2><div class="advovw"><p></p></div></div>';
 var q=ov.querySelector('p'),w=ov.querySelector('.advovw');
 // 12/29 제이: 말하듯이 2~3단어씩 한 줄 · 전체 최대 10초 · 넘치면 새 줄 나올 때마다 위로 밀림
 var ws=p.textContent.trim().split(/\s+/),lines=[],cur=[];
 ws.forEach(function(x,i){cur.push(x);var t=cur.join(' '),end=/[,.?!…]$/.test(x),pt=/(이|가|을|를|은|는|의|로|에서|에게|고|며|서|면|지만|와|과|도)$/.test(x.replace(/["'”’)]+$/,''));
  var nx=ws[i+1]||'',nshort=nx&&nx.length<=3&&/[,.?!…]$/.test(nx),vb=/(고|며|서|면|지만|하여|해서)$/.test(x.replace(/[,.]+$/,''));
  if(!nshort&&(end||vb||(cur.length>=2&&pt)||t.length>=12)||i==ws.length-1){lines.push(t);cur=[]}});
 lines.forEach(function(t){var sp=document.createElement('span');sp.className='advph';sp.textContent=t;q.appendChild(sp)});
 document.body.appendChild(ov);document.documentElement.classList.add('advlock');
 var n=lines.length,sps=q.querySelectorAll('.advph'),lh=sps[0]?sps[0].offsetHeight:36,ph=q.offsetHeight;
 // 12/29 제이: 창 = 위아래 한 줄씩 여유 (최대 7줄) · 새 줄은 아래 여유 칸 위에서 나오고 · 넘치면 부드럽게 계속 올라감
 var wh=Math.min(ph+lh*2,lh*7,Math.round(innerHeight*0.62));q.style.paddingTop=lh+'px';q.style.paddingBottom=Math.round(lh*0.8)+'px';
 w.style.height=wh+'px';w.classList.add('ovf');
 var fi=1,hold=2,step=Math.max(0.4,Math.min(1,(10-fi-hold)/n)),T=fi+n*step+hold;
 if(RM){w.style.height='auto';w.classList.remove('ovf');q.style.paddingTop='0';step=0;T=fi+Math.max(4,n*0.5+2)}   // 1/1 제이 PC = 애니메이션 줄이기 → 안 잘리게 전체 글 한 번에   // 줄당 최대 1초 · 많으면 빨리 · 합계 10초 이하
 ov.style.setProperty('--T',(T+2)+'s');
 var vis=wh-lh*2,k=-1;[].forEach.call(sps,function(sp,i){if(k<0&&sp.offsetTop-sps[0].offsetTop+sp.offsetHeight>vis)k=i});
 var tot=k<0?0:(ph-vis+lh*0.8),t0=k<0?0:fi+k*step-step/2,t1=fi+(n-1)*step+0.6;   // 1/1 제이: 아래 여백 (마지막 줄이 흐림에 안 걸리게)
 requestAnimationFrame(function(){requestAnimationFrame(function(){ov.classList.add('in');
  var y0=sps[0]?sps[0].offsetTop:0;q.style.transition='transform '+Math.min(0.9,step*0.9)+'s ease-out';
  [].forEach.call(sps,function(sp,i){setTimeout(function(){sp.classList.add('on');   // 1/1 제이: 새 줄이 나올 때 그 줄이 아래 흐림 위에 오도록 한 칸씩 올림
   var need=Math.max(0,(sp.offsetTop-y0+lh)+sp.offsetHeight+wh*0.12+lh*0.6-wh);if(need>0&&!RM)q.style.transform='translateY('+(-need)+'px)'},(fi+i*step)*1000)})})});
 setTimeout(function(){ov.classList.add('out');document.documentElement.classList.remove('advlock');sec.scrollIntoView({block:'start'})},T*1000);
 setTimeout(function(){ov.remove()},T*1000+2100)}
var ENDGO=/[?&]end=1/.test(location.search);   // ?end=1 = 테스트용 강제 재생
function ending(bx){
 var tt=(document.querySelector('.advbook h1')||document.querySelector('h1')||{}).textContent||'',ov=document.createElement('div');ov.className='advov advfx';
 ov.style.setProperty('--adv',getComputedStyle(bk).getPropertyValue('--adv'));if(bx.dataset.endbg){ov.classList.add('hasbg');ov.style.setProperty('--bg','url("'+bx.dataset.endbg+'")')}   // 12/30 제이: 엔딩 동화책 그림
 ov.innerHTML='<div class="advovb"><small>THE END</small><h2>'+tt.replace(/[<>&]/g,'')+'</h2><div class="advovw"><p></p></div></div>';
 var q=ov.querySelector('p'),w=ov.querySelector('.advovw'),ws=bx.dataset.end.split(/\s+/),lines=[],cur=[];
 ws.forEach(function(x,i){cur.push(x);var t=cur.join(' '),end=/[,.?!…"]$/.test(x),pt=/(이|가|을|를|은|는|의|로|에서|에게|고|며|서|면|지만|와|과|도)$/.test(x.replace(/["'”’)]+$/,''));
  if(end||(cur.length>=2&&pt)||t.length>=12||i==ws.length-1){lines.push(t);cur=[]}});
 lines.forEach(function(t){var sp=document.createElement('span');sp.className='advph';sp.textContent=t;q.appendChild(sp)});
 document.body.appendChild(ov);document.documentElement.classList.add('advlock');
 var n=lines.length,sps=q.querySelectorAll('.advph'),lh=sps[0]?sps[0].offsetHeight:36,ph=q.offsetHeight,wh=Math.min(ph+lh*2,lh*7,Math.round(innerHeight*0.62));
 q.style.paddingTop=lh+'px';q.style.paddingBottom=Math.round(lh*0.8)+'px';w.style.height=wh+'px';w.classList.add('ovf');
 if(RM){w.style.height='auto';w.classList.remove('ovf');q.style.paddingTop='0'}   // 1/1 제이 PC = 애니메이션 줄이기 → 잘리던 원인 · 전체 글 한 번에
 var fi=1,step=RM?0:Math.max(0.5,Math.min(1.1,10/n)),vis=wh-lh*2,k=-1;[].forEach.call(sps,function(sp,i){if(k<0&&sp.offsetTop-sps[0].offsetTop+sp.offsetHeight>vis)k=i});
 var tot=k<0?0:(ph-vis+lh*0.8),t0=k<0?0:fi+k*step-step/2,t1=fi+(n-1)*step+0.6,T=RM?fi+Math.max(5.5,n*0.5+3):fi+(n-1)*step+5.5;   // 1/1 제이: 아래 여백 · 마지막 줄 나오고 5.5초 머문 뒤 완주 카드
 requestAnimationFrame(function(){requestAnimationFrame(function(){ov.classList.add('in');
  var y0=sps[0]?sps[0].offsetTop:0;q.style.transition='transform '+Math.min(0.9,step*0.9)+'s ease-out';
  [].forEach.call(sps,function(sp,i){setTimeout(function(){sp.classList.add('on');   // 1/1 제이: 새 줄이 나올 때 그 줄이 아래 흐림 위에 오도록 한 칸씩 올림
   var need=Math.max(0,(sp.offsetTop-y0+lh)+sp.offsetHeight+wh*0.12+lh*0.6-wh);if(need>0&&!RM)q.style.transform='translateY('+(-need)+'px)'},(fi+i*step)*1000)})})});
 var done=0;function card(){if(done)return;done=1;   // 2) 완주 카드
  var fs=[].map.call(bk.querySelectorAll('.advparty .advc img'),function(im,i){return '<img src="'+im.getAttribute('src')+'" alt="" style="--i:'+i+'">'}).join('');
  ov.querySelector('.advovb').innerHTML='<small>COMPLETE</small><h2>'+tt.replace(/[<>&]/g,'')+'</h2><div class="advfaces">'+fs+'</div><div class="advstamp">🏆 완주!</div><p class="advsm">화면을 누르면 닫힙니다</p>';
  setTimeout(function(){ov.classList.add('stamp');if(!RM)confetti(ov)},400+bk.querySelectorAll('.advparty .advc').length*90);
  ov.addEventListener('click',function(){ov.classList.add('out');document.documentElement.classList.remove('advlock');setTimeout(function(){ov.remove()},2100)})}
 setTimeout(card,T*1000);ov.addEventListener('click',card,{once:true})}
function confetti(ov){   // 3) 금화 · 폭죽 2~3초
 var em=['🪙','🪙','🪙','✨','🎉','💰'];for(var i=0;i<46;i++){var c=document.createElement('i');c.className='advcf';c.textContent=em[i%em.length];
  c.style.left=Math.random()*100+'%';c.style.animationDelay=(Math.random()*0.9)+'s';c.style.animationDuration=(1.6+Math.random()*1.2)+'s';c.style.fontSize=(16+Math.random()*16)+'px';ov.appendChild(c)}}
// 1/2 제이: 👤 캐릭터 선택 v1 (캐슬) · 고른 캐릭터 = ll_adv_pick
var PKC='';try{PKC=localStorage.getItem('ll_adv_pick')||''}catch(e){}
function pick(D,L,jl,ch,has){
 var by={};L.forEach(function(li){by[li.dataset.n]=li});
 var left=function(n){return by[n]&&!by[n].querySelector('input').checked},can=function(n){var d=by[n].dataset;return (!d.need||d.need.split(' ').every(has))};
 Object.keys(D.on).forEach(function(n){if(by[n])by[n].style.display=''});   // 숨김 풀고 다시 계산
 var star={};D.st.forEach(function(s){if(left(s[0])&&!by[s[0]].closest('.advch').hidden)star[s[1]]=1});
 var own={};D.ch.forEach(function(c){c.n.forEach(function(n){own[n]=1})});
 var cs=D.ch.filter(function(c){return ch[c.c]&&c.n.some(left)});
 cs.forEach(function(c){c.r=star[c.c]?-1:(c.g&&left(c.sv)?0:c.sv&&left(c.sv)?1:2)});cs.sort(function(a,b){return a.r-b.r});
 var cur=cs.filter(function(c){return c.c==PKC})[0]||cs[0],h='';
 if(cur){
  h+='<div class="advpk"><small>👤 누구로 할까요 <i>'+(cs.some(function(c){return star[c.c]})?'⭐ = 다음 에피 열기 좋음 · ':'')+'🎁 = 패시브 보상</i></small><div class="advpks">'+cs.map(function(c){return '<button type="button" class="advpb'+(c===cur?' on':'')+'" data-pk="'+c.c+'">'+(star[c.c]?'<u>⭐</u>':'')+'<img src="'+c.i+'" alt=""><b>'+c.s+'</b>'+(c.g&&left(c.sv)?'<em>🎁<img src="'+c.g[0]+'" alt="'+c.g[1]+'" title="'+c.g[1]+'"></em>':'')+'</button>'}).join('')+'</div></div>';
  h+='<div class="advg"><h3>🧛 '+cur.nm+' 판</h3>'+cur.n.filter(left).map(function(n){if(can(n))return lk(by[n]);
   return '<div class="advneed">'+lk(by[n])+'</div>'}).join('')+'</div>'}
 var w=jl.filter(function(li){return !own[li.dataset.n]}),cin={};
 if(w.length)h+='<div class="advg"><h3>🗺️ 이 판에서 같이</h3>'+w.map(lk).join('')+'</div>';
 var shown={};w.forEach(function(li){shown[li.dataset.n]=1});if(cur)cur.n.forEach(function(n){shown[n]=1});
 var hasOwn={};D.ch.forEach(function(c){if(ch[c.c])c.n.forEach(function(n){hasOwn[n]=1})});   // 1/2 그 캐릭터가 합류했으면 사탕 칸엔 안 나옴 (#60)
 var cd=D.cd.filter(function(d){return left(d.n)&&!shown[d.n]&&!hasOwn[d.n]&&d.need.every(has)});
 if(cd.length){var a=cd.slice(0,5),b=cd.slice(5),f=function(d){return lk(by[d.n])};
  h+='<details class="advg advcd"><summary>🍬 사탕 상자가 나오면 <small>'+cd.length+'개</small></summary><p class="advsm">본편에서 캐슬 스킬을 해금해 둔 경우에만 사탕 상자에 나옵니다. 안 나오면 그 캐릭터가 합류한 뒤에 하면 됩니다.</p>'+a.map(f).join('')+(b.length?'<details class="advcm"><summary>➕ 더보기 '+b.length+'개</summary>'+b.map(f).join('')+'</details>':'')+'</details>'}
 Object.keys(D.on).forEach(function(n){if(by[n]&&left(n)&&ch[D.on[n]])by[n].style.display='none'});   // 그 캐릭터가 아니면 절대 안 되는 것 = 그 캐릭터 판에만 (중복 X · 합류 전이면 지도 아래에 보임)
 return h||'<p class="advsm">이 에피소드의 목표만 남았습니다. 위 🎯 목록을 끝내고 🔄 갱신!</p>'}
document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.advpb');if(!b)return;PKC=b.dataset.pk;try{localStorage.setItem('ll_adv_pick',PKC)}catch(x){}var o=bk.querySelector('.advcd'),op=o&&o.open;reco();o=bk.querySelector('.advcd');if(o)o.open=!!op});
function reco(){
 var bx=bk.querySelector('.advreco');if(!bx)return;var st={},ch={},un={};st[bx.dataset.s0]=1;ch[bx.dataset.c0]=1;
 var L=[].slice.call(bk.querySelectorAll('.advch [data-n]'));
 L.forEach(function(li){if(li.querySelector('input').checked){un[li.querySelector('input').dataset.k.split(':')[1]]=1;if(li.dataset.us)st[li.dataset.us]=1;if(li.dataset.uc)ch[li.dataset.uc]=1}});
 var ok=[];L.forEach(function(li){var d=li.dataset,done=li.querySelector('input').checked,can=(!d.st||st[d.st])&&(!d.ch||ch[d.ch]);
  li.classList.toggle('lock',!done&&!can);li.classList.toggle('now',!done&&can);if(!done&&can)ok.push(li)});
 if(STORY){var last=null;Object.keys(SEC).forEach(function(k){var on=!!st[k];SEC[k].hidden=!on;if(on)last=SEC[k]});
  var any0=bk.querySelector('.advany'),end=bk.querySelector('.advend');if(end)end.hidden=!!ok.length||L.some(function(li){return !li.querySelector('input').checked});
  if(last)last.after(bx);
  if(last)typeOnce(last);
  // 1/2 제이: "열었다 ≠ 끝났다" → 그 에피 해금을 다 해야 ✅ · 남은 에피는 안 접음 (눌러서 접을 수는 있음)
  var nav=[];Object.keys(SEC).forEach(function(k,i){var sc=SEC[k],on=!!st[k],left=L.filter(function(li){return (li.dataset.st==k||li.closest('.advch')===sc)&&!li.querySelector('input').checked}).length;
   var past=on&&(sc!==last||!left);sc.classList.toggle('past',past);sc.classList.toggle('open',past&&left>0&&!sc.dataset.uf);
   var fr=sc.querySelector('.advfold .fr'),fk=sc.querySelector('.advfold .fk');if(fr)fr.textContent=left?' · 남은 '+left:'';if(fk)fk.hidden=left>0;
   var lf=sc.querySelector('.advleft');if(lf)lf.remove();   // 1/2 제이: 남은 N = 뭐가 남았는지 그 에피에서 바로 보이게 (일지에서 캐릭터를 골라야 보이던 것 포함)
   var D=ADVCHK.pre(bk.dataset.adv||''),R=past&&left&&D?L.filter(function(li){return li.dataset.st==k&&li.closest('.advch')!==sc&&!li.querySelector('input').checked}):[];
   if(R.length){lf=document.createElement('div');lf.className='advleft';lf.innerHTML='<b>🎯 이 에피에 남은 것</b>'+R.map(function(li){var q=D.it[li.dataset.n];return '<label class="advq"><input type="checkbox" data-qk="'+bk.dataset.adv+':'+q.k+'"> <span><b>'+q.l+'</b>'+(q.r?' → '+q.r:'')+'</span></label>'}).join('');
    var at=sc.querySelector('.advtodo')||sc.querySelector('.advmapw');at.after(lf)}
   nav.push(on?'<button type="button" data-ep="'+k+'" class="'+(left?'left':'ok')+'" title="'+sc.dataset.nm+'">'+(i+1)+' '+(left?'<b>남은 '+left+'</b>':'✅')+'</button>':'<span>'+(i+1)+' 🔒</span>')});
  [].forEach.call(bk.querySelectorAll('.advepn'),function(e){e.innerHTML=nav.join('')});
  [].forEach.call(bk.querySelectorAll('.advgap'),function(x){x.remove()});   // 1/2 제이: 뒤 에피만 체크 → 가운데 에피가 사라져 보이던 것
  if(ADVCHK.pre(bk.dataset.adv||''))Object.keys(SEC).forEach(function(k,i,A){if(st[k]||!A.slice(i+1).some(function(x){return st[x]}))return;
   var o=L.filter(function(li){return li.dataset.us==k})[0];if(!o)return;var g=document.createElement('button');g.type='button';g.className='advgap';
   g.innerHTML='📖 EPISODE '+(i+1)+' · '+SEC[k].dataset.nm+'<small>게임에서 이미 열려 있으면 누르세요</small>';
   g.addEventListener('click',function(){ADVCHK.set(o.querySelector('input').dataset.k,true);reco()});SEC[k].before(g)});
  var ks=Object.keys(SEC),ep=bk.querySelector('.advep span');if(ep&&last)ep.textContent=ks.indexOf(last.dataset.sk)+1;
  var mem=[].slice.call(bk.querySelectorAll('.advparty .advc')),got=0;
  mem.forEach(function(m){var on=!!ch[m.dataset.c],b=m.querySelector('b');if(!m.dataset.nm)m.dataset.nm=b.textContent;if(!m.dataset.pk)m.dataset.pk=m.dataset.pop||'';
   m.classList.toggle('unk',!on);b.textContent=on?m.dataset.nm:'???';if(on){m.setAttribute('data-pop',m.dataset.pk);got++}else m.removeAttribute('data-pop')});
  var cn=bk.querySelector('.advcnt');if(cn)cn.textContent=got+' / '+mem.length}
 if(L.length&&L.every(function(li){return li.querySelector('input').checked})){   // 12/29 제이: 완주 → 엔딩 글 → 완주 카드 → 축하
  bx.querySelector('.advrl').innerHTML='<p>🏆 다 끝났습니다!</p>'+(bx.dataset.end?'<button type="button" class="advendb">📖 엔딩 다시 보기</button>':'');
  var eb=bx.querySelector('.advendb');if(eb)eb.addEventListener('click',function(){ending(bx)});
  var EK='ll_adv_end_'+location.pathname;if(bx.dataset.end&&(ENDGO||!localStorage.getItem(EK))){ENDGO=0;try{localStorage.setItem(EK,1)}catch(e){}ending(bx)}
  return}
 if(!ok.length){bx.querySelector('.advrl').innerHTML='<p>🏆 다 끝났습니다!</p>';return}
 var c0=bx.dataset.c0,free=function(li){var d=li.dataset;return !d.st&&(!d.ch||(d.ch==c0&&!d.min))};
 var any=ok.filter(free),bySt={},byCh={};
 ok.forEach(function(li){var d=li.dataset;if(free(li))return;if(d.ch)(byCh[d.ch]=byCh[d.ch]||[]).push(li);else if(d.st)(bySt[d.st]=bySt[d.st]||[]).push(li)});
 if(STORY){var h1=!!bx.dataset.hide1&&Object.keys(SEC).filter(function(k){return st[k]}).length<2;[].forEach.call(bx.querySelectorAll('.advrl,.advlg'),function(e){e.hidden=h1});   // 목록만 숨김 · 🔄 갱신 버튼은 남김
  // 1/1 제이: 해금 순서도 = 필요한 것(data-need: s:장 · c:캐릭터 · a|b 하나만) 다 갖춰지면 원정 일지 · 게임 번호순 · 지도 아래(다음 맵 해금)는 빼고
  var has=function(z){return z.split('|').some(function(x){return x.slice(0,2)=='s:'?st[x.slice(2)]:x.slice(0,2)=='c:'?ch[x.slice(2)]:x.slice(0,2)=='u:'?un[x.slice(2)]:1})};
  var jl=ok.filter(function(li){var d=li.dataset;if(d.main)return false;if(d.need!==undefined)return (d.need?d.need.split(' ').every(has):true)&&(!d.af||st[d.af])&&(!d.acx||ch[d.acx]);return (free(li)||d.ch&&d.ch!=c0&&!d.st)&&(!d.af||st[d.af])&&(!d.acx||ch[d.acx])}).sort(function(a,b){return a.dataset.n-b.dataset.n});
  // 12/28 제이: 열외 칸 = 아직 안 열린 장의 해금인데 랜덤 이벤트로 먼저 풀릴 수 있는 것
  var rx=L.filter(function(li){var d=li.dataset;return d.rnd&&!li.querySelector('input').checked&&d.st&&!st[d.st]});
  var PK=bx.querySelector('.advpick');
  bx.querySelector('.advrl').innerHTML=PK?pick(JSON.parse(PK.textContent),L,jl,ch,has):(jl.length?'<div>'+jl.map(lk).join('')+'</div>':'<p class="advsm">이 에피소드의 목표만 남았습니다. 위 🎯 목록을 끝내고 🔄 갱신!</p>')
   +(rx.length?'<div class="advx"><small>🎲 열외 · 랜덤 이벤트 나오면 해금 가능</small>'+rx.map(function(li){return lk(li).replace('<span class="k">','<span class="advxr">🎲 '+li.dataset.rnd+'</span><span class="k">')}).join('')+'</div>':'');
  [].forEach.call(bx.querySelectorAll('input[data-rk]'),function(r){var o=bk.querySelector('input[data-k="'+r.dataset.rk+'"]'),row=r.closest('details');r.checked=o.checked;row.classList.toggle('done',r.checked);row.classList.remove('lock','now');
   r.addEventListener('click',function(e){e.stopPropagation()});r.addEventListener('change',function(){ADVCHK.set(r.dataset.rk,r.checked)})});ADVCHK.fill();return}
 var order=Object.keys(SEC).filter(function(k){return bySt[k]}),h='';
 if(order.length){var k0=order[0];
  h+='<div class="advb main"><b>⭐ 이번 판 · 📜 '+SEC[k0].dataset.nm+'</b><ul>'+bySt[k0].map(lk).join('')+'</ul>'
   +(any.length?'<small>🎒 같이 챙기기 (어느 장에서든)</small><ul>'+any.map(lk).join('')+'</ul>':'')+'</div>';
  order.slice(1).forEach(function(k){h+='<div class="advb"><b>📜 '+SEC[k].dataset.nm+'에서도 가능</b><ul>'+bySt[k].map(lk).join('')+'</ul></div>'})}
 else if(any.length)h+='<div class="advb main"><b>⭐ 이번 판 · 어느 장이든</b><ul>'+any.map(lk).join('')+'</ul></div>';
 Object.keys(byCh).forEach(function(c){var g=byCh[c],mx=Math.max.apply(null,g.map(function(x){return +x.dataset.min||0}));
var t=g[0].querySelector('label').textContent.replace(/^\s*#\d+\s*\S*\s*/,'');
  var who=t.split(/로 |으로 /)[0];
  var fit=mx?Object.keys(SEC).filter(function(k){var tl=+SEC[k].dataset.tl;return st[k]&&(!tl||tl>=mx)}).map(function(k){return SEC[k].dataset.nm}):[];
  h+='<div class="advb"><b>🧛 '+who+(mx?'로 '+mx+'분 생존':'로')+' → '+g.map(function(x){return '#'+x.dataset.n}).join(' · ')+(g.length>1?' 한 판에':'')+'</b>'
   +(mx?'<small>'+(fit.length?'⏱️ '+mx+'분 이상 버틸 수 있는 장: '+fit.join(' · '):'⏱️ 아직 '+mx+'분 넘게 버틸 장이 안 열림')+'</small>':'')+'<ul>'+g.map(lk).join('')+'</ul></div>'});
 bx.querySelector('.advrl').innerHTML=h;
 if(STORY)[].forEach.call(bx.querySelectorAll('input[data-rk]'),function(r){var o=bk.querySelector('input[data-k="'+r.dataset.rk+'"]');r.checked=o.checked;
  r.addEventListener('change',function(){o.checked=r.checked;o.dispatchEvent(new Event('change'));r.closest('[data-n],[data-jn],li').classList.toggle('done',r.checked)})})}
reco();
document.addEventListener('llchk',function(e){if(e.detail!=='save')return;ADVCHK.marks();reco()});   // 1/1 세이브 로드 → 바로 반영
[].forEach.call(bk.querySelectorAll('.advfold'),function(b){b.addEventListener('click',function(){var c=b.closest('.advch');if(c.classList.toggle('open'))delete c.dataset.uf;else c.dataset.uf=1})});
bk.addEventListener('click',function(e){var t=e.target.closest&&e.target.closest('.advepn [data-ep]');if(!t)return;var c=SEC[t.dataset.ep];if(c.classList.contains('past')){c.classList.add('open');delete c.dataset.uf}c.scrollIntoView({behavior:'smooth',block:'start'})});
var ub=bk.querySelector('.advupd');if(ub)ub.addEventListener('click',function(){ADVCHK.marks();reco();var bx=bk.querySelector('.advreco');if(bx)bx.scrollIntoView({behavior:'smooth',block:'start'})});
var b=bk.querySelector('.advmode');if(b)b.addEventListener('click',function(){var on=bk.classList.toggle('guide');b.textContent=on?'📖 이야기로 보기':'📋 공략만 보기'});
})();
