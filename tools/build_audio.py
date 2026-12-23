"""Builds audio.json: religious audio lectures and qasa'id from public podcast feeds (Apple Podcasts directory
search -> the publisher's own RSS feed). Only direct audio enclosures are kept; nothing is re-hosted."""
import json, re, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET, os, sys
UA = {'User-Agent': 'Mozilla/5.0 (KhadimAlitra audio index; +https://alariqyaljryh5-code.github.io/khadim-alitra-site/)'}
DI = re.compile('[\u064B-\u0652\u0670\u0640]')
def norm(t):
    t = DI.sub('', t or ''); t = re.sub('[أإآ]', 'ا', t); t = t.replace('ة', 'ه').replace('ى', 'ي'); return t.lower()
BLOCK = r'رسلان|الحوالي|بن حمود|ابن قدامه|بدايه المجتهد|ابن رجب|ابن رشد|فواز الكعبي|fawaz|اضواء البيان|سيف الكعبي|فتحي الصافي|حيدري|حيدرى|haidari|haydari|احمد الكاتب|alkatib|bukhari|بخاري|riyadul|kamani|deobandi|mufti|صرخي|صرخى|sarkhi|ما ?قبل المهد|اللهياري|allahyari|يهاجم|الخط المرجعي|اليماني|احمد الحسن|حسن فرحان|المالكي|السلفي|ابن تيميه|عثيمين|ابن باز|العريفي|الحويني|محمد حسان|موسيقى|music|remix|ريمكس'
# key, display name, kind (lect|qas), search terms, words that must appear in podcast/item title or artist (normalized, any)
P = [
 ('waili','الشيخ أحمد الوائلي','lect',['الشيخ احمد الوائلي','الوائلي محاضرات','Ahmad al-Waeli','احمد الوائلي'],['احمد الوائلي','al-waeli','waeli archive','للوائلي','al-waeli.com']),
 ('kaabi','الشيخ عبد الزهراء الكعبي','lect',['عبد الزهراء الكعبي','مقتل الكعبي','عبدالزهراء الكعبي'],['عبد الزهراء الكعبي','عبدالزهراء','مقتل الحسين','مقتل الامام الحسين','abdul zahra']),
 ('muhajir','الشيخ عبد الحميد المهاجر','lect',['عبد الحميد المهاجر','المهاجر محاضرات'],['المهاجر','muhajir']),
 ('ibrahimi','الشيخ جعفر الإبراهيمي','lect',['جعفر الابراهيمي','الابراهيمي محاضرات'],['الابراهيمي','ibrahimi']),
 ('khabbaz','السيد منير الخباز','lect',['منير الخباز','Munir al-Khabbaz','محاضرات العلامة المنير'],['الخباز','khabbaz','المنير']),
 ('kadhimi','الشيخ حبيب الكاظمي','lect',['حبيب الكاظمي'],['حبيب الكاظمي','habib al-kadhimi']),
 ('aish','الشيخ حسين العايش','lect',['حسين العايش'],['العايش']),
 ('kourani','الشيخ علي الكوراني','lect',['علي الكوراني','الكوراني العاملي'],['الكوراني','kourani','korani']),
 ('sanqour','الشيخ محمد صنقور','lect',['محمد صنقور'],['صنقور','sanqoor','sanqour']),
 ('hakim','السيد محمد باقر الحكيم','lect',['محمد باقر الحكيم'],['باقر الحكيم']),
 ('safi','خطب الجمعة من كربلاء','lect',['خطبة الجمعة كربلاء','خطب الجمعة العتبة الحسينية','احمد الصافي','عبد المهدي الكربلائي'],['خطبه الجمعه','خطب الجمعه','احمد الصافي','عبد المهدي الكربلائي','alkafeel','imamhussain']),
 ('english','محاضرات بالإنجليزية','lect',['Usama Al-Atar','Shia lectures','Ammar Nakshawani','Sayed Mahdi Modarresi'],['al-atar','nakshawani','modarresi']),
 ('lectgen','محاضرات ومجالس حسينية','lect',['محاضرات حسينية','مجالس حسينية','محاضرات اسلامية شيعية','مجلس حسيني','محاضرات عاشوراء'],['حسيني','حسينيه','شيعه','اهل البيت','ahlulbayt','عاشوراء','محاضرات العلامه','عليه السلام']),
 ('basim','باسم الكربلائي','qas',['باسم الكربلائي','Basim Karbalaei','Bassem Karbalaei'],['باسم','basim','bassem']),
 ('jalil','جليل الكربلائي','qas',['جليل الكربلائي'],['جليل']),
 ('akraf','حسين الأكرف','qas',['حسين الاكرف','Hussain Akraf'],['الاكرف','akraf']),
 ('jamri','الملا عطية الجمري','qas',['عطية الجمري','الملا عطية'],['الجمري','عطيه']),
 ('wataniya','رواديد الزمن الجميل','qas',['ياسين الرميثي','وطن النجفي','عبد الرضا النجفي','حمزة الزغير','رواديد التسعينات','رواديد قدامى'],['الرميثي','وطن','النجفي','الزغير','رواديد التسعينات','قديم']),
 ('bahrain','العزاء البحراني','qas',['عزاء بحراني','صالح الدرازي','مهدي سهوان'],['بحراني','الدرازي','سهوان','ba7rani']),
 ('latmiya','لطميات وقصائد حسينية','qas',['لطميات حسينية','قصائد حسينية','نعي حسيني','لطميات','صوتيات الشيعة','latmiyat','حسينيات','رادود حسيني'],['لطميات','لطميه','قصائد حسينيه','نعي','نوحه','رواديد','رادود','عزاء','صوتيات الشيعه','ya hussain','يا حسين','latmiya','latmiyat','حسينيات']),
]
GEN = {'lect': ['حسيني','حسينيه','شيعه','اهل البيت','عاشوراء','عليه السلام','ahlulbayt','majlis'], 'qas': ['لطمي','نعي','نوحه','رواديد','رادود','عزاء','ya hussain','يا حسين','latmi','حسينيات']}
MOJI = re.compile('[ÃÇÈÉÊÌÍÎÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþ]{3,}')
def fix(t, pt='', i=0):
    t = (t or '').strip()
    if MOJI.search(t):
        try: t = t.encode('latin-1').decode('cp1256')
        except Exception: t = re.sub(r'\S*' + MOJI.pattern + r'\S*', '', t).strip()
    t = re.sub(r'(www\.)?[\w.-]+\.(com|net|org)\S*', '', t).replace('()', '').strip(' -|_(')
    bad = len(t) < 5 or re.fullmatch(r'(track)?[\s\d_.-]*(track\s*\d+)?', t, re.I) or (re.search('[\u0600-\u06FF]', pt) and not re.search('[\u0600-\u06FF]', t) and not re.search(r'[a-z]{3,}\s+[a-z]{3,}', t, re.I))
    return (f'{pt} — {i + 1}' if bad and pt else t)[:160]
