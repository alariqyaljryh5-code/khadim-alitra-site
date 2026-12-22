"""Builds videos.json (tips + lectures) from YouTube search results. Runs daily in GitHub Actions.
Keeps earlier entries, so the catalogue grows over time."""
import re as _re_b
import json, subprocess, os, time, re
S = [  # key, display name, words that must appear in the title, search names
 ('sistani', 'السيد علي السيستاني', ['السيستاني'], ['السيد السيستاني', 'المرجع السيستاني']),
 ('mayahi', 'الشيخ علي المياحي', ['المياحي'], ['الشيخ علي المياحي']),
 ('hasnawi', 'الشيخ زمان الحسناوي', ['الحسناوي'], ['الشيخ زمان الحسناوي']),
 ('waeli', 'الشيخ أحمد الوائلي', ['الوائلي'], ['الشيخ احمد الوائلي', 'الدكتور احمد الوائلي']),
 ('modarresi', 'آل المدرسي', ['المدرسي'], ['السيد محمد تقي المدرسي', 'السيد هادي المدرسي', 'السيد محمد رضا المدرسي', 'السيد مرتضى المدرسي']),
 ('akram', 'السيد أكرم الموسوي', ['أكرم الموسوي', 'اكرم الموسوي'], ['السيد اكرم الموسوي']),
 ('tufaili', 'الشيخ صلاح الطفيلي', ['الطفيلي'], ['الشيخ صلاح الطفيلي']),
 ('gharawi', 'الشيخ حازم الغراوي', ['الغراوي'], ['الشيخ حازم الغراوي']),
 ('saffar', 'الشيخ فاضل الصفار', ['فاضل الصفار'], ['الشيخ فاضل الصفار']),
 ('murawwij', 'السيد جعفر مروج', ['جعفر المروج', 'جعفر مروج'], ['السيد جعفر مروج', 'السيد جعفر المروج']),
 ('rubaie', 'السيد محمد سلمان الربيعي', ['سلمان الربيعي', 'محمد الربيعي'], ['السيد محمد سلمان الربيعي']),
 ('safi', 'السيد محمد الصافي', ['محمد الصافي'], ['السيد محمد الصافي']),
 ('abdulmahdi', 'الشيخ عبد المهدي الكربلائي', ['عبد المهدي الكربلائي', 'عبدالمهدي الكربلائي'], ['الشيخ عبد المهدي الكربلائي']),
 ('baha', 'السيد بهاء الموسوي', ['بهاء الموسوي'], ['السيد بهاء الموسوي']),
 ('ansari', 'الشيخ مصطفى الأنصاري', ['مصطفى الأنصاري', 'مصطفى الانصاري'], ['الشيخ مصطفى الانصاري', 'مصطفى الانصاري محاضرة']),
]
TIPS = ['نصيحة', 'نصائح', 'موعظة', 'مقطع مؤثر', 'shorts']
LECT = ['محاضرة', 'محاضرات', 'مجلس', 'خطبة']
N = int(os.environ.get('N', '120'))
BANNED_RE=_re_b.compile(r'صرخي|صرخى|sarkhi|ما ?قبل المهد|اللهياري|allahyari|خيانة المرجع|يهاجم السيستاني|يهاجم المرجع|الشركية في منهج|تركت التشيع|وليد إسماعيل|وليد اسماعيل|مناظرة ونقاش مع السيستاني|اليماني احمد الحسن|أحمد الحسن اليماني',_re_b.I)
def banned(x):
    return isinstance(x,dict) and bool(BANNED_RE.search((x.get('t') or '')+' '+(x.get('c') or '')))
def _clean_b(o):
    if isinstance(o,dict):return {k:([x for x in v if not banned(x)] if isinstance(v,list) else v) for k,v in o.items()}
    return o
def search(q, n):
    try:
        out = subprocess.run(['yt-dlp', '--flat-playlist', '-J', '--no-warnings', f'ytsearch{n}:{q}'], capture_output=True, text=True, timeout=300).stdout
        return (json.loads(out) or {}).get('entries') or []
    except Exception as e:
        print('ERR', q, e); return []
SECS = ('tips', 'lect', 'lat', 'mad', 'sp', 'si', 'su', 'sb', 'mw', 'amr', 'nai', 'jum')
old = {}
if os.path.exists('videos.json'):
    for sec in SECS:
        for v in json.load(open('videos.json', encoding='utf-8')).get(sec, []): old[(sec, v['id'])] = v
