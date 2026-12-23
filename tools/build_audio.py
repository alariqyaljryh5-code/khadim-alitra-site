"""Builds audio.json: religious audio lectures and qasa'id from public podcast feeds (Apple Podcasts directory
search -> the publisher's own RSS feed). Only direct audio enclosures are kept; nothing is re-hosted."""
import json, re, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET, os, sys
UA = {'User-Agent': 'Mozilla/5.0 (KhadimAlitra audio index; +https://alariqyaljryh5-code.github.io/khadim-alitra-site/)'}
DI = re.compile('[\u064B-\u0652\u0670\u0640]')
def norm(t):
    t = DI.sub('', t or ''); t = re.sub('[أإآ]', 'ا', t); t = t.replace('ة', 'ه').replace('ى', 'ي'); return t.lower()
BLOCK = r'fawaidalqasim|عبد المحسن القاسم|العدني|مسجد الرشاد|العفاسي|afasy|alafasy|onlymp|السديس|الشريم|المعيقلي|ماهر المعيقلي|عزام|الدوله الاسلاميه|دوله الاسلام|المجاهد|الجهاد|جهادي|فك الله اسره|مجموعه الانصار|ابو قدامه|ابي محمد الانصاري|اهل السنه والجماعه|القاعده|داعش|\bisis\b|خلافه|الحرم المكي|الحرم المدني|المسجد الحرام|ربيع الفردوس|مقاتلي|ابو بكر البغدادي|العدناني|الزرقاوي|بن لادن|الظواهري|منتديات الفلوجه|السلفيه|سلفي|رضي الله عنه|رضي الله عنها|رضي الله عنهم|الالباني|ابن عثيمين|الفوزان|الطريفي|المنجد|الشنقيطي|ابن القيم|صحيح البخاري|صحيح مسلم|khwab|madina|rauza|nabwi|tamilbayans|haram forum|taha momin|habeebiya|rasool|مهرجان|مزيكا|اغنيه|اغاني|mazika|mhrgn|دي جي|\bdj\b|شعبي|sha3by|متصوفه|القران الكريم كامل|القران كامل|القران الكريم كاملا|mp3 quran|الدوسري|العجمي|فارس عباد|الشاطري|ياسر الحبيب|yasser al-habib|فدك تي في|fadak tv|رسلان|الحوالي|بن حمود|ابن قدامه|بدايه المجتهد|ابن رجب|ابن رشد|فواز الكعبي|fawaz|اضواء البيان|سيف الكعبي|فتحي الصافي|حيدري|حيدرى|haidari|haydari|احمد الكاتب|alkatib|bukhari|بخاري|riyadul|kamani|deobandi|mufti|صرخي|صرخى|sarkhi|ما ?قبل المهد|اللهياري|allahyari|يهاجم|الخط المرجعي|اليماني|احمد الحسن|حسن فرحان|المالكي|السلفي|ابن تيميه|عثيمين|ابن باز|العريفي|الحويني|محمد حسان|موسيقى|music|remix|ريمكس'
# key, display name, kind (lect|qas), search terms, words that must appear in podcast/item title or artist (normalized, any)
def R(key, name, kind, terms, must=None): return (key, name, kind, terms, must or terms)
P = [
 R('waili','الشيخ أحمد الوائلي','lect',['الشيخ احمد الوائلي','الوائلي محاضرات','Ahmad al-Waeli','احمد الوائلي','محاضرات الوائلي'],['احمد الوائلي','al-waeli','waeli archive','للوائلي','al-waeli.com','الوائلي رحمه','محاضرات الوائلي']),
 R('kaabi','الشيخ عبد الزهراء الكعبي','lect',['عبد الزهراء الكعبي','مقتل الكعبي','عبدالزهراء الكعبي','مقتل الحسين الكعبي'],['عبد الزهراء الكعبي','عبدالزهراء','مقتل الكعبي','abdul zahra']),
 R('muhajir','الشيخ عبد الحميد المهاجر','lect',['عبد الحميد المهاجر','عبدالحميد المهاجر'],['عبد الحميد المهاجر','عبدالحميد المهاجر']),
 R('ibrahimi','الشيخ جعفر الإبراهيمي','lect',['جعفر الابراهيمي'],['جعفر الابراهيمي']),
 R('khabbaz','السيد منير الخباز','lect',['منير الخباز','Munir al-Khabbaz','محاضرات العلامة المنير'],['منير الخباز','khabbaz','المنير']),
 R('dhiya','السيد ضياء الخباز','lect',['ضياء الخباز','محاضرات الضياء'],['ضياء الخباز','محاضرات الضياء']),
 R('kadhimi','الشيخ حبيب الكاظمي','lect',['حبيب الكاظمي','m-mahdi'],['حبيب الكاظمي','m-mahdi','الدراسات التخصصيه في الامام المهدي']),
 R('hasnawi','الشيخ زمان الحسناوي','lect',['زمان الحسناوي']),
 R('maqdisi','الشيخ باقر المقدسي','lect',['باقر المقدسي']),
 R('aish','الشيخ حسين العايش','lect',['حسين العايش']),
 R('dashti','الشيخ عبد الله دشتي','lect',['عبدالله دشتي','عبد الله دشتي']),
 R('ghuraifi','السيد عبد الله الغريفي','lect',['عبدالله الغريفي','عبد الله الغريفي']),
 R('asifi','الشيخ محمد مهدي الآصفي','lect',['محمد مهدي الاصفي'],['مهدي الاصفي']),
 R('salman','الشيخ أحمد سلمان','lect',['الشيخ احمد سلمان']),
 R('kourani','الشيخ علي الكوراني','lect',['علي الكوراني','الكوراني العاملي'],['الكوراني','kourani','korani']),
 R('sanqour','الشيخ محمد صنقور','lect',['محمد صنقور'],['صنقور','sanqoor','sanqour']),
 R('hakim','السيد محمد باقر الحكيم','lect',['محمد باقر الحكيم','شهيد المحراب'],['باقر الحكيم','شهيد المحراب']),
 R('safi','خطب الجمعة من كربلاء','lect',['خطبة الجمعة كربلاء','خطب الجمعة العتبة الحسينية','احمد الصافي','عبد المهدي الكربلائي','خطبة الجمعة الصحن الحسيني'],['احمد الصافي','احمد الصاقي','عبد المهدي الكربلائي','كربلاء','العتبه الحسينيه','العتبه العباسيه','alkafeel','imamhussain']),
 R('english','محاضرات بالإنجليزية','lect',['Usama Al-Atar','Ammar Nakshawani','Sayed Mahdi Modarresi','Shia lectures','Shia Islam lectures','majlis lecture','Muharram majlis'],['al-atar','nakshawani','modarresi','shia','majlis','muharram','ahlulbayt','imam hussain','karbala','husayn','hussain']),
 R('lectgen','محاضرات ومجالس حسينية','lect',['محاضرات حسينية','مجالس حسينية','محاضرات اسلامية شيعية','مجلس حسيني','محاضرات عاشوراء','محاضرات محرم','حسينية','مجالس عزاء'],['حسيني','حسينيه','شيعه','اهل البيت','ahlulbayt','عاشوراء','محاضرات العلامه','عليهم السلام','الامام الحسين','الزهراء','مقتل الحسين']),
 R('basim','باسم الكربلائي','qas',['باسم الكربلائي','Basim Karbalaei','Bassem Karbalaei','Basem al-Karbalayi'],['باسم الكربلائي','basim','bassem','basem','bassim']),
 R('jalil','جليل الكربلائي','qas',['جليل الكربلائي']),
 R('akraf','حسين الأكرف','qas',['حسين الاكرف','Hussain Akraf'],['حسين الاكرف','akraf']),
 R('jamri','الملا عطية الجمري','qas',['عطية الجمري'],['عطيه الجمري']),
 R('wataniya','رواديد الزمن الجميل','qas',['ياسين الرميثي','وطن النجفي','عبد الرضا النجفي','حمزة الزغير','حمزة الصغير','رواديد التسعينات','رواديد قدامى','كاظم المنظور'],['الرميثي','وطن النجفي','عبد الرضا النجفي','الزغير','الصغير','رواديد التسعينات','المنظور']),
 R('salam','سيد سلام الحسيني','qas',['سلام الحسيني','سيد سلام']),
 R('mahdi','مهدي العذاري','qas',['مهدي العذاري']),
 R('dulfi','علي الدلفي','qas',['علي الدلفي']),
 R('faisal','حسين فيصل','qas',['حسين فيصل']),
 R('janami','محمد الجنامي','qas',['محمد الجنامي']),
 R('halfi','محمد الحلفي','qas',['محمد الحلفي']),
 R('bayati','حيدر البياتي','qas',['حيدر البياتي']),
 R('kinani','عمار الكناني','qas',['عمار الكناني']),
 R('muslimw','مسلم الوائلي','qas',['مسلم الوائلي']),
 R('khaqani','محمد باقر الخاقاني','qas',['باقر الخاقاني'],['الخاقاني']),
 R('halwaji','أباذر الحلواجي','qas',['اباذر الحلواجي','ابا ذر الحلواجي'],['اباذر الحلواجي','ابا ذر الحلواجي','اباذر حلواجي']),
 R('buhamad','علي بوحمد','qas',['علي بوحمد']),
 R('qatari','نزار القطري','qas',['نزار القطري']),
 R('qambar','عبد الحي آل قمبر','qas',['عبدالحي ال قمبر','عبد الحي قمبر'],['عبد الحي','عبدالحي','abdulhai']),
 R('bahrain','العزاء البحراني','qas',['عزاء بحراني','صالح الدرازي','مهدي سهوان','فاضل البلادي','فوزي الدرازي'],['بحراني','الدرازي','سهوان','البلادي','ba7rani']),
 R('sindi','السيد مرتضى السندي','qas',['مرتضى السندي']),
 R('latmiya','لطميات وقصائد حسينية','qas',['لطميات حسينية','قصائد حسينية','نعي حسيني','لطميات','صوتيات الشيعة','latmiyat','حسينيات','رادود حسيني','قصائد اهل البيت','موكب عزاء','قصائد فاطمية','مواليد اهل البيت'],['لطميات','لطميه','قصائد حسينيه','نعي','نوحه','رواديد','رادود','عزاء','صوتيات الشيعه','ya hussain','يا حسين','latmiya','latmiyat','حسينيات','فاطميه','قصائد اهل البيت','مواليد اهل البيت']),
 R('kumayl','دعاء كميل','dua',['دعاء كميل','Dua Kumayl','Dua Kumail'],['كميل','kumayl','kumail']),
 R('ashura_z','زيارة عاشوراء','dua',['زيارة عاشوراء','Ziyarat Ashura'],['زياره عاشوراء','ziyarat ashura','ziarat ashura']),
 R('ziyarat','الزيارات','dua',['زيارة الجامعة الكبيرة','زيارة وارث','زيارة امين الله','زيارة الامام الحسين','زيارات المعصومين','Ziyarat'],['زياره','زيارات','ziyarat','ziarat']),
 R('nudba','دعاء الندبة والعهد','dua',['دعاء الندبة','دعاء العهد','Dua Nudba'],['الندبه','العهد','nudba']),
 R('duas','أدعية متنوعة','dua',['دعاء الصباح','دعاء ابي حمزة الثمالي','دعاء الافتتاح','دعاء عرفة','دعاء التوسل','دعاء الجوشن الكبير','دعاء السمات','مناجاة امير المؤمنين','المناجاة الخمس عشرة','ادعية شيعية'],['دعاء الصباح','ابي حمزه','ابو حمزه','الافتتاح','عرفه','التوسل','الجوشن','السمات','مناجاه','المناجاه','ادعيه شيعيه','munajat','ادعيه اهل البيت']),
 R('sahifa','الصحيفة السجادية','dua',['الصحيفة السجادية','Sahifa Sajjadiya'],['الصحيفه السجاديه','sahifa','sajjad']),
]
GEN = {'dua': ['زياره','زيارات','كميل','الندبه','ziyarat','ادعيه شيعيه','اهل البيت'], 'lect': ['حسيني','حسينيه','شيعه','اهل البيت','عاشوراء','عليهم السلام','ahlulbayt'], 'qas': ['لطمي','نعي','نوحه','رواديد','رادود','عزاء','ya hussain','يا حسين','latmi','حسينيات']}
MOJI = re.compile('[ÃÇÈÉÊÌÍÎÑÒÓÔÕÖØÙÚÛÜÝÞßàáâãäåæçèéêëìíîïðñòóôõöøùúûüýþ]{3,}')
def fix(t, pt='', i=0):
    t = (t or '').strip()
    if MOJI.search(t):
        try: t = t.encode('latin-1').decode('cp1256')
        except Exception: t = re.sub(r'\S*' + MOJI.pattern + r'\S*', '', t).strip()
    t = re.sub(r'(www\.)?[\w.-]+\.(com|net|org)\S*', '', t).replace('()', '').strip(' -|_(')
    bad = len(t) < 5 or re.fullmatch(r'(track)?[\s\d_.-]*(track\s*\d+)?', t, re.I) or (re.search('[\u0600-\u06FF]', pt) and not re.search('[\u0600-\u06FF]', t) and not re.search(r'[a-z]{3,}\s+[a-z]{3,}', t, re.I))
    return (f'{pt} — {i + 1}' if bad and pt else t)[:160]

