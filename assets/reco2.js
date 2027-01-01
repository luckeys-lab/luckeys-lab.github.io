// 🧭 추천 해금 v2 (12/12 제이 "최적화" · 설계도 = claude/reco_design.md)
// 예전 추천 창(site.js calcBase/grpBase)은 안 가져옴 · 설계도만 보고 새로 만든 것
(function(){
  var root=null,OPT={};
  var VER=(function(){var c=document.querySelector('script[src*="site.js?v="]');return c?c.src.split('v=')[1]:''})();
  var J=function(u){return fetch(u+'?v='+VER).then(function(r){return r.json()})};
  var esc=function(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
  var LS=function(k,d){try{var v=JSON.parse(localStorage.getItem(k)||'null');return v==null?d:v}catch(e){return d}};
  var SV=function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
  var SHOWN=6,GI={base:'🧛',extra:'🧛',ms:'🌙',fs:'🌊',em:'🚀',og:'🔫',cv:'🦇',ac:'🏛️',bm:'🌕',ed:'💎'},GN={base:'본편',extra:'본편 추가',ms:'문스펠',fs:'포스카리',em:'긴급회의',og:'작전 총기',cv:'캐슬바니아',ac:'안테 챔버',bm:'블러드문',ed:'에메랄드 디오라마'};
  var BR,RB,ORD,IT,S,G,FOC=null,CHOPEN=false,OPEN=LS('ll_r2open',{});
  var has=function(k){return !!S[k]},ok=function(nd){return !nd||!nd.length||nd.some(has)},needOK=function(k){return RB[k]&&RB[k].need.every(function(g){return g.some(has)})};
  var ro=function(n){var c=n.charCodeAt(n.length-1)-0xAC00;return n+((c>=0&&c<11172&&c%28&&c%28!==8)?'으로':'로')};
  var cb=function(k){return String(k).split('~')[0]},fm=function(x){return !!(FOC&&x.who&&x.who.some(function(w){return cb(w)===FOC}))};   /* 12/21 유화: 스킨별 칩 → 캐릭터 하나로 합침 (스킨은 카드 위 🎭 줄) */
  var ckey=function(c){return IT&&IT['DC_'+c]?'DC_'+c:'CH_'+c};
  // 보상 종류 → 순서 (🎁 캐릭터 → 유물 → 스킬 → 나머지)
  var cls=function(x){if(x.sec)return 4;var w=x.rw!=null?x.rw:(RB[x.id]&&RB[x.id].rw)||'';w=Array.isArray(w)?w.join(' '):String(w);return /캐릭터/.test(w)?0:/유물/.test(w)?1:/스킬/.test(w)?2:3};
  var ord=function(x){var g=x.id.split('-')[0],o=ORD&&ORD[g]&&ORD[g][x.id];return o?o[0]:(x.sc||1)*10+(RB[x.id]?RB[x.id].n:0)/1000};

  function calc(){
    S=LS('ll_chk',{});G=LS('ll_rgrp',{base:1});
    var BUY=BR.buy||{},bought=function(id){try{var g=JSON.parse(localStorage.getItem('ll_buy')||'{}');if(id in g)return !!g[id];var X=JSON.parse(localStorage.getItem('ll_extra')||'null');return !!(X&&((X.bc&&X.bc.indexOf(id)>=0)||(X.oc&&X.oc.indexOf(id)>=0)))}catch(e){return false}};
    var NOBUY=[];BR.chars.forEach(function(c){var id=c.c.split('~')[0];if(c.c.indexOf('~')<0&&BUY[id]&&ok(c.need)&&!bought(id))NOBUY.push(c)});   /* 💰 12/21 제이: 해금됐지만 안 산 캐릭터는 추천 X */
    var CH=BR.chars.filter(function(c){return c.c.indexOf('~')>0?c.need.every(has):ok(c.need)}).filter(function(c){var id=c.c.split('~')[0];return !BUY[id]||bought(id)})/* 12/21 유화: 스킨 = 캐릭터 + 스킨 해금 둘 다 */,own={};CH.forEach(function(c){own[c.c]=c});
    var ST=BR.stages.filter(function(x){return ok(x.need)}),stn={};ST.forEach(function(x){stn[x.s]=x.sn});
    var inv=has(BR.invk),cards={},corder=[];
    var card=function(key,title,g){if(!cards[key]){cards[key]={key:key,title:title,g:g,L:[],box:null};corder.push(key)}return cards[key]};
    var starters=function(w){return CH.filter(function(c){return c.w.indexOf(w)>=0}).map(function(c){return c.c})};
    var wlock=function(w){var l=BR.lock[w];return !!l&&!l.some(has)};
    var pushIt=function(cd,x){if(!cd.L.some(function(y){return y.id===x.id}))cd.L.push(x)};
    var gStage={};   // 그룹 → 기본 판 (스테이지 조건 없는 줄)
    // 1) 해금 줄 (카드 데이터에 있는 것)
    var multi=[];
    Object.keys(BR.rows).forEach(function(k){var R=BR.rows[k];if(!G[R.g]||has(k)||!needOK(k)||R.nl)return;
      if(R.inv&&!inv)return;if(R.nd&&!R.nd.some(has))return;if(R.ps&&R.ps.some(wlock))return;
      var x={id:k,sc:R.sc,tg:[],who:null};
      // 캐릭터 조건
      if(R.ch.length){var oc=R.ch.filter(function(c){return own[c]});if(!oc.length)return;x.who=oc}
      // 스킬 조건: 시작 캐릭터 · 필드 · 보스 드랍 · 상자 운
      var bad=false,DR=(BR.drop||{})[R.g];
      R.w.forEach(function(w){if((BR.selfch||[]).indexOf(w)>=0){var s1=starters(w);if(s1.length)x.who=s1;else bad=true;return}   /* 12/25 제이: 안테 챔버 = 캐릭터 시작 무기 · 캐릭터 없으면 아직 */
        if(BR.lock[w]&&BR.lock[w].indexOf(k)>=0){x.tg.push('📍 필드');return}   /* 12/24 제이: 이 줄이 그 스킬을 주는 줄 = 필드에서 줍는 스킬 · 캐릭터 안 묶음 (생명 징후 Lv7) */
        if(DR&&DR.f&&DR.f[w]&&!DR.f[w].length){x.tg.push('📍 필드');return}   /* 12/25 제이: 맵 바닥 무기는 캐릭터 안 묶고 필드 */
        var sc=starters(w),wc=x.who?sc.filter(function(c){return x.who.indexOf(c)>=0}):sc;
        if(x.who&&wc.length){x.who=wc;return}   // 그 캐릭터 시작 스킬
        if(!x.who&&sc.length){x.who=sc;return}   // 시작 스킬로 들고 있는 캐릭터 추천 (확정)
        if(DR&&DR.f&&DR.f[w]&&DR.f[w].every(has)){x.tg.push('📍 필드');return}
        if(DR&&DR.b&&DR.b.indexOf(w)>=0&&!(DR.bn&&DR.bn[w]&&!DR.bn[w].every(has))){x.tg.push('🎁 보스 드랍'+(DR.bb&&DR.bb[w]?' · '+DR.bb[w]:''));return}
        if(wlock(w)&&!BR.lock[w].some(function(l){return /Find/.test(l)&&BR.rows[l]&&!BR.rows[l].nl&&!has(l)})){bad=true;return}   /* 12/22 제이: 같은 판에 찾을 수 있는 스킬은 안 막힘 (밤의 검 찾기 → 진화 · 1판) */
        x.tg.push('🎲 상자 운')});
      R.it.forEach(function(w){var l=BR.lock[w];if(l&&l.indexOf(k)<0&&!l.some(has))bad=true});
      if(bad)return;
      if(R.solo){var s0=R.st.filter(function(s){return stn[s]})[0];if(!s0)return;x.tg.push('🧍 혼자 하는 판');pushIt(card('solo|'+k,'📍 '+stn[s0]+' · 혼자 하는 판',R.g),x);return}
      if(R.add){x.add=1}
      if(R.inv)x.tg.push('🔄 인버스');
      var sts=R.st.filter(function(s){return stn[s]});if(R.st.length&&!sts.length)return;
      x.g=R.g;x.inv=!!R.inv;
      if(sts.length===1)pushIt(card(sts[0]+(R.inv?'|inv':''),'📍 '+stn[sts[0]]+(R.inv?' · 🔄 인버스':''),R.g),x);
      else if(sts.length>1){x.sts=sts;multi.push(x)}
      else pushIt(card('any|'+R.g,'📍 아무 스테이지 · '+GN[R.g],R.g),x)});
    // 여러 스테이지 중 하나 = 줄이 많은 판으로
    multi.forEach(function(x){var best=x.sts.map(function(s){var c=cards[s+(x.inv?'|inv':'')];return [s,c?c.L.length:0]}).sort(function(a,b){return b[1]-a[1]})[0][0];
      x.tg.push('📍 '+x.sts.map(function(s){return stn[s]}).join(' · ')+' 중');pushIt(card(best+(x.inv?'|inv':''),'📍 '+stn[best]+(x.inv?' · 🔄 인버스':''),x.g),x)});
    // 2) DLC 누적 · 특수 (dx) · ⭐ 무기 모으기
    var gcard=function(g){var c=corder.map(function(k){return cards[k]}).filter(function(c){return c.g===g&&c.key.indexOf('solo|')<0})[0];
      if(c)return c;var s0=null;Object.keys(BR.rows).some(function(k){var R=BR.rows[k];if(R.g!==g||!R.st.length)return false;s0=R.st.filter(function(s){return stn[s]})[0];return !!s0});
      return s0?card(s0,'📍 '+stn[s0],g):card('any|'+g,'📍 '+GN[g],g)};
    if(BR.dx)Object.keys(BR.dx).forEach(function(g){if(!G[g])return;
      BR.dx[g].forEach(function(x0){if(has(x0.id)||x0.adv)return;
        if(x0.ln){var c=gcard(g);(c.box=c.box||[]).push(x0);return}
        if(!needOK(x0.id))return;if(x0.ri&&wlock(x0.ri))return;
        var who=(x0.ch||[]).slice(),hint=x0.hint||'';
        if(x0.any&&!x0.any.some(has))return;   /* 12/20 제이: 스킬을 손에 넣을 방법이 하나도 없으면 X */
        if(x0.nd&&!x0.nd.every(has)){if(x0.alt&&own[x0.alt.ch]){who=[x0.alt.ch];hint=x0.alt.t}else return}
        if(who.some(function(c){return !own[c]}))return;
        var x={id:x0.id,sc:1,tg:[],who:who.length===1?who:null};
        if(x0.chx){var cx=x0.chx.filter(function(c){return own[c]});if(!cx.length)return;x.who=cx}   /* 12/21 제이: '보니 또는 포미나' = 둘 중 가진 캐릭터 */
        if(x0.w){var sc=starters(x0.w);if(sc.length&&!x.who)x.who=sc;else if(wlock(x0.w)&&BR.lock[x0.w].indexOf(x0.id)<0)return;/* 12/22 제이: 갓파 6000 = 보상 스킬(밀레 볼레 블루)에 안 막힘 · 1판 */x.w=x0.w;
          if(x.who&&x.who.some(function(c){return own[c]&&(own[c].tw||[]).indexOf(x0.w)>=0})&&!x.who.some(function(c){return own[c]&&own[c].w[0]===x0.w}))x.tg.push('👥 팀 · 솔로 스킨 ✕')}   /* 12/21 유화: 짝꿍 무기 줄 (보니 → 포미나 세이버 기관총) */
        if(x0.k==='spc')x.tg.push('⭐ 특수');
        if(hint)x.hint=hint;if(x0.k==='cum'){CUM=CUM||[];CUM.push(x);return}/* 1/2 제이: DLC 누적도 접는 칸 */pushIt(gcard(g),x)})});
    if(G.cv&&BR.dx&&BR.dx.cv&&!has('s-tp_clocktower')&&!((LS('ll_extra',{})||{}).cw||[]).some(function(k){return k==='TP_CLOCKTOWER_WEAPON'})){var cc=gcard('cv');cc.clk=1}   /* 12/15 제이: 시계탑 = 4종 합체 진화 하나 · 비밀 체크 또는 세이브에 시계탑 있으면 안 뜸 */   // 12/12 제이: ⭐ 무기 모으기에 🕰️ 시계탑 4종 (수집 진행도만)
    // 3) 본편 누적
    var CUM=CUM||[],one={};   /* 1/2 제이: 누적 = 하다 보면 되는 것 → 맨 아래 접는 칸 · 컬렉션 N개는 바로 다음 것 하나만 */
    if(BR.cum&&(G.base||G.extra))BR.cum.forEach(function(k){if(has(k)||!needOK(k))return;var cs=(BR.cst||{})[k];if(cs&&!cs.some(function(s){return stn[s]}))return;/* 1/2 제이: 그 몹 나오는 맵이 열려야 */var cn=(BR.cnd||{})[k];if(cn&&!cn.some(has))return;var on=/^b-See\d+Items$/.test(k)?'see':/^b-Unlock\dHypers/.test(k)?'hyp':'';if(on){if(one[on])return;one[on]=1}CUM.push({id:k,sc:3,tg:[]})});
    corder.forEach(function(k){var c=cards[k],b=c.L.filter(function(x){return /^b-Banish\d+Items$/.test(x.id)}).sort(function(a,b){return RB[a.id].n-RB[b.id].n});if(b.length>1)c.L=c.L.filter(function(x){return b.indexOf(x)<1})});
    // 4) 🟣 비밀 (조건 되는 것만)
    if(BR.secs&&(G.base||G.extra))BR.secs.forEach(function(x0){if(has(x0.id)||!x0.need.every(function(g){return g.some(has)}))return;var s0=x0.st.filter(function(s){return stn[s]})[0];if(!s0)return;pushIt(card(s0,'📍 '+stn[s0],'base'),{id:x0.id,sec:1,t:x0.t,rw:x0.rw,tg:['🟣 비밀']})});
    var CHK={};BR.chars.forEach(function(c){CHK[c.c]=1});
    var X2=LS('ll_extra',null),CW2={};(X2&&X2.cw||[]).forEach(function(k){CW2[k]=1});
    var nm=function(k){var it=IT&&(IT['DW_'+k]||IT[k]||IT[ckey(k)]);return it?it.n:k};
    if(BR.dsecs)Object.keys(BR.dsecs).forEach(function(g){if(!G[g])return;BR.dsecs[g].forEach(function(x0){var ids=x0.ids||[x0.id];if(ids.every(has))return;
      var un=x0.need.filter(function(gg){return !gg.some(has)});if(un.some(function(gg){return gg.indexOf(BR.pile)>=0}))return;   // 비밀 더미 전엔 아예 없음
      var why=[];un.forEach(function(gg){why.push((x0.nl&&x0.nl[gg[0]])||gg[0])});
      var ch=x0.ch||[],wh=ch.filter(function(c){return !CHK[c]||own[c]});if(ch.length&&!wh.length)why.push(ch.map(nm).join(' / '));   // 12/12 제이: 비밀 데이터 = 조건 사슬
      (x0.w||[]).forEach(function(w){if(wlock(w))why.push(nm(w))});
      if(x0.id==='s-tp_chaos'&&BR.dsecs[g].some(function(y){return y!==x0&&!(y.ids||[y.id]).every(has)}))why.push('나머지 비밀 전부');
      var rw=x0.rkw||[],rc=x0.rkc||[];if((rw.length||rc.length)&&rw.every(function(k){return !wlock(k)||CW2[k]})&&rc.every(function(k){return own[k]}))return;/* 12/13 제이: 보상을 이미 다 가짐 */
      var x={si:BR.dsecs[g].indexOf(x0),id:x0.id,ids:ids,sec:1,dl:1,t:x0.t,rw:x0.rw,g:x0.g,gh:x0.gh,swl:x0.swl,q:x0.q,who:wh.length?wh:null,tg:[]};
      if(!why.length)pushIt(gcard(g),x)/* 12/12 제이: 못 하는 건 안 보임 */})});
    // 12/13 제이: 비밀은 나중에 · 하나씩 = 그 DLC 일반 해금이 남아 있으면 비밀 X · 다 끝나면 다음 비밀 하나만 (👤 고른 캐릭터로 할 수 있는 것 우선)
    var gs={};corder.forEach(function(k){var c=cards[k];(gs[c.g]=gs[c.g]||[]).push(c)});
    Object.keys(gs).forEach(function(g){var cs=gs[g],rest=cs.some(function(c){return c.L.some(function(x){return !x.sec})}),sec=[];
      cs.forEach(function(c){c.L.forEach(function(x){if(x.sec)sec.push(x)})});if(!sec.length)return;
      var keep=null;if(!rest){sec.sort(function(a,b){return a.si-b.si});keep=(FOC&&sec.filter(function(x){return fm(x)})[0])||sec.filter(function(x){return !x.who||!FOC})[0]||sec[0]}
      cs.forEach(function(c){c.L=c.L.filter(function(x){return !x.sec||x===keep})})});
    // 정렬 · 판 순서
    var L=corder.map(function(k){return cards[k]}).filter(function(c){return c.L.length||c.box||c.clk});
    /* 1/2 제이: 본편 = 다음 맵 여는 것 → 금방 되는 것(레벨 5 · 1분) → 캐릭터 보상 … 순 */
    var opn=function(x){return /^b-/.test(x.id)&&/스테이지/.test(String((RB[x.id]||{}).rw||''))},quick=function(x){var q=BR.rows[x.id];return !!q&&/^b-/.test(x.id)&&!x.sec&&q.sc===1&&!q.w.length&&!q.it.length&&!q.ch.length&&!q.add},tier=function(x){return opn(x)?0:quick(x)?1:2};
    L.forEach(function(c){c.L.sort(function(a,b){return (tier(a)-tier(b))||(tier(a)===1?(BR.rows[a.id].sec-BR.rows[b.id].sec)||(RB[a.id].n-RB[b.id].n):0)||(cls(a)-cls(b))||(ord(a)-ord(b))});
      c.L.slice().forEach(function(x){if(!/^b-Get.*ToLevel/.test(x.id))return;var w=(BR.rows[x.id]||{w:[]}).w[0],y=c.L.filter(function(z){return /^b-Evolve/.test(z.id)&&BR.rows[z.id]&&BR.rows[z.id].w.indexOf(w)>=0})[0];if(!w||!y||c.L.indexOf(y)>c.L.indexOf(x))return;c.L.splice(c.L.indexOf(y),1);c.L.splice(c.L.indexOf(x)+1,0,y)});/* 레벨 → 진화 순서 *//* 12/24 제이: 레벨 줄은 짝인 진화 줄 바로 앞에 (생명 징후 Lv7 → 진화) */
      c.L.slice().forEach(function(x){if(!/ToLevel/i.test(x.id)||!RB[x.id])return;var g=x.id.split('-')[0],n=RB[x.id].n,y=c.L.filter(function(z){return z.id.split('-')[0]===g&&RB[z.id]&&RB[z.id].n===n+1&&/Evolve|Unite/.test(z.id)})[0];if(!y)return;
        c.L.splice(c.L.indexOf(x),1);c.L.splice(c.L.indexOf(y),0,x)});c.nch=c.L.filter(function(x){return cls(x)===0||tier(x)<2}).length;c.op=c.L.some(opn)?1:0});
    L.sort(function(a,b){return (b.op-a.op)||((b.box||b.clk?1:0)-(a.box||a.clk?1:0))||(b.nch-a.nch)||(b.L.length-a.L.length)});
    // 👤 추천 캐릭터
    var cnt={},mn={};L.forEach(function(c){c.L.forEach(function(x){var sn={},no=RB[x.id]?RB[x.id].n:999;(x.who||[]).forEach(function(w){w=cb(w);if(sn[w])return;sn[w]=1;cnt[w]=(cnt[w]||0)+1;mn[w]=Math.min(mn[w]==null?999:mn[w],no)})})});
    var chs=Object.keys(cnt).sort(function(a,b){return (mn[a]-mn[b])||(cnt[b]-cnt[a])})   /* 12/26 제이: 진행 순서 (그 캐릭터로 하는 줄 번호 빠른 순) · 끝판 캐릭터가 맨 앞에 안 오게 */.map(function(c){return {c:c,n:cnt[c],cn:(own[c]||{}).cn||c}});
    return {L:L,chs:chs,own:own,nobuy:NOBUY,cum:CUM}}

  function buyLine(){return R&&R.nobuy&&R.nobuy.length?'<p class="r2n">💰 해금됐지만 아직 안 산 캐릭터 '+R.nobuy.length+'명 · '+R.nobuy.map(function(c){return esc(c.cn)}).join(' · ')+' → 사고 💰 구입 체크하면 추천에 들어갑니다</p>':''}
  /* 1/2 제이: 비밀 줄 = 지금 풀 수 있는 비밀일 때만 · 가리지 않고 이름으로 (누르면 그 줄로) */
  function infoLines(){var h='';if(!(G.base||G.extra))return h;
    if(BR.bsec){var BS={},blk=0,need={};BR.bsec.forEach(function(k){BS[k]=1});
      var walk=function(k){if(need[k]||S[k]||!RB[k])return;need[k]=1;RB[k].need.forEach(function(g){if(!g.some(has)){var x=g.filter(function(y){return BS[y]})[0];if(x)walk(x)}})};
      Object.keys(BR.rows).forEach(function(k){if(BS[k]||!G[BR.rows[k].g]||S[k]||!RB[k])return;var un=RB[k].need.filter(function(g){return !g.some(has)});if(!un.length||!un.every(function(g){return g.some(function(y){return BS[y]})}))return;
        var sub=un.map(function(g){return g.filter(function(y){return BS[y]})[0]});if(!sub.every(function(x){return RB[x].need.every(function(g){return g.some(has)||g.some(function(y){return BS[y]})})}))return;blk++;sub.forEach(walk)});
      var nk=Object.keys(need).sort(function(a,b){return RB[a].n-RB[b].n});
      if(blk&&nk.length&&nk.some(needOK))h+='<p class="r2n">🤫 <b>먼저 풀 비밀 '+nk.length+'개</b> · 다 풀면 해금 '+blk+'개가 더 열립니다<br>'+nk.map(function(k){return '<a href="/vs/unlocks.html#'+k+'">#'+RB[k].n+' '+esc(RB[k].t)+'</a>'}).join(' → ')+'</p>'}
    return h}
  // 🔑 12/19 제이: 주문 줄은 맨 뒤로 (해금·비밀 먼저)
  function spellLine(){if(!(G.base||G.extra)||!S['b-FindForbiddenScroll']||!BR.spells)return '';var ns=BR.spells.filter(function(k){return !S[k]}).length;return ns?'<p class="r2n">🔑 주문만 넣으면 열리는 비밀 '+ns+'개 · <a href="/vs/secret/spells.html">주문 목록</a></p>':''}

  function mbx(c){var X=LS('ll_extra',null),CW={};(X&&X.cw||[]).forEach(function(k){CW[k]=1});
    var wok=function(w){var l=BR.lock[w];return !l||l.some(has)};
    var wic=function(w,cl){var k=IT&&IT['DW_'+w]?'DW_'+w:w,it=IT&&IT[k];return '<span class="pop r2w '+cl+'" data-pop="'+k+'" title="'+esc(it?it.n:w)+'">'+(it&&it.i?'<img src="'+it.i+'" alt="">':esc(it?it.n:w))+'</span>'};
    var CLK=['TP_GEARS_WEAPON','TP_PENDULUM_WEAPON','TP_ELEVATOR_WEAPON','TP_HEADS_WEAPON'],clk='';
    if(c.clk){var cn=CLK.filter(function(w){return CW[w]}).length;clk='<div class="r2bx r2clk"><a href="/vs/unlocks.html#s-tp_clocktower">🕰️ 시계탑 4종 모아 합체 진화 · 📍 거대 뱀 게이트 이후 필드</a><div class="r2wl">'+CLK.map(function(w){return wic(w,CW[w]?'ok':'')}).join('')+' <b>'+cn+'/4</b>'+(cn===4?' ✅':'')+'</div></div>'}
    var bx=c.box||[];
    var k='box|'+c.key,op=OPEN[k]!==0;
    return '<details class="r2box" data-o="'+esc(k)+'"'+(op?' open':'')+'><summary>⭐ 강추 · 📦 무기 모으기 '+(bx.length+(c.clk?1:0))+'개 · 판마다 하나씩 진화</summary>'+bx.map(function(x){var n=0,ic=x.ln.map(function(w){var ev=x.ev&&x.ev[w],d=ev?CW[ev]:CW[w];if(d)n++;return wic(w,d?'ok':(wok(w)?'':'lock'))}).join('');
      return '<div class="r2bx"><label><input type="checkbox" class="rq" data-q="'+x.id+'"'+(S[x.id]?' checked':'')+'> <a href="/vs/unlocks.html#'+x.id+'">'+x.n+'. '+x.t+'</a></label><div class="r2wl">'+ic+' <b>'+n+'/'+x.ln.length+'</b></div></div>'}).join('')+clk+
      '<p class="r2h">✅ = 세이브에 진화형 기록 · 흐림 = 아직 잠긴 무기 (누르면 해금 방법)</p></details>'}

  function line(x){var rb=RB[x.id]||{},o=OPEN['ln|'+x.id]===1,foc=FOC&&fm(x);
    var gi=x.id.charAt(0)==='b'?'#':(GI[x.id.split('-')[0]]||'');
    var txt=x.sec?'🟣 '+esc(x.t):(gi+(rb.n||'')+' '+(rb.th||esc(rb.t)));
    var tags=(x.tg||[]).map(function(t){return '<em class="r2t">'+esc(t)+'</em>'}).join('')+(x.hint?'<em class="r2t">'+x.hint+'</em>':'');
    var det=o?'<div class="r2det">'+(x.sec?(x.swl||(x.rw?'<p>🎁 보상 → '+esc(x.rw)+'</p>':''))+(x.g?'<p>💡 '+(x.who&&x.who.length===1?(function(c){var k=ckey(c),it=IT&&IT[k];return it?'<span class="pop" data-pop="'+k+'">'+(it.i?'<img class="ic" src="'+it.i+'" alt="">':'')+esc(ro(it.n))+'</span> · ':esc(ro(c))+' '})(x.who[0]):'')+(x.gh||esc(x.g)+(x.q?' · 🟡 확인 중':''))+'</p>':'')+'':'<p>🎁 보상 → '+(rb.rwh||esc(rb.rw))+'</p>'+(rb.g||'')+'<a href="/vs/unlocks.html#'+x.id+'">목록에서 보기 →</a>')+'</div>':'';
    return '<li class="'+(foc?'foc':'')+(S[x.id]?' done':'')+'"><input type="checkbox" class="rq" data-q="'+(x.ids||[x.id]).join(',')+'"'+(S[x.id]?' checked':'')+' aria-label="해금 완료"><a class="r2l" data-l="'+x.id+'">'+txt+'</a> '+tags+det+'</li>'}   // 12/12 제이: 👤 ○○로 X (중복 · 통합 카드 · 추천 캐릭터에서 보임)

  // 🎭 12/21 유화: 고른 캐릭터의 스킨별 시작 무기 → 어떤 줄을 할 수 있는지 · 팀 캐릭터는 솔로 스킨 ✕
  function skinLine(){var vs=Object.keys(R.own).filter(function(k){return cb(k)===FOC});if(!vs.length)return '';
    var rows={};vs.forEach(function(v){rows[v]=[]});R.L.forEach(function(c){c.L.forEach(function(x){var ws=x.who||[];if(!x.w&&ws.indexOf(FOC)>=0)ws=vs;/* 무기 조건 없는 줄(32 등) = 아무 스킨 */ws.forEach(function(w){if(rows[w]&&rows[w].indexOf(x)<0)rows[w].push(x)})})});
    vs.forEach(function(v){rows[v].sort(function(a,b){return ((RB[a.id]||{}).n||0)-((RB[b.id]||{}).n||0)})});
    var use=vs.filter(function(v){return rows[v].length}),tm=vs.map(function(v){return R.own[v].tm}).filter(Boolean)[0];
    if(use.length<2&&!tm)return '';
    var num=function(x){var rb=RB[x.id]||{};return (GI[x.id.split('-')[0]]||'#')+(rb.n||'')};
    var nm=function(v){var o=R.own[v],sk=v.indexOf('~')>0?v.split('~')[1]:'기본';return '<b>'+esc(sk)+'</b>'+(o.wn?' ('+esc(o.wn)+' 시작)':'')};
    return '<p class="r2n r2sk">🎭 '+(use.length>1?use.map(function(v){return nm(v)+' → '+rows[v].map(num).join('·')}).join(' / '):nm(use[0]||vs[0])+' 스킨으로')+(tm?' · 솔로 스킨 ✕ — 👥 '+esc(tm)+'가 같이 나와야 합니다':'')+'</p>'}

  var R=null;
  function draw(re){if(re||!R)R=calc();var h='';
    h+='<div class="r2top"><span class="r2tt">🧭 추천 해금</span><button type="button" class="r2re" title="체크 반영해서 다시 계산">🔄</button><a class="r2help" href="/vs/howto.html" title="사용법">❓</a>'+(OPT.close?'<button type="button" class="r2x" title="닫기">✕</button>':'')+'</div>';
    if(FOC&&!R.chs.some(function(c){return c.c===FOC}))FOC=null;
    if(R.chs.length){   /* 12/26 제이: 캐릭터 고르기 = 눌러서 펼치는 목록 · 안 골랐으면 반짝 · 고르면 강조 */
      var cinfo=function(c){var k=ckey(c.c),it=IT&&IT[k];return {i:it&&it.i,n:it?it.n:c.cn}},sel=R.chs.filter(function(c){return c.c===FOC})[0],bt;
      if(sel){var si=cinfo(sel);bt='<button type="button" class="r2cs on">'+(si.i?'<img src="'+si.i+'" alt="">':'')+'<span><b>'+esc(si.n)+'</b>로 하는 줄만 보는 중</span><i>'+(CHOPEN?'▴':'▾')+'</i></button>'}
      else if(R.chs.length>1)bt='<button type="button" class="r2cs need">👤 <span>이번 판 캐릭터 고르기 <small>('+R.chs.length+'명)</small></span><i>'+(CHOPEN?'▴':'▾')+'</i></button>';
      else bt='<button type="button" class="r2cs">👤 <span>추천 캐릭터 <small>(1명)</small></span><i>'+(CHOPEN?'▴':'▾')+'</i></button>';
      h+='<div class="r2ch">'+bt+(CHOPEN?'<div class="r2cl"><button type="button" class="r2c'+(sel?'':' on')+'" data-c="">📋 전체 보기'+(sel?'':' <em>✔</em>')+'</button>'+R.chs.map(function(c){var ci=cinfo(c),on=FOC===c.c;return '<button type="button" class="r2c'+(on?' on':'')+'" data-c="'+c.c+'">'+(ci.i?'<img src="'+ci.i+'" alt="">':'')+'<span>'+esc(ci.n)+'</span> <b>'+c.n+'</b>'+(on?' <em>✔</em>':'')+'</button>'}).join('')+'</div>':'')+'</div>'}
    if(FOC)h+=skinLine();
    h+=infoLines();
    if(!R.L.length&&!R.cum.length)h+='<p class="r2n">지금 체크 상태로는 추천할 해금이 없습니다 · 해금 페이지 각 탭 맨 위 🧭 스위치를 확인해 주세요</p>';
    R.L.forEach(function(c){var L=c.L.slice();if(FOC){L=L.filter(function(x){return !x.who||fm(x)});/* 12/13 제이: 다른 캐릭터 줄 숨김 */L.sort(function(a,b){var fa=fm(a)?0:1,fb=fm(b)?0:1;return fa-fb})}
      var nch=FOC?L.filter(function(x){return (fm(x))||cls(x)===0}).length:c.nch,cut=c.g==='ed'?SHOWN:Math.max(SHOWN,nch)/* 12/20 제이: 디오라마는 6줄까지 */,mk='more|'+c.key,mo=OPEN[mk]===1;
      var adds=L.filter(function(x){return x.add}),main=L.filter(function(x){return !x.add});
      h+='<section class="r2card"><h3>'+(GI[c.g]||'')+' '+esc(c.title)+'</h3>'+((c.box||c.clk)?mbx(c):'')+'<ul>'+main.slice(0,cut).map(line).join('')+'</ul>';
      if(main.length>cut)h+='<button type="button" class="r2more" data-o="'+esc(mk)+'">'+(mo?'➖ 접기':'➕ '+(main.length-cut)+'개 더보기')+'</button>'+(mo?'<ul>'+main.slice(cut).map(line).join('')+'</ul>':'');
      if(adds.length)h+='<p class="r2addh">➕ 어느 판에서나 같이 할 수 있는 것</p><ul>'+adds.map(line).join('')+'</ul>';
      h+='</section>'});
    if(R.cum.length){var co=OPEN['cum']===1;h+='<section class="r2card r2cum"><button type="button" class="r2more" data-o="cum">🔁 하다 보면 되는 것 '+R.cum.length+'개 '+(co?'➖ 접기':'➕ 보기')+'</button>'+(co?'<ul>'+R.cum.map(line).join('')+'</ul>':'')+'</section>'}
    h+=buyLine()+spellLine();
    h+='<p class="r2foot">☐ 를 누르면 해금 목록에 바로 체크됩니다 · 🔄 를 누르면 체크를 반영해 다시 추천합니다</p>';
    root.innerHTML=h}

  function bind(){root.addEventListener('click',function(e){var t;
    if(t=e.target.closest('.rq')){if(t.checked&&window.LLBUY)LLBUY.ask(t.dataset.q,t);/* 💰 12/21 제이: 캐릭터 주는 줄 체크 → 샀나요? */var S0=LS('ll_chk',{});t.dataset.q.split(',').forEach(function(q){if(t.checked)S0[q]=1;else delete S0[q]});SV('ll_chk',S0);S=S0;t.closest('li')&&t.closest('li').classList.toggle('done',t.checked);try{document.dispatchEvent(new CustomEvent('llchk',{detail:'reco2'}))}catch(x){}return}
    if(e.target.closest('.pop'))return;
    if(e.target.closest('.r2x')){OPT.close&&OPT.close();return}
    if(t=e.target.closest('.r2re')){draw(1);return}
    if(e.target.closest('.r2cs')){CHOPEN=!CHOPEN;draw();return}
    if(t=e.target.closest('.r2c')){FOC=t.dataset.c||null;CHOPEN=false;try{localStorage.setItem('ll_r2foc',FOC||'')}catch(_){}draw();return}
    if(t=e.target.closest('.r2more')){var k=t.dataset.o;OPEN[k]=OPEN[k]===1?0:1;SV('ll_r2open',OPEN);draw();return}
    if(t=e.target.closest('.r2l')){var k2='ln|'+t.dataset.l;OPEN[k2]=OPEN[k2]===1?0:1;SV('ll_r2open',OPEN);draw();return}});
  root.addEventListener('toggle',function(e){var d=e.target;if(d.classList&&d.classList.contains('r2box')){OPEN[d.dataset.o]=d.open?1:0;SV('ll_r2open',OPEN)}},true);   // 접고 편 상태 기억
}
  var DATA=null;function data(){if(!DATA)DATA=Promise.all([J('/data/vs/breco.json'),J('/data/vs/ed/rbar.json'),J('/data/vs/dlc/reco.json').catch(function(){return null}),J('/data/vs/items.json')]).then(function(j){BR=j[0];RB=j[1];ORD=j[2];IT=j[3]});return DATA}
  // 12/12 제이: 추천 창(왼쪽 아래 🧭)과 테스트 페이지가 같은 걸 씀 · mount(자리, {close}) · 열 때마다 새로 계산
  function mount(el,opt){root=el;OPT=opt||{};root.classList.add('reco2');if(!root.dataset.r2b){root.dataset.r2b=1;bind()}
    if(!BR)root.innerHTML='<p class="r2n">불러오는 중…</p>';try{FOC=localStorage.getItem('ll_r2foc')||null}catch(_){FOC=null}/* 12/13 제이: 고른 캐릭터 기억 */OPEN=LS('ll_r2open',{});
    data().then(function(){draw(1)}).catch(function(e){root.innerHTML='<p class="r2n">불러오기 실패: '+esc(e)+'</p>'})}
  window.RECO2={mount:mount};
  var pg=document.getElementById('reco2');if(pg)mount(pg);
})();
