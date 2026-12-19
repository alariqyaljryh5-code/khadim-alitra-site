"""Discovery only: file lists of shortlisted Internet Archive items, for hand review."""
import json, time, urllib.parse, urllib.request
UA = {'User-Agent': 'khadim-alitra-audio/2.1'}
def get(url):
    for i in range(3):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8'))
        except Exception: time.sleep(2)
    return {}
def d(x):
    try: return float(x or 0)
    except Exception:
        try: p = [float(v) for v in str(x).split(':')]; return sum(v * 60 ** i for i, v in enumerate(reversed(p)))
        except Exception: return 0
IDS = ['duas_arabic_audio_mp3', 'ziyaraat_arabic_audio', 'AbadarAlhalwaji', 'ziyara-22', 'latom94', 'fatimacity530_gmail_11', 'na_300', 'na_436', 'na_13', 'azabahrain',
       '20200827_20200827_1959', 'BasimAlKarbalaiDahab-2010', 'muhajer_khataba1', '20200816_20200816_1233', 'l-.-2024-mp-3-160-k', 'jalalrashid192_gmail_02', 'elrohani-falak_live_201405',
       'madadyaali7_gmail_20160910_0856', '1439143_201709', 'alameeer'] + ['doua%d' % i for i in range(1, 60)] + ['ziyara-%d' % i for i in range(1, 40)]
for ident in IDS:
    m = get('https://archive.org/metadata/' + urllib.parse.quote(ident))
    if not m.get('files'): continue
    md = m.get('metadata') or {}
    fl = sorted([f for f in m['files'] if f['name'].lower().endswith('.mp3') and f.get('source') == 'original'], key=lambda f: f['name'])
    print(f"\n=== {ident} | {md.get('title')} | {md.get('creator')} | n={len(fl)}")
    for f in fl[:400]:
        print(f"  {f['name'][:90]} | {(f.get('title') or '')[:50]} | {int(d(f.get('length')))//60}m")
for q in ['creator:(اباذر الحلواجي)', 'title:(الحلواجي)', 'title:(أباذر)', 'creator:(Sipah-e-Masoomeen)', 'title:(ميثم التمار)', 'title:(الوائلي)', 'title:(دعاء) AND creator:(الحلواجي)', 'subject:(shia) AND title:(دعاء)', 'subject:(شيعة)', 'title:(زيارة) AND language:(ara)']:
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': f'({q}) AND mediatype:audio', 'fl[]': ['identifier', 'title', 'creator', 'downloads'], 'rows': 40, 'sort[]': 'downloads desc', 'output': 'json'}, doseq=True)
    print('\n### search', q)
    for x in (get(u).get('response') or {}).get('docs') or []:
        t = x.get('title'); c = x.get('creator')
        print(f"  {x['identifier']} | {str(t)[:70]} | {str(c)[:30]} | {x.get('downloads')}")
