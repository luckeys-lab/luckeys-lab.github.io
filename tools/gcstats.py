#!/usr/bin/env python3
"""12/26 제이: 오늘(한국 새벽 5시 초기화) 접속자 · 페이지뷰 → data/stats.json
GitHub Actions가 1시간마다 실행 · 고트카운터 export API (CSV) · 토큰 = 저장소 비밀값 GOATCOUNTER_TOKEN
접속자 = 오늘 세션 수(중복 X) · 페이지뷰 = 오늘 기록 줄 수 · 봇 제외"""
import os, sys, json, csv, io, time, gzip, datetime as dt, urllib.request, urllib.error
SITE = 'https://luckeys.goatcounter.com'
TOK = os.environ.get('GOATCOUNTER_TOKEN', '').strip()
if not TOK: print('GOATCOUNTER_TOKEN 없음 · 건너뜀'); sys.exit(0)
ST = 'data/stats_state.json'; OUT = 'data/stats.json'
KST = dt.timezone(dt.timedelta(hours=9))
now = dt.datetime.now(KST)
day0 = (now - dt.timedelta(hours=5)).replace(hour=5, minute=0, second=0, microsecond=0)   # 오늘 새벽 5시 (한국)
day = day0.strftime('%Y-%m-%d')

def req(path, data=None, method='GET'):
    r = urllib.request.Request(SITE + path, data=json.dumps(data).encode() if data is not None else None, method=method,
        headers={'Authorization': 'Bearer ' + TOK, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=60) as f: return f.status, f.read()

try: S = json.load(open(ST))
except Exception: S = {}
if S.get('day') != day: S = {'day': day, 'last_hit_id': S.get('last_hit_id', 0), 'sess': [], 'pv': 0}

# export 시작 (한 시간에 한 번만 됨)
try:
    _body = {'format': 'csv'}
    if int(S.get('last_hit_id', 0)) > 0: _body['start_from_hit_id'] = int(S['last_hit_id'])   # 0 을 보내면 404 (없는 기록)
    st, b = req('/api/v0/export', _body, 'POST')
except urllib.error.HTTPError as e:
    _m = e.read()[:200]
    if e.code in (400, 429) and (b'hour' in _m or b'rate' in _m.lower()): print('한 시간에 한 번 제한 · 다음에', _m); sys.exit(0)
    sys.exit(f'export 시작 실패 {e.code} {_m}')
ex = json.loads(b); eid = ex['id']
for _ in range(60):
    time.sleep(5)
    st, b = req(f'/api/v0/export/{eid}'); ex = json.loads(b)
    if ex.get('finished_at'): break
else: sys.exit('export 시간 초과')
if ex.get('error'): sys.exit('export 오류 ' + str(ex['error']))
print('진단 export: num_rows', ex.get('num_rows'), 'size', ex.get('size'), 'last_hit_id 있음', bool(ex.get('last_hit_id')), 'finished', bool(ex.get('finished_at')))   # 12/28 원인 찾기 (토큰·계정 정보 X)
st, b = req(f'/api/v0/export/{eid}/download')
print('진단 download: status', st, 'bytes', len(b), 'gzip', b[:2] == b'\x1f\x8b')
if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)   # 12/26: 내려받은 파일이 gzip
rows = list(csv.reader(io.StringIO(b.decode('utf-8', 'replace'))))
hd = rows[0] if rows else []
print('진단 csv: 줄', len(rows), '머리', [h[:20] for h in hd][:20])
col = {n.strip().lstrip('0123456789,'): i for i, n in enumerate(hd)}
def g(r, *names):
    for n in names:
        i = col.get(n)
        if i is not None and i < len(r): return r[i]
    return ''
sess = set(S['sess']); pv = S['pv']
for r in rows[1:]:
    if not r: continue
    if g(r, 'Bot') not in ('', '0', 'false'): continue
    if g(r, 'IsEvent') in ('true', '1'): continue
    try: t = dt.datetime.fromisoformat(g(r, 'Date').replace('Z', '+00:00'))
    except Exception: continue
    if t < day0: continue
    pv += 1; sess.add(g(r, 'Session'))
if ex.get('last_hit_id'): S['last_hit_id'] = ex['last_hit_id']
S['sess'] = sorted(sess); S['pv'] = pv
json.dump(S, open(ST, 'w'))
json.dump({'day': day, 'visitors': len(sess), 'pageviews': pv, 'updated': now.strftime('%Y-%m-%d %H:%M')}, open(OUT, 'w'), ensure_ascii=False)
print('ok', day, len(sess), pv, 'rows', len(rows) - 1)
