"""Builds videos.json (tips + lectures) from YouTube search results. Runs daily in GitHub Actions.
Keeps earlier entries, so the catalogue grows over time."""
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
 ('ansari', 'عن الشيخ مرتضى الأنصاري (قده)', ['مرتضى الأنصاري', 'مرتضى الانصاري'], ['الشيخ مرتضى الانصاري']),
]
TIPS = ['نصيحة', 'نصائح', 'موعظة', 'مقطع مؤثر', 'shorts']
LECT = ['محاضرة', 'محاضرات', 'مجلس', 'خطبة']
N = int(os.environ.get('N', '120'))
def search(q, n):
    try:
        out = subprocess.run(['yt-dlp', '--flat-playlist', '-J', '--no-warnings', f'ytsearch{n}:{q}'], capture_output=True, text=True, timeout=300).stdout
        return (json.loads(out) or {}).get('entries') or []
    except Exception as e:
        print('ERR', q, e); return []
old = {}
if os.path.exists('videos.json'):
    for sec in ('tips', 'lect', 'lat', 'mad'):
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
# تنظيف: أبقِ فقط ما يطابق شروط الاسم الحالية
MUST = {k: m for k, _, m, _ in S + P}
for key in list(new):
    v = new[key]
    if v.get('s') in MUST and not any(m in v['t'] for m in MUST[v['s']]): del new[key]
    elif any(x in v['t'] for x in ('عدنان إبراهيم', 'عدنان ابراهيم')): del new[key]
res = {'v': 1, 'at': now, 'who': {k: n for k, n, _, _ in S}, 'pwho': {k: n for k, n, _, _ in P}, 'tips': [], 'lect': [], 'lat': [], 'mad': []}
for (sec, _), v in new.items(): res[sec].append(v)
for sec in ('tips', 'lect', 'lat', 'mad'):
    res[sec].sort(key=lambda v: (-v['at'], -v.get('v', 0)))
    res[sec] = res[sec][:6000]
json.dump(res, open('videos.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('total', {k: len(res[k]) for k in ('tips', 'lect', 'lat', 'mad')}, 'new', cnt)
