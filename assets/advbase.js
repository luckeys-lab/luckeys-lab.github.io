// 12/26 어드벤처 기본 페이지(해금 · 캐릭터 · 컬렉션 · 지도): 체크(ll_adv_chk = 이야기 페이지와 같이) · 진행 수
// 12/28 세계 탭 전환은 클래식 해금 페이지와 같은 site.js(.cp) 가 함
(function(){
var W=[].slice.call(document.querySelectorAll('.aw'));if(!W.length)return;
var FAB=null;function fab(){if(!FAB&&window.LLREF)FAB=LLREF('.aul',function(){clean()});return FAB}   // site.js 가 나중에 읽혀서 처음 쓸 때 만듦
function cnt(){W.forEach(function(w){var r=w.querySelectorAll('.aul'),d=w.querySelectorAll('.aul.done').length,c=w.querySelector('.awc');if(c&&r.length)c.textContent=d+' / '+r.length;
 var tb=document.querySelector('.cpt-b[data-tab="'+w.dataset.tab+'"] .acn');if(tb&&r.length)tb.textContent=d+'/'+r.length;
 [].forEach.call(w.querySelectorAll('.sec'),function(s){var a=s.querySelectorAll('.aul'),b=s.querySelectorAll('.aul.done').length,sc=s.querySelector('.sc');if(sc)sc.textContent=b+' / '+a.length})})}
[].forEach.call(document.querySelectorAll('.aul input[data-k]'),function(i){i.addEventListener('click',function(e){e.stopPropagation()});
 i.addEventListener('change',function(){if(fab())FAB.tick(i.dataset.k);ADVCHK.set(i.dataset.k,i.checked)})});
document.addEventListener('change',function(e){var i=e.target;if(i.dataset&&i.dataset.qk&&fab())FAB.tick(i.dataset.qk)});
// 1/2 제이: ☐ 미해금만 보기 (클래식과 같음 · 기억함) · 체크는 저장만 → 🔄 갱신 때 숨김
var OK_='ll_only',only=false;try{only=localStorage.getItem(OK_)==='1'}catch(e){}
var OB=[].slice.call(document.querySelectorAll('.advonly'));
function clean(){ADVCHK.marks();ADVCHK.fill();OB.forEach(function(o){o.checked=only});
 [].forEach.call(document.querySelectorAll('.aul'),function(r){r.classList.toggle('hide',only&&r.classList.contains('done'))});
 W.forEach(function(w){[].forEach.call(w.querySelectorAll('.sec'),function(s){var a=s.querySelectorAll('.aul');if(a.length)s.classList.toggle('alld',only&&!s.querySelector('.aul:not(.hide)'))})})}
OB.forEach(function(o){o.addEventListener('change',function(){only=o.checked;try{localStorage.setItem(OK_,only?'1':'0')}catch(e){}clean()})});
// 1/2 제이: 📖 에피소드 / 🔢 번호 순서 · ⭐ 다음 에피 여는 것 · 🔍 찾기 (Classic 과 같은 줄)
var ord='ep',HOME=[];try{ord=localStorage.getItem('ll_aorder')||'ep'}catch(e){}
function secv(){W.forEach(function(w){[].forEach.call(w.querySelectorAll('.sec'),function(s){if(s.classList.contains('cpt'))return;var a=s.querySelectorAll('.aul');s.classList.toggle('shide',!a.length&&ord==='num'||(a.length>0&&!s.querySelector('.aul:not(.ghide):not(.qhide)')))})})}
function sortA(){[].forEach.call(document.querySelectorAll('.lord [data-ao]'),function(b){b.classList.toggle('on',b.dataset.ao===ord)});
 W.forEach(function(w){var bx=w.querySelector('.anum');if(ord==='num'){if(bx)return;var L=[].slice.call(w.querySelectorAll('.aul'));if(!L.length)return;L.forEach(function(r){var m=document.createComment('');r.parentNode.insertBefore(m,r);HOME.push([r,m])});bx=document.createElement('div');bx.className='anum';L.sort(function(a,b){return a.dataset.n-b.dataset.n}).forEach(function(r){bx.appendChild(r)});w.querySelector('.frow').after(bx)}
  else if(bx){HOME=HOME.filter(function(h){if(!bx.contains(h[0]))return true;h[1].replaceWith(h[0]);return false});bx.remove()}});secv()}
if(document.querySelector('.agx')){document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-ao],[data-ag]');if(!b)return;
  if(b.dataset.ao){ord=b.dataset.ao;try{localStorage.setItem('ll_aorder',ord)}catch(x){}sortA();cnt();return}
  [].forEach.call(b.parentNode.children,function(x){x.classList.toggle('on',x===b)});[].forEach.call(b.closest('.aw').querySelectorAll('.aul'),function(r){r.classList.toggle('ghide',!!b.dataset.ag&&!r.dataset.main)});secv()});
 document.addEventListener('input',function(e){var q=e.target.closest&&e.target.closest('.lfind');if(!q)return;var v=q.value.trim().replace(/^#/,'');[].forEach.call(q.closest('.aw').querySelectorAll('.aul'),function(r){r.classList.toggle('qhide',!(!v||(/^\d+$/.test(v)?r.dataset.n===v:r.textContent.indexOf(v)>=0)))});secv()});sortA()}
document.addEventListener('advmark',cnt);clean();
document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.aupd')){if(fab())FAB.go();else clean()}});   // 🔄 갱신
document.addEventListener('llchk',function(e){if(e.detail!=='save')return;clean();if(FAB)FAB.clear()});   // 1/1 세이브 로드 → 바로 반영
})();
