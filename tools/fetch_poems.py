"""Research fetch: classical Husayni poems from Arabic Wikisource (public domain texts) and candidate recordings on Internet Archive.
Writes raw material to sira/poems_raw.json for hand review; nothing is published from here."""
import json, os, time, urllib.parse, urllib.request
UA = {'User-Agent': 'khadim-alitra-research/1.0 (noreply@anthropic.com)'}
def get(url, t=40):
    for i in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t).read().decode('utf-8'))
        except Exception: time.sleep(2)
    return {}
WS = 'https://ar.wikisource.org/w/api.php?'
def ws_search(q, n=5):
    r = get(WS + urllib.parse.urlencode({'action': 'query', 'list': 'search', 'srsearch': q, 'srlimit': n, 'format': 'json'}))
    return [x['title'] for x in (r.get('query') or {}).get('search') or []]
def ws_text(title):
    r = get(WS + urllib.parse.urlencode({'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main', 'titles': title, 'format': 'json', 'formatversion': 2}))
    try: return r['query']['pages'][0]['revisions'][0]['slots']['main']['content']
    except Exception: return ''
POEMS = {
 'dibil': ['"مدارس آيات خلت من تلاوة"', 'تائية دعبل'],
 'kumayt': ['"طربت وما شوقا إلى البيض أطرب"', 'الهاشميات الكميت'],
 'himyari_ayn': ['"لأم عمرو باللوى مربع"', 'عينية الحميري'],
 'himyari_jadath': ['"أمرر على جدث الحسين"', 'جدث الحسين الحميري'],
 'radi': ['"كربلا لا زلت كربا وبلا"', 'الشريف الرضي كربلاء'],
 'abufiras': ['"الحق مهتضم والدين مخترم"', 'الشافية أبو فراس'],
 'farazdaq': ['"هذا الذي تعرف البطحاء وطأته"', 'ميمية الفرزدق'],
 'arandas': ['"طوايا نظامي في الزمان لها نشر"', 'ابن العرندس'],
 'jhilli': ['"وجه الصباح علي ليل مظلم"', 'جعفر الحلي'],
 'hhilli': ['حيدر الحلي الحسين', 'حيدر الحلي'],
 'mihyar': ['مهيار الديلمي الحسين', 'مهيار الديلمي'],
 'kawaz': ['صالح الكواز', 'الكواز الحلي'],
 'kabi': ['هاشم الكعبي', 'الكعبي الحسين'],
 'bishr': ['"يا أهل يثرب لا مقام لكم بها"', 'بشر بن حذلم'],
 'ummbanin': ['"لا تدعوني ويك أم البنين"', 'أم البنين رثاء'],
 'murtada': ['الشريف المرتضى الحسين', 'الشريف المرتضى'],
 'mahyar2': ['"أبكيك لو نقع الغليل بكائي"', 'الشريف الرضي رثاء الحسين'],
}
out = {'ws': {}, 'ia': {}}
for k, qs in POEMS.items():
    seen = set(); res = []
    for q in qs:
        for t in ws_search(q):
            if t in seen: continue
            seen.add(t); txt = ws_text(t)
            res.append({'q': q, 'title': t, 'len': len(txt), 'text': txt[:60000]})
            time.sleep(.3)
    out['ws'][k] = res
    print(k, [(r['title'], r['len']) for r in res], flush=True)
def ia(q, rows=25):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'({q}) AND mediatype:audio', 'fl[]': ['identifier', 'title', 'creator', 'downloads', 'date'], 'rows': rows, 'sort[]': 'downloads desc', 'output': 'json'}, doseq=True)
    return (get(u).get('response') or {}).get('docs') or []
def files(ident):
    m = get('https://archive.org/metadata/' + urllib.parse.quote(ident))
    def d(x):
        try: return float(x or 0)
        except Exception:
            try: p = [float(v) for v in str(x).split(':')]; return sum(v * 60 ** i for i, v in enumerate(reversed(p)))
            except Exception: return 0
    return [{'name': f['name'], 'title': f.get('title') or '', 'len': int(d(f.get('length')))} for f in (m.get('files') or []) if f['name'].lower().endswith('.mp3') and f.get('source') == 'original'][:300], (m.get('metadata') or {})
IAQ = ['نعي', 'نعي حسيني', 'نعي الحسين', 'نعي العباس', 'نعي القاسم', 'نعي علي الاكبر', 'نعي الزهراء', 'نعاوي', 'نعي الشيخ', 'ملا نعي', 'ابوذية حسينية', 'ابوذيات', 'مقتل الحسين عبد الزهراء الكعبي', 'عبد الزهراء الكعبي',
       'تائية دعبل', 'قصيدة دعبل الخزاعي', 'هاشميات الكميت', 'جعفر الحلي قصيدة', 'حيدر الحلي قصيدة', 'الشريف الرضي كربلا', 'ابن العرندس', 'قصيدة الفرزدق', 'الشافية ابي فراس', 'قصائد حسينية فصحى', 'شعر حسيني فصيح', 'قصيدة عينية الحميري']
for q in IAQ:
    docs = ia(q); out['ia'][q] = []
    for x in docs[:14]:
        fl, md = files(x['identifier'])
        if not fl: continue
        out['ia'][q].append({'id': x['identifier'], 'title': str(x.get('title'))[:120], 'creator': str(x.get('creator'))[:80], 'dl': x.get('downloads'), 'date': str(md.get('date') or ''), 'desc': str(md.get('description') or '')[:400], 'files': fl[:120]})
    print('IA', q, len(out['ia'][q]), flush=True)
os.makedirs('sira', exist_ok=True)
json.dump(out, open('sira/poems_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('done')
