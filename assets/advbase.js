// 12/26 어드벤처 기본 페이지(해금 · 캐릭터 · 컬렉션 · 지도): 체크(ll_adv_chk = 이야기 페이지와 같이) · 진행 수
// 12/28 세계 탭 전환은 클래식 해금 페이지와 같은 site.js(.cp) 가 함
(function(){
var W=[].slice.call(document.querySelectorAll('.aw'));if(!W.length)return;
function cnt(){W.forEach(function(w){var r=w.querySelectorAll('.aul'),d=w.querySelectorAll('.aul.done').length,c=w.querySelector('.awc');if(c&&r.length)c.textContent=d+' / '+r.length;
 var tb=document.querySelector('.cpt-b[data-tab="'+w.dataset.tab+'"] .acn');if(tb&&r.length)tb.textContent=d+'/'+r.length;
 [].forEach.call(w.querySelectorAll('.sec'),function(s){var a=s.querySelectorAll('.aul'),b=s.querySelectorAll('.aul.done').length,sc=s.querySelector('.sc');if(sc)sc.textContent=b+' / '+a.length})})}
[].forEach.call(document.querySelectorAll('.aul input[data-k]'),function(i){i.addEventListener('click',function(e){e.stopPropagation()});
 i.addEventListener('change',function(){ADVCHK.set(i.dataset.k,i.checked)})});
document.addEventListener('advmark',cnt);ADVCHK.marks();ADVCHK.fill();
document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.aupd')){ADVCHK.marks();ADVCHK.fill()}});   // 🔄 갱신
document.addEventListener('llchk',function(e){if(e.detail!=='save')return;ADVCHK.marks();ADVCHK.fill()});   // 1/1 세이브 로드 → 바로 반영
})();