GENERIC = {'lectgen', 'latmiya', 'english', 'duas', 'ziyarat', 'kumayl', 'ashura_z', 'nudba', 'sahifa'}
SHIA_AR = r'لطمي|زيارات|ادعيه وزيارات|دعاء الصباح كامل|علي الكعبي|ميثم التمار|الحلواجي|اباذر|حسين|الزهراء|فاطمه|زينب|العباس|كربلاء|عاشوراء|اهل البيت|موكب|رادود|الرادود|ماتم|ماتم|حسيني|حسينيه|عليهم السلام|عليها السلام|ام البنين|المعصوم|الائمه|امير المؤمنين|علي بن ابي طالب|ال محمد|الحجه|المهدي عج|عجل الله|الكاظم|الرضا|الجواد|الهادي|العسكري|السجاد|الصادق|الباقر|كميل|الندبه|العهد|السمات|الجوشن|ابي حمزه|الافتتاح|الصحيفه|زياره عاشوراء|زياره الاربعين|زياره وارث|الجامعه الكبيره|ملا |الملا|الشيخ احمد الساعي|الدمستاني|ahlulbayt|ahl al-bayt|hussain|husayn|husain|karbala|shia|nakshawani|modarresi|qazwini|al-atar|zainab|zahra|abbas|sakina|thaqlain|hujjah|kumayl|kumail|nudba|ziyarat|ziarat|latmiy|ya ali|imam ali|imam reza|imam jawad|imam mahdi|baqi|masumah|ummul|bint asad|hakima'
SUNNI = r'رضي|صلى الله عليه وسلم|ﷺ|\bra\b|r\.a|sayyiduna|sayyidina|tariq jameel|abdal hakim|limbada|kekir|bayan|المدخلي|ابي شجاع|المشايخ|يصام|مجلس ذكر وعلم|الشعال|عبد الرزاق البدر|الحبيشي|البوري|korea|كوريا|متحف|differential|geometry|tensor|rfe/rl|markets|morning majlis|نعيمه|بلكبير|علينا ان نعي|الجنازه|بماذا ندعو|الجواب|مجلس سماع|عقد اللول|الموقع الرسمي للشيخ عب|محمد كمال|اهل الحديث|المنذري'
def gen_ok(key, txt):
    if key not in GENERIC: return True
    return bool(re.search(SHIA_AR, txt)) and not re.search(SUNNI, txt)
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
out = {'v': 2, 'at': int(time.time()), 'lect': [], 'qas': [], 'dua': []}
seen_feed = set(); seen_ep = set(); log = []; spill = {'lect': [], 'qas': [], 'dua': []}; seen_t = {}; seen_item = set()
def itunes(term, c):
    for attempt in range(4):
        try:
            return json.loads(get('https://itunes.apple.com/search?' + urllib.parse.urlencode({'media': 'podcast', 'term': term, 'limit': 200, 'country': c})))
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
        if len(eps) >= 1000: break
    if eps:
        log.append(f'ok {key} | {cn} | {an} | {len(eps)}')
        return {'t': cn[:120], 'a': an[:80], 'img': art, 'feed': f, 'eps': eps}
    log.append(f'empty {key} | {cn}'); return None
