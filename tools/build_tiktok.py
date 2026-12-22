"""Builds tiktok.json from the TikTok accounts the app owner approved. Runs daily; keeps earlier entries.
Each clip is sorted into the app's sections by its words, and clips with blocked words are left out."""
import json, subprocess, os, time, re
ACC=[  # handle, display name, default section(s)
 ('imamhussainorg','العتبة الحسينية المقدسة',['ahl']),
 ('aljawadaintv','قناة الجوادين: العتبة الكاظمية المقدسة',['ahl']),
 ('h_320_h','أولياء النعم',['mawiza']),
]
KW={
 'quran':['قرآن','القرآن','تلاوة','سورة','آية','ختمة','مصحف','ترتيل'],
 'dua':['دعاء','زيارة','مناجاة','كميل','الندبة','العهد','الصحيفة','مفاتيح الجنان','ذكر','تسبيح','صلوات','المراسم العبادية'],
 'poem':['قصيدة','لطمية','رادود','شعر','مدح','مديح','نعي','موكب عزاء','موكب','مواليد','أنشودة','انشودة'],
 'fiqh':['حكم','أحكام','احكام','فتوى','استفتاء','الوضوء','الصلاة','الصوم','الخمس','الزكاة','الطهارة','الحلال','الحرام','مسألة'],
 'story':['قصة','حكاية','كرامة','معجزة','رؤيا','حادثة','واقعة'],
 'mawiza':['موعظة','نصيحة','أخلاق','اخلاق','توبة','النفس','الصبر','القدوة','النجاح','الشباب','الأسرة','الاسرة','تربية','محاضرة','الشيخ','السيد'],
 'ahl':['الإمام','الامام','الحسين','العباس','الزهراء','فاطمة','علي','المهدي','الظهور','أهل البيت','اهل البيت','العتبة','الضريح','ولادة','استشهاد','شهادة','الأربعين','الاربعين','كربلاء','محرم','عاشوراء'],
}
BLOCK=['صرخي','صرخى','ما قبل المهد','اللهياري','خيانة المرجع','يهاجم السيستاني','تركت التشيع','وليد إسماعيل','يخطئ','أخطأ','اخطأ','أخطاء','اخطاء','يتهجم','هجوم على','شبهة','شبهات','كذاب','ستوريات','ستوري','حالات واتساب','حالات واتس','حالات','كرومات','شاشه سوداء','شاشة سوداء','بدون حقوق','💔','فراق','حزينه','الاحباب','الأحباب','حبيبي','اعلان','الإعلان','الاعلان','تصاميم','تصميم','رد على','الرد على','فضيحة','يفضح','ترند','تحدي','ريمكس','remix','مقلب','ضحك','سياسي','انتخابات','مصر','وهابي','الوهابية','النواصب','ناصبي','لعن','يلعن','سب ']
def cats(t,dflt):
    c=[k for k,ws in KW.items() if any(w in t for w in ws)]
    if 'mawiza' in c and len(c)>1 and all(w not in t for w in ['موعظة','نصيحة','أخلاق','اخلاق','توبة']): c.remove('mawiza')
    return c or dflt
old={}
if os.path.exists('tiktok.json'):
    for v in json.load(open('tiktok.json',encoding='utf-8')).get('vids',[]): old[('yt:'+v['id']) if v.get('p')=='yt' else v['id']]=v
now=int(time.time());N=int(os.environ.get('N','80'))
for h,name,dflt in ACC:
    try:
        r=json.loads(subprocess.run(['yt-dlp','--no-warnings','-J','--flat-playlist','--playlist-items',f'1:{N}',f'https://www.tiktok.com/@{h}'],capture_output=True,text=True,timeout=900).stdout or 'null')
    except Exception as e: print('ERR',h,e); continue
    ents=(r or {}).get('entries') or []; add=0
    for e in ents:
        vid=str(e.get('id') or '');t=re.sub(r'\s+',' ',(e.get('title') or e.get('description') or '')).strip()
        if not re.fullmatch(r'\d{8,25}',vid) or len(t)<6: continue
        if any(b in t for b in BLOCK): continue
        d=e.get('duration') or 0
        if d and d>600: continue
        t=re.sub(r'(\s*#\S+)+\s*$','',t).strip()[:160]
        v=old.get(vid,{'at':now});v.update({'id':vid,'t':t,'a':h,'n':name,'c':cats(t,dflt),'ts':e.get('timestamp') or v.get('ts') or 0,'d':int(d or 0)})
        old[vid]=v;add+=1
    print(h,len(ents),add,flush=True)