def get(url, t=25):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=t) as r: return r.read()
def dur(s):
    if not s: return 0
    s = s.strip()
    if s.isdigit(): return int(s)
    p = [int(x) for x in s.split(':') if x.isdigit()]
    return sum(v * 60 ** i for i, v in enumerate(reversed(p))) if p else 0
NS = {'itunes': 'http://www.itunes.com/dtds/podcast-1.0.dtd'}
out = {'v': 1, 'at': int(time.time()), 'lect': [], 'qas': []}
seen_feed = set(); seen_ep = set(); log = []; spill = {'lect': [], 'qas': []}; seen_item = set()
def itunes(term, c):
    for attempt in range(4):
        try:
            return json.loads(get('https://itunes.apple.com/search?' + urllib.parse.urlencode({'media': 'podcast', 'term': term, 'limit': 50, 'country': c})))
        except Exception as e:
            if '429' in str(e) or '403' in str(e): time.sleep(25 * (attempt + 1)); continue
            log.append(f'search fail {term} {c} {e}'); return None
    log.append(f'search gave up {term} {c}'); return None
def read_feed(key, f, cn, an, art):
    try: x = ET.fromstring(get(f, 30))
    except Exception as e: log.append(f'feed fail {cn} {e}'); return None
    eps = []
    for it in x.iter('item'):
        enc = it.find('enclosure')
        if enc is None: continue
        u = (enc.get('url') or '').strip(); ty = enc.get('type') or ''
        if u.startswith('http://'): u = 'https://' + u[7:]
        if not u.startswith('https://') or not (ty.startswith('audio') or re.search(r'\.(mp3|m4a|aac)(\?|$)', u, re.I)): continue
        t = fix(it.findtext('title'), cn, len(eps))
        if not t or re.search(BLOCK, norm(t)) or u in seen_ep: continue
        seen_ep.add(u)
        eps.append([t[:160], u, dur(it.findtext('itunes:duration', default='', namespaces=NS)), (it.findtext('pubDate') or '')[:16]])
        if len(eps) >= 150: break
    if eps:
        log.append(f'ok {key} | {cn} | {an} | {len(eps)}')
        return {'t': cn[:120], 'a': an[:80], 'img': art, 'feed': f, 'eps': eps}
    log.append(f'empty {key} | {cn}'); return None
