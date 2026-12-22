"""Builds lectures.json: YouTube lectures explaining each part of Nahj al-Balagha, each of the
Beautiful Names of Allah, and a few topics. Only metadata is stored; the app plays the videos with
YouTube's official embedded player. Runs in batches so the whole index fills over a few runs and
then refreshes the oldest entries."""
import json, os, re, subprocess, time, sys
LIMIT = int(os.environ.get('LIMIT', '140'))
K = json.load(open('tools/lect_keys.json', encoding='utf-8'))
old = json.load(open('lectures.json', encoding='utf-8')) if os.path.exists('lectures.json') else {'v': 1, 'items': {}, 's': {}}
items, seen = old.get('items', {}), old.get('s', {})
DI = re.compile('[\u064B-\u0652\u0670\u0640]')
def norm(t):
    t = DI.sub('', t or ''); t = re.sub('[أإآ]', 'ا', t); t = t.replace('ة', 'ه').replace('ى', 'ي')
    return t.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))
ORD = {1: 'الاولي|الاول', 2: 'الثانيه|الثاني', 3: 'الثالثه|الثالث', 4: 'الرابعه|الرابع', 5: 'الخامسه|الخامس', 6: 'السادسه|السادس', 7: 'السابعه|السابع', 8: 'الثامنه|الثامن', 9: 'التاسعه|التاسع', 10: 'العاشره|العاشر'}
NAMED = {(1, 3): 'الشقشقيه', (1, 193): 'المتقين|همام', (1, 192): 'القاصعه', (1, 91): 'الاشباح', (1, 83): 'الغراء', (1, 27): 'الجهاد', (2, 53): 'الاشتر|عهد الامام علي لمالك', (2, 31): 'لابنه الحسن|وصيه الامام علي لابنه', (2, 45): 'عثمان بن حنيف'}
WORD = {1: 'خطب|خطبه|الخطبه', 2: 'كتاب|الكتاب|رساله|الرساله|عهد|وصيه|كتب', 3: 'حكمه|الحكمه|حكم|قصار'}
WQ = {1: 'الخطبة', 2: 'الكتاب', 3: 'الحكمة'}
def search(q, n=20):
    try:
        r = subprocess.run(['yt-dlp', '-J', '--flat-playlist', '--no-warnings', f'ytsearch{n}:{q}'], capture_output=True, text=True, timeout=180).stdout
        return (json.loads(r) or {}).get('entries') or []
    except Exception as e:
        print('ERR', q, e, file=sys.stderr); return []
def good_len(e):
    d = e.get('duration') or 0
    return 150 <= d <= 4 * 3600 if d else True
def pick(entries, test, maxn=6):
    out, ids = [], set()
    for e in entries:
        t = e.get('title') or ''
        if not e.get('id') or e['id'] in ids or not good_len(e) or e.get('live_status') in ('is_live', 'is_upcoming'):
            continue
        sc = test(norm(t))
        if sc <= 0:
            continue
        ids.add(e['id'])
        out.append((sc, e.get('view_count') or 0, [e['id'], t.strip()[:140], (e.get('channel') or e.get('uploader') or '')[:60], int(e.get('duration') or 0), e.get('channel_id') or '']))
    out.sort(key=lambda x: (-x[0], -x[1]))
    return [x[2] for x in out[:maxn]]
def nj_test(s, n):
    num = re.compile('(?:' + WORD[s] + r')\s*(?:رقم|ر\.)?\s*[\(\[:#\-_]?\s*' + str(n) + r'(?![0-9])')
    def f(t):
        if 'نهج' not in t and not ((s, n) in NAMED and re.search(NAMED[(s, n)], t)):
            return 0
        sc = 0
        if re.search('[پچژگ]|جلسه', t): return 0
        if num.search(t): sc = 3
        elif n in ORD and re.search('(' + WORD[s] + r')\s+(' + ORD[n] + r')(?![\u0621-\u064A])', t): sc = 3
        elif (s, n) in NAMED and re.search(NAMED[(s, n)], t): sc = 3
        if not sc: return 0
        if 'نهج' in t: sc += 1
        if 'شرح' in t or 'محاضره' in t or 'درس' in t: sc += 1
        return sc
    return f
def asma_test(name):
    b = norm(name); core = b[2:] if b.startswith('ال') and len(b) > 4 else b
    pat = re.compile(r'(?<![\u0621-\u064A])(ال)?' + re.escape(core) + r'(?![\u0621-\u064A])')
    def f(t):
        if not pat.search(t): return 0
        sc = 2 if ('اسم' in t or 'اسماء' in t) else 1
        if 'شرح' in t or 'معني' in t or 'محاضره' in t: sc += 1
        return sc if ('الله' in t or 'اسماء' in t or 'الحسني' in t) else 0
    return f
def topic_test(must):
    M = [norm(m) for m in must]
    return lambda t: sum(1 for m in M if m in t)
now = int(time.time())
order = sorted(K, key=lambda k: (k['k'] in seen, seen.get(k['k'], 0)))  # stable: unseen first, in file order
done = 0
for k in order[:LIMIT]:
    key = k['k']
    if k['t'] == 'nj':
        q = f"شرح نهج البلاغة {WQ[k['s']]} {k['n']}"
        res = pick(search(q), nj_test(k['s'], k['n']))
    elif k['t'] == 'asma':
        res = pick(search(f"شرح اسم الله {k['name']}") + search(f"{k['name']} من أسماء الله الحسنى", 12), asma_test(k['name']))
    else:
        E = []
        for q in k['q']: E += search(q, 15)
        res = pick(E, topic_test(k['must']))
    if res or key not in items:
        items[key] = res
    seen[key] = now; done += 1
    print(key, len(res))
# series: channels covering most Nahj items
cov = {}
for key, L in items.items():
    if not key.startswith('nj:'): continue
    for v in L:
        cid = v[4] or v[2]
        c = cov.setdefault(cid, {'ch': v[2], 'n': 0, 'first': None, 'fk': None})
        c['n'] += 1
        s, n = key[3:].split('-')
        rank = (int(s), int(n))
        if c['fk'] is None or rank < c['fk']: c['fk'] = rank; c['first'] = [key, v[0], v[1]]
series = sorted(({'ch': c['ch'], 'cid': cid, 'n': c['n'], 'first': c['first']} for cid, c in cov.items() if c['n'] >= 3), key=lambda x: -x['n'])[:8]
json.dump({'v': 1, 'at': now, 'items': items, 's': seen, 'series': series}, open('lectures.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('done', done, 'keys', len(items), 'series', len(series))
