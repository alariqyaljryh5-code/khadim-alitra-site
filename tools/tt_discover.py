"""Find official TikTok accounts linked from shrine sites and from scholars' YouTube channels, then test fetching each.
Output is reviewed by hand before anything is added to the app."""
import json, re, subprocess, urllib.request, collections
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
RX=re.compile(r'tiktok\.com/@([A-Za-z0-9_.]{2,40})')
found=collections.defaultdict(set)
SITES=['https://imamhussain.org/arabic','https://imamhussain.org','https://alkafeel.net/','https://www.imamali.net/','https://aljawadain.org/','https://www.sistani.org/arabic/','https://karbala.tv/','https://www.al-askarian.org/']
for u in SITES:
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf-8','ignore')
        for m in RX.findall(h): found[m.lower()].add(u)
        print('site',u,len(h),sorted(set(RX.findall(h))),flush=True)
    except Exception as e: print('site ERR',u,e,flush=True)
def yj(args,timeout=300):
    try: return json.loads(subprocess.run(['yt-dlp','--no-warnings','-J']+args,capture_output=True,text=True,timeout=timeout).stdout or 'null')
    except Exception as e: print('yt ERR',args[-1],e); return None
NAMES=['مكتب السيد السيستاني','الشيخ علي المياحي','الشيخ زمان الحسناوي','الشيخ احمد الوائلي','السيد محمد تقي المدرسي','السيد اكرم الموسوي','الشيخ صلاح الطفيلي','الشيخ حازم الغراوي','الشيخ فاضل الصفار','السيد جعفر مروج','السيد محمد سلمان الربيعي','السيد محمد الصافي','الشيخ عبد المهدي الكربلائي','السيد بهاء الموسوي','الشيخ مصطفى الانصاري','العتبة الحسينية المقدسة','العتبة العباسية المقدسة','العتبة العلوية المقدسة','قناة كربلاء الفضائية','باسم الكربلائي','محمد الحلفي','عمار الكناني']
chans={}
for n in NAMES:
    r=yj(['--flat-playlist',f'ytsearch5:{n}'])
    for e in (r or {}).get('entries') or []:
        cu=e.get('channel_url') or (('https://www.youtube.com/channel/'+e['channel_id']) if e.get('channel_id') else None)
        if cu and cu not in chans: chans[cu]=(n,e.get('channel') or '')
print('channels',len(chans),flush=True)
for cu,(n,cn) in list(chans.items())[:110]:
    r=yj(['--flat-playlist','--playlist-items','0',cu],120)
    d=((r or {}).get('description') or '')
    for m in RX.findall(d): found[m.lower()].add('yt:'+cn+' | '+n)
res={}
for h,src in found.items():
    r=yj(['--flat-playlist','--playlist-items','1:12',f'https://www.tiktok.com/@{h}'],180)
    ents=(r or {}).get('entries') or []
    res[h]={'src':sorted(src),'n':len(ents),'name':(r or {}).get('title') or (r or {}).get('uploader'),'sample':[(e.get('title') or e.get('description') or '')[:120] for e in ents[:6]],'keys':sorted(ents[0].keys()) if ents else []}
    print('tt',h,len(ents),flush=True)
json.dump(res,open('tt_discover.json','w'),ensure_ascii=False,indent=1)
