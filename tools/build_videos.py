"""Builds videos.json (tips + lectures) from YouTube search results. Runs daily in GitHub Actions.
Keeps earlier entries, so the catalogue grows over time."""
import json, subprocess, os, time, re
S = [  # key, display name, words that must appear in the title, search names
 ('sistani', 'السيد علي السيستاني', ['السيستاني'], ['السيد السيستاني', 'المرجع السيستاني']),
 ('mayahi', 'الشيخ علي المياحي', ['المياحي'], ['الشيخ علي المياحي']),
 ('hasnawi', 'الشيخ زمان الحسناوي', ['الحسناوي'], ['الشيخ زمان الحسناوي']),
 ('waeli', 'الشيخ أحمد الوائلي', ['الوائلي'], ['الشيخ احمد الوائلي', 'الدكتور احمد الوائلي']),
 ('modarresi', 'آل المدرسي', ['المدرسي'], ['السيد محمد تقي المدرسي', 'السيد هادي المدرسي', 'السيد محمد رضا المدرسي', 'السيد مرتضى المدرسي']),
]
TIPS = ['نصيحة', 'نصائح', 'موعظة', 'مقطع مؤثر', 'shorts']
LECT = ['محاضرة', 'محاضرات', 'مجلس', 'خطبة']
N = int(os.environ.get('N', '120'))
def search(q, n):
    try:
        out = subprocess.run(['yt-dlp', '--flat-playlist', '-J', '--no-warnings', f'ytsearch{n}:{q}'], capture_output=True, text=True, timeout=300).stdout
        return (json.loads(out) or {}).get('entries') or []
    except Exception as e:
        print('ERR', q, e); return []
old = {}
if os.path.exists('videos.json'):
    for sec in ('tips', 'lect'):
        for v in json.load(open('videos.json', encoding='utf-8')).get(sec, []): old[(sec, v['id'])] = v
now = int(time.time()); new = dict(old); cnt = 0
for key, name, must, names in S:
    for sec, words in (('tips', TIPS), ('lect', LECT)):
        for nm in names:
            for w in words[:3] if sec == 'tips' else words[:2]:
                for e in search(f'{nm} {w}', N):
                    vid, t, d = e.get('id'), (e.get('title') or '').strip(), e.get('duration') or 0
                    if not vid or len(vid) != 11 or not any(m in t for m in must): continue
                    if sec == 'tips' and not (15 <= d <= 600): continue
                    if sec == 'lect' and d < 900: continue
                    if (sec, vid) in new: continue
                    new[(sec, vid)] = {'id': vid, 't': t[:140], 'd': int(d), 's': key, 'c': (e.get('channel') or e.get('uploader') or '')[:60], 'v': e.get('view_count') or 0, 'at': now}
                    cnt += 1
        print(key, sec, cnt, flush=True)
res = {'v': 1, 'at': now, 'who': {k: n for k, n, _, _ in S}, 'tips': [], 'lect': []}
for (sec, _), v in new.items(): res[sec].append(v)
for sec in ('tips', 'lect'):
    res[sec].sort(key=lambda v: (-v['at'], -v.get('v', 0)))
    res[sec] = res[sec][:6000]
json.dump(res, open('videos.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('total tips', len(res['tips']), 'lect', len(res['lect']), 'new', cnt)
