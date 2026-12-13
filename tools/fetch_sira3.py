import urllib.request,urllib.parse,os,re,gzip,json,time,html,concurrent.futures as cf
os.makedirs('sira/raw3',exist_ok=True)
def get(u,tries=4):
  for k in range(tries):
    try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 KhadimAlitra (noreply@anthropic.com)'}),timeout=60).read().decode('utf-8','replace')
    except Exception:time.sleep(3*(k+1))
  return ''
def body(t):
  t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S);i=t.find('id="responsiveMenuBar"');return t[i:] if i>0 else t
# ابحث عن معرّفات الإرشاد والغيبة في فهرس «همه‌گروه‌ها»
found={}
WANT={'irshad':r'^الإرشاد( في معرفة حجج الله)?|^الارشاد في معرفة','ghayba_tusi':r'^(كتاب )?الغيبة.*الطوسي|^الغيبة للطوسي','ghayba_numani':r'^(كتاب )?الغيبة.*النعماني|^الغيبة للنعماني'}
cats=['عقاید','علوم_حدیث','سیره','تاریخ_و_جغرافیا','all']
seen=[]
for c in cats:
  for p in range(1,40):
    t=get('https://lib.eshia.ir/'+urllib.parse.quote(c)+('?page=%d'%p if p>1 else ''))
    L=re.findall(r'<a[^>]+href="/(\d+)"[^>]*>(.*?)</a>(?:\s*</td>\s*<td[^>]*>(.*?)</td>)?',t,re.S)
    if not L:break
    for i,tt,au in L:
      tt=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',tt))).strip();au=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',au or ''))).strip()
      seen.append((c,i,tt,au))
open('sira/raw3/catalog.tsv','w').write('\n'.join('\t'.join(x) for x in seen))
cand=[x for x in seen if re.search(r'الإرشاد|الارشاد|الغيبة|الغيبه',x[2])]
open('sira/raw3/cand.tsv','w').write('\n'.join('\t'.join(x) for x in cand))
BOOKS={86808:None,27045:None}
for c,i,tt,au in cand:
  if re.search(r'^(الإرشاد|الارشاد)\b',tt) and re.search(r'مفيد',tt+au):BOOKS[int(i)]=None
  if re.search(r'^(كتاب )?(الغيبة|الغيبه)',tt) and re.search(r'طوسي|نعماني|النعماني|الطوسي',tt+au):BOOKS[int(i)]=None
meta={}
for b in list(BOOKS)[:8]:
  t=get('https://lib.eshia.ir/%d'%b)
  vols=sorted(set(int(v) for v in re.findall(r'<option[^>]*value="(\d+)"',t)))or sorted(set(int(v) for v in re.findall(r'href="/%d/(\d+)/'%b,t)))
  meta[b]={'title':(re.search(r'<title>(.*?)</title>',t,re.S) or [None,''])[1].strip(),'vols':{}}
  for v in vols:
    t1=get('https://lib.eshia.ir/%d/%d/1'%(b,v))
    last=max([int(x) for x in re.findall(r'href="/%d/%d/(\d+)"'%(b,v),t1)]+[1])
    meta[b]['vols'][v]=last
    def one(p):
      time.sleep(0.25);return p,body(get('https://lib.eshia.ir/%d/%d/%d'%(b,v,p)))
    pages={}
    with cf.ThreadPoolExecutor(3) as ex:
      for p,h in ex.map(one,range(0,last+1)):pages[p]=h
    with gzip.open('sira/raw3/%d_%d.json.gz'%(b,v),'wt') as f:json.dump(pages,f,ensure_ascii=False)
    json.dump(meta,open('sira/raw3/meta.json','w'),ensure_ascii=False,indent=1)
