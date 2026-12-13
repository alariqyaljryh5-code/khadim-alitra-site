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
BLOCK=['رد على','الرد على','فضيحة','يفضح','ترند','تحدي','ريمكس','remix','مقلب','ضحك','سياسي','انتخابات','مصر','وهابي','الوهابية','النواصب','ناصبي','لعن','يلعن','سب ']
def cats(t,dflt):
    c=[k for k,ws in KW.items() if any(w in t for w in ws)]
    if 'mawiza' in c and len(c)>1 and all(w not in t for w in ['موعظة','نصيحة','أخلاق','اخلاق','توبة']): c.remove('mawiza')
    return c or dflt
old={}
if os.path.exists('tiktok.json'):
    for v in json.load(open('tiktok.json',encoding='utf-8')).get('vids',[]): old[v['id']]=v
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
vids=sorted(old.values(),key=lambda v:-(v.get('ts') or v.get('at') or 0))[:900]
out={'v':1,'tags':tagrep,'at':now,'acc':[{'h':h,'n':n,'c':d} for h,n,d in ACC],'block':[],'vids':vids}
json.dump(out,open('tiktok.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print(len(vids),Counter(c for v in vids for c in v['c']))
