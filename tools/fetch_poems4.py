"""Research fetch 4: Arabic Wikisource poems by classical poets of Ahl al-Bayt (all public domain). Keeps poems that mention Ahl al-Bayt, for hand review."""
import json, os, time, urllib.parse, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
API = 'https://ar.wikisource.org/w/api.php?format=json&'
def get(q):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(API + q, headers=UA), timeout=60).read())
        except Exception as e: time.sleep(3)
    return {}
POETS = ['حيدر بن سليمان الحلي', 'حيدر الحلي', 'السيد الحميري', 'الشريف الرضي', 'الشريف المرتضى', 'ابن الرومي', 'دعبل الخزاعي', 'الكميت بن زيد', 'الكميت',
 'أبو فراس الحمداني', 'مهيار الديلمي', 'الصاحب بن عباد', 'صفي الدين الحلي', 'ابن معصوم المدني', 'جعفر الحلي', 'صالح الكواز', 'عبد الباقي العمري', 'ابن أبي الحديد',
 'كشاجم', 'ديك الجن', 'أبو الأسود الدؤلي', 'الفرزدق', 'الإمام الشافعي', 'الشافعي', 'ابن حماد', 'ابن العرندس', 'رضا الهندي', 'حسان بن ثابت', 'أبو طالب', 'كاظم الأزري',
 'الأزري', 'محسن أبو الحب', 'هاشم الكعبي', 'ابن الحجاج', 'منصور النمري', 'العوني', 'الناشئ', 'ابن هانئ الأندلسي', 'البحتري', 'أبو تمام', 'المتنبي', 'ابن نباتة', 'عبد المحسن الكاظمي', 'محمد سعيد الحبوبي', 'السيد مهدي بحر العلوم', 'الشيخ كاظم الأزري', 'ابن مكي', 'البرعي', 'البوصيري', 'ابن الفارض']
KW = ['الحسين', 'حسين', 'كربلا', 'الطف', 'عاشوراء', 'الزهراء', 'فاطم', 'البتول', 'الوصي', 'الغدير', 'آل محمد', 'آل أحمد', 'آل النبي', 'آل الرسول', 'آل بيت', 'أهل البيت', 'آل طه', 'آل ياسين', 'حيدر', 'أبي تراب', 'أبا تراب', 'المرتضى', 'علي', 'السبط', 'المصطفى', 'الرضا', 'الكاظم', 'المهدي', 'القائم', 'العباس', 'زينب', 'خيبر', 'ذو الفقار', 'ذي الفقار', 'هاشم', 'الحسن']
cats = {}
for p in POETS:
    r = get('action=query&list=search&srnamespace=14&srlimit=5&srsearch=' + urllib.parse.quote(p))
    for x in r.get('query', {}).get('search', []):
        t = x['title']
        if any(w in t for w in p.replace('ال', '').split()[:1]) or p in t: cats.setdefault(t, p)
    time.sleep(0.3)
print('cats', cats, flush=True)
pages = {}
for c, p in cats.items():
    cont = ''
    while True:
        r = get('action=query&list=categorymembers&cmlimit=500&cmnamespace=0&cmtitle=' + urllib.parse.quote(c) + cont)
        for m in r.get('query', {}).get('categorymembers', []): pages.setdefault(m['title'], c)
        if 'continue' in r: cont = '&cmcontinue=' + urllib.parse.quote(r['continue']['cmcontinue'])
        else: break
    print(c, len(pages), flush=True)
out = {}
T = [t for t in pages if '/' not in t or 'ديوان' in t]
for i in range(0, len(T), 40):
    b = T[i:i + 40]
    r = get('action=query&prop=revisions&rvprop=content&rvslots=main&titles=' + urllib.parse.quote('|'.join(b)))
    for pg in r.get('query', {}).get('pages', {}).values():
        try: txt = pg['revisions'][0]['slots']['main']['*']
        except Exception: continue
        if any(k in txt for k in KW): out[pg['title']] = {'cat': pages.get(pg['title'], ''), 'txt': txt}
    time.sleep(0.4)
os.makedirs('sira', exist_ok=True)
json.dump({'cats': cats, 'n': len(T), 'pages': out}, open('sira/poems_ws4.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('total', len(T), 'kept', len(out))
