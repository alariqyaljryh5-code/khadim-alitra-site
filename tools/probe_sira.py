import json,urllib.request,urllib.parse,os
os.makedirs('sira',exist_ok=True)
def get(u):
  try:
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'KhadimAlitra/1.0 (noreply@anthropic.com)'}),timeout=40);return r.read().decode('utf-8','replace')
  except Exception as e:return 'ERR '+str(e)
out={}
for q in ['الإرشاد المفيد','قصص الأنبياء','إعلام الورى','كشف الغمة','مناقب آل أبي طالب','دلائل الإمامة','روضة الواعظين','الأنوار البهية','تاج المواليد','مقتل الحسين','اللهوف']:
  u='https://ar.wikisource.org/w/api.php?action=query&list=search&format=json&srlimit=15&srnamespace=0|104&srsearch='+urllib.parse.quote(q)
  t=get(u)
  try:out[q]=[h['title'] for h in json.loads(t)['query']['search']]
  except:out[q]=t[:200]
  u='https://ar.wikisource.org/w/api.php?action=query&list=allpages&format=json&aplimit=50&apprefix='+urllib.parse.quote(q.split()[0])
  t=get(u)
  try:out['AP '+q]=[h['title'] for h in json.loads(t)['query']['allpages']]
  except:out['AP '+q]=t[:200]
for u in ['https://lib.eshia.ir/','https://www.rafed.net/','https://ketabonline.com/ar','https://shiaonlinelibrary.com/','https://al-maktaba.org/','https://www.aqaed.com/book/','https://github.com/']:
  t=get(u);out['URL '+u]=t[:120]
open('sira/probe.json','w').write(json.dumps(out,ensure_ascii=False,indent=1))
