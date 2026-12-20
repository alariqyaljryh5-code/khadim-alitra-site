"""Find the narration of the 99 names of God in al-Saduq's al-Tawhid via thaqalayn API (raw)."""
import json, os, urllib.request, urllib.parse
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
def raw(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode('utf-8', 'replace')
    except Exception as e: return 'ERR ' + str(e)
out = {}
books = json.loads(raw('https://www.thaqalayn-api.net/api/v2/allbooks'))
out['books'] = [(b['bookId'], b.get('idRangeMin'), b.get('idRangeMax'), b.get('BookName') or b.get('bookName')) for b in books]
tid = [b['bookId'] for b in books if 'Tawhid' in b['bookId']]
out['tid'] = tid
for q in ['تسعة وتسعين اسما', 'تسعة وتسعين', 'ninety-nine names']:
    out['q:' + q] = raw('https://www.thaqalayn-api.net/api/v2/query?q=' + urllib.parse.quote(q))[:200000]
H = []
if tid:
    mx = [b for b in books if b['bookId'] == tid[0]][0].get('idRangeMax') or 600
    for i in range(1, min(int(mx), 600) + 1):
        s = raw(f'https://www.thaqalayn-api.net/api/v2/{tid[0]}/{i}')
        if 'تسعة وتسعين' in s or 'تِسْعَةً وَتِسْعِينَ' in s or 'تِسْعَةٌ وَتِسْعُونَ' in s or 'ninety' in s.lower(): H.append(s)
out['hits'] = H
os.makedirs('sira', exist_ok=True)
json.dump(out, open('sira/asma.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(tid, len(H))