def archive(key, terms, must, limit=12):
    """Internet Archive audio items whose title or creator names the speaker/reciter; files are linked, not copied."""
    pods = []
    for term in terms:
        q = f'(title:("{term}") OR creator:("{term}")) AND mediatype:(audio)'
        try:
            j = json.loads(get('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode([('q', q), ('fl[]', 'identifier'), ('fl[]', 'title'), ('fl[]', 'creator'), ('fl[]', 'downloads'), ('sort[]', 'downloads desc'), ('rows', 60), ('output', 'json')]), 40))
        except Exception as e: log.append(f'archive search fail {term} {e}'); continue
        docs = j.get('response', {}).get('docs', [])
        log.append(f'archive {term}: {len(docs)}')
        for d in docs:
            if len(pods) >= limit: break
            iid = d.get('identifier'); tt = d.get('title') or ''; cr = d.get('creator') or ''
            if isinstance(tt, list): tt = ' '.join(tt)
            if isinstance(cr, list): cr = ' '.join(cr)
            if not iid or iid in seen_item: continue
            n = norm(tt + ' ' + cr)
            if re.search(BLOCK, n) or not any(norm(m) in n for m in must): continue
            seen_item.add(iid)
            try: m = json.loads(get(f'https://archive.org/metadata/{iid}', 40))
            except Exception as e: log.append(f'archive meta fail {iid} {e}'); continue
            files = m.get('files', []); stems = {}
            for fl in files:
                nm = fl.get('name') or ''
                if not re.search(r'\.mp3$', nm, re.I): continue
                st_ = re.sub(r'(_64kb|_vbr)?\.mp3$', '', nm, flags=re.I)
                if st_ in stems and fl.get('source') != 'original': continue
                stems[st_] = fl
            eps = []
            for st_, fl in sorted(stems.items(), key=lambda kv: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', kv[0])]):
                t = fix((fl.get('title') or os.path.basename(st_)).replace('_', ' '), fix(tt), len(eps))
                if re.search(BLOCK, norm(t)): continue
                u = f'https://archive.org/download/{iid}/' + urllib.parse.quote(fl['name'])
                if u in seen_ep: continue
                seen_ep.add(u)
                try: ln = int(float(fl.get('length') or 0)) if ':' not in str(fl.get('length', '')) else dur(fl['length'])
                except Exception: ln = 0
                eps.append([t[:160], u, ln, ''])
                if len(eps) >= 150: break
            if eps:
                pods.append({'t': fix(tt)[:120], 'a': cr[:80] or 'أرشيف الإنترنت', 'img': f'https://archive.org/services/img/{iid}', 'feed': f'https://archive.org/details/{iid}', 'eps': eps})
                log.append(f'ok-archive {key} | {tt[:60]} | {len(eps)}')
            time.sleep(0.6)
    return pods
groups = {}
for key, name, kind, terms, must in P:
    feeds = []
    for term in terms:
        for c in ('iq', 'us', 'sa', 'kw', 'bh', 'lb'):
            j = itunes(term, c)
            if j is None: continue
            log.append(f'search {term} {c}: {j.get("resultCount", 0)}, ' + ' ; '.join(((r.get('collectionName') or '')[:40]) for r in j.get('results', [])[:6]))
            for r in j.get('results', []):
                f = r.get('feedUrl'); nm = (r.get('collectionName') or '') + ' ' + (r.get('artistName') or '')
                if not f or f in seen_feed: continue
                n = norm(nm)
                if re.search(BLOCK, n): log.append('blocked ' + nm); continue
                info = (f, r.get('collectionName') or '', r.get('artistName') or '', r.get('artworkUrl600') or r.get('artworkUrl100') or '')
                if any(norm(m) in n for m in must): seen_feed.add(f); feeds.append(info)
                elif any(g in n for g in GEN[kind]): seen_feed.add(f); spill[kind].append(info); log.append('spill ' + nm)
            time.sleep(3.5)
    pods = [p for p in (read_feed(key, *fd) for fd in feeds[:10]) if p]
    pods += archive(key, terms, must)
    groups[key] = {'k': key, 'n': name, 'kind': kind, 'pods': pods}
for kind, gk in (('lect', 'lectgen'), ('qas', 'latmiya')):
    for fd in spill[kind][:12]:
        p = read_feed(gk, *fd)
        if p: groups[gk]['pods'].append(p)
for key, name, kind, terms, must in P:
    g = groups[key]
    if g['pods']: out[kind].append({'k': g['k'], 'n': g['n'], 'pods': g['pods']})
json.dump(out, open('audio.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
open('audio_log.txt', 'w', encoding='utf-8').write('\n'.join(log))
print('\n'.join(l for l in log if l.startswith(('ok', 'empty', 'feed fail', 'archive'))))
print({k: sum(len(p['eps']) for g in out[k] for p in g['pods']) for k in ('lect', 'qas')}, 'episodes', len(seen_ep))
