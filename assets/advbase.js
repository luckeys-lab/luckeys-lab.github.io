// 12/26 어드벤처 기본 페이지(해금 · 캐릭터): 세계 탭 · 체크(ll_adv_chk = 이야기 페이지와 같이)
(function(){
var K='ll_adv_chk',S={};try{S=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
var W=[].slice.call(document.querySelectorAll('.aw')),T=[].slice.call(document.querySelectorAll('.awtabs a'));if(!W.length)return;
function cnt(){W.forEach(function(w){var r=w.querySelectorAll('.aul'),d=w.querySelectorAll('.aul.done').length,c=w.querySelector('.awc');if(c&&r.length)c.textContent=d+' / '+r.length;
 [].forEach.call(w.querySelectorAll('.sec'),function(s){var a=s.querySelectorAll('.aul'),b=s.querySelectorAll('.aul.done').length,sc=s.querySelector('.sc');if(sc)sc.textContent=b+' / '+a.length})})}
[].forEach.call(document.querySelectorAll('.aul input[data-k]'),function(i){var r=i.closest('.aul');i.checked=!!S[i.dataset.k];r.classList.toggle('done',i.checked);
 i.addEventListener('click',function(e){e.stopPropagation()});
 i.addEventListener('change',function(){if(i.checked)S[i.dataset.k]=1;else delete S[i.dataset.k];r.classList.toggle('done',i.checked);try{localStorage.setItem(K,JSON.stringify(S))}catch(e){}cnt()})});
function go(){var h=(location.hash||'').slice(1),w=W.filter(function(x){return x.id===h})[0]||W[0];W.forEach(function(x){x.hidden=x!==w});T.forEach(function(t){t.classList.toggle('on',t.getAttribute('href')==='#'+w.id)})}
addEventListener('hashchange',go);go();cnt();
})();
