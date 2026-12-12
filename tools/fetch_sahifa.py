"""Downloads the Arabic text of al-Sahifa al-Sajjadiyya from ar.wikisource (page 2828) as raw wikitext."""
import json, urllib.request
u = 'https://ar.wikisource.org/w/api.php?action=parse&pageid=2828&prop=wikitext&format=json&formatversion=2'
r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'khadim-alitra/1.0 (texts)'}), timeout=60)
d = json.loads(r.read().decode('utf-8'))
open('sahifa.wikitext', 'w', encoding='utf-8').write(d['parse']['wikitext'])
print(len(d['parse']['wikitext']))
