"""Builds audio.json: religious audio lectures and qasa'id from public podcast feeds (Apple Podcasts directory
search -> the publisher's own RSS feed). Only direct audio enclosures are kept; nothing is re-hosted."""
import json, re, time, urllib.request, urllib.parse, xml.etree.ElementTree as ET, os, sys
UA = {'User-Agent': 'Mozilla/5.0 (KhadimAlitra audio index; +https://alariqyaljryh5-code.github.io/khadim-alitra-site/)'}
DI = re.compile('[\u064B-\u0652\u0670\u0640]')
def norm(t):
    t = DI.sub('', t or ''); t = re.sub('[أإآ]', 'ا', t); t = t.replace('ة', 'ه').replace('ى', 'ي'); return t.lower()
BLOCK = r'صرخي|صرخى|sarkhi|ما ?قبل المهد|اللهياري|allahyari|يهاجم|الخط المرجعي|اليماني|احمد الحسن|حسن فرحان|المالكي|السلفي|ابن تيميه|عثيمين|ابن باز|العريفي|الحويني|محمد حسان|موسيقى|music|remix|ريمكس'
# key, display name, kind (lect|qas), search terms, words that must appear in podcast title/artist (normalized, any)
P = [
 ('waili','الشيخ أحمد الوائلي','lect',['الشيخ احمد الوائلي','الوائلي محاضرات','Ahmad al-Waeli'],['الوائلي','waeli','waili']),
 ('muhajir','الشيخ عبد الحميد المهاجر','lect',['عبد الحميد المهاجر'],['المهاجر','muhajir']),
 ('ibrahimi','الشيخ جعفر الإبراهيمي','lect',['جعفر الابراهيمي'],['الابراهيمي','ibrahimi']),
 ('khabbaz','السيد منير الخباز','lect',['منير الخباز','Munir al-Khabbaz'],['الخباز','khabbaz']),
 ('kadhimi','الشيخ حبيب الكاظمي','lect',['حبيب الكاظمي'],['حبيب الكاظمي','habib']),
 ('kourani','الشيخ علي الكوراني','lect',['علي الكوراني العاملي'],['الكوراني','kourani','korani']),
 ('sanqour','الشيخ محمد صنقور','lect',['محمد صنقور'],['صنقور','sanqoor','sanqour']),
 ('kaabi','الشيخ عبد الزهراء الكعبي','lect',['عبد الزهراء الكعبي','مقتل الكعبي'],['الكعبي','kaabi']),
 ('safi','الشيخ أحمد الصافي (خطب الجمعة)','lect',['خطبة الجمعة كربلاء','العتبة الحسينية','العتبة العباسية'],['العتبه','كربلاء','الجمعه','alkafeel','imamhussain']),
 ('haidari','السيد كمال الحيدري','lect',['كمال الحيدري'],['الحيدري','haydari','haidari']),
 ('hakim','السيد محمد باقر الحكيم','lect',['محمد باقر الحكيم'],['باقر الحكيم']),
 ('lectgen','محاضرات حسينية','lect',['محاضرات حسينية','مجالس حسينية','محاضرات اسلامية شيعية','Shia lectures'],['حسيني','حسينيه','شيعه','shia','اهل البيت','ahlulbayt']),
 ('basim','باسم الكربلائي','qas',['باسم الكربلائي','Basim Karbalaei'],['الكربلائي','karbala']),
 ('jalil','جليل الكربلائي','qas',['جليل الكربلائي'],['جليل']),
 ('akraf','حسين الأكرف','qas',['حسين الاكرف'],['الاكرف','akraf']),
 ('jamri','الملا عطية الجمري','qas',['عطية الجمري'],['الجمري']),
 ('wataniya','الرواديد القدامى','qas',['ياسين الرميثي','وطن النجفي','عبد الرضا النجفي','حمزة الزغير'],['الرميثي','وطن','النجفي','الزغير']),
 ('latmiya','لطميات وقصائد حسينية','qas',['لطميات حسينية','قصائد حسينية','نعي حسيني','latmiyat'],['لطميات','لطميه','قصائد حسينيه','نعي','latmiya','noha','نوحه']),
]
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
out = {'v': 1, 'at': int(time.time()), 'lect': [], 'qas': []}
seen_feed = set(); seen_ep = set(); log = []
for key, name, kind, terms, must in P:
    feeds = []
    for term in terms:
        for c in ('us', 'iq'):
            j = None
            for attempt in range(4):
                try:
                    j = json.loads(get('https://itunes.apple.com/search?' + urllib.parse.urlencode({'media': 'podcast', 'term': term, 'limit': 50, 'country': c}))); break
                except Exception as e:
                    if '429' in str(e) or '403' in str(e): time.sleep(25 * (attempt + 1)); continue
                    log.append(f'search fail {term} {c} {e}'); break
            if j is None:
                log.append(f'search gave up {term} {c}'); continue
            log.append(f'search {term} {c}: {j.get("resultCount", 0)} results, names: ' + ' ; '.join(((r.get('collectionName') or '')[:40]) for r in j.get('results', [])[:6]))
            for r in j.get('results', []):
                f = r.get('feedUrl'); nm = (r.get('collectionName') or '') + ' ' + (r.get('artistName') or '')
                if not f or f in seen_feed: continue
                n = norm(nm)
                if not any(norm(m) in n for m in must): continue
                if re.search(BLOCK, n): log.append('blocked ' + nm); continue
                seen_feed.add(f); feeds.append((f, r.get('collectionName') or '', r.get('artistName') or '', r.get('artworkUrl600') or r.get('artworkUrl100') or ''))
            time.sleep(4.5)
    group = {'k': key, 'n': name, 'pods': []}
    for f, cn, an, art in feeds[:8]:
        try:
            x = ET.fromstring(get(f, 30))
        except Exception as e:
            log.append(f'feed fail {cn} {e}'); continue
        eps = []
        for it in x.iter('item'):
            enc = it.find('enclosure')
            if enc is None: continue
            u = enc.get('url') or ''; ty = enc.get('type') or ''
            if not u.startswith('https://') or not (ty.startswith('audio') or re.search(r'\.(mp3|m4a|aac)(\?|$)', u, re.I)): continue
            t = (it.findtext('title') or '').strip()
            if not t or re.search(BLOCK, norm(t)) or u in seen_ep: continue
            seen_ep.add(u)
            eps.append([t[:160], u, dur(it.findtext('itunes:duration', default='', namespaces=NS)), (it.findtext('pubDate') or '')[:16]])
            if len(eps) >= 150: break
        if eps:
            group['pods'].append({'t': cn[:120], 'a': an[:80], 'img': art, 'feed': f, 'eps': eps})
            log.append(f'ok {key} | {cn} | {an} | {len(eps)}')
    if group['pods']: out[kind].append(group)
json.dump(out, open('audio.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
open('audio_log.txt', 'w', encoding='utf-8').write('\n'.join(log))
print('\n'.join(log[-200:]))
print('lect groups', len(out['lect']), 'qas groups', len(out['qas']), 'episodes', len(seen_ep))
