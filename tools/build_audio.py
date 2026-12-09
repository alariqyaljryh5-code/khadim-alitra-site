"""Builds audio.json from a hand-reviewed whitelist of Internet Archive items.
Only the items listed in WL are used; nothing is searched for automatically.
Each entry: (identifier, category, key, words, max_files). When words is set, only files
whose name/title contains one of the words are taken (for items that mix several texts)."""
import json, re, time, urllib.parse, urllib.request
UA = {'User-Agent': 'khadim-alitra-audio/2.0'}
def get(url):
    err = None
    for i in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8'))
        except Exception as e: err = e; time.sleep(2)
    print('ERR', url[:120], err); return {}
KUM = ['كميل', 'kumail', 'kumayl', 'komail', 'kumeel']
WL = [
    # الأدعية
    ('DuaKumail', 'dua', 'kumayl', None, 2), ('ShabeerKirmaniDuaEKumail_0', 'dua', 'kumayl', None, 1),
    ('amerhmod_gmail_201606', 'dua', 'kumayl', None, 1), ('DuaKumaylSheikhHamzaSodagar', 'dua', 'kumayl', None, 1),
    ('Ali1955j1000', 'dua', 'kumayl', KUM, 2), ('mohammed_201505', 'dua', 'kumayl', None, 1),
    ('128k_20230118', 'dua', 'sabah', ['الصباح'], 1), ('20260602_20260602_2337', 'dua', 'kumayl', None, 1),
    ('20260616_20260616_2137', 'dua', 'kumayl', None, 1), ('2020-hd_202606', 'dua', 'kumayl', None, 1),
    ('20260616_20260616_2123', 'dua', 'kumayl', None, 1),
    ('DuaTawasul', 'dua', 'tawassul', None, 2), ('20230117_20230117_1721', 'dua', 'tawassul', None, 1),
    ('DuaSabah', 'dua', 'sabah', None, 2), ('20230117_20230117_1801', 'dua', 'sabah', None, 1),
    ('mp-3-160-k_20250813', 'dua', 'sabah', None, 1), ('1_20260616_20260616_2208', 'dua', 'sabah', None, 1),
    ('DuaAhad_741', 'dua', 'ahd', None, 1), ('DuaAhad', 'dua', 'ahd', None, 1), ('d3at_net_al3ahd', 'dua', 'ahd', None, 1),
    ('arkaan99_yahoo', 'dua', 'ahd', None, 1), ('20260616_20260616_2249', 'dua', 'ahd', None, 1),
    ('DuaNudba', 'dua', 'nudba', None, 2), ('2023_20231226', 'dua', 'nudba', None, 1), ('2014010132', 'dua', 'nudba', None, 1),
    ('20230118_20230118_0724', 'dua', 'nudba', None, 1), ('20260616_20260616_2209', 'dua', 'nudba', None, 1),
    ('dua-iftitah-al-halawaji', 'dua', 'iftitah', None, 1), ('dua-iftitah-valid-al-mazidi', 'dua', 'iftitah', None, 1),
    ('dua-iftitah-basem-alkarbalayi', 'dua', 'iftitah', None, 1), ('DuaIftitah', 'dua', 'iftitah', None, 1),
    ('dua_alaftta7', 'dua', 'iftitah', None, 1), ('20260324_20260324_1403', 'dua', 'iftitah', None, 1),
    ('20230118_20230118_0729', 'dua', 'abuhamza', None, 1),
    ('dua-arafah', 'dua', 'arafa', None, 2),
    ('dua-joshan-kabir_mirdamad', 'dua', 'jawshan', None, 1), ('dua-joshan-kabir-motei', 'dua', 'jawshan', None, 1),
    ('aljawshan', 'dua', 'jawshan', None, 1), ('joshan.-kabir.-mosavi.-qahar-yas-dl.com', 'dua', 'jawshan', None, 1),
    ('samavati-dua-mujeer-fa', 'dua', 'mujir', None, 1), ('DuaMujeer_212', 'dua', 'mujir', None, 1),
    ('DuaMujeer', 'dua', 'mujir', None, 1), ('128-kbps-abdwap-2.com_202203', 'dua', 'mujir', None, 1),
    # الزيارات
    ('Zeyarat-Ashura', 'ziy', 'ashura', None, 2), ('Ashoora', 'ziy', 'ashura', None, 1), ('Ziarat3ashora', 'ziy', 'ashura', None, 1),
    ('Ziarat3ashora_mehdi_semawati', 'ziy', 'ashura', None, 1), ('ZiaratAshooraKarbalaiiMohammadJavadBoostani', 'ziy', 'ashura', None, 1),
    ('KarbalaiiMohamadJavadBoostaniZiaratAshoora', 'ziy', 'ashura', None, 1), ('20250827_20250827_0614', 'ziy', 'ashura', None, 1),
    ('Ali1955j1000', 'ziy', 'warith', ['وارث', 'warith', 'waris'], 1),
    ('ZiaratAlarba3een', 'ziy', 'arbaeen', None, 1), ('ziyarat-arbaeen-abdulhai-qambar', 'ziy', 'arbaeen', None, 1),
    ('ZiyaratAl-hussain', 'ziy', 'hussain', None, 2),
    ('ZiyaratEAbbas', 'ziy', 'abbas', None, 1), ('ZiyaratZainab', 'ziy', 'zainab', None, 1),
    ('ZiyaratFatimahZahra', 'ziy', 'zahra', None, 1), ('ZiyaratUmulBannen', 'ziy', 'ummalbanin', None, 1),
    ('ziarat_emam_javad_farahmand.mp3_106895', 'ziy', 'jawad', None, 1), ('ziyarat_baqi_kaabi', 'ziy', 'baqi', None, 1),
    # المناجاة الخمس عشرة (كتاب مسموع) وأدعية أخرى
    ('altaayibin', 'book', 'munajat', None, 1), ('alkaefin', 'book', 'munajat', None, 1), ('alshakrin', 'book', 'munajat', None, 1),
    ('alraghbin', 'book', 'munajat', None, 1), ('alraajin', 'book', 'munajat', None, 1), ('20260318_20260318_0801', 'book', 'munajat', None, 1),
    ('almuftqrin', 'book', 'munajat', None, 1), ('alzahdin', 'book', 'munajat', None, 1), ('almutwslin', 'book', 'munajat', None, 1),
    ('almu3tsmin', 'book', 'munajat', None, 1), ('almuredyn', 'book', 'munajat', None, 1), ('al3arfin', 'book', 'munajat', None, 1),
    ('almu7byn', 'book', 'munajat', None, 1), ('alshaakrin', 'book', 'munajat', None, 1), ('aldakrin', 'book', 'munajat', None, 1),
    ('almuta3yn', 'book', 'munajat', None, 1),
    ('dua_Akhlaq', 'dua', 'makarim', None, 1), ('bualhasan_gmail', 'dua', 'shabaniya', None, 1),
    ('alkahf_munajat_amir_almumineen_kufa_almousawi', 'dua', 'kufa', None, 1),
    ('HadithAlKisa', 'dua', 'kisa', None, 1), ('amm_q8y_hotmail', 'dua', 'kisa', None, 1),
    # القصائد واللطميات
    ('fatemiyeh-basem', 'poem', 'basim', None, 12), ('alsadiq', 'poem', 'basim', None, 8), ('wahay_alqawafi', 'poem', 'basim', None, 12),
    ('BasimKarbalai_1443', 'poem', 'basim', None, 12), ('MindsFood14_gmail_50', 'poem', 'basim', None, 10),
    ('alijawad7787_yahoo_201605', 'poem', 'basim', None, 3), ('almaaqal2012_gmail_201705', 'poem', 'basim', None, 3),
    ('31436', 'poem', 'basim', None, 2), ('mx1_2013_yahoo_1434', 'poem', 'basim', None, 6),
    ('fatemiyah-2', 'poem', 'fatimiya', None, 6), ('fatemiyah-3', 'poem', 'fatimiya', None, 6),
    ('Matambinrajab_gmail_1', 'poem', 'nai', None, 1), ('Matambinrajab_gmail_2', 'poem', 'nai', None, 1),
    ('alooi94_gmail', 'poem', 'nai', None, 1), ('baba7baba7_yahoo_201809', 'poem', 'nai', None, 2),
    ('baba7baba7_yahoo_201808', 'poem', 'nai', None, 2), ('baba7baba7_yahoo_20180815', 'poem', 'nai', None, 2), ('Saaie', 'poem', 'nai', None, 3),
    # المحاضرات والنصائح
    ('20210101_20210101_1318', 'lect', 'waeli', None, 1), ('20210103_20210103_1033', 'lect', 'waeli', None, 1),
    ('mp-3-160-k_20260129', 'lect', 'waeli', None, 1), ('1-mp-3-128-k_202208', 'lect', 'waeli', None, 3), ('zoomiraq_gmail', 'lect', 'waeli', None, 1),
]
NAMES = {'kumayl': 'دعاء كميل', 'tawassul': 'دعاء التوسل', 'sabah': 'دعاء الصباح', 'ahd': 'دعاء العهد', 'nudba': 'دعاء الندبة',
         'iftitah': 'دعاء الافتتاح', 'abuhamza': 'دعاء أبي حمزة الثمالي', 'arafa': 'دعاء عرفة', 'jawshan': 'دعاء الجوشن الكبير', 'mujir': 'دعاء المجير',
         'ashura': 'زيارة عاشوراء', 'warith': 'زيارة وارث', 'arbaeen': 'زيارة الأربعين', 'jamia': 'الزيارة الجامعة الكبيرة', 'hussain': 'زيارة الإمام الحسين',
         'abbas': 'زيارة أبي الفضل العباس', 'zainab': 'زيارة السيدة زينب', 'zahra': 'زيارة السيدة الزهراء', 'ummalbanin': 'زيارة أم البنين',
         'jawad': 'زيارة الإمام الجواد', 'baqi': 'زيارة أئمة البقيع',
         'basim': 'باسم الكربلائي', 'fatimiya': 'فاطميات', 'nai': 'نعي ومجالس', 'waeli': 'الشيخ أحمد الوائلي', 'munajat': 'المناجاة الخمس عشرة (الصحيفة السجادية)', 'makarim': 'دعاء مكارم الأخلاق', 'shabaniya': 'المناجاة الشعبانية', 'kufa': 'مناجاة أمير المؤمنين في مسجد الكوفة', 'kisa': 'حديث الكساء'}
