"""يكتب مصدر AltStore/SideStore (altstore.json) لتثبيت نسخة الآيفون وتحديثها تلقائياً."""
import json,sys,datetime
V,C,S=sys.argv[1],sys.argv[2],int(sys.argv[3])
B='https://alariqyaljryh5-code.github.io/khadim-alitra-site/'
IPA='https://github.com/alariqyaljryh5-code/khadim-alitra-site/releases/download/ios/khadim-alitra.ipa'
d=datetime.date.today().isoformat()
src={"name":"خادم العترة","identifier":"com.khadim.alitra.source","subtitle":"رفيقك اليومي على نهج أهل البيت (ع)",
 "description":"المصدر الرسمي لتطبيق خادم العترة على الآيفون.","iconURL":B+"app/icons/icon-512.png","website":B,"tintColor":"#0b4a3a",
 "apps":[{"name":"خادم العترة","bundleIdentifier":"com.khadim.alitra","developerName":"م. مسلم هاني صادق","subtitle":"مواقيت الصلاة والأذان والقرآن والأدعية",
  "localizedDescription":"مواقيت الصلاة على الطريقة الجعفرية مع إشعار الأذان، والقرآن الكريم، ومفاتيح الجنان، ونهج البلاغة والصحيفة السجادية، ومكتبة السيرة، والمصمّم الذكي، وغيرها.",
  "iconURL":B+"app/icons/icon-512.png","tintColor":"#0b4a3a","category":"lifestyle",
  "versions":[{"version":V,"buildVersion":C,"date":d,"localizedDescription":"الإصدار "+V,"downloadURL":IPA,"size":S,"minOSVersion":"15.0"}],
  "appPermissions":{"entitlements":[],"privacy":{"NSLocationWhenInUseUsageDescription":"لحساب مواقيت الصلاة والقبلة","NSMicrophoneUsageDescription":"لتسجيل التلاوة في التجويد","NSPhotoLibraryAddUsageDescription":"لحفظ التصاميم"}}}],"news":[]}
json.dump(src,open('altstore.json','w'),ensure_ascii=False,indent=1)
print('altstore.json',V,C,S)