# مقاطع من الوسوم: تُعرض بمشغّل تيك توك الرسمي مع اسم صاحبها، ولا يُنزَّل منها شيء.
TAGS=[('تلاوة_خاشعة',['quran']),('قرآن_كريم',['quran']),('تلاوة_قرآن',['quran']),('دعاء_كميل',['dua']),('زيارة_عاشوراء',['dua']),('دعاء_الفرج',['dua']),('مناجاة',['dua']),
 ('الامام_الحسين',['ahl']),('اهل_البيت',['ahl']),('الامام_علي',['ahl']),('ابا_الفضل_العباس',['ahl']),('السيدة_الزهراء',['ahl']),
 ('لطميات',['poem']),('قصائد_حسينية',['poem']),('باسم_الكربلائي',['poem']),('مواعظ',['mawiza']),('محاضرات_دينية',['mawiza']),('الشيخ_علي_المياحي',['mawiza']),('الشيخ_زمان_الحسناوي',['mawiza']),
 ('استفتاءات',['fiqh']),('السيد_السيستاني',['fiqh']),('احكام_شرعية',['fiqh']),('قصص_اهل_البيت',['story']),('قصص_دينية',['story'])]
TRUST=['السيستاني','المياحي','الحسناوي','الوائلي','المدرسي','الموسوي','الطفيلي','الغراوي','الصفار','مروج','الربيعي','الصافي','الكربلائي','الأنصاري','الانصاري','العتبة','عبد الباسط','عبدالباسط','المنشاوي','الحصري','ميثم التمار','الحلفي','الكناني','بوحمد','الخاقاني','الفريجي']
MINV=int(os.environ.get('MINV','20000'));tagrep={}
for tag,dflt in TAGS:
    try:
        r=json.loads(subprocess.run(['yt-dlp','--no-warnings','-J','--flat-playlist','--playlist-items','1:60',f'https://www.tiktok.com/tag/{tag}'],capture_output=True,text=True,timeout=600).stdout or 'null')
    except Exception as e: print('ERR tag',tag,e); continue
    ents=[e for e in ((r or {}).get('entries') or []) if isinstance(e,dict)];add=0
    for e in ents:
        vid=str(e.get('id') or '');t=re.sub(r'\s+',' ',(e.get('title') or e.get('description') or '')).strip()
        if not re.fullmatch(r'\d{8,25}',vid) or len(t)<6 or vid in old: continue
        if any(b in t for b in BLOCK): continue
        if (e.get('view_count') or 0)<MINV: continue
        d=e.get('duration') or 0
        if d and (d>600 or d<8): continue
        trusted=any(w in t for w in TRUST)
        c=cats(t,dflt)
        if 'fiqh' in c and not trusted: c=[x for x in c if x!='fiqh']
        if dflt==['fiqh'] and not trusted: continue
        if not c: continue
        up=(e.get('uploader') or e.get('channel') or '')[:60]
        t=re.sub(r'(\s*#\S+)+\s*$','',t).strip()[:160] or t[:160]
        old[vid]={'id':vid,'t':t,'a':up,'n':'@'+up if up else '','c':c,'ts':e.get('timestamp') or 0,'d':int(d or 0),'at':now,'src':'tag','vw':e.get('view_count') or 0}
        add+=1
    tagrep[tag]=(len(ents),add);print('tag',tag,len(ents),add,flush=True)
