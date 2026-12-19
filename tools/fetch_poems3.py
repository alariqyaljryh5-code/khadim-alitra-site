"""Research fetch 3: find more public-domain Ahl al-Bayt poems on Al-Diwan (search + poem pages) and Arabic Wikisource. Raw pages only, for hand review."""
import json, os, re, time, urllib.parse, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
def raw(u):
    err = ''
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf-8', 'replace')
        except Exception as e: err = str(e); time.sleep(2)
    return 'ERR ' + err
Q = ['طربت وما شوقا إلى البيض أطرب', 'من لقلب متيم مستهام', 'أنى ومن أين آبك الطرب', 'لأم عمرو باللوى مربع',
 'كربلا لا زلت كربا وبلا', 'أمامك فانظر أي نهجيك تنهج', 'يا آل بيت رسول الله حبكم', 'يا راكبا قف بالمحصب من منى',
 'يا رسم لا رسمتك ريح زعزع', 'أمفلج ثغرك أم جوهر', 'أنت العلي الذي فوق العلا رفعا', 'خليلي ما أذني لأول عاذل',
 'ألا يا عين ويحك أسعدينا', 'لمن الشمس في قباب قباها', 'إن كان عندك عبرة تجريها', 'الحق مهتضم والدين مخترم',
 'الشريف المرتضى الحسين', 'مهيار الديلمي علي', 'الصاحب بن عباد علي', 'صفي الدين الحلي علي', 'حيدر الحلي الحسين',
 'صالح الكواز', 'هاشم الكعبي', 'محمد سعيد الحبوبي', 'السيد مهدي بحر العلوم', 'ابن حماد العبدي', 'منصور النمري',
 'كشاجم', 'ابن أبي الحديد', 'الكميت بن زيد', 'السيد الحميري', 'دعبل الخزاعي', 'رثاء الحسين', 'كربلاء', 'عاشوراء', 'الطف',
 'أمير المؤمنين علي', 'الزهراء', 'آل محمد', 'الغدير']
out = {'search': {}, 'poems': {}, 'ws': {}}
seen = set()
for q in Q:
    h = raw('https://www.aldiwan.net/search.php?q=' + urllib.parse.quote(q))
    items = []
    for m in re.finditer(r'href="(?:https://www\.aldiwan\.net/)?(poem\d+\.html)"[^>]*>(.*?)</a>', h, re.S):
        t = re.sub(r'<[^>]+>', ' ', m.group(2)); t = re.sub(r'\s+', ' ', t).strip()
        if t and (m.group(1), t) not in items: items.append((m.group(1), t))
    out['search'][q] = items[:30] if items else h[:3000]
    for p, t in items[:3]:
        if p not in seen:
            seen.add(p); out['poems'][p] = raw('https://www.aldiwan.net/' + p); time.sleep(0.7)
    s = raw('https://ar.wikisource.org/w/api.php?action=query&list=search&format=json&srlimit=5&srsearch=' + urllib.parse.quote(q))
    try:
        for r in json.loads(s)['query']['search'][:2]:
            t = r['title']
            if t not in out['ws']: out['ws'][t] = raw('https://ar.wikisource.org/w/index.php?action=raw&title=' + urllib.parse.quote(t))
    except Exception as e: out['ws']['ERR ' + q] = s[:500]
    time.sleep(0.7)
    print(q, len(items), flush=True)
os.makedirs('sira', exist_ok=True)
json.dump(out, open('sira/poems_raw3.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out['poems']), len(out['ws']))
