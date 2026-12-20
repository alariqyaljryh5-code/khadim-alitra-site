"""One-off: find official 24/7 live streams of the holy shrines on YouTube."""
import json, subprocess, os
subprocess.run(['pip', 'install', '-q', 'yt-dlp'], check=False)
Q = ['بث مباشر حرم الامام الحسين', 'البث المباشر العتبة الحسينية المقدسة', 'بث مباشر العتبة العباسية المقدسة', 'بث مباشر حرم ابي الفضل العباس',
     'بث مباشر حرم الامام علي النجف', 'البث المباشر العتبة العلوية المقدسة', 'بث مباشر العتبة الكاظمية المقدسة', 'بث مباشر العتبة العسكرية سامراء',
     'Imam Hussain shrine live', 'Imam Ali shrine live Najaf', 'حرم الامام الرضا بث مباشر', 'بث مباشر حرم السيدة زينب']
os.makedirs('sira', exist_ok=True); out = []
for q in Q:
    r = subprocess.run(['yt-dlp', '-J', '--flat-playlist', '--no-warnings', f'ytsearch25:{q}', '--extractor-args', 'youtubetab:approximate_date'], capture_output=True, text=True, timeout=300).stdout
    try: es = (json.loads(r) or {}).get('entries') or []
    except Exception: es = []
    for e in es:
        out.append({'q': q, 'id': e.get('id'), 't': e.get('title'), 'ch': e.get('channel'), 'cid': e.get('channel_id'), 'live': e.get('live_status'), 'dur': e.get('duration')})
chs = {}
for e in out:
    if e['cid']: chs.setdefault(e['cid'], [e['ch'], 0, 0]); chs[e['cid']][1] += 1; chs[e['cid']][2] += 1 if e['live'] == 'is_live' else 0
# for channels that look official, check their /live page
for cid, (name, n, lv) in sorted(chs.items(), key=lambda z: -z[1][1])[:40]:
    r = subprocess.run(['yt-dlp', '-J', '--no-warnings', '--skip-download', f'https://www.youtube.com/channel/{cid}/live'], capture_output=True, text=True, timeout=120).stdout
    try: j = json.loads(r); chs[cid].append({'id': j.get('id'), 't': j.get('title'), 'live': j.get('live_status'), 'subs': j.get('channel_follower_count')})
    except Exception: chs[cid].append(None)
json.dump({'search': out, 'channels': chs}, open('sira/live.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), len(chs))