# مقاطع يوتيوب القصيرة (Shorts): بحث بأسماء القرّاء والمشايخ الموثوقين، تُعرض بمشغّل يوتيوب الرسمي.
YQ=[('quran',['سورة الرحمن تلاوة shorts','سورة يس تلاوة shorts','آيات مؤثرة تلاوة shorts','تلاوة هادئة قبل النوم shorts','سورة الملك تلاوة shorts','تلاوة خاشعة shorts','عبد الباسط عبد الصمد تلاوة shorts','المنشاوي تلاوة shorts','الحصري تلاوة shorts','ميثم التمار تلاوة','تلاوة قرآن مؤثرة shorts'],['تلاوة','سورة','قرآن','القرآن','آية','ترتيل']),
 ('dua',['دعاء كميل shorts','زيارة عاشوراء shorts','مناجاة اهل البيت shorts','دعاء الفرج shorts','دعاء العهد shorts'],['دعاء','زيارة','مناجاة','كميل','العهد','الفرج']),
 ('fiqh',['السيد السيستاني استفتاء shorts','حكم شرعي السيد السيستاني','استفتاءات السيد السيستاني'],['السيستاني']),
 ('mawiza',['الشيخ علي المياحي shorts','الشيخ زمان الحسناوي shorts','الشيخ احمد الوائلي shorts','السيد محمد الصافي موعظة','الشيخ عبد المهدي الكربلائي موعظة','الشيخ حازم الغراوي shorts','السيد اكرم الموسوي shorts'],['المياحي','الحسناوي','الوائلي','الصافي','الكربلائي','الغراوي','الموسوي']),
 ('poem',['باسم الكربلائي shorts','محمد الحلفي shorts','عمار الكناني shorts','قصيدة حسينية shorts'],['الكربلائي','الحلفي','الكناني','قصيدة','لطمية']),
 ('story',['قصص اهل البيت shorts','قصة مؤثرة اهل البيت'],['قصة','قصص']),
 ('ahl',['الامام الحسين shorts','العتبة الحسينية shorts','العتبة العباسية shorts','الامام علي shorts'],['الحسين','العباس','علي','الزهراء','العتبة','المهدي'])]
YMIN=int(os.environ.get('YMIN','10000'));yrep={}
for cat,qs,must in YQ:
    add=0
    for q in qs:
        try: r=json.loads(subprocess.run(['yt-dlp','--no-warnings','-J','--flat-playlist',f'ytsearch60:{q}'],capture_output=True,text=True,timeout=300).stdout or 'null')
        except Exception as e: print('ERR yt',q,e); continue
        for e in [e for e in ((r or {}).get('entries') or []) if isinstance(e,dict)]:
            vid=str(e.get('id') or '');t=re.sub(r'\s+',' ',e.get('title') or '').strip();d=e.get('duration') or 0
            key='yt:'+vid
            if len(vid)!=11 or key in old or not t: continue
            if not (8<=d<=180) or (e.get('view_count') or 0)<YMIN: continue
            if not any(m in t for m in must) or any(b in t for b in BLOCK): continue
            c=cats(t,[cat])
            if cat not in c: c=[cat]+c
            if 'fiqh' in c and 'السيستاني' not in t: c=[x for x in c if x!='fiqh']
            ch=(e.get('channel') or e.get('uploader') or '')[:60]
            old[key]={'id':vid,'p':'yt','t':t[:160],'a':ch,'n':ch,'c':c,'ts':e.get('timestamp') or 0,'d':int(d),'at':now,'vw':e.get('view_count') or 0}
            add+=1
    yrep[cat]=add;print('yt',cat,add,flush=True)
# اقتراحات المستخدمين من داخل التطبيق: تُجمع للمراجعة فقط ولا تُنشر تلقائياً.
pend={}
if os.path.exists('tiktok_pending.json'):
    try: pend=json.load(open('tiktok_pending.json',encoding='utf-8'))
    except Exception: pend={}
try:
    import urllib.request
    raw=urllib.request.urlopen('https://ntfy.sh/khadim-alitra-clip-9d41c7e2a6/json?poll=1&since=14d',timeout=30).read().decode('utf-8','ignore')
    for ln in raw.splitlines():
        try: m=json.loads(ln)
        except Exception: continue
        for u in re.findall(r'https?://\S+',m.get('message') or ''):
            if re.search(r'(tiktok\.com|youtube\.com|youtu\.be)',u) and u not in pend: pend[u]={'at':m.get('time'),'note':(m.get('message') or '')[:200]}
except Exception as e: print('pending ERR',e)
json.dump(pend,open('tiktok_pending.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('pending',len(pend))
old={k:v for k,v in old.items() if not any(b in (v.get('t') or '')+' '+(v.get('n') or '') for b in BLOCK)}
vids=sorted(old.values(),key=lambda v:-(v.get('ts') or v.get('at') or 0))[:1500]
out={'v':1,'tags':tagrep,'yt':yrep,'at':now,'acc':[{'h':h,'n':n,'c':d} for h,n,d in ACC],'block':[],'vids':vids}
json.dump(out,open('tiktok.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print(len(vids),Counter(c for v in vids for c in v['c']))
