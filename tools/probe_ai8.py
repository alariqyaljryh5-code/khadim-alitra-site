import json,urllib.request,os,time
os.makedirs('sira',exist_ok=True);out={}
H={'Origin':'https://appassets.androidplatform.net','User-Agent':'Mozilla/5.0 (Linux; Android 14) Chrome/131 Mobile'}
def get(u,data=None,h={}):
  try:
    r=urllib.request.Request(u,data=data,headers=dict(H,**h))
    with urllib.request.urlopen(r,timeout=60) as f:return [f.status,dict(f.headers).get('Access-Control-Allow-Origin') or dict(f.headers).get('access-control-allow-origin'),f.read().decode('utf-8','replace')[:1500]]
  except urllib.error.HTTPError as e:return [e.code,e.headers.get('access-control-allow-origin'),e.read().decode('utf-8','replace')[:600]]
  except Exception as e:return ['x',None,str(e)[:200]]
out['models']=get('https://text.pollinations.ai/models')
out['gen_models']=get('https://gen.pollinations.ai/text/models')
for m in ['openai','openai-fast','searchgpt','gemini-search','mistral']:
  out['chat_'+m]=get('https://text.pollinations.ai/openai?referrer=khadim-alitra',json.dumps({'model':m,'messages':[{'role':'user','content':'ما هو آخر إصدار من أندرويد؟ أجب باختصار'}],'private':True}).encode(),{'Content-Type':'application/json'});time.sleep(16)
out['get_simple']=get('https://text.pollinations.ai/'+urllib.parse.quote('قل أهلاً')+'?referrer=khadim-alitra');time.sleep(16)
out['ddg_html']=get('https://html.duckduckgo.com/html/?q='+urllib.parse.quote('الإمام الرضا'))
out['ddg_lite']=get('https://lite.duckduckgo.com/lite/?q='+urllib.parse.quote('الإمام الرضا'))
out['ddg_api']=get('https://api.duckduckgo.com/?q=Baghdad&format=json&no_html=1')
out['wiki']=get('https://ar.wikipedia.org/w/api.php?action=query&list=search&srsearch='+urllib.parse.quote('الإمام الرضا')+'&format=json&origin=*')
out['jina_r']=get('https://r.jina.ai/https://example.com')
out['jina_s']=get('https://s.jina.ai/'+urllib.parse.quote('Baghdad weather'))
out['bing']=get('https://www.bing.com/search?q=test&format=rss')
out['gnews']=get('https://news.google.com/rss/search?q='+urllib.parse.quote('العراق')+'&hl=ar&gl=IQ&ceid=IQ:ar')
open('sira/probe8.json','w').write(json.dumps(out,ensure_ascii=False,indent=1))
