"""Research fetch 2: raw pages of chosen public-domain poems (Al-Diwan, WikiShia, Wikisource) for hand review. Nothing is published from here."""
import json, os, time, urllib.parse, urllib.request
UA = {'User-Agent': 'Mozilla/5.0 (khadim-alitra research; noreply@anthropic.com)'}
def raw(u):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf-8', 'replace')
        except Exception as e: err = str(e); time.sleep(2)
    return 'ERR ' + err
P = {
 'dibil': 'https://www.aldiwan.net/poem28547.html',
 'radi': 'https://www.aldiwan.net/poem30772.html',
 'farazdaq': 'https://www.aldiwan.net/poem5493.html',
 'abufiras': 'https://www.aldiwan.net/poem25156.html',
 'himyari_jadath': 'https://www.aldiwan.net/poem89448.html',
}
W = ['قصيدة_ابن_العرندس_الحلي', 'بشير_بن_جذلم', 'أم_البنين', 'عينية_السيد_حيدر', 'غديرية_حسان', 'تائية_دعبل', 'ميمية_الفرزدق', 'السيد_الحميري', 'جعفر_الحلي', 'حيدر_الحلي', 'الشريف_الرضي', 'أبو_فراس_الحمداني', 'دعبل_بن_علي_الخزاعي', 'الفرزدق', 'ابن_العرندس_الحلي', 'أبو_هارون_المكفوف', 'الهاشميات', 'لامية_أبي_طالب', 'حسان_بن_ثابت', 'المنبر_الحسيني', 'النعي']
out = {}
for k, u in P.items(): out['ad:' + k] = raw(u); time.sleep(1)
for t in W:
    u = 'https://ar.wikishia.net/w/index.php?title=' + urllib.parse.quote(t) + '&action=raw'
    out['ws:' + t] = raw(u); time.sleep(1)
for u in ['https://forums.alkafeel.net/node/1045031', 'https://forums.alkafeel.net/node/1018888']:
    out['kf:' + u.rsplit('/', 1)[-1]] = raw(u); time.sleep(1)
os.makedirs('sira', exist_ok=True)
json.dump(out, open('sira/poems_raw2.json', 'w', encoding='utf-8'), ensure_ascii=False)
print({k: len(v) for k, v in out.items()})
