// 1/2 LucKey's Lab 댓글 (Cloudflare Workers + D1 · 워커 luckeys-comments · D1 luckeys-comments · 방문자 카운터와 따로)
// 비밀값(코드에 없음): SALT = 알아볼 수 없게 바꿀 때 쓰는 값 · TURNSTILE_SECRET = 사람 확인
// 관리자 = 비밀번호 없이 기기 등록 (D1 devices): 브라우저가 열쇠를 만들어 /dev 로 보냄 → 바꾼 값 + 숫자 네 자리만 저장(ok 0) → 럭키가 말한 숫자를 D1에서 승인(ok 1) · 끊기 = 그 줄 지우기
// 공지 = D1 notice 표 맨 마지막 줄 하나 (첫 줄이 제목) · 공개 글이라 그대로 보임
// 아이피는 그대로 저장하지 않음 (SALT로 바꾼 값만) · 막는 낱말은 D1 words 표에만 (이 파일은 공개라 안 적음)
// GET /list?w=세계&sort=new|top&off=0 · GET /counts · POST /add /del /like /report · POST /dev · POST /adm
const HOSTS = ['luckeyslab.com', 'luckeys-lab.github.io'], ORIGINS = HOSTS.map(h => 'https://' + h);   // 1/2 새 주소 + 옛 주소
const WORLDS = ['base','ms','fs','em','og','cv','ed','ac','bm','a-garlic','a-lightdark','a-iceage','a-moonspell','a-foscari','a-emergency','a-guns','a-otc','a-bloodmoon'];
const PAGE = 30, HIDE_AT = 3, WAIT = 36e5;   // WAIT = 기기 등록 숫자가 살아 있는 시간 (1시간)

const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
async function mac(env, s) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(env.SALT), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return hex(await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(s)));
}
async function same(env, a, b) { const [x, y] = await Promise.all([mac(env, 'cmp' + a), mac(env, 'cmp' + b)]); let d = 0; for (let i = 0; i < x.length; i++) d |= x.charCodeAt(i) ^ y.charCodeAt(i); return d === 0; }
// 아이피 → 앞부분(IPv6는 /64)만 써서 바꾼 값
function net(ip) { if (!ip.includes(':')) return ip; const [h, t = ''] = ip.split('::'), a = h.split(':').filter(Boolean), b = t.split(':').filter(Boolean); if (ip.includes('::')) while (a.length + b.length < 8) a.push('0'); return a.concat(b).slice(0, 4).join(':'); }
const DKEY = /^[a-f0-9]{64}$/;
const clean = (s, n) => String(s == null ? '' : s).normalize('NFC').replace(/[\u0000-\u0009\u000b-\u001f\u007f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]/g, '').trim().slice(0, n);

const LINK = /https?:|www\s*\.|[a-z0-9-]{2,}\s*\.\s*(com|net|org|kr|io|me|gg|co|xyz|shop|site|link|info|top|app|ly|tv|club|online|store|cc)(?![a-z])|t\.me|open\.?kakao|카톡\s*(아이디|id)|텔레그램/i;
// 낱말 검사: 글자 사이 기호 · 숫자를 빼고 낱말마다 봄 ("다시 발견" 같은 멀쩡한 말은 안 걸리게 낱말끼리는 안 붙임) · 한 글자씩 띄어 쓴 것만 붙임
function toks(s) {
  const a = s.toLowerCase().split(/\s+/).map(x => x.replace(/[^가-힣ㄱ-ㅎㅏ-ㅣa-z]/g, '').replace(/(.)\1{2,}/g, '$1$1')).filter(Boolean), o = a.slice(); let run = '';
  for (const x of a.concat('##')) { if (x.length === 1) run += x; else { if (run.length > 1) o.push(run); run = ''; } }
  return o;
}
async function judge(db, s) {   // 0 통과 · 1 막기 · 2 올리되 표시
  const { results } = await db.prepare('SELECT w, k, lv FROM words').all(); let r = 0;
  for (let t of toks(s)) {
    for (const x of results) if (x.lv === 0) t = t.split(x.w).join('_');
    for (const x of results) { if (!x.lv || r === 1) continue; if (x.k === 'start' ? t.startsWith(x.w) : x.k === 'eq' ? t === x.w : t.includes(x.w)) r = x.lv === 1 ? 1 : 2; }
  }
  return r;
}
async function human(env, token, ip) {
  if (typeof token !== 'string' || !token || token.length > 2048) return false;
  try {
    const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', signal: AbortSignal.timeout(10000), headers: { 'Content-Type': 'application/x-www-form-urlencoded' }, body: new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: token, remoteip: ip }) });
    if (!r.ok) return false; const d = await r.json();
    return d.success === true && d.action === 'comment' && HOSTS.includes(d.hostname);
  } catch (e) { return false; }
}
// 횟수 제한: 사람(who) × 하는 일(k)
async function over(db, who, k, sec, max) {
  const now = Date.now(), r = await db.prepare('SELECT COUNT(*) c FROM rate WHERE who = ? AND k = ? AND ts > ?').bind(who, k, now - sec * 1000).first();
  return r.c >= max;
}
const mark = (db, who, k) => db.prepare('INSERT INTO rate (who, k, ts) VALUES (?, ?, ?)').bind(who, k, Date.now());
const pub = (c, who, liked) => ({ id: c.id, p: c.parent, w: c.w, row: c.row || undefined, rt: c.rowt || undefined, n: c.nick, t: c.body, ts: c.ts, l: c.likes, lk: liked.has(c.id) ? 1 : undefined, a: c.adm ? 1 : undefined });

