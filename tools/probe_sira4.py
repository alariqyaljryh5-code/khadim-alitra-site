import urllib.request,urllib.parse,os,re,html,json
os.makedirs('sira',exist_ok=True)
def get(u):
  try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 KhadimAlitra'}),timeout=40).read().decode('utf-8','replace')
  except Exception as e:return 'ERR '+str(e)
out=[]
t=get('https://lib.eshia.ir/16005/1/50')
i=t.find('rightsection');out.append('#RAW16005/1/50\n'+re.sub(r'<script.*?</script>','',t[t.find('</ul>',t.find('link-sharing-ul'))+5:],flags=re.S)[:9000])
for b in [16001,16005,16052,22029,22018,44836,16020,86569,86572,15097,16057,86843,86423,16047,11012,26610,10642,16043,16029,16030,27843,10397,86808,27045,86876,10417]:
  t=get('https://lib.eshia.ir/%d'%b)
  title=re.search(r'<title>(.*?)</title>',t,re.S);body=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S))))
  k=body.find('مشخصات');out.append('#BOOK %d %s\n%s\nLINKS %s'%(b,title.group(1).strip() if title else '',body[max(0,k-200):k+900] if k>0 else body[1500:2600],' '.join(sorted(set(re.findall(r'href="(/%d/[^"]+)"'%b,t)))[:60])))
open('sira/probe4.txt','w').write('\n\n'.join(out))
