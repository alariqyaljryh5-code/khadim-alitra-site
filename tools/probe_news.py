"""Probe sources for the daily newspaper: thaqalayn API (hadith) and sistani.org Q&A (structure only)."""
import json, os, re, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
def raw(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf-8', 'replace')
    except Exception as e: return 'ERR ' + str(e)
out = {}
for u in ['https://www.thaqalayn-api.net/api/v2/allbooks', 'https://www.thaqalayn-api.net/api/v2/Al-Kafi-Volume-2-Kulayni/1',
          'https://www.sistani.org/arabic/qa/', 'https://www.sistani.org/arabic/qa/0105/', 'https://www.sistani.org/arabic/qa/0143/']:
    out[u] = raw(u)
os.makedirs('sira', exist_ok=True)
json.dump(out, open('sira/probe_news.json', 'w', encoding='utf-8'), ensure_ascii=False)
for k, v in out.items(): print(k, len(v), v[:200].replace('\n', ' '))
