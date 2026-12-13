import urllib.request,urllib.parse,os,re,html
os.makedirs('sira',exist_ok=True)
def get(u):
  try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 KhadimAlitra'}),timeout=40).read().decode('utf-8','replace')
  except Exception as e:return 'ERR '+str(e)
L=[]
for cat in ['سیره','تاریخ_و_جغرافیا','علوم_حدیث']:
  for p in range(1,8):
    t=get('https://lib.eshia.ir/'+urllib.parse.quote(cat)+('?page=%d'%p if p>1 else ''))
    for h,txt in re.findall(r'<a[^>]+href="(/\d+[^"]*)"[^>]*>(.*?)</a>',t,re.S):
      L.append(cat+'\t'+h+'\t'+re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',txt))).strip())
# sample book page structure
t=get('https://lib.eshia.ir/10252/18/4');L.append('#SAMPLE\n'+t[:200]+'\n'+re.sub(r'\s+',' ',re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S))[:6000])
open('sira/probe3.txt','w').write('\n'.join(L))