now = int(time.time()); new = dict(old); cnt = 0
for key, name, must, names in S:
    for sec, words in (('tips', TIPS), ('lect', LECT)):
        for nm in names:
            for w in words[:3] if sec == 'tips' else words[:2]:
                for e in search(f'{nm} {w}', N):
                    vid, t, d = e.get('id'), (e.get('title') or '').strip(), e.get('duration') or 0
                    if not vid or len(vid) != 11 or not any(m in t for m in must): continue
                    if sec == 'tips' and not (15 <= d <= 600): continue
                    if sec == 'lect' and d < 900: continue
                    if (sec, vid) in new: continue
                    new[(sec, vid)] = {'id': vid, 't': t[:140], 'd': int(d), 's': key, 'c': (e.get('channel') or e.get('uploader') or '')[:60], 'v': e.get('view_count') or 0, 'at': now}
                    cnt += 1
        print(key, sec, cnt, flush=True)
# القصائد والمدائح
P = [
 ('karbalai', 'باسم الكربلائي', ['الكربلائي'], ['باسم الكربلائي']),
 ('halfi', 'محمد الحلفي', ['الحلفي'], ['محمد الحلفي']),
 ('kanani', 'عمار الكناني', ['الكناني'], ['عمار الكناني']),
 ('bouhamad', 'علي بوحمد', ['بوحمد', 'بو حمد'], ['علي بوحمد']),
 ('dalfi', 'علي الدلفي', ['الدلفي'], ['علي الدلفي']),
 ('bayati', 'حيدر البياتي', ['البياتي'], ['حيدر البياتي']),
 ('salam', 'السيد سلام الحسيني', ['سيد سلام', 'السيد سلام'], ['سيد سلام', 'السيد سلام الحسيني']),
 ('khaqani', 'محمد باقر الخاقاني', ['الخاقاني'], ['محمد باقر الخاقاني']),
 ('faqid', 'السيد فاقد الموسوي', ['فاقد'], ['سيد فاقد الموسوي']),
 ('aliwaeli', 'علي الوائلي', ['علي الوائلي'], ['علي الوائلي']),
 ('muslimwaeli', 'مسلم الوائلي', ['مسلم الوائلي'], ['مسلم الوائلي']),
 ('kaabi', 'مجتبى الكعبي', ['الكعبي'], ['مجتبى الكعبي']),
 ('fraiji', 'حيدر الفريجي', ['الفريجي'], ['حيدر الفريجي']),
]
MADW = ['مولد', 'مواليد', 'ميلاد', 'مدح', 'مدائح', 'مديح', 'أفراح', 'افراح', 'فرح', 'الغدير', 'عيد']
def addp(sec, e, key, must):
    global cnt
    vid, t, d = e.get('id'), (e.get('title') or '').strip(), e.get('duration') or 0
    if not vid or len(vid) != 11 or not (60 <= d <= 1800): return
    if must and not any(m in t for m in must): return
    ismad = any(w in t for w in MADW)
    if (sec == 'mad') != ismad: return
    if (sec, vid) in new: return
    new[(sec, vid)] = {'id': vid, 't': t[:140], 'd': int(d), 's': key, 'c': (e.get('channel') or e.get('uploader') or '')[:60], 'v': e.get('view_count') or 0, 'at': now}
    cnt += 1
for key, name, must, names in P:
    for nm in names:
        for q in ('قصيدة', 'لطمية', 'قصائد حسينية'):
            for e in search(f'{nm} {q}', N): addp('lat', e, key, must)
        for q in ('مولد', 'مواليد اهل البيت'):
            for e in search(f'{nm} {q}', N): addp('mad', e, key, must)
    print('poets', key, cnt, flush=True)
for q in ('مدائح اهل البيت', 'مولد الامام علي', 'مولد السيدة الزهراء', 'مولد الامام الحسين', 'مولد الامام المهدي', 'مواليد عيد الغدير'):
    for e in search(q, N): addp('mad', e, '', [])
