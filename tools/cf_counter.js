// 12/28 LucKey's Lab 방문 카운터 (Cloudflare Workers + D1 · 무료)
// 대시보드 워커 luckeys-counter 의 코드 편집기에 통째로 붙여 넣고 배포 · 바인딩 DB = D1 luckeys
// 하루 = 한국 새벽 5시 ~ 다음날 새벽 5시
// GET /hit?new=1  → 페이지뷰 +1 (new=1 이면 오늘 방문자 +1) · 숫자 돌려줌
// GET /stats      → 숫자만 (안 셈)
// GET /days?n=30  → 날짜별 (안 셈)
// GET /hours?day=YYYY-MM-DD → 그날 시간대별 (한국 시간 0~23시 · 안 셈) · 12/30 제이
// GET /hit?p=/vs/evo.html&t=탭 → 그 페이지도 +1 · GET /pg?p=…&t=… → 탭만 바꿈 (페이지만 +1 · 전체 페이지뷰는 그대로)
// GET /rank?d=1|7|0 → 페이지 랭킹 (0 = 전체 · prev = 그 앞 같은 기간 · 안 셈) · 1/2 제이
const ALLOW = ['https://luckeyslab.com', 'https://luckeys-lab.github.io'];
const BOT = /bot|crawl|spider|slurp|preview|monitor|headless|lighthouse/i;

function today() {
  const t = new Date(Date.now() + (9 - 5) * 3600e3);   // 한국 시간 - 5시간 → 날짜
  return t.toISOString().slice(0, 10);
}
function hourKST() { return new Date(Date.now() + 9 * 3600e3).getUTCHours(); }   // 한국 시간 몇 시
function pkey(u) {   // 페이지 이름표 (경로#탭) · 이상한 값은 버림
  const p = (u.searchParams.get('p') || '').replace(/index\.html$/, ''), t = u.searchParams.get('t') || '';
  return /^\/[\w\-.\/]{0,80}$/.test(p) ? p + (/^[\w-]{1,20}$/.test(t) ? '#' + t : '') : '';
}
const addPage = (db, day, k) => db.prepare('INSERT INTO page (day, k, pv) SELECT ?1, ?2, 1 WHERE (SELECT COUNT(*) FROM page WHERE day = ?1) < 600 OR EXISTS (SELECT 1 FROM page WHERE day = ?1 AND k = ?2) ON CONFLICT(day, k) DO UPDATE SET pv = pv + 1').bind(day, k);
const back = n => new Date(Date.now() + 4 * 3600e3 - n * 864e5).toISOString().slice(0, 10);   // n일 전 날짜
function cors(req) {
  const o = req.headers.get('Origin') || '';
  return { 'Access-Control-Allow-Origin': ALLOW.includes(o) ? o : ALLOW[0], 'Vary': 'Origin',
           'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' };
}
async function read(db, day) {
  const d = await db.prepare('SELECT pv, uv FROM daily WHERE day = ?').bind(day).first();
  const t = await db.prepare("SELECT v FROM total WHERE k = 'pv'").first();
  const u = await db.prepare("SELECT v FROM total WHERE k = 'uv'").first();
  return { day, pv: d ? d.pv : 0, uv: d ? d.uv : 0, total_pv: t ? t.v : 0, total_uv: u ? u.v : 0 };
}

export default {
  async fetch(req, env) {
    const h = cors(req);
    if (req.method === 'OPTIONS') return new Response(null, { headers: h });
    const url = new URL(req.url), db = env.DB, day = today();
    await db.batch([
      db.prepare('CREATE TABLE IF NOT EXISTS daily (day TEXT PRIMARY KEY, pv INTEGER NOT NULL DEFAULT 0, uv INTEGER NOT NULL DEFAULT 0)'),
      db.prepare('CREATE TABLE IF NOT EXISTS total (k TEXT PRIMARY KEY, v INTEGER NOT NULL DEFAULT 0)'),
      db.prepare('CREATE TABLE IF NOT EXISTS hourly (day TEXT NOT NULL, hr INTEGER NOT NULL, pv INTEGER NOT NULL DEFAULT 0, uv INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, hr))'),
      db.prepare('CREATE TABLE IF NOT EXISTS page (day TEXT NOT NULL, k TEXT NOT NULL, pv INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (day, k))'),
    ]);
    if (url.pathname === '/hit') {
      const isNew = url.searchParams.get('new') === '1' ? 1 : 0;
      const ua = req.headers.get('User-Agent') || '';
      if (!BOT.test(ua)) {
        await db.batch([
          db.prepare('INSERT INTO daily (day, pv, uv) VALUES (?, 1, ?) ON CONFLICT(day) DO UPDATE SET pv = pv + 1, uv = uv + ?').bind(day, isNew, isNew),
          db.prepare("INSERT INTO total (k, v) VALUES ('pv', 1) ON CONFLICT(k) DO UPDATE SET v = v + 1"),
          db.prepare("INSERT INTO total (k, v) VALUES ('uv', ?) ON CONFLICT(k) DO UPDATE SET v = v + ?").bind(isNew, isNew),
          db.prepare('INSERT INTO hourly (day, hr, pv, uv) VALUES (?, ?, 1, ?) ON CONFLICT(day, hr) DO UPDATE SET pv = pv + 1, uv = uv + ?').bind(day, hourKST(), isNew, isNew),
        ].concat(pkey(url) ? [addPage(db, day, pkey(url))] : []));
      }
      return new Response(JSON.stringify(await read(db, day)), { headers: h });
    }
    if (url.pathname === '/pg') {
      if (pkey(url) && !BOT.test(req.headers.get('User-Agent') || '')) await addPage(db, day, pkey(url)).run();
      return new Response('{}', { headers: h });
    }
    if (url.pathname === '/rank') {
      const n = Math.min(366, Math.max(0, parseInt(url.searchParams.get('d') || '7', 10) || 0)), q = 'SELECT k, SUM(pv) pv FROM page WHERE day >= ? AND day < ? GROUP BY k ORDER BY pv DESC, k LIMIT 300';
      const [c, p, f] = await db.batch([db.prepare(q).bind(n ? back(n - 1) : '0', '9'), db.prepare(q).bind(n ? back(2 * n - 1) : '9', n ? back(n - 1) : '9'), db.prepare('SELECT MIN(day) d FROM page')]);
      return new Response(JSON.stringify({ d: n, from: f.results[0].d, rank: c.results, prev: p.results }), { headers: h });
    }
    // 12/28 제이: 날짜별 통계 (통계 페이지용 · 안 셈) · /days?n=30 → 최근 n일
    if (url.pathname === '/days') {
      const n = Math.min(366, Math.max(1, parseInt(url.searchParams.get('n') || '30', 10) || 30));
      const r = await db.prepare('SELECT day, pv, uv FROM daily ORDER BY day DESC LIMIT ?').bind(n).all();
      return new Response(JSON.stringify({ days: r.results || [] }), { headers: h });
    }
    // 12/30 제이: 그날 시간대별 (통계 페이지 · 날짜 누르면)
    if (url.pathname === '/hours') {
      const d = /^\d{4}-\d{2}-\d{2}$/.test(url.searchParams.get('day') || '') ? url.searchParams.get('day') : day;
      const r = await db.prepare('SELECT hr, pv, uv FROM hourly WHERE day = ? ORDER BY hr').bind(d).all();
      return new Response(JSON.stringify({ day: d, hours: r.results || [] }), { headers: h });
    }
    if (url.pathname === '/stats') return new Response(JSON.stringify(await read(db, day)), { headers: h });
    return new Response(JSON.stringify({ ok: true, day }), { headers: h });
  },
};
