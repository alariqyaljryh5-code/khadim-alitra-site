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
    ('mx1_2013_yahoo_1434', 'poem', 'basim', None, 6),
    ('fatemiyah-2', 'poem', 'fatimiya', None, 6), ('fatemiyah-3', 'poem', 'fatimiya', None, 6),
    # المحاضرات والنصائح
    ('20210101_20210101_1318', 'lect', 'waeli', None, 1), ('20210103_20210103_1033', 'lect', 'waeli', None, 1),
    ('mp-3-160-k_20260129', 'lect', 'waeli', None, 1), ('1-mp-3-128-k_202208', 'lect', 'waeli', None, 3), ('zoomiraq_gmail', 'lect', 'waeli', None, 1),
    # النعي (٦٫٩): كل تسجيل بعنوانه وقارئه ومكان الإلقاء ووقته كما في وصف التسجيل
    ('baba7baba7_yahoo_201809', 'nai', 'mushaiqri', None, 1, 'ندبة زينب لأخيها الحسين (ع)', 'الشيخ محمد المشيقري', {'tm': 'مقدمة المجلس وختامه'}),
    ('baba7baba7_yahoo_20180813', 'nai', 'mushaiqri', None, 1, 'عكب الخدر يحسين', 'الشيخ محمد المشيقري'),
    ('baba7baba7_yahoo_201808', 'nai', 'mushaiqri', None, 1, 'نعي شهادة الإمام الجواد (ع)', 'الشيخ محمد المشيقري', {'tm': 'شهادة الإمام الجواد (ع)'}),
    ('baba7baba7_yahoo_20180815', 'nai', 'bayabi', None, 1, 'ما للعوالم نكست أعلامها', 'الشيخ علي البيابي', {'tm': 'شهادة الإمام الباقر (ع)'}),
    ('alooi94_gmail', 'nai', 'saie', None, 1, 'نعي وفاة السيدة زينب (ع)', 'ملا أحمد الساعي', {'pl': 'حسينية فاطمة الزهراء (ع)، جبلة حبشي', 'tm': 'وفاة السيدة زينب (ع)، ٢٠١٥'}),
    ('1439143_201709', 'nai', 'saie', None, 1, 'نعي ختام مجلس ليلة الثاني من محرم', 'الشيخ أحمد الساعي', {'pl': 'مأتم بن رجب', 'tm': 'ليلة ٢ محرم ١٤٣٩ هـ'}),
    ('Saaie', 'nai', 'msaie', None, 1, 'نعي حسيني', 'الشيخ محمود الساعي', {'pl': 'حسينية فاطمة الزهراء (ع)، جبلة حبشي', 'tm': 'محرم ١٤٣٧ هـ'}),
    ('Karani2015', 'nai', 'karani', None, 1, 'نعي حسيني', 'الشيخ عبد الأمير الكراني', {'pl': 'حسينية فاطمة الزهراء (ع)', 'tm': 'محرم ١٤٣٧ هـ'}),
    ('1439143_20170924', 'nai', 'dumistani', None, 1, 'نعي اليوم الثالث من محرم', 'ملا جواد الدمستاني', {'pl': 'مأتم بن رجب', 'tm': '٣ محرم ١٤٣٩ هـ'}),
    ('Matambinrajab_gmail_1439', 'nai', 'dumistani', None, 1, 'نعي اليوم السابع من محرم', 'ملا جواد الدمستاني', {'pl': 'مأتم بن رجب', 'tm': '٧ محرم ١٤٣٩ هـ'}),
    ('Matambinrajab_gmail_1', 'nai', 'ummbanin', None, 1, 'نعي بداية مجلس السيدة أم البنين (ع)', '', {'tm': 'مجلس السيدة أم البنين (ع)'}),
    ('Matambinrajab_gmail_2', 'nai', 'ummbanin', None, 1, 'نعي ختام مجلس السيدة أم البنين (ع)', '', {'tm': 'مجلس السيدة أم البنين (ع)'}),
    ('14341_201304', 'nai', 'afluj', None, 1, 'نعي وفاة السيدة أم البنين (ع)', 'ملا عثمان العفلوج', {'tm': 'وفاة أم البنين (ع)، ١٤٣٤ هـ'}),
    ('madadyaali7_gmail_20160910_0856', 'nai', 'husaini', None, 1, 'رحلوا', 'السيد سلام الحسيني', {'pl': 'موكب دموع الزهراء، السماوة'}),
    ('mp-3-160-k_202407', 'nai', 'kabi', None, 1, 'مقتل الإمام الحسين (ع)', 'الشيخ عبد الزهراء الكعبي', {'tm': 'يُقرأ صباح العاشر من محرم'}),
    ('mseersbayaalmohammad', 'nai', 'kabi', None, 1, 'مسير سبايا آل محمد (الأربعين)', 'الشيخ عبد الزهراء الكعبي'),
    # إضافات ٦٫٧: مجموعات مراجعة يدوياً (الكلمة تطابق اسم الملف، والعنوان العربي يُكتب هنا)
    ('duas_arabic_audio_mp3', 'dua', 'ahd', ['Dua_e_Ahad'], 1, 'دعاء العهد'),
    ('duas_arabic_audio_mp3', 'dua', 'alqama', ['Dua_e_Alqamah'], 1, 'دعاء علقمة'),
    ('duas_arabic_audio_mp3', 'dua', 'bahaa', ['Dua_e_Bahaa'], 1, 'دعاء البهاء (دعاء السحر)'),
    ('duas_arabic_audio_mp3', 'dua', 'faraj', ['Dua_e_Faraj'], 1, 'دعاء الفرج'),
    ('duas_arabic_audio_mp3', 'dua', 'hazin', ['Dua_e_Hazeen'], 1, 'دعاء الحزين'),
    ('duas_arabic_audio_mp3', 'dua', 'iftitah', ['Dua_e_Iftitah'], 1, 'دعاء الافتتاح'),
    ('duas_arabic_audio_mp3', 'dua', 'ihtijab', ['Dua_e_Ihtijab'], 1, 'دعاء الاحتجاب'),
    ('duas_arabic_audio_mp3', 'dua', 'jawshan', ['Dua_e_Jawshan Kabeer'], 1, 'دعاء الجوشن الكبير'),
    ('duas_arabic_audio_mp3', 'dua', 'jawshans', ['Dua_e_Jawshan Sagheer'], 1, 'دعاء الجوشن الصغير'),
    ('duas_arabic_audio_mp3', 'dua', 'kumayl', ['Dua_e_Kumail'], 1, 'دعاء كميل'),
    ('duas_arabic_audio_mp3', 'dua', 'makarim', ['Dua_e_Makarimul'], 1, 'دعاء مكارم الأخلاق'),
    ('duas_arabic_audio_mp3', 'dua', 'mashlool', ['Dua_e_Mashlool'], 1, 'دعاء المشلول'),
    ('duas_arabic_audio_mp3', 'dua', 'mujir', ['Dua_e_Mujeer'], 1, 'دعاء المجير'),
    ('duas_arabic_audio_mp3', 'dua', 'nudba', ['Dua_e_Nudbah'], 1, 'دعاء الندبة'),
    ('duas_arabic_audio_mp3', 'dua', 'samat', ['Dua_e_Samaat'], 1, 'دعاء السمات'),
    ('duas_arabic_audio_mp3', 'dua', 'tawassul', ['Dua_e_Tawassul'], 1, 'دعاء التوسل'),
    ('duas_arabic_audio_mp3', 'dua', 'ayyam', ['Dua_e_Youm [1] Ahad'], 1, 'دعاء يوم الأحد'),
    ('duas_arabic_audio_mp3', 'dua', 'ayyam', ['Dua_e_Youm [2] Sani'], 1, 'دعاء يوم الاثنين'),
    ('duas_arabic_audio_mp3', 'dua', 'ayyam', ['Dua_e_Youm [3] Salis'], 1, 'دعاء يوم الثلاثاء'),
    ('duas_arabic_audio_mp3', 'dua', 'ayyam', ['Dua_e_Youm [4] Arbah'], 1, 'دعاء يوم الأربعاء'),
    ('duas_arabic_audio_mp3', 'dua', 'ayyam', ['Dua_e_Youm [5] Khamis'], 1, 'دعاء يوم الخميس'),
    ('duas_arabic_audio_mp3', 'dua', 'ayyam', ['Dua_e_Youm [6] Jummah'], 1, 'دعاء يوم الجمعة'),
    ('duas_arabic_audio_mp3', 'dua', 'ayyam', ['Dua_e_Youm [7] Sabi'], 1, 'دعاء يوم السبت'),
    ('ziyaraat_arabic_audio', 'ziy', 'alyasin', ['Ziyarat_e_Aal_e_Yaseen'], 1, 'زيارة آل يس'),
    ('ziyaraat_arabic_audio', 'ziy', 'ashura', ['Ziyarat_e_Aashura'], 1, 'زيارة عاشوراء'),
    ('ziyaraat_arabic_audio', 'ziy', 'abbas', ['Ziyarat_e_Abbas'], 1, 'زيارة أبي الفضل العباس'),
    ('ziyaraat_arabic_audio', 'ziy', 'baqi', ['Ziyarat_e_Aiema Baqi'], 1, 'زيارة أئمة البقيع'),
    ('ziyaraat_arabic_audio', 'ziy', 'aminallah', ['Ziyarat_e_Aminallah'], 1, 'زيارة أمين الله'),
    ('ziyaraat_arabic_audio', 'ziy', 'arafaz', ['Ziyarat_e_Arafah'], 1, 'زيارة الإمام الحسين يوم عرفة'),
    ('ziyaraat_arabic_audio', 'ziy', 'zahra', ['Ziyarat_e_Fatima Zehra'], 1, 'زيارة السيدة الزهراء'),
    ('ziyaraat_arabic_audio', 'ziy', 'hamza', ['Ziyarat_e_Hazrat Hamza'], 1, 'زيارة حمزة سيد الشهداء'),
    ('ziyaraat_arabic_audio', 'ziy', 'ali', ['Ziyarat_e_Imam Ali'], 1, 'زيارة أمير المؤمنين'),
    ('ziyaraat_arabic_audio', 'ziy', 'kazim', ['Ziyarat_e_Imam Kazim'], 1, 'زيارة الإمام الكاظم'),
    ('ziyaraat_arabic_audio', 'ziy', 'mahdi', ['Ziyarat_e_Imam Mehdi'], 1, 'زيارة الإمام المهدي'),
    ('ziyaraat_arabic_audio', 'ziy', 'hadi', ['Ziyarat_e_Imam Naqi'], 1, 'زيارة الإمام الهادي'),
    ('ziyaraat_arabic_audio', 'ziy', 'rida', ['Ziyarat_e_Imam Riza'], 1, 'زيارة الإمام الرضا'),
    ('ziyaraat_arabic_audio', 'ziy', 'jawad', ['Ziyarat_e_Imam Taqi'], 1, 'زيارة الإمام الجواد'),
    ('ziyaraat_arabic_audio', 'ziy', 'jamia', ['Ziyarat_e_Jamia Kabeera'], 1, 'الزيارة الجامعة الكبيرة'),
    ('ziyaraat_arabic_audio', 'ziy', 'nabi', ['Ziyarat_e_Muhammad Mustafa'], 1, 'زيارة النبي محمد (ص)'),
    ('ziyaraat_arabic_audio', 'ziy', 'nahiya', ['Ziyarat_e_Nahiya'], 1, 'زيارة الناحية المقدسة'),
    ('ziyaraat_arabic_audio', 'ziy', 'ummalbanin', ['Ziyarat_e_Umm Al-Baneen'], 1, 'زيارة أم البنين'),
    ('ziyaraat_arabic_audio', 'ziy', 'warith', ['Ziyarat_e_Warisa'], 1, 'زيارة وارث'),
    ('ziyaraat_arabic_audio', 'ziy', 'ziyayyam', ['Ziyarat_e_Youm [1] Ahad'], 1, 'زيارة يوم الأحد'),
    ('ziyaraat_arabic_audio', 'ziy', 'ziyayyam', ['Ziyarat_e_Youm [2] Sani'], 1, 'زيارة يوم الاثنين'),
    ('ziyaraat_arabic_audio', 'ziy', 'ziyayyam', ['Ziyarat_e_Youm [3] Salis'], 1, 'زيارة يوم الثلاثاء'),
    ('ziyaraat_arabic_audio', 'ziy', 'ziyayyam', ['Ziyarat_e_Youm [4] Arbah'], 1, 'زيارة يوم الأربعاء'),
    ('ziyaraat_arabic_audio', 'ziy', 'ziyayyam', ['Ziyarat_e_Youm [5] Khamis'], 1, 'زيارة يوم الخميس'),
    ('ziyaraat_arabic_audio', 'ziy', 'ziyayyam', ['Ziyarat_e_Youm [6] Jummah'], 1, 'زيارة يوم الجمعة'),
    ('ziyaraat_arabic_audio', 'ziy', 'ziyayyam', ['Ziyarat_e_Youm [7] Sabi'], 1, 'زيارة يوم السبت'),
    ('doua16', 'dua', 'abuhamza', None, 1, 'دعاء أبي حمزة الثمالي'), ('doua18', 'dua', 'jawshan', None, 1, 'دعاء الجوشن الكبير'), ('doua19', 'dua', 'jawshans', None, 1, 'دعاء الجوشن الصغير'),
    ('doua21', 'dua', 'jibrail', None, 1, 'دعاء جبرائيل', 'الحاج أباذر الحلواجي'), ('doua37', 'dua', 'qadah', None, 1, 'دعاء القدح', 'ميثم التمار'),
    ('jalalrashid192_gmail_02', 'dua', 'iftitah', None, 1, 'دعاء الافتتاح', 'طه آل معيبد'), ('elrohani-falak_live_201405', 'dua', 'hazin', None, 1, 'دعاء الحزين', 'ميثم التمار'),
    ('20230117_20230117_1420', 'dua', 'kisa', None, 1, 'حديث الكساء', 'الحاج أباذر الحلواجي'),
    ('doua25', 'ziy', 'arbaeen', None, 1, 'زيارة الأربعين', 'الحاج أباذر الحلواجي'), ('ziyara-22', 'ziy', 'jamia', None, 1, 'الزيارة الجامعة الكبيرة', 'الحاج أباذر الحلواجي'),
    ('ziyara-24', 'ziy', 'ghadir', None, 1, 'زيارة أمير المؤمنين يوم الغدير', 'يوسف أحمد'), ('l-.-2024-mp-3-160-k', 'ziy', 'ashura', None, 1, 'زيارة عاشوراء', 'الحاج علي الكعبي'),
    ('latom94', 'poem', 'sindi', None, 30), ('20200816_20200816_1233', 'poem', 'hamzas', None, 12), ('azabahrain', 'poem', 'wadai', ['الوداعي'], 11),
    ('20200827_20200827_1959', 'poem', 'azza', None, 40),
    ('fatimacity530_gmail_11', 'lect', 'jamiash', None, 30), ('muhajer_khataba1', 'lect', 'muhajir', None, 7, None, 'الشيخ عبد الحميد المهاجر'),
    ('na_300', 'lect', 'haji', None, 1, None, 'الشيخ محمد الحاجي'), ('na_436', 'lect', 'haji', None, 1, None, 'الشيخ محمد الحاجي'), ('na_13', 'lect', 'haji', None, 1, None, 'الشيخ محمد الحاجي'),
]
NAMES = {'kumayl': 'دعاء كميل', 'tawassul': 'دعاء التوسل', 'sabah': 'دعاء الصباح', 'ahd': 'دعاء العهد', 'nudba': 'دعاء الندبة',
         'iftitah': 'دعاء الافتتاح', 'abuhamza': 'دعاء أبي حمزة الثمالي', 'arafa': 'دعاء عرفة', 'jawshan': 'دعاء الجوشن الكبير', 'mujir': 'دعاء المجير',
         'ashura': 'زيارة عاشوراء', 'warith': 'زيارة وارث', 'arbaeen': 'زيارة الأربعين', 'jamia': 'الزيارة الجامعة الكبيرة', 'hussain': 'زيارة الإمام الحسين',
         'abbas': 'زيارة أبي الفضل العباس', 'zainab': 'زيارة السيدة زينب', 'zahra': 'زيارة السيدة الزهراء', 'ummalbanin': 'زيارة أم البنين',
         'jawad': 'زيارة الإمام الجواد', 'baqi': 'زيارة أئمة البقيع',
         'basim': 'باسم الكربلائي', 'fatimiya': 'فاطميات', 'nai': 'نعي ومجالس', 'waeli': 'الشيخ أحمد الوائلي', 'munajat': 'المناجاة الخمس عشرة (الصحيفة السجادية)', 'makarim': 'دعاء مكارم الأخلاق', 'shabaniya': 'المناجاة الشعبانية', 'kufa': 'مناجاة أمير المؤمنين في مسجد الكوفة', 'kisa': 'حديث الكساء',
         'alqama': 'دعاء علقمة', 'bahaa': 'دعاء البهاء', 'faraj': 'دعاء الفرج', 'hazin': 'دعاء الحزين', 'ihtijab': 'دعاء الاحتجاب', 'jawshans': 'دعاء الجوشن الصغير',
         'mashlool': 'دعاء المشلول', 'samat': 'دعاء السمات', 'ayyam': 'أدعية أيام الأسبوع', 'jibrail': 'دعاء جبرائيل', 'qadah': 'دعاء القدح',
         'alyasin': 'زيارة آل يس', 'aminallah': 'زيارة أمين الله', 'arafaz': 'زيارة الحسين يوم عرفة', 'hamza': 'زيارة حمزة سيد الشهداء', 'ali': 'زيارة أمير المؤمنين',
         'kazim': 'زيارة الإمام الكاظم', 'mahdi': 'زيارة الإمام المهدي', 'hadi': 'زيارة الإمام الهادي', 'rida': 'زيارة الإمام الرضا', 'nabi': 'زيارة النبي (ص)',
         'nahiya': 'زيارة الناحية المقدسة', 'ziyayyam': 'زيارات أيام الأسبوع', 'ghadir': 'زيارة الغدير',
         'sindi': 'السيد مرتضى السندي', 'hamzas': 'حمزة الصغير', 'wadai': 'السيد هاني الوداعي', 'azza': 'عزاء محرم',
         'jamiash': 'شرح الزيارة الجامعة الكبيرة',
         'mushaiqri': 'الشيخ محمد المشيقري', 'bayabi': 'الشيخ علي البيابي', 'saie': 'الشيخ أحمد الساعي', 'msaie': 'الشيخ محمود الساعي', 'karani': 'الشيخ عبد الأمير الكراني',
         'dumistani': 'ملا جواد الدمستاني', 'ummbanin': 'مجلس أم البنين', 'afluj': 'ملا عثمان العفلوج', 'husaini': 'السيد سلام الحسيني', 'kabi': 'الشيخ عبد الزهراء الكعبي', 'muhajir': 'الشيخ عبد الحميد المهاجر', 'haji': 'الشيخ محمد الحاجي'}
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
for ent in WL:
    ident, cat, key, words, mx = ent[:5]; tover = ent[5] if len(ent) > 5 else None; wover = ent[6] if len(ent) > 6 else None; xtra = ent[7] if len(ent) > 7 else {}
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
        if tover: t = tover
        it_ = {'u': u, 't': t[:120], 'it': (tover or it)[:120], 'w': (wover if wover is not None else who)[:60], 'd': int(d), 'c': cat, 'k': key, 'id': ident, 'at': now}
        it_.update({k2: v2 for k2, v2 in xtra.items() if v2})
        items.append(it_)
    report.append(f'{cat}/{key} {ident}: {n} | {it[:70]}')
json.dump({'v': 2, 'at': now, 'names': NAMES, 'items': items}, open('audio.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('\n'.join(report)); print('total', len(items))
