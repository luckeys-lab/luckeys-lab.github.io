// luckeyslab.com 길잡이 (파일이 없을 때만 불림) · 1/2
// "/vs/" → /vs/index.html · "/vs" → "/vs/" · 나머지 = 404.html
export default {
  async fetch(req, env) {
    const u = new URL(req.url), get = p => env.ASSETS.fetch(new Request(new URL(p, u), { method: req.method === 'HEAD' ? 'HEAD' : 'GET', headers: req.headers }));
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('', { status: 405 });
    if (u.pathname.endsWith('/')) { const r = await get(u.pathname + 'index.html'); if (r.status !== 404) return r; }
    else if (!/\.\w+$/.test(u.pathname)) { const r = await get(u.pathname + '/index.html'); if (r.status !== 404) return Response.redirect(u.origin + u.pathname + '/' + u.search, 301); }
    const h = new Headers(req.headers); h.delete('If-None-Match'); h.delete('If-Modified-Since');
    const n = await env.ASSETS.fetch(new Request(new URL('/404.html', u), { method: req.method === 'HEAD' ? 'HEAD' : 'GET', headers: h }));
    return new Response(n.body, { status: 404, headers: n.headers });
  },
};
