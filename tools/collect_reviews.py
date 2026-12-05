"""Collects comments sent from the site/app (via ntfy.sh) into reviews.json.
Runs in GitHub Actions. To remove a comment, delete its entry from reviews.json."""
import json, re, sys, time, urllib.request
TOPIC = 'khadim-alitra-rv-5ff74ccd4eae'
BAD = ['كس', 'زب', 'قحب', 'شرموط', 'منيوك', 'عاهر', 'خنزير', 'كلب ابن', 'ابن الكلب', 'fuck', 'sex', 'porn', 'casino', 'bitcoin', 'crypto']
URLRE = re.compile(r'(https?://|www\.|\.com\b|\.net\b|\.org\b|t\.me/|wa\.me/)', re.I)
def clean(x, n): return re.sub(r'\s+', ' ', str(x or '')).strip()[:n]
def words(t): return re.findall(r'[\w؀-ۿ]+', t.lower())
def bad(t):
    w = words(t); j = ' '.join(w)
    return any((b in w) if ' ' not in b and len(b) <= 3 else (b in j) for b in BAD)
req = urllib.request.Request(f'https://ntfy.sh/{TOPIC}/json?poll=1&since=24h', headers={'User-Agent': 'khadim-alitra-reviews'})
raw = urllib.request.urlopen(req, timeout=60).read().decode('utf-8')
db = json.load(open('reviews.json', encoding='utf-8'))
items = db.get('items', [])
seen = {i.get('id') for i in items}
recent = {(i.get('n'), i.get('t')) for i in items}
added = 0
for line in raw.splitlines():
    try: m = json.loads(line)
    except Exception: continue
    if m.get('event') != 'message' or m.get('id') in seen: continue
    try: p = json.loads(m.get('message') or '{}')
    except Exception: continue
    if not isinstance(p, dict): continue
    t, n = clean(p.get('t'), 1000), clean(p.get('n'), 40)
    try: s = max(0, min(5, int(p.get('s') or 0)))
    except Exception: s = 0
    src = 'app' if p.get('src') == 'app' else 'web'
    if len(t) < 3 or URLRE.search(t + ' ' + n) or bad(t + ' ' + n) or (n, t) in recent:
        print('skip', m.get('id')); continue
    at = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(int(m.get('time') or time.time())))
    items.append({'id': m['id'], 's': s, 't': t, 'n': n, 'src': src, 'at': at})
    seen.add(m['id']); recent.add((n, t)); added += 1
    if added >= 40: break
items.sort(key=lambda i: i.get('at', ''), reverse=True)
db['items'] = items[:800]
if added:
    json.dump(db, open('reviews.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('added', added)