print('generic mad', cnt, flush=True)
# النعي: نعي حسيني ومقتل، يُشترط في العنوان «نعي/نعاوي/مقتل» واسم من أهل البيت (ع) أو الناعي
NAI = [
 ('nkarbalai', 'باسم الكربلائي', ['الكربلائي'], ['باسم الكربلائي']),
 ('ndumistani', 'جواد الدمستاني', ['الدمستاني'], ['ملا جواد الدمستاني']),
 ('nkaabi', 'الشيخ عبد الزهراء الكعبي', ['عبد الزهراء الكعبي', 'عبدالزهراء الكعبي'], ['عبد الزهراء الكعبي']),
 ('nhalfi', 'محمد الحلفي', ['الحلفي'], ['محمد الحلفي']),
 ('nfaqid', 'السيد فاقد الموسوي', ['فاقد'], ['سيد فاقد الموسوي']),
 ('nsalam', 'السيد سلام الحسيني', ['سيد سلام', 'السيد سلام'], ['السيد سلام الحسيني']),
 ('nbayati', 'حيدر البياتي', ['البياتي'], ['حيدر البياتي']),
 ('nkanani', 'عمار الكناني', ['الكناني'], ['عمار الكناني']),
 ('nfraiji', 'حيدر الفريجي', ['الفريجي'], ['حيدر الفريجي']),
 ('nwaeli', 'مسلم الوائلي', ['مسلم الوائلي'], ['مسلم الوائلي']),
]
NAIW = ['نعي', 'نعاوي', 'نعاوة', 'مقتل']
NAIBAD = ['مسلسل', 'فيلم', 'مشهد', 'تمثيل', 'اخبار', 'أخبار', 'القصة الكاملة', 'غدر أهل العراق', 'خان اهل العراق', 'خان أهل العراق', 'كشك', 'تفجير', 'نعي فقيد', 'ينعى', 'تنعى', 'وفاة الفنان', 'نعي الفقيد', 'نعي المرحوم', 'نعي المرحومة']
NAIIM = ['الإمام', 'الامام', 'أمير المؤمنين', 'امير المؤمنين', 'الزهراء', 'فاطمة', 'أهل البيت', 'اهل البيت', 'المهدي', 'رسول الله', 'الحسين', 'العباس', 'الأكبر', 'الاكبر', 'القاسم', 'الرضيع', 'زينب', 'رقية', 'ام البنين', 'أم البنين', 'الكاظم', 'الرضا', 'الجواد', 'الهادي', 'العسكري', 'السجاد', 'الباقر', 'الصادق', 'المجتبى', 'الحسن', 'مسلم بن عقيل', 'كربلاء', 'الطف', 'عاشوراء', 'محرم', 'حسيني']
def naiok(t):
    if any(w in t for w in NAIBAD): return False
    im = any(w in t for w in NAIIM)
    if any(w in t for w in ('المرحوم', 'المرحومة', 'الفقيد', 'الفقيدة', 'للفاكد')) and not im: return False
    if not any(w in t for w in ('نعي', 'نعاوي', 'نعاوة')) and not im: return False
    return True
def addn(e, key, must):
    global cnt
    vid, t, d = e.get('id'), (e.get('title') or '').strip(), e.get('duration') or 0
    if not vid or len(vid) != 11 or not (60 <= d <= 5400): return
    if not any(w in t for w in NAIW) or any(w in t for w in NAIBAD) or any(w in t for w in MADW): return
    if must and not any(m in t for m in must): return
    if not must and not any(w in t for w in NAIIM): return
    if not naiok(t): return
    if ('nai', vid) in new: return
    new[('nai', vid)] = {'id': vid, 't': t[:140], 'd': int(d), 's': key, 'c': (e.get('channel') or e.get('uploader') or '')[:60], 'v': e.get('view_count') or 0, 'at': now}
    cnt += 1
for key, name, must, names in NAI:
    for nm in names:
        for q in ('نعي', 'نعي حسيني', 'مقتل' if key == 'nkaabi' else 'نعاوي'):
            for e in search(f'{nm} {q}', N): addn(e, key, must)
    print('nai', key, cnt, flush=True)
for q in ('نعي حسيني', 'نعي الامام الحسين', 'نعي العباس', 'نعي علي الاكبر', 'نعي القاسم', 'نعي الطفل الرضيع', 'نعي السيدة زينب', 'نعي السيدة الزهراء', 'نعي ام البنين', 'نعي الامام علي', 'نعي الامام الكاظم', 'نعي الامام الحسن', 'نعي مسلم بن عقيل', 'نعاوي حسينية', 'مقتل الامام الحسين'):
    for e in search(q, N): addn(e, '', [])
