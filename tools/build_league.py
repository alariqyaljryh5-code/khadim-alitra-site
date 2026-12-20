"""Builds leaderboard.json for «المنافسة العامة» from results players send to an ntfy topic.
Runs hourly. ntfy keeps messages ~12h, so every run reads what arrived since the last run.
Each result: {"v":1,"id":<random device id>,"n":<nickname>,"d":"YYYY-MM-DD","c":<correct 0..10>,"s":<score: 5,10,15,25,40 by level + up to half for speed>,"t":<seconds>}"""
import json, os, re, time, urllib.request, datetime as dt
TOPIC = 'khadim-alitra-lg-ff33e47403'
ST = 'league/state.json'; BAN = 'league/ban.json'; OUT = 'leaderboard.json'
BAGHDAD = dt.timezone(dt.timedelta(hours=3))
BAD = ['كلب', 'حمار', 'زبال', 'قحب', 'شرموط', 'منيوك', 'خنزير', 'سافل', 'ناصبي', 'وهابي', 'رافضي', 'http', 'www', '.com', 'fuck', 'sex']
st = json.load(open(ST, encoding='utf-8')) if os.path.exists(ST) else {'since': 0, 'p': {}}
ban = set(json.load(open(BAN, encoding='utf-8'))) if os.path.exists(BAN) else set()

def clean_name(n):
    n = re.sub(r'[\u0000-\u001f<>{}\[\]"\\`]', '', str(n or '')).strip()[:20]
    n = re.sub(r'\d{5,}', '', n).strip()
    if len(n) < 2 or any(b in n.lower() for b in BAD): return 'مشارك'
    return n

def wk_key(d):  # الأسبوع يبدأ يوم السبت
    x = dt.date.fromisoformat(d); s = x - dt.timedelta(days=(x.weekday() + 2) % 7); return s.isoformat()

since = st.get('since') or int(time.time()) - 12 * 3600
url = f'https://ntfy.sh/{TOPIC}/json?poll=1&since={since}'
msgs = []
try:
    with urllib.request.urlopen(url, timeout=60) as r:
        for line in r.read().decode('utf-8').splitlines():
            try: m = json.loads(line)
            except Exception: continue
            if m.get('event') == 'message': msgs.append(m)
except Exception as e:
    print('fetch error', e)
added = 0
for m in msgs:
    st['since'] = max(st.get('since', 0), int(m.get('time', 0)))
    try: r = json.loads(m.get('message', ''))
    except Exception: continue
    pid = str(r.get('id', ''))
    if not re.fullmatch(r'[a-z0-9]{12,24}', pid) or pid in ban: continue
    d = str(r.get('d', ''))
    try: day = dt.date.fromisoformat(d)
    except Exception: continue
    sent = dt.datetime.fromtimestamp(m.get('time', 0), BAGHDAD).date()
    if abs((day - sent).days) > 1: continue
    try: c = int(r.get('c')); s = int(r.get('s')); t = int(r.get('t'))
    except Exception: continue
    if not (0 <= c <= 10) or s < 0 or s > min(285, c * 60) or s < c * 5 or t < max(15, c * 2) or t > 400: continue
    p = st['p'].setdefault(pid, {'n': 'مشارك', 'tot': 0, 'days': {}, 'wk': {}, 'cnt': 0})
    if d in p['days']: continue  # جولة واحدة في اليوم
    p['n'] = clean_name(r.get('n')); p['days'][d] = [s, c, t]; p['tot'] += s; p['cnt'] += 1
    w = wk_key(d); p['wk'][w] = p['wk'].get(w, 0) + s; p['last'] = d; added += 1
# تنظيف: أيام وأسابيع قديمة
today = dt.datetime.now(BAGHDAD).date()
for p in st['p'].values():
    p['days'] = {k: v for k, v in p['days'].items() if (today - dt.date.fromisoformat(k)).days <= 8}
    p['wk'] = {k: v for k, v in p['wk'].items() if (today - dt.date.fromisoformat(k)).days <= 21}
for pid in list(st['p']):
    if pid in ban: del st['p'][pid]
P = st['p']
def row(pid, p, s, extra=None): return [p['n'], s, pid[:8]] + (extra or [])
td, yd, wk = today.isoformat(), (today - dt.timedelta(days=1)).isoformat(), wk_key(today.isoformat())
def board(key):
    L = [(pid, p, p['days'][key]) for pid, p in P.items() if key in p['days']]
    L.sort(key=lambda z: (-z[2][0], z[2][2]))
    return {'d': key, 'n': len(L), 'top': [row(pid, p, v[0], [v[1], v[2]]) for pid, p, v in L[:100]], 'q': quant([v[0] for _, _, v in L])}
def quant(v):
    v = sorted(v, reverse=True)
    return [v[min(len(v) - 1, int(len(v) * i / 20))] for i in range(1, 20)] if v else []
W = sorted(((pid, p, p['wk'].get(wk, 0)) for pid, p in P.items() if p['wk'].get(wk)), key=lambda z: -z[2])
A = sorted(((pid, p, p['tot']) for pid, p in P.items() if p['tot']), key=lambda z: -z[2])
out = {'v': 1, 'upd': int(time.time()), 'players': len(P),
       'day': board(td), 'yday': board(yd),
       'week': {'k': wk, 'n': len(W), 'top': [row(pid, p, s) for pid, p, s in W[:100]], 'q': quant([s for _, _, s in W])},
       'all': {'n': len(A), 'top': [row(pid, p, s, [p['cnt']]) for pid, p, s in A[:100]], 'q': quant([s for _, _, s in A])}}
os.makedirs('league', exist_ok=True)
json.dump(st, open(ST, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(out, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('messages', len(msgs), 'added', added, 'players', len(P))
