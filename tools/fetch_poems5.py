"""Research fetch 5: Hashimiyyat of al-Kumayt and a few named poems from Arabic Wikisource (public domain), raw wikitext for hand review."""
import json, os, time, urllib.parse, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
API = 'https://ar.wikisource.org/w/api.php?format=json&'
def get(q):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(API + q, headers=UA), timeout=60).read())
        except Exception: time.sleep(3)
    return {}
T = set()
for c in ['تصنيف:هاشميات الكميت', 'تصنيف:أبو الأسود الدؤلي', 'تصنيف:أبو طالب']:
    r = get('action=query&list=categorymembers&cmlimit=500&cmtitle=' + urllib.parse.quote(c))
    for m in r.get('query', {}).get('categorymembers', []): T.add(m['title'])
r = get('action=query&list=prefixsearch&pslimit=100&pssearch=' + urllib.parse.quote('هاشميات الكميت'))
for m in r.get('query', {}).get('prefixsearch', []): T.add(m['title'])
for q in ['ألا يا عين ويحك أسعدينا', 'طربت وما شوقا إلى البيض أطرب', 'أنى ومن أين آبك الطرب', 'ألا هل عم في رأيه متأمل']:
    r = get('action=query&list=search&srlimit=3&srsearch=' + urllib.parse.quote(q))
    for m in r.get('query', {}).get('search', []): T.add(m['title'])
T = sorted(T); out = {}
for i in range(0, len(T), 40):
    r = get('action=query&prop=revisions&rvprop=content&rvslots=main&titles=' + urllib.parse.quote('|'.join(T[i:i + 40])))
    for pg in r.get('query', {}).get('pages', {}).values():
        try: out[pg['title']] = pg['revisions'][0]['slots']['main']['*']
        except Exception: pass
os.makedirs('sira', exist_ok=True)
json.dump(out, open('sira/poems_ws5.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(T), list(out)[:80])