print('generic nai', cnt, flush=True)
# خطب الجمعة من كربلاء المقدسة: يُشترط «خطبة» و«الجمعة» في العنوان مع كربلاء أو الصحن الحسيني أو العتبة
JUMQ = ['خطبة الجمعة الصحن الحسيني الشريف', 'خطبة صلاة الجمعة كربلاء المقدسة', 'الخطبة الأولى صلاة الجمعة الصحن الحسيني', 'خطبة الجمعة العتبة الحسينية المقدسة', 'خطبة الجمعة كربلاء اليوم', 'صلاة الجمعة الصحن الحسيني الشريف']
def jumok(t):
    return any(w in t for w in ['الصحن الحسيني', 'العتبة الحسينية', 'كربلاء المقدسة', 'الكربلائي', 'الصافي']) and not any(w in t for w in ['هصاوي', 'رزق', 'مسلسل'])
def addj(e):
    global cnt
    vid, t, d = e.get('id'), (e.get('title') or '').strip(), e.get('duration') or 0
    if not vid or len(vid) != 11 or not (300 <= d <= 5400): return
    if 'خطبة' not in t and 'خطبه' not in t: return
    if 'الجمعة' not in t and 'الجمعه' not in t: return
    if not jumok(t): return
    if ('jum', vid) in new: return
    new[('jum', vid)] = {'id': vid, 't': t[:140], 'd': int(d), 's': '', 'c': (e.get('channel') or e.get('uploader') or '')[:60], 'v': e.get('view_count') or 0, 'at': now}
    cnt += 1
for q in JUMQ:
    for e in search(q, N): addj(e)
print('jum', cnt, flush=True)
# القصص والمواعظ: من خطباء الشيعة فقط (يُشترط اسم الخطيب في العنوان)
SPK = [(k, m, names[0]) for k, _, m, names in S if k not in ('sistani', 'modarresi')] + [('ibrahimi', ['جعفر الإبراهيمي', 'جعفر الابراهيمي'], 'الشيخ جعفر الابراهيمي')]
PROPH = ['آدم', 'ادم', 'إدريس', 'ادريس', 'نوح', 'هود', 'صالح', 'إبراهيم', 'ابراهيم', 'لوط', 'إسماعيل', 'اسماعيل', 'إسحاق', 'يعقوب', 'يوسف', 'أيوب', 'ايوب', 'شعيب', 'موسى', 'هارون', 'ذي الكفل', 'داود', 'سليمان', 'إلياس', 'الياس', 'اليسع', 'يونس', 'زكريا', 'يحيى', 'عيسى', 'المسيح', 'الأنبياء', 'الانبياء', 'نبي الله', 'النبي']
IMAMW = ['الإمام', 'الامام', 'أمير المؤمنين', 'امير المؤمنين', 'الزهراء', 'فاطمة', 'أهل البيت', 'اهل البيت', 'العباس', 'زينب', 'الحسين', 'المهدي', 'رسول الله', 'المصطفى']
ULAMA = ['المرجع', 'العلماء', 'العالم', 'آية الله', 'اية الله', 'الخوئي', 'السيستاني', 'بحر العلوم', 'الأنصاري', 'الانصاري', 'المقدس', 'القاضي', 'بهجت', 'السيد محسن الحكيم', 'الصدر', 'الشيرازي', 'كاشف الغطاء', 'الطباطبائي', 'المجلسي', 'الكليني', 'الشيخ المفيد', 'الطوسي', 'العلامة']
def adds(sec, e, key, must, lo, hi):
    global cnt
    vid, t, d = e.get('id'), (e.get('title') or '').strip(), e.get('duration') or 0
    if not vid or len(vid) != 11 or not (lo <= d <= hi) or not any(m in t for m in must): return
    if (sec, vid) in new: return
    new[(sec, vid)] = {'id': vid, 't': t[:140], 'd': int(d), 's': key, 'c': (e.get('channel') or e.get('uploader') or '')[:60], 'v': e.get('view_count') or 0, 'at': now}
    cnt += 1
def story_sec(t):
    if 'قص' not in t and 'حكاية' not in t and 'سيرة' not in t: return None
    imam = any(w in t for w in ('الإمام', 'الامام', 'أمير المؤمنين', 'امير المؤمنين', 'الزهراء', 'أهل البيت', 'اهل البيت', 'العباس', 'زينب', 'المهدي', 'رسول الله', 'النبي محمد', 'المصطفى'))
    if imam: return 'si'
    if 'نبي الله' in t or 'الأنبياء' in t or 'الانبياء' in t or 'النبي' in t or 'مسيح' in t or any(('قصة ' + w) in t or ('سيدنا ' + w) in t for w in PROPH[:-4]): return 'sp'
    if any(w in t.replace('العالمين', '') for w in ULAMA): return 'su'
    return 'sb'