from concurrent.futures import ThreadPoolExecutor
ARCH_LIMIT = int(os.environ.get('ARCH_LIMIT', '160'))
def _meta(iid):
    for attempt in range(3):
        try: return json.loads(get(f'https://archive.org/metadata/{iid}', 40))
        except Exception: time.sleep(3 * (attempt + 1))
    return None
def _vars(w):
    v = {w}
    for x in list(v):
        if x[:1] in 'اأإآ': v |= {c + x[1:] for c in 'اأإ'}
        if x.startswith('ال') and len(x) > 3 and x[2:3] in 'اأإ': v |= {'ال' + c + x[3:] for c in 'اأإ'}
    for x in list(v):
        if x[-1:] in 'هة': v |= {x[:-1] + 'ه', x[:-1] + 'ة'}
        if x[-1:] in 'يى': v |= {x[:-1] + 'ي', x[:-1] + 'ى'}
    return '(' + ' OR '.join(sorted(v)) + ')'
def _aq(t):
    if re.search('[a-zA-Z]', t): body = '"' + t + '"'
    else: body = ' AND '.join(_vars(w) for w in t.split() if len(w) > 1 and w not in ('الشيخ', 'السيد', 'الملا'))
    body = body or '"' + t + '"'
    return f'(title:({body}) OR creator:({body}) OR subject:({body})) AND mediatype:(audio)'
