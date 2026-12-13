import urllib.request,urllib.parse,os,re
os.makedirs('sira',exist_ok=True)
def get(u):
  try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 KhadimAlitra'}),timeout=40).read().decode('utf-8','replace')
  except Exception as e:return 'ERR '+str(e)
L=[]
for u in ['https://lib.eshia.ir/robots.txt','https://lib.eshia.ir/','https://lib.eshia.ir/search/'+urllib.parse.quote('الإرشاد في معرفة حجج الله'),
 'https://lib.eshia.ir/Search/Books?q='+urllib.parse.quote('الإرشاد'),'https://lib.eshia.ir/books?q='+urllib.parse.quote('الإرشاد'),
 'https://www.rafed.net/robots.txt','https://www.rafed.net/books/search?q='+urllib.parse.quote('الإرشاد المفيد'),
 'https://ketabonline.com/robots.txt','https://ketabonline.com/ar/search?q='+urllib.parse.quote('الإرشاد في معرفة حجج الله على العباد')]:
  t=get(u);L.append('#### '+u+'\n'+t[:300]+'\nLINKS: '+' '.join(sorted(set(re.findall(r'href="([^"]+)"',t)))[:200]))
open('sira/probe2.txt','w').write('\n\n'.join(L))
