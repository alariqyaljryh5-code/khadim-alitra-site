"""Builds live.json: current 24/7 live streams from the official channels of the holy shrines.
Live video ids change when a stream restarts, so this runs several times a day."""
import json, subprocess, os, time
CH = [  # key, display name, official channel ids (first match wins), search queries
 ('husain', 'كربلاء: الحرمان الحسيني والعباسي', ['UCFHL7Ku2fj2FcMW1n6ILrhw', 'UCI4gZRGRdfnfPajdxs8QtPQ'], ['بث مباشر العتبة العباسية المقدسة', 'بث مباشر من العتبة الحسينية والعباسية', 'Karbala TV Live Stream']),
 ('najaf', 'النجف: حرم أمير المؤمنين', ['UCiE5ev_voWCwuIKfc0k2hOA', 'UCi4CSgJk3i_slWnWG9Y14qA'], ['العتبة العلوية المقدسة البث المباشر', 'بث مباشر حرم الامام علي النجف']),
 ('askari', 'سامراء: حرم العسكريين', ['UCVHMwTQ7lsfqCzTzCVsW69A'], ['العتبة العسكرية المقدسة بث مباشر']),
 ('rida', 'مشهد: حرم الإمام الرضا', ['UCJh5-9X-aV5KBgQpYTE-IXw'], ['بث مباشر من العتبة الرضوية المقدسة', 'IMAM REZA TV live']),
]
NAMES = {'UCFHL7Ku2fj2FcMW1n6ILrhw': 'العتبة العباسية المقدسة', 'UCI4gZRGRdfnfPajdxs8QtPQ': 'قناة كربلاء الفضائية (العتبة الحسينية)', 'UCiE5ev_voWCwuIKfc0k2hOA': 'العتبة العلوية المقدسة',
         'UCi4CSgJk3i_slWnWG9Y14qA': 'فضائية العتبة العلوية المقدسة', 'UCVHMwTQ7lsfqCzTzCVsW69A': 'العتبة العسكرية المقدسة', 'UCJh5-9X-aV5KBgQpYTE-IXw': 'قناة الإمام الرضا العالمية'}
def search(q):
    try:
        r = subprocess.run(['yt-dlp', '-J', '--flat-playlist', '--no-warnings', f'ytsearch30:{q}'], capture_output=True, text=True, timeout=240).stdout
        return (json.loads(r) or {}).get('entries') or []
    except Exception as e:
        print('ERR', q, e); return []
old = {}
if os.path.exists('live.json'):
    for i in json.load(open('live.json', encoding='utf-8')).get('items', []): old[i['k']] = i
items = []
for k, name, cids, qs in CH:
    found = {}
    for q in qs:
        for e in search(q):
            if e.get('live_status') == 'is_live' and e.get('channel_id') in cids and e.get('channel_id') not in found:
                found[e['channel_id']] = e
    best = next((found[c] for c in cids if c in found), None)
    if best:
        items.append({'k': k, 'n': name, 'id': best['id'], 'cid': best['channel_id'], 'ch': NAMES.get(best['channel_id'], best.get('channel') or ''), 'at': int(time.time())})
    elif k in old and time.time() - old[k].get('at', 0) < 3 * 86400:
        items.append(old[k])  # keep yesterday's stream for a while if search missed it
    print(k, best and best['id'])
json.dump({'v': 1, 'items': items}, open('live.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
