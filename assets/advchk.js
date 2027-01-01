// 1/2 제이: 어드벤처 체크 한 곳에서 (창 여러 개 열어도 안 지워지게) + ☑️ 먼저 할 것 (캐슬 먼저)
// 체크 = 저장만 · 정리(사라짐 · 다시 계산) = 🔄 갱신
window.ADVCHK=(function(){
var K='ll_adv_chk';
function all(){try{return JSON.parse(localStorage.getItem(K)||'{}')}catch(e){return {}}}
function marks(){var S=all();   // 같은 해금의 체크 표시 전부 맞추기 (목록 · 일지 · 먼저 할 것)
 [].forEach.call(document.querySelectorAll('input[data-k],input[data-rk],input[data-qk]'),function(i){var k=i.dataset.k||i.dataset.rk||i.dataset.qk;if(k.indexOf(':')<0)return;
  i.checked=!!S[k];var r=i.closest(i.dataset.qk?'.advq':'[data-n],[data-jn]');if(r)r.classList.toggle('done',i.checked)});
 try{document.dispatchEvent(new CustomEvent('advmark'))}catch(e){}return S}
function set(k,on){var S=all();if(on)S[k]=1;else delete S[k];   // 늘 최신 목록을 다시 읽고 그 줄 하나만
 try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}marks()}
window.addEventListener('storage',function(e){if(e.key===K||e.key===null)marks()});
window.addEventListener('pageshow',function(e){if(e.persisted)marks()});
document.addEventListener('change',function(e){var i=e.target;if(i.dataset&&i.dataset.qk)set(i.dataset.qk,i.checked)});
// ☑️ 먼저 할 것: 안 깬 선행 해금 중 제일 먼저 할 것 하나만
var PRE={};
function load(){[].forEach.call(document.querySelectorAll('script.advprej'),function(s){if(!PRE[s.dataset.w])PRE[s.dataset.w]=JSON.parse(s.textContent)})}
function fill(){load();var S=all();
 [].forEach.call(document.querySelectorAll('.advpre[data-p]'),function(bx){var p=bx.dataset.p.split(':'),D=PRE[p[0]];if(!D)return;
  var done=function(n){return !!S[p[0]+':'+D.it[n].k]},prov=function(t){return (D.by[t]||[])},ok=function(t){return D.free[t]||prov(t).some(done)};
  function first(n,seen){   // → {n:먼저 할 줄, d:몇 단계}
   if(seen[n])return null;var s2={};for(var x in seen)s2[x]=1;s2[n]=1;var gs=D.it[n].g,res=null;
   for(var i=0;i<gs.length;i++){if(gs[i].t.some(ok))continue;var r=best(gs[i].t,s2);if(!r)return null;if(!res)res={n:r.n,d:0};res.d+=r.d}
   return res?{n:res.n,d:res.d+1}:{n:n,d:1}}
  function best(ts,seen){var b=null;ts.forEach(function(t){prov(t).forEach(function(n){var r=first(n,seen);if(r&&(!b||r.d<b.d))b=r})});return b}
  var me=+p[1],h='',seen={},r0={};r0[me]=1;
  if(!done(me))D.it[me].g.forEach(function(g){if(g.t.some(ok))return;var r=best(g.t,r0);if(!r||seen[r.n])return;seen[r.n]=1;var q=D.it[r.n];
   var buy=g.m&&g.b.some(ok)?' <small>또는 '+g.m+'</small>':'';
   h+='<label class="advq"><input type="checkbox" data-qk="'+p[0]+':'+q.k+'"> <span><b>'+q.l+'</b>'+(q.r?' → '+q.r:'')+buy+'</span></label>'});
  bx.innerHTML=h?'<div class="advqh">🔒 먼저 할 것</div>'+h:'';bx.hidden=!h;
  var row=bx.closest('details'),tt=row&&row.querySelector('summary .tt');if(!tt)return;var w=tt.querySelector('.advwhy');if(w)w.remove();
  if(h&&(row.classList.contains('lock')||row.closest('.advneed'))){w=document.createElement('span');w.className='advwhy';w.innerHTML='🔒 먼저: '+[].map.call(bx.querySelectorAll('.advq b'),function(b){return b.innerHTML}).join(' · ');tt.appendChild(w)}})}
return {all:all,set:set,marks:marks,fill:fill,pre:function(w){load();return PRE[w]}}})();