ALLOW_FMT = ('VBR MP3', '128Kbps MP3', '64Kbps MP3', '192Kbps MP3', '320Kbps MP3', '160Kbps MP3', 'MP3')
def dur(x):
    try: return float(x or 0)
    except Exception:
        try: p = [float(v) for v in str(x).split(':')]; return sum(v * 60 ** i for i, v in enumerate(reversed(p)))
        except Exception: return 0
def junk(t):
    t = (t or '').strip()
    return (len(t) < 3 or re.search(r'www\.|\.com|\.net|\.ir\b|multimedia|shia source', t, re.I) or re.fullmatch(r'[\d\s\-_.]+', t)
            or re.search(r'[\u00c0-\u00ff]{2}', t) or (not re.search(r'[\u0600-\u06ff]', t) and len(t) < 6))
now = int(time.time()); items = []; seen = set(); report = []
for ident, cat, key, words, mx in WL:
    m = get(f'https://archive.org/metadata/{urllib.parse.quote(ident)}')
    md = m.get('metadata') or {}
    it = md.get('title') if isinstance(md.get('title'), str) else ident
    who = md.get('creator') if isinstance(md.get('creator'), str) else ''
    if junk(who) or not re.search(r'[\u0600-\u06ff]', who) or len(who) > 40: who = ''
    if junk(it): it = NAMES[key]
    fl = sorted([f for f in m.get('files') or [] if f.get('format') in ALLOW_FMT and f['name'].lower().endswith('.mp3')], key=lambda f: f['name'])
    # one copy per recording: prefer the original over derivatives with the same stem
    by = {}
    for f in fl:
        stem = re.sub(r'(_vbr|_64kb|_128kb)?\.mp3$', '', f['name'], flags=re.I)
        if stem not in by or f.get('source') == 'original': by[stem] = f
    n = 0
    for f in sorted(by.values(), key=lambda f: f['name']):
        if n >= mx: break
        t = re.sub(r'\.mp3$', '', f.get('title') or f['name'].rsplit('/', 1)[-1], flags=re.I).replace('_', ' ').strip()
        stem = re.sub(r'\.mp3$', '', f['name'].rsplit('/', 1)[-1], flags=re.I).replace('_', ' ').replace('-', ' ').strip()
        if junk(t): t = stem
        if junk(t) or not re.search(r'[\u0600-\u06ff]', t): t = f'{NAMES[key]} ({sum(1 for v in items if v["k"] == key) + 1})'
        if words and not any(w.lower() in (t + ' ' + f['name']).lower() for w in words): continue
        d = dur(f.get('length'))
        if not (60 <= d <= 4 * 3600): continue
        u = f'https://archive.org/download/{ident}/' + urllib.parse.quote(f['name'])
        if u in seen: continue
        seen.add(u); n += 1
        items.append({'u': u, 't': t[:120], 'it': it[:120], 'w': who[:60], 'd': int(d), 'c': cat, 'k': key, 'id': ident, 'at': now})
    report.append(f'{cat}/{key} {ident}: {n} | {it[:70]}')
json.dump({'v': 2, 'at': now, 'names': NAMES, 'items': items}, open('audio.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('\n'.join(report)); print('total', len(items))
