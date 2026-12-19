"""Research fetch 6: exact Arabic Wikisource pages of selected public-domain Ahl al-Bayt poems (raw wikitext)."""
import json, os, time, urllib.parse, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
API = 'https://ar.wikisource.org/w/api.php?format=json&'
def get(q):
    for i in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(API + q, headers=UA), timeout=60).read())
        except Exception: time.sleep(3)
    return {}
P = ['ألله ياحامي الشريعة', 'كم ذا تطارح في منى ورقاءها', 'تركت حشاك وسلوانها', 'قد عهدنا الربوع وهي ربيع', 'أناعي قتلى الطف لازلت ناعيا', 'لتلو لوي الجيد ناكسة الطرف',
 'أمية غوري في الخمول وأنجدي', 'على كل واد دمع عينيك ينطف', 'لا تحذرن فما يقيك حذار', 'تروم مقام العز والذل نازل', 'كم توعد الخيل في الهيجاء أن تلجا', 'قم ناشد الأسلام عن مصابه',
 'أهذا نبي الهدى أحمد', 'لأم عمرو باللوى مربع', 'ألا طرقتنا هند والركب هجع', 'على آل الرسول وأقربيه', 'لمن طلل كالوشم لم يتكلم', 'قد اطلتم في العذل والتنقيد',
 'هذي المنازل بالغميم فنادها', 'راحل أنت والليالي نزول', 'الا لله بادرة الطلاب', 'لك الليل بعد الذاهبين طويلا', 'أأسقى نمير الماء ثم يلذ لي',
 'إن كنت ممن يلج الوادي فسل', 'مشين لنا بين ميل وهيف', 'من حاكم وخصومي الأقدار', 'في الظباء الغادين أمس غزال', 'تأسفت جارتي لما رأت زوري', 'أأسبلت دمع العين بالعبرات',
 'ما أنت مني ولا ربعاك لي وطر', 'يا عين لا للغضا ولا الكثب', 'إن الرسول لم يزل يقول', 'أمامك فانظر أي نهجيك تنهج', 'أليلة الحشر لا بل يوم عاشور', 'ما عاد عاشوراء إلا همت',
 'يا آل بيت رسول الله حبكم', 'يا راكبا قف', 'لامية أبي طالب', 'أنت النبي محمد', 'إن عليا وجعفرا ثقتي', 'أمفندي في حب آل محمد', 'أترجو أمة قتلت حسينا']
out = {}
for i in range(0, len(P), 40):
    r = get('action=query&redirects=1&prop=revisions&rvprop=content&rvslots=main&titles=' + urllib.parse.quote('|'.join(P[i:i + 40])))
    for pg in r.get('query', {}).get('pages', {}).values():
        try: out[pg['title']] = pg['revisions'][0]['slots']['main']['*']
        except Exception: out['MISSING ' + pg.get('title', '')] = ''
os.makedirs('sira', exist_ok=True)
json.dump(out, open('sira/poems_ws6.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), [k for k in out if k.startswith('MISSING')])