SN = int(os.environ.get('SN', '60'))
for key, must, nm in SPK:
    for q in ('قصة النبي', 'قصص الانبياء', 'قصة الامام', 'قصة العلماء', 'قصة مؤثرة'):
        for e in search(f'{nm} {q}', SN):
            sec = story_sec((e.get('title') or ''))
            if sec: adds(sec, e, key, must, 60, 3600)
    for q in ('موعظة', 'مواعظ', 'الامر بالمعروف والنهي عن المنكر'):
        for e in search(f'{nm} {q}', SN):
            t = e.get('title') or ''
            if 'المعروف' in t or 'المنكر' in t: adds('amr', e, key, must, 30, 3600)
            elif any(w in t for w in ('موعظ', 'مواعظ', 'وعظ', 'عبرة', 'عِبرة')): adds('mw', e, key, must, 30, 3600)
    print('stories', key, cnt, flush=True)
# إعادة تصنيف القصص بقواعد التصنيف الحالية
for key in [k for k in list(new) if k[0] in ('sp', 'si', 'su', 'sb')]:
    v = new.pop(key); sec = story_sec(v['t']) or 'sb'
    if (sec, key[1]) not in new: new[(sec, key[1])] = v
# تنظيف: أبقِ فقط ما يطابق شروط الاسم الحالية
MUST = {k: m for k, _, m, _ in S + P + NAI}
MUST['ibrahimi'] = ['جعفر الإبراهيمي', 'جعفر الابراهيمي']
for key in list(new):
    v = new[key]
    if v.get('s') in MUST and not any(m in v['t'] for m in MUST[v['s']]): del new[key]
    elif any(x in v['t'] for x in ('عدنان إبراهيم', 'عدنان ابراهيم')): del new[key]
    elif any(x in v['t'] for x in ('ردا على', 'رداً على', 'رد على', 'الرد على', 'اللا شيخ', 'يقلل أدبه', 'احذروا', 'أحذروا', 'فضيحة', 'كذب')): del new[key]
    elif key[0] == 'nai' and not naiok(v['t']): del new[key]
    elif key[0] == 'jum' and not jumok(v['t']): del new[key]
    elif key[0] == 'amr' and not any(x in v['t'] for x in ('المنكر', 'الأمر بالمعروف', 'الامر بالمعروف', 'يأمرون بالمعروف', 'وأمر بالمعروف', 'وامر بالمعروف')): del new[key]
# فحص التوفر: تُحذف المقاطع المحذوفة أو الخاصة أو الممنوع تضمينها (تفشل داخل التطبيق). يُفحص كل يوم جزء، الأقدم فحصاً أولاً.
import urllib.request, urllib.error, concurrent.futures as cf
CHK = int(os.environ.get('CHK', '2500'))
def alive(vid):
    u = 'https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://www.youtube.com/watch?v=' + vid)
    for i in range(2):
        try:
            urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=20); return True
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404): return False
            time.sleep(2)
        except Exception: time.sleep(2)
    return None
import urllib.parse
todo = sorted(new, key=lambda k: new[k].get('ck', 0))[:CHK]
gone = 0
with cf.ThreadPoolExecutor(16) as ex:
    for key, ok in zip(todo, ex.map(lambda k: alive(k[1]), todo)):
        if ok is False: del new[key]; gone += 1
        elif ok: new[key]['ck'] = now
print('checked', len(todo), 'removed', gone, flush=True)
res = {'v': 1, 'at': now, 'who': dict([(k, n) for k, n, _, _ in S] + [('ibrahimi', 'الشيخ جعفر الإبراهيمي')] + [(k, n) for k, n, _, _ in NAI]), 'pwho': {k: n for k, n, _, _ in P}, 'tips': [], 'lect': [], 'lat': [], 'mad': [], 'sp': [], 'si': [], 'su': [], 'sb': [], 'mw': [], 'amr': [], 'nai': [], 'jum': []}
for (sec, _), v in new.items(): res[sec].append(v)
for sec in SECS:
    res[sec].sort(key=lambda v: (-v['at'], -v.get('v', 0)))
    res[sec] = res[sec][:6000]
json.dump(_clean_b(res), open('videos.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('total', {k: len(res[k]) for k in SECS}, 'new', cnt)