def archive(key, terms, must, limit=ARCH_LIMIT, extra=()):
    """Internet Archive audio items whose title, creator or subject names the speaker/reciter; files are linked, not copied."""
    cands = []
    qs = [_aq(t) for t in terms] + list(extra)
    for q in qs:
        page = 1
        while len(cands) < limit * 2 and page <= 4:
            try:
                j = json.loads(get('https://archive.org/advancedsearch.php?' + urllib.parse.urlencode([('q', q), ('fl[]', 'identifier'), ('fl[]', 'title'), ('fl[]', 'creator'), ('sort[]', 'downloads desc'), ('rows', 250), ('page', page), ('output', 'json')]), 60))
            except Exception as e: log.append(f'archive search fail {q[:60]} {e}'); break
            docs = j.get('response', {}).get('docs', []); tot = j.get('response', {}).get('numFound', 0)
            if page == 1: log.append(f'archive {key} {q[:70]}: {tot}')
            for d in docs:
                iid = d.get('identifier'); tt = d.get('title') or ''; cr = d.get('creator') or ''
                if isinstance(tt, list): tt = ' '.join(tt)
                if isinstance(cr, list): cr = ' '.join(cr)
                if not iid or iid in seen_item: continue
                n = norm(tt + ' ' + cr)
                if re.search(BLOCK, n) or not any(norm(m) in n for m in must): continue
                seen_item.add(iid); cands.append((iid, tt, cr))
            if len(docs) < 250: break
            page += 1
    cands = cands[:limit]
    with ThreadPoolExecutor(8) as ex: metas = list(ex.map(lambda c: _meta(c[0]), cands))
    pods = []
    for (iid, tt, cr), m in zip(cands, metas):
        if not m: log.append(f'archive meta fail {iid}'); continue
        stems = {}
        for fl in m.get('files', []):
            nm = fl.get('name') or ''
            if not re.search(r'\.(mp3|m4a|ogg)$', nm, re.I): continue
            st_ = re.sub(r'(_64kb|_vbr)?\.(mp3|m4a|ogg)$', '', nm, flags=re.I)
            if st_ in stems and (fl.get('source') != 'original' or not nm.lower().endswith('.mp3')): continue
            if st_ in stems and stems[st_]['name'].lower().endswith('.mp3') and not nm.lower().endswith('.mp3'): continue
            stems[st_] = fl
        eps = []
        for st_, fl in sorted(stems.items(), key=lambda kv: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', kv[0])]):
            t = fix((fl.get('title') or os.path.basename(st_)).replace('_', ' '), fix(tt), len(eps))
            if re.search(BLOCK, norm(t)): continue
            u = f'https://archive.org/download/{iid}/' + urllib.parse.quote(fl['name'])
            if u in seen_ep: continue
            seen_ep.add(u)
            try: ln = dur(fl['length']) if ':' in str(fl.get('length', '')) else int(float(fl.get('length') or 0))
            except Exception: ln = 0
            eps.append([t[:160], u, ln, ''])
            if len(eps) >= 1500: break
        if eps:
            pods.append({'t': fix(tt)[:120], 'a': cr[:80] or 'أرشيف الإنترنت', 'img': f'https://archive.org/services/img/{iid}', 'feed': f'https://archive.org/details/{iid}', 'eps': eps})
    log.append(f'ok-archive {key} | {len(pods)} items | {sum(len(p["eps"]) for p in pods)} eps')
    return pods
EXTRA = {
 'latmiya': ['title:(لطمية OR لطميات OR لطمیه OR نعي OR نعاوي OR قصيدة حسينية OR قصائد حسينية OR رادود OR موكب) AND mediatype:(audio)', 'subject:(لطميات OR latmiyat OR noha OR nauha OR latmiya) AND mediatype:(audio)', 'title:(latmiya OR latmiyat OR latmya) AND mediatype:(audio)'],
 'lectgen': ['title:(محاضرة OR محاضرات OR مجلس OR مجالس) AND title:(حسينية OR عاشوراء OR "الإمام الحسين" OR "أهل البيت" OR الزهراء OR "عليهم السلام") AND mediatype:(audio)', 'title:(خطيب حسيني OR "الليلة الأولى" OR "ليلة العاشر" OR "مقتل الحسين") AND mediatype:(audio)'],
 'english': ['title:(majlis OR lecture OR muharram) AND title:(hussain OR husayn OR ahlulbayt OR karbala OR imam) AND mediatype:(audio)'],
 'duas': ['title:(دعاء OR مناجاة) AND title:(الصباح OR "أبي حمزة" OR الافتتاح OR عرفة OR التوسل OR الجوشن OR السمات OR المجير OR العديلة OR يستشير OR الفرج OR "الامام زين العابدين" OR "علي بن الحسين") AND mediatype:(audio)'],
 'ziyarat': ['title:(زيارة) AND title:(الحسين OR العباس OR الجامعة OR وارث OR "أمين الله" OR الأربعين OR الناحية OR "الإمام" OR علي OR الكاظم OR الرضا OR العسكريين OR "آل ياسين") AND mediatype:(audio)'],
}
groups = {}
for key, name, kind, terms, must in P:
    feeds = []
    for term in terms:
        for c in ('iq', 'us', 'sa', 'kw'):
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
            time.sleep(3.2)
    pods = [p for p in (read_feed(key, *fd) for fd in feeds[:25]) if p]
    pods += archive(key, terms, must, extra=EXTRA.get(key, ()))
    groups[key] = {'k': key, 'n': name, 'kind': kind, 'pods': pods}
for kind, gk in (('lect', 'lectgen'), ('qas', 'latmiya'), ('dua', 'duas')):
    for fd in spill[kind][:20]:
        p = read_feed(gk, *fd)
        if p: groups[gk]['pods'].append(p)
for key, name, kind, terms, must in P:
    g = groups[key]; seen_g = set(); keep = []
    for p in g['pods']:
        if not gen_ok(key, norm(p['t'] + ' ' + p['a'] + ' ' + ' '.join(e[0] for e in p['eps'][:3]))): continue
        if kind == 'lect' and re.search('لطمي|رادود|قصيد|الملا ', norm(p['t'])): continue
        p['eps'] = [e for e in p['eps'] if not (re.sub(r'\W+', '', norm(e[0])) in seen_g or seen_g.add(re.sub(r'\W+', '', norm(e[0]))))]
        if p['eps']: keep.append(p)
    g['pods'] = sorted(keep, key=lambda p: -len(p['eps']))
    if g['pods']: out[kind].append({'k': g['k'], 'n': g['n'], 'pods': g['pods']})
try: prev = json.load(open('audio.json', encoding='utf-8'))
except Exception: prev = {}
have = {e[1] for k in ('lect', 'qas', 'dua') for g in out[k] for p in g['pods'] for e in p['eps']}
for k in ('lect', 'qas', 'dua'):
    cur = {g['k']: g for g in out[k]}; valid = {x[0] for x in P if x[2] == k}
    for g in prev.get(k, []):
        if g['k'] not in valid: continue
        for p in g['pods']:
            _tx = norm(p['t'] + ' ' + p['a'] + ' ' + ' '.join(e[0] for e in p['eps'][:3]))
            if re.search(BLOCK, _tx) or not gen_ok(g['k'], _tx): continue
            eps = [e for e in p['eps'] if e[1] not in have and not re.search(BLOCK, norm(e[0]))]
            if not eps: continue
            have.update(e[1] for e in eps)
            if g['k'] not in cur: cur[g['k']] = {'k': g['k'], 'n': next(x[1] for x in P if x[0] == g['k']), 'pods': []}; out[k].append(cur[g['k']])
            cur[g['k']]['pods'].append(dict(p, eps=eps))
    order = [x[0] for x in P]; out[k].sort(key=lambda g: order.index(g['k']))
# the hand-reviewed library (duas, ziyarat, poems, nai, books) used by the app's original audio section
try:
    lib = json.load(open('audio_library.json', encoding='utf-8')); out['names'] = lib['names']; out['items'] = lib['items']; out['v'] = 3
except Exception as e: log.append(f'library missing {e}')
json.dump(out, open('audio.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
open('audio_log.txt', 'w', encoding='utf-8').write('\n'.join(log))
print('\n'.join(l for l in log if l.startswith(('ok', 'empty', 'feed fail', 'archive'))))
print({k: sum(len(p['eps']) for g in out[k] for p in g['pods']) for k in ('lect', 'qas', 'dua')}, 'episodes', len(seen_ep))
