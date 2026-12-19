"""Discovery only: lists Internet Archive candidates for review and checks the current audio.json links.
Nothing is published from here; chosen items are added by hand to the whitelist in build_audio.py."""
import json, re, time, urllib.parse, urllib.request, concurrent.futures as cf
UA = {'User-Agent': 'khadim-alitra-audio/2.1'}
def get(url, t=40):
    for i in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read().decode('utf-8'))
        except Exception as e: err = e; time.sleep(1.5)
    return {}
def head(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=dict(UA, Range='bytes=0-1')), timeout=40); return r.status
    except urllib.error.HTTPError as e: return e.code
    except Exception as e: return str(e)[:40]
cur = json.load(open('audio.json', encoding='utf-8'))
have = {v['id'] for v in cur['items']}
print('== link check ==')
with cf.ThreadPoolExecutor(12) as ex:
    for v, s in zip(cur['items'], ex.map(lambda v: head(v['u']), cur['items'])):
        if s not in (200, 206): print('DEAD', s, v['id'], v['k'], v['t'][:50])
print('== candidates ==')
Q = {
 'dua': ['دعاء كميل', 'دعاء التوسل', 'دعاء الصباح', 'دعاء العهد', 'دعاء الندبة', 'دعاء الافتتاح', 'دعاء ابي حمزة الثمالي', 'دعاء عرفة الحسين', 'دعاء الجوشن الكبير', 'دعاء المجير', 'دعاء السمات', 'دعاء الفرج', 'دعاء يستشير', 'دعاء مكارم الاخلاق', 'دعاء الجوشن الصغير', 'دعاء ابي حمزة', 'Dua Abu Hamza', 'Dua Simat', 'Dua Jawshan', 'دعاء الصحيفة السجادية', 'دعاء الامام زين العابدين', 'مناجاة', 'دعاء علقمة', 'دعاء الحزين', 'تعقيبات الصلاة'],
 'ziy': ['زيارة عاشوراء', 'الزيارة الجامعة الكبيرة', 'زيارة امين الله', 'زيارة وارث', 'زيارة الناحية المقدسة', 'زيارة الاربعين', 'زيارة ال ياسين', 'زيارة الامام علي', 'زيارة الامام الرضا', 'زيارة الامام الكاظم', 'زيارة العسكريين', 'زيارة السيدة المعصومة', 'Ziyarat Jamia', 'Ziyarat Ameenallah', 'زيارة عاشوراء غير المعروفة', 'زيارة الحسين يوم عرفة'],
 'lect': ['الشيخ احمد الوائلي', 'الوائلي محاضرة', 'محاضرات الوائلي', 'عبد الحميد المهاجر', 'الشيخ عبد الحميد المهاجر', 'السيد محمد باقر الفالي', 'الشيخ حبيب الكاظمي', 'الشيخ علي الكوراني', 'محاضرة حسينية', 'مجلس حسيني', 'السيد منير الخباز', 'الشيخ جعفر الابراهيمي', 'السيد حسن نصر الله محاضرة', 'Waeli', 'Al-Waeli lecture'],
 'poem': ['باسم الكربلائي', 'لطميات', 'لطمية', 'قصائد حسينية', 'محمد الحلفي', 'نزار القطري', 'جليل الكربلائي', 'ملا باسم', 'عزاء', 'مواليد اهل البيت', 'مولد', 'قصيدة الامام الحسين', 'نعي', 'حيدر البياتي', 'Latmiya', 'Basim Karbalai', 'Nohay Arabic'],
 'book': ['كتاب مسموع شيعي', 'نهج البلاغة صوتي', 'الصحيفة السجادية صوتي', 'مفاتيح الجنان صوتي', 'رسالة الحقوق', 'خطب نهج البلاغة', 'Nahjul Balagha audio'],
}
def search(q):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'({q}) AND mediatype:audio', 'fl[]': ['identifier', 'title', 'creator', 'downloads'], 'rows': 14, 'sort[]': 'downloads desc', 'output': 'json'}, doseq=True)
    return (get(u).get('response') or {}).get('docs') or []
def meta(ident):
    m = get('https://archive.org/metadata/' + urllib.parse.quote(ident))
    fl = [f for f in m.get('files') or [] if f['name'].lower().endswith('.mp3') and f.get('source') == 'original']
    def d(x):
        try: return float(x or 0)
        except Exception:
            try: p = [float(v) for v in str(x).split(':')]; return sum(v * 60 ** i for i, v in enumerate(reversed(p)))
            except Exception: return 0
    tot = sum(d(f.get('length')) for f in fl)
    md = m.get('metadata') or {}
    lic = md.get('licenseurl') or ''
    return len(fl), int(tot), [(f.get('title') or f['name'].rsplit('/', 1)[-1])[:40] for f in sorted(fl, key=lambda f: f['name'])[:4]], str(md.get('language') or '')[:12], lic[-20:]
seen = set(have)
for cat, qs in Q.items():
    print(f'\n##### {cat}')
    for q in qs:
        docs = [d for d in search(q) if d['identifier'] not in seen]
        for d in docs: seen.add(d['identifier'])
        with cf.ThreadPoolExecutor(8) as ex: ms = list(ex.map(lambda d: meta(d['identifier']), docs))
        print(f'--- {q}')
        for d, (n, tot, names, lang, lic) in zip(docs, ms):
            if not n or tot < 60: continue
            t = d.get('title'); t = t if isinstance(t, str) else str(t)
            c = d.get('creator'); c = c if isinstance(c, str) else (c[0] if isinstance(c, list) and c else '')
            print(f"{d['identifier']} | {t[:60]} | {c[:30]} | dl={d.get('downloads')} | n={n} | {tot//60}m | {lang} | {names}")
