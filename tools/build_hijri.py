"""Keeps the app's Hijri date on the calendar of Sayyid al-Sistani's office (followed by the Imam Hussain Holy Shrine).
Daily: reads news reports of the office's month-start announcement (Google News RSS), requires two independent
sources to agree, checks the date is within 2 days of the Umm al-Qura month start, then stores the anchor in hijri.json
and sets news.json → hilal.adj, which every installed app applies automatically (unless the user adjusted by hand)."""
import json, re, os, subprocess, urllib.request, urllib.parse, datetime as dt, email.utils, xml.etree.ElementTree as ET
subprocess.run(['pip', 'install', '-q', 'hijridate==2.3.0'], check=False)
from hijridate import Gregorian
BAG = dt.timezone(dt.timedelta(hours=3))
MONTHS = [(r'المحرّ?م|محرّ?م', 1), (r'صفر', 2), (r'ربيع ال?أول', 3), (r'ربيع ال?(آخر|ثاني)', 4), (r'جمادى ال?(أولى|اولى|أول)', 5),
          (r'جمادى ال?(آخرة|اخرة|ثانية|الآخر)', 6), (r'رجب', 7), (r'شعبان', 8), (r'رمضان', 9), (r'شوّ?ال', 10), (r'ذي القعدة|ذو القعدة', 11), (r'ذي الحجة|ذو الحجة', 12)]
DAYS = {'الاثنين': 0, 'الإثنين': 0, 'الثلاثاء': 1, 'الأربعاء': 2, 'الاربعاء': 2, 'الخميس': 3, 'الجمعة': 4, 'السبت': 5, 'الأحد': 6, 'الاحد': 6}
Q = ['مكتب السيد السيستاني غرة شهر', 'مكتب السيد السيستاني الأول من شهر', 'مكتب السيستاني أول أيام شهر', 'العتبة الحسينية غرة شهر بحسب مكتب السيد السيستاني']
def uq(d): h = Gregorian(d.year, d.month, d.day).to_hijri(); return h.year, h.month, h.day
def month_of(t):
    for pat, m in MONTHS:
        if re.search('شهر ' + pat if m != 9 else pat, t): return m
    return None
def parse(title, pub):
    t = re.sub(r'[\u064B-\u0652\u0640]', '', title)
    if 'السيستاني' not in t or not re.search(r'غرة|غرّة|أول|الأول|اول', t): return None
    m = month_of(t)
    if not m: return None
    # أقرب يوم أسبوع إلى كلمة «أول/غرة»
    k = min([x.start() for x in re.finditer(r'غرة|غرّة|أول|الأول|اول', t)])
    best = None
    for name, wd in DAYS.items():
        for x in re.finditer(name, t):
            dist = abs(x.start() - k)
            if best is None or dist < best[0]: best = (dist, wd)
    pd = pub.astimezone(BAG).date()
    if best:
        for delta in (0, 1, 2, 3, -1):
            d = pd + dt.timedelta(days=delta)
            if d.weekday() == best[1]: return m, d
        return None
    if re.search(r'غداً|غدا|غدٍ', t): return m, pd + dt.timedelta(days=1)
    if 'اليوم' in t: return m, pd
    return None
found = {}
for q in Q:
    u = 'https://news.google.com/rss/search?' + urllib.parse.urlencode({'q': q + ' when:6d', 'hl': 'ar', 'gl': 'IQ', 'ceid': 'IQ:ar'})
    try:
        x = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
        root = ET.fromstring(x)
    except Exception as e:
        print('rss error', q, e); continue
    for it in root.iter('item'):
        title = (it.findtext('title') or '').strip(); src = (it.findtext('source') or '').strip() or title.rsplit(' - ', 1)[-1]
        try: pub = email.utils.parsedate_to_datetime(it.findtext('pubDate'))
        except Exception: continue
        if (dt.datetime.now(dt.timezone.utc) - pub).days > 6: continue
        r = parse(title.rsplit(' - ', 1)[0], pub)
        if r: found.setdefault(r, set()).add(src); print('candidate', r[0], r[1], '|', src, '|', title[:90])
anchors = json.load(open('hijri.json', encoding='utf-8'))['anchors'] if os.path.exists('hijri.json') else []
changed = False
for (m, d), srcs in sorted(found.items(), key=lambda z: z[0][1]):
    if len(srcs) < 2: continue
    # تحقق: قريب من بداية الشهر في أم القرى
    ok = None
    for off in range(-2, 3):
        y2, m2, d2 = uq(d + dt.timedelta(days=off))
        if m2 == m and d2 == 1: ok = (y2, off); break
    if not ok: print('rejected (far from astronomical start)', m, d); continue
    y = ok[0]
    if any(a[0] == y and a[1] == m for a in anchors):
        a = next(a for a in anchors if a[0] == y and a[1] == m)
        if a[2] != d.isoformat(): print('conflict, keeping existing', a, d)
        continue
    anchors.append([y, m, d.isoformat(), sorted(srcs)[:4]]); changed = True; print('NEW ANCHOR', y, m, d, srcs)
anchors.sort(key=lambda a: a[2])
if changed or not os.path.exists('hijri.json'):
    json.dump({'v': 1, 'note': 'أوائل الشهور الهجرية حسب إعلان مكتب السيد السيستاني (المعتمد في العتبة الحسينية المقدسة)', 'anchors': anchors}, open('hijri.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
# الفرق عن أم القرى بحسب أحدث إعلان
if anchors:
    y, m, ds = anchors[-1][:3]; d = dt.date.fromisoformat(ds); adj = None
    for off in range(-2, 3):
        if uq(d + dt.timedelta(days=off))[1:] == (m, 1): adj = off; break
    if adj is not None:
        nj = json.load(open('news.json', encoding='utf-8')); h = nj.get('hilal') or {}
        if h.get('adj') != adj:
            names = ['المحرم', 'صفر', 'ربيع الأول', 'ربيع الآخر', 'جمادى الأولى', 'جمادى الآخرة', 'رجب', 'شعبان', 'رمضان', 'شوال', 'ذي القعدة', 'ذي الحجة']
            nj['hilal'] = {'id': y * 10000 + m * 100 + 1, 'adj': adj, 'note': f'ضُبط التاريخ الهجري حسب إعلان مكتب سماحة السيد السيستاني، المعتمد في العتبة الحسينية المقدسة: أول شهر {names[m-1]} {y} يوم {ds}'}
            json.dump(nj, open('news.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('hilal.adj ->', adj)
        else: print('hilal unchanged', adj)