export default {
  async fetch(req, env) {
    const o = req.headers.get('Origin') || '', H = { 'Access-Control-Allow-Origin': ORIGINS.includes(o) ? o : ORIGINS[0], 'Vary': 'Origin', 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' };
    const out = (d, st = 200) => new Response(JSON.stringify(d), { status: st, headers: H }), no = (m, st = 400) => out({ err: m }, st);
    if (req.method === 'OPTIONS') return new Response(null, { headers: { ...H, 'Access-Control-Allow-Methods': 'GET, POST', 'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '86400' } });
    const u = new URL(req.url), db = env.DB, ip = req.headers.get('CF-Connecting-IP') || '0';
    try {
      const who = (await mac(env, 'ip' + net(ip))).slice(0, 32);
      if (req.method === 'GET' && u.pathname === '/counts') {
        const { results } = await db.prepare('SELECT w, COUNT(*) c FROM comments WHERE st = 0 GROUP BY w').all();
        return out(Object.fromEntries(results.map(x => [x.w, x.c])));
      }
      if (req.method === 'GET' && u.pathname === '/list') {
        const w = u.searchParams.get('w'), top = u.searchParams.get('sort') === 'top', off = Math.max(0, Math.min(5000, parseInt(u.searchParams.get('off'), 10) || 0));
        if (!WORLDS.includes(w)) return no('없는 세계');
        const a = (await db.prepare('SELECT * FROM comments WHERE w = ? AND st = 0 AND parent = 0 ORDER BY ' + (top ? 'likes DESC, id DESC' : 'id DESC') + ' LIMIT ? OFFSET ?').bind(w, PAGE + 1, off).all()).results, more = a.length > PAGE; a.splice(PAGE);
        const n = (await db.prepare('SELECT COUNT(*) c FROM comments WHERE w = ? AND st = 0').bind(w).first()).c;
        let re = []; const lk = new Set();
        if (a.length) {
          const q = a.map(() => '?').join(',');
          re = (await db.prepare(`SELECT * FROM comments WHERE st = 0 AND parent IN (${q}) ORDER BY id LIMIT 600`).bind(...a.map(x => x.id)).all()).results;
          const all = a.concat(re).map(x => x.id);
          for (let i = 0; i < all.length; i += 80) { const s = all.slice(i, i + 80); (await db.prepare(`SELECT cid FROM likes WHERE who = ? AND cid IN (${s.map(() => '?').join(',')})`).bind(who, ...s).all()).results.forEach(x => lk.add(x.cid)); }
        }
        const nt = off ? null : await db.prepare('SELECT t, ts FROM notice ORDER BY id DESC LIMIT 1').first();
        return out({ n, more, nt: nt && nt.t ? nt : undefined, c: a.map(c => ({ ...pub(c, who, lk), r: re.filter(x => x.parent === c.id).map(x => pub(x, who, lk)) })) });
      }
      if (req.method !== 'POST') return no('없는 주소', 404);
      if (!ORIGINS.includes(o)) return no('사이트에서만 쓸 수 있습니다', 403);
      const raw = await req.text(); if (raw.length > 8000) return no('글이 너무 깁니다'); let b; try { b = JSON.parse(raw); } catch (e) { return no('잘못된 요청'); } if (!b || typeof b !== 'object') return no('잘못된 요청');
      // 관리자
      let adm = false; const au = (req.headers.get('Authorization') || '').replace(/^Bearer /, '');
      if (au) {
        if (await over(db, who, 'adm', 600, 8)) return no('잠시 뒤에 다시 해 주세요', 429);
        if (!DKEY.test(au) || !(await db.prepare('SELECT 1 FROM devices WHERE h = ? AND ok = 1').bind(await mac(env, 'dev' + au)).first())) { await mark(db, who, 'adm').run(); return out({ err: '등록된 기기가 아닙니다', out: 1 }, 403); }
        adm = true;
      }
      // 기기 등록
      if (u.pathname === '/dev') {
        if (!DKEY.test(b.k)) return no('잘못된 요청');
        const h = await mac(env, 'dev' + b.k), old = Date.now() - WAIT, d = await db.prepare('SELECT code, ok FROM devices WHERE h = ? AND (ok = 1 OR ts > ?)').bind(h, old).first();
        if (b.act !== 'new') { if (await over(db, who, 'devs', 600, 150)) return no('잠시 뒤에 다시 해 주세요', 429); await mark(db, who, 'devs').run(); return out(d ? { ok: d.ok, code: d.ok ? undefined : d.code } : { ok: 0 }); }
        if (d) return out({ ok: d.ok, code: d.ok ? undefined : d.code });
        if (await over(db, who, 'dev', 600, 5)) return no('잠시 뒤에 다시 해 주세요', 429);
        await db.batch([mark(db, who, 'dev'), db.prepare('DELETE FROM devices WHERE ok = 0 AND ts <= ?').bind(old)]);
        const has = new Set((await db.prepare('SELECT code FROM devices WHERE ok = 0').all()).results.map(x => x.code)); if (has.size >= 20) return no('잠시 뒤에 다시 해 주세요', 429);
        let code; do code = String(1000 + crypto.getRandomValues(new Uint32Array(1))[0] % 9000); while (has.has(code));
        await db.prepare('INSERT INTO devices (h, code, ok, ts) VALUES (?, ?, 0, ?)').bind(h, code, Date.now()).run();
        return out({ ok: 0, code });
      }
      const id = Number.isInteger(b.id) ? b.id : 0;
      if (u.pathname === '/adm') {
        if (!adm) return no('관리자만', 403);
        if (b.act === 'list') return out({ c: (await db.prepare('SELECT id, parent p, w, row, rowt rt, nick n, body t, ts, likes l, st, flag, rep, adm a, who FROM comments WHERE st < 2 ORDER BY (st = 1 OR flag > 0 OR rep > 0) DESC, id DESC LIMIT 100').all()).results });
        const c = await db.prepare('SELECT * FROM comments WHERE id = ?').bind(id).first(); if (!c) return no('없는 글');
        if (b.act === 'del') await db.batch([db.prepare('DELETE FROM likes WHERE cid = ? OR cid IN (SELECT id FROM comments WHERE parent = ?)').bind(id, id), db.prepare('DELETE FROM comments WHERE id = ? OR parent = ?').bind(id, id)]);
        else if (b.act === 'hide') await db.prepare('UPDATE comments SET st = 1 WHERE id = ?').bind(id).run();
        else if (b.act === 'show') await db.batch([db.prepare('UPDATE comments SET st = 0, flag = 0, rep = 0 WHERE id = ?').bind(id), db.prepare('DELETE FROM reports WHERE cid = ?').bind(id)]);
        else if (b.act === 'block') await db.prepare('INSERT INTO blocks (who, until, why) VALUES (?, ?, ?) ON CONFLICT(who) DO UPDATE SET until = excluded.until, why = excluded.why').bind(c.who, Date.now() + Math.min(30, Math.max(1, parseInt(b.days, 10) || 7)) * 864e5, 'id ' + id).run();
        else return no('없는 일');
        return out({ ok: 1 });
      }
      if (u.pathname === '/add') {
        const w = b.w, nick = adm ? '럭키' : clean(b.nick, 12).replace(/\s+/g, ' '), body = clean(b.body, 500).replace(/\n{3,}/g, '\n\n'), pw = String(b.pw || '');
        if (!WORLDS.includes(w)) return no('없는 세계');
        if (!nick) return no('별명을 적어 주세요'); if (!body) return no('내용을 적어 주세요');
        if (!adm && !/^\d{4,8}$/.test(pw)) return no('비밀번호는 숫자 4~8자리입니다');
        const bl = await db.prepare('SELECT until FROM blocks WHERE who = ?').bind(who).first(); if (bl && bl.until > Date.now()) return no('지금은 글을 쓸 수 없습니다', 403);
        if (!adm) {
          if (/럭키|luc?key|관리자|운영자|admin|^유화$/i.test(nick.replace(/[^가-힣a-z]/gi, ''))) return no('이 별명은 쓸 수 없습니다');
          if (LINK.test(body) || LINK.test(nick)) return no('링크 · 광고는 쓸 수 없습니다');
          if (await over(db, who, 'add', 20, 1)) return no('조금만 쉬었다가 써 주세요', 429);
          if (await over(db, who, 'add', 3600, 15) || await over(db, who, 'try', 600, 30)) return no('너무 많이 썼습니다. 잠시 뒤에 써 주세요', 429);
        }
        const j = adm ? 0 : Math.max(...[await judge(db, body), await judge(db, nick)].map(x => x === 1 ? 9 : x));
        if (j === 9) { await mark(db, who, 'try').run(); return no('욕은 빼고 써 주세요'); }
        if (!adm && await db.prepare('SELECT 1 FROM comments WHERE who = ? AND body = ? AND ts > ?').bind(who, body, Date.now() - 864e5).first()) return no('같은 글을 이미 썼습니다');
        let parent = Number.isInteger(b.parent) ? b.parent : 0;
        if (parent) { const p = await db.prepare('SELECT id, parent, w, st FROM comments WHERE id = ?').bind(parent).first(); if (!p || p.st || p.w !== w) return no('지워진 글입니다'); parent = p.parent || p.id; }
        if (!adm) { await mark(db, who, 'try').run(); if (!(await human(env, b.token, ip))) return no('사람 확인이 안 됐습니다. 다시 눌러 주세요', 403); }
        const salt = hex(crypto.getRandomValues(new Uint8Array(8))), now = Date.now();
        const r = await db.batch([
          db.prepare('INSERT INTO comments (w, parent, row, rowt, nick, body, pw, salt, who, ts, flag, adm) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)').bind(w, parent, /^[\w:.,-]{1,80}$/.test(b.row || '') ? b.row : '', b.row ? clean(b.rt, 40).replace(/\s+/g, ' ') : '', nick, body, adm ? '' : await mac(env, 'pw' + salt + pw), salt, who, now, j === 2 ? 1 : 0, adm ? 1 : 0),
          mark(db, who, 'add'), db.prepare('DELETE FROM rate WHERE ts < ?').bind(now - 864e5),
        ]);
        return out({ ok: 1, id: r[0].meta.last_row_id });
      }
      const c = id && await db.prepare('SELECT * FROM comments WHERE id = ? AND st < 2').bind(id).first(); if (!c) return no('지워진 글입니다', 404);
      if (u.pathname === '/del') {
        if (await over(db, who, 'del', 600, 8)) return no('잠시 뒤에 다시 해 주세요', 429);
        if (c.adm || !(await same(env, await mac(env, 'pw' + c.salt + String(b.pw || '')), c.pw))) { await mark(db, who, 'del').run(); return no('비밀번호가 다릅니다', 403); }
        // 답글이 달린 글은 자리만 남기고 내용을 지움
        const k = c.parent ? null : await db.prepare('SELECT 1 FROM comments WHERE parent = ? AND st = 0').bind(id).first();
        if (k) await db.prepare("UPDATE comments SET nick = '', body = '', pw = '', row = '', rowt = '', who = '', likes = 0, flag = 0, rep = 0 WHERE id = ?").bind(id).run();
        else await db.batch([db.prepare('DELETE FROM likes WHERE cid = ?').bind(id), db.prepare('DELETE FROM reports WHERE cid = ?').bind(id), db.prepare('DELETE FROM comments WHERE id = ?').bind(id)]);
        return out({ ok: 1 });
      }
      if (c.st || !c.body) return no('지워진 글입니다', 404);
      if (u.pathname === '/like') {
        if (await over(db, who, 'like', 60, 30)) return no('조금만 쉬었다가 눌러 주세요', 429);
        const d = await db.prepare('DELETE FROM likes WHERE cid = ? AND who = ?').bind(id, who).run(), on = !d.meta.changes;
        const q = [db.prepare('UPDATE comments SET likes = (SELECT COUNT(*) FROM likes WHERE cid = ?) WHERE id = ?').bind(id, id), mark(db, who, 'like')];
        if (on) q.unshift(db.prepare('INSERT OR IGNORE INTO likes (cid, who) VALUES (?, ?)').bind(id, who));
        await db.batch(q); return out({ on, l: (await db.prepare('SELECT likes FROM comments WHERE id = ?').bind(id).first()).likes });
      }
      if (u.pathname === '/report') {
        if (c.adm) return out({ ok: 1 }); if (await over(db, who, 'rep', 3600, 10)) return no('잠시 뒤에 다시 해 주세요', 429);
        await db.batch([db.prepare('INSERT OR IGNORE INTO reports (cid, who) VALUES (?, ?)').bind(id, who), db.prepare('UPDATE comments SET rep = (SELECT COUNT(*) FROM reports WHERE cid = ?) WHERE id = ?').bind(id, id), db.prepare('UPDATE comments SET st = 1 WHERE id = ? AND rep >= ?').bind(id, HIDE_AT), mark(db, who, 'rep')]);
        return out({ ok: 1 });
      }
      return no('없는 주소', 404);
    } catch (e) { console.error(e && e.stack); return no('잠시 뒤에 다시 해 주세요', 500); }
  },
};
