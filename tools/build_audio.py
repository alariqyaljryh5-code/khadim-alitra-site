"""Builds audio.json: duas, ziyarat, poems and lectures as audio files from the Internet Archive.
Runs in GitHub Actions. Keeps earlier entries so the library grows."""
import json, os, re, time, urllib.parse, urllib.request
UA = {'User-Agent': 'khadim-alitra-audio/1.0'}
def get(url):
    for i in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8'))
        except Exception as e: err = e; time.sleep(2)
    print('ERR', url[:120], err); return {}
def search(q, rows=60):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'mediatype:audio AND ({q})', 'fl[]': ['identifier', 'title', 'creator'], 'sort[]': 'downloads desc', 'rows': rows, 'output': 'json'}, doseq=True)
    return (get(u).get('response') or {}).get('docs') or []
DUA = [('kumayl', 'دعاء كميل', ['كميل', 'kumail', 'kumayl', 'komail']), ('tawassul', 'دعاء التوسل', ['التوسل', 'tawassul', 'tawasul']), ('sabah', 'دعاء الصباح', ['دعاء الصباح', 'dua sabah']),
       ('ahd', 'دعاء العهد', ['دعاء العهد', 'dua ahad', 'dua e ahad']), ('nudba', 'دعاء الندبة', ['الندبة', 'nudba', 'nudbah']), ('simat', 'دعاء السمات', ['السمات', 'simat']),
       ('iftitah', 'دعاء الافتتاح', ['الافتتاح', 'iftitah']), ('abuhamza', 'دعاء أبي حمزة الثمالي', ['ابي حمزة', 'أبي حمزة', 'abu hamza']), ('arafa', 'دعاء عرفة', ['دعاء عرفة', 'arafa', 'arafah']),
       ('jawshan', 'دعاء الجوشن الكبير', ['الجوشن', 'jawshan', 'joshan']), ('mujir', 'دعاء المجير', ['المجير', 'mujeer', 'mujir']), ('yastashir', 'دعاء يستشير', ['يستشير', 'yastashir'])]
ZIY = [('ashura', 'زيارة عاشوراء', ['عاشوراء', 'ashura', 'ashoora']), ('warith', 'زيارة وارث', ['وارث', 'warith', 'waris']), ('aminallah', 'زيارة أمين الله', ['أمين الله', 'امين الله', 'aminullah', 'amin allah']),
       ('jamia', 'الزيارة الجامعة الكبيرة', ['الجامعة', 'jamia', 'jamea']), ('nahiya', 'زيارة الناحية', ['الناحية', 'nahiya']), ('alyasin', 'زيارة آل ياسين', ['آل ياسين', 'ال ياسين', 'aale yasin', 'al yasin'])]
POEM = ['لطمية', 'لطميات', 'قصيدة حسينية', 'قصائد حسينية', 'ردة حسينية', 'نعي حسيني', 'latmiya', 'latmiyat', 'باسم الكربلائي', 'محمد الحلفي', 'مسلم الوائلي', 'علي الدلفي']
LECT = [('waeli', 'الشيخ أحمد الوائلي', ['الوائلي', 'waeli', 'waili']), ('mayahi', 'الشيخ علي المياحي', ['المياحي']), ('hasnawi', 'الشيخ زمان الحسناوي', ['الحسناوي']),
        ('ibrahimi', 'الشيخ جعفر الإبراهيمي', ['الابراهيمي', 'الإبراهيمي']), ('tufaili', 'الشيخ صلاح الطفيلي', ['الطفيلي'])]
ALLOW_FMT = ('VBR MP3', '128Kbps MP3', '64Kbps MP3', '192Kbps MP3', '320Kbps MP3', 'MP3', 'Ogg Vorbis')
def files(ident):
    m = get(f'https://archive.org/metadata/{urllib.parse.quote(ident)}')
    out = []
    for f in m.get('files') or []:
        if f.get('format') not in ALLOW_FMT or not f['name'].lower().endswith(('.mp3', '.ogg')): continue
        try: d = float(f.get('length') or 0)
        except Exception:
            try: p = [float(x) for x in str(f.get('length')).split(':')]; d = sum(x * 60 ** i for i, x in enumerate(reversed(p)))
            except Exception: d = 0
        out.append((f['name'], f.get('title') or '', d))
    return m.get('metadata') or {}, out
old = {}
if os.path.exists('audio.json'):
    for v in json.load(open('audio.json', encoding='utf-8')).get('items', []): old[v['u']] = v
new = dict(old); now = int(time.time())
def add(cat, key, ident, md, name, title, d):
    u = f'https://archive.org/download/{ident}/' + urllib.parse.quote(name)
    if u in new or not (90 <= d <= 4 * 3600): return False
    t = re.sub(r'\.(mp3|ogg)$', '', title or name, flags=re.I).replace('_', ' ').strip()
    it = (md.get('title') or ident) if isinstance(md.get('title'), str) else ident
    who = md.get('creator') if isinstance(md.get('creator'), str) else ''
    new[u] = {'u': u, 't': t[:120], 'it': it[:120], 'w': who[:60], 'd': int(d), 'c': cat, 'k': key, 'id': ident, 'at': now}
    return True
def harvest(cat, key, q, words, limit, per_item=6, need=None):
    n = 0
    for doc in search(q):
        if n >= limit: break
        ttl = str(doc.get('title') or '').lower()
        md, fl = files(doc['identifier'])
        k = 0
        for name, ft, d in fl:
            text = (ft + ' ' + name + ' ' + ttl).lower()
            if words and not any(w.lower() in text for w in words): continue
            if need and not any(w.lower() in text for w in need): continue
            if add(cat, key, doc['identifier'], md, name, ft, d): n += 1; k += 1
            if k >= per_item or n >= limit: break
    print(cat, key, n, flush=True)
for key, name, words in DUA:
    harvest('dua', key, ' OR '.join(f'title:("{w}")' for w in words), words, 25, per_item=3)
for key, name, words in ZIY:
    harvest('ziy', key, ' OR '.join(f'title:("{w}")' for w in words), words, 25, per_item=3, need=['زيارة', 'زياره', 'ziyara', 'ziarat', 'ziyarat', 'zyarat', 'ashura', 'عاشوراء'] if key != 'ashura' else None)
for w in POEM:
    harvest('poem', 'poem', f'title:("{w}")', None, 40, per_item=8)
for key, name, words in LECT:
    harvest('lect', key, ' OR '.join(f'title:("{w}") OR creator:("{w}")' for w in words), words, 80, per_item=10)
items = sorted(new.values(), key=lambda v: (v['c'], v['k'], -v['at']))
NAMES = {**{k: n for k, n, _ in DUA}, **{k: n for k, n, _ in ZIY}, **{k: n for k, n, _ in LECT}, 'poem': 'قصائد ولطميات'}
json.dump({'v': 1, 'at': now, 'names': NAMES, 'items': items}, open('audio.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print('total', len(items), Counter(v['c'] for v in items))
