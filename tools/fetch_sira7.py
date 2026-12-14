import urllib.request,os,re,gzip,json,time,concurrent.futures as cf
os.makedirs('sira/raw10',exist_ok=True)
def get(u,tries=4):
  for k in range(tries):
    try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 KhadimAlitra (noreply@anthropic.com)'}),timeout=60).read().decode('utf-8','replace')
    except Exception:time.sleep(3*(k+1))
  return ''
def body(t):
  t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S);i=t.find('id="responsiveMenuBar"');return t[i:] if i>0 else t
JOBS=[(11008,v) for v in (15,16,17,18,19,20,21,22,35,42,44,45,47,48,49,51)]
meta={}
for b,v in JOBS:
  last=0
  for probe in (1,2,5,10,20):
    t1=get('https://lib.eshia.ir/%d/%d/%d'%(b,v,probe))
    L=[int(x) for x in re.findall(r'href="/%d/%d/(\d+)"'%(b,v),t1)]
    if L:last=max(L);break
  if last<5:last=700
  pages={};empty=0
  def one(p):
    time.sleep(0.25);return p,body(get('https://lib.eshia.ir/%d/%d/%d'%(b,v,p)))
  with cf.ThreadPoolExecutor(3) as ex:
    for p,h in ex.map(one,range(0,last+1)):pages[p]=h
  meta['%d_%d'%(b,v)]=last
  with gzip.open('sira/raw10/%d_%d.json.gz'%(b,v),'wt') as f:json.dump(pages,f,ensure_ascii=False)
  json.dump(meta,open('sira/raw10/meta.json','w'))
