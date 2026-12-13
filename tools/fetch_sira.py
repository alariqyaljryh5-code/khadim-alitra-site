# يجلب نصوص كتب السيرة الكلاسيكية من مكتبة مدرسة الفقاهة (robots.txt يسمح) بهدوء: خيطان وتأخير.
import urllib.request,os,re,gzip,json,time,concurrent.futures as cf
BOOKS=[16001,16005,16052,22029,86572,16047,86423,16057,16020]
os.makedirs('sira/raw',exist_ok=True)
def get(u,tries=4):
  for k in range(tries):
    try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 KhadimAlitra (noreply@anthropic.com)'}),timeout=60).read().decode('utf-8','replace')
    except Exception as e:time.sleep(3*(k+1))
  return ''
def body(t):
  t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
  i=t.find('id="responsiveMenuBar"');return t[i:] if i>0 else t
meta={}
for b in BOOKS:
  t=get('https://lib.eshia.ir/%d'%b)
  vols=sorted(set(int(v) for v in re.findall(r'href="/%d/(\d+)/'%b,t)))
  fh=re.findall(r'href="([^"]+)"[^>]*>\s*فهرست',t)
  meta[b]={'vols':{},'fihrist':fh}
  if fh:
    f=get('https://lib.eshia.ir'+fh[0] if fh[0].startswith('/') else fh[0]);open('sira/raw/%d_fihrist.html'%b,'w').write(body(f))
  for v in vols:
    t1=get('https://lib.eshia.ir/%d/%d/1'%(b,v))
    last=max([int(x) for x in re.findall(r'href="/%d/%d/(\d+)"'%(b,v),t1)]+[1])
    meta[b]['vols'][v]=last
    pages={}
    def one(p):
      time.sleep(0.25);return p,body(get('https://lib.eshia.ir/%d/%d/%d'%(b,v,p)))
    with cf.ThreadPoolExecutor(3) as ex:
      for p,h in ex.map(one,range(0,last+1)):pages[p]=h
    with gzip.open('sira/raw/%d_%d.json.gz'%(b,v),'wt') as f:json.dump(pages,f,ensure_ascii=False)
    print(b,v,last,flush=True)
json.dump(meta,open('sira/raw/meta.json','w'),ensure_ascii=False,indent=1)
