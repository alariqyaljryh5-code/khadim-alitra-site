"""Newspaper sources: Mu'jam al-Ahadith al-Mu'tabara (thaqalayn API) and selected everyday Q&A topics from sistani.org (raw pages)."""
import json, os, re, time, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
def raw(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf-8', 'replace')
        except Exception as e: err = str(e); time.sleep(2)
    return 'ERR ' + err
H = []
for i in range(1, 556):
    s = raw(f'https://www.thaqalayn-api.net/api/v2/Mujam-al-Ahadith-al-Mutabara-Muhsini/{i}')
    try: H.append(json.loads(s))
    except Exception: H.append({'id': i, 'err': s[:200]})
    time.sleep(0.15)
print('hadith', len(H), flush=True)
WANT = ['الأذان والإقامة', 'أوقات الفرائض', 'الإسراف والتبذير', 'الاستخارة', 'أحكام المسافر', 'آداب التجارة', 'أحكام اليتيم', 'الإصلاح بين الناس', 'احترام النعمة', 'آداب شرب الماء',
 'البكاء', 'البهتان', 'التقليد', 'التيمّم', 'الترتيب في الوضوء', 'التحيّة والسلام', 'تسمية الأبناء', 'التدخين', 'التوسّل', 'التربة الحسينيّة', 'تربية الأولاد', 'ثواب الأعمال', 'الحسد', 'الحقد',
 'حقوق الوالدين', 'حقوق الأبناء', 'حقّ الجار', 'الخمس', 'الدعاء', 'ردّ التحيّة', 'ردّ الأمانة', 'رؤية الهلال', 'الرشوة', 'الزكاة', 'زكاة الفطرة', 'الزيارة', 'زيارة الأربعين', 'سجود السهو', 'السياقة',
 'الشعائر الحسينيّة', 'الصلاة - ', 'صلاة الجماعة', 'صلاة الليل', 'صلاة الآيات', 'الصلاة في المسجد', 'الصلاة في الطائرة', 'الصلاة في القطار', 'صلاة المريض', 'صلاة الوالدين', 'صلاة الغفيلة', 'صلاة الوحشة', 'صلاة العيد', 'صلاة الجمعة',
 'الصوم', 'صوم ', 'الصدقة', 'صلة الأرحام', 'الصداقة', 'طاعة الوالدين', 'الظلم', 'عقوق الوالدين', 'الغيبة', 'الغش في الإمتحان', 'الكذب', 'كثير الشك', 'المائدة وآدابها', 'المساجد', 'مكارم الأخلاق',
 'النصيحة', 'النميمة', 'النية في الوضوء', 'الوضوء', 'الوسواس', 'الهدية', 'الهجر بين المؤمنين', 'المحبة', 'قراءة القصص', 'لعب الأطفال', 'الألعاب الإلكترونيّة', 'الإنترنت', 'السب', 'الشكوك', 'المطهرات', 'المياه',
 'غسل الجمعة', 'الغسل المستحب', 'النوافل اليومية', 'الصلوات المستحبّة', 'العمل', 'الدَين', 'ردّ المظالم', 'القبور', 'دفن الميّت', 'صلاة الميّت', 'التبرّع بالدم', 'الجمعيّات الخيريّة', 'التبرّعات', 'التجويد', 'كتب تحتوي على أسماء مقدسة']
idx = raw('https://www.sistani.org/arabic/qa/')
L = re.findall(r'href="(/arabic/qa/\d+/)"[^>]*>([^<]{2,60})<', idx)
pick = [(u, t.strip()) for u, t in L if any(t.strip().startswith(w) or t.strip() == w for w in WANT)]
pick = [x for x in pick if not any(b in x[1] for b in ['الاستمناء', 'العادة', 'الجماع', 'الحائض', 'الحيض', 'النفساء', 'المستحاضة', 'مكياج', 'التدخين والصوم'])]
print('topics', len(pick), flush=True)
Q = {}
for u, t in pick:
    Q[u] = {'t': t, 'h': raw('https://www.sistani.org' + u)}; time.sleep(0.4)
os.makedirs('sira', exist_ok=True)
json.dump({'hadith': H, 'qa': Q}, open('sira/news_raw.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('done', len(H), len(Q))
