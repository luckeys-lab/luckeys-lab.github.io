// 12/28 LucKey's Lab 방문 카운터 (Cloudflare Workers + D1 · 무료)
// 대시보드 워커 luckeys-counter 의 코드 편집기에 통째로 붙여 넣고 배포 · 바인딩 DB = D1 luckeys
// 하루 = 한국 새벽 5시 ~ 다음날 새벽 5시
// GET /hit?new=1  → 페이지뷰 +1 (new=1 이면 오늘 방문자 +1) · 숫자 돌려줌
// GET /stats      → 숫자만 (안 셈)
// GET /days?n=30  → 날짜별 (안 셈)
const ALLOW = ['https://luckeys-lab.github.io'];
const BOT = /bot|crawl|spider|slurp|preview|monitor|headless|lighthouse/i;

function today() {
  const t = new Date(Date.now() + (9 - 5) * 3600e3);   // 한국 시간 - 5시간 → 날짜
  return t.toISOString().slice(0, 10);
}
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
    ]);
    if (url.pathname === '/hit') {
      const isNew = url.searchParams.get('new') === '1' ? 1 : 0;
      const ua = req.headers.get('User-Agent') || '';
      if (!BOT.test(ua)) {
        await db.batch([
          db.prepare('INSERT INTO daily (day, pv, uv) VALUES (?, 1, ?) ON CONFLICT(day) DO UPDATE SET pv = pv + 1, uv = uv + ?').bind(day, isNew, isNew),
          db.prepare("INSERT INTO total (k, v) VALUES ('pv', 1) ON CONFLICT(k) DO UPDATE SET v = v + 1"),
          db.prepare("INSERT INTO total (k, v) VALUES ('uv', ?) ON CONFLICT(k) DO UPDATE SET v = v + ?").bind(isNew, isNew),
        ]);
      }
      return new Response(JSON.stringify(await read(db, day)), { headers: h });
    }
    // 12/28 제이: 날짜별 통계 (통계 페이지용 · 안 셈) · /days?n=30 → 최근 n일
    if (url.pathname === '/days') {
      const n = Math.min(366, Math.max(1, parseInt(url.searchParams.get('n') || '30', 10) || 30));
      const r = await db.prepare('SELECT day, pv, uv FROM daily ORDER BY day DESC LIMIT ?').bind(n).all();
      return new Response(JSON.stringify({ days: r.results || [] }), { headers: h });
    }
    if (url.pathname === '/stats') return new Response(JSON.stringify(await read(db, day)), { headers: h });
    return new Response(JSON.stringify({ ok: true, day }), { headers: h });
  },
};
