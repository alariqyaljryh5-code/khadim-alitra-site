import urllib.request,urllib.parse,json,os,time
os.makedirs('sira/raw8',exist_ok=True);R={}
def get(u,data=None,h=None):
  t=time.time()
  try:
    r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=dict({'User-Agent':'Mozilla/5.0'},**(h or {}))),timeout=120)
    b=r.read();return {'s':r.status,'ct':r.headers.get('content-type'),'n':len(b),'sec':round(time.time()-t,1),'head':b[:300].decode('utf-8','replace') if 'image' not in (r.headers.get('content-type') or '') else ''}
  except urllib.error.HTTPError as e:return {'s':e.code,'body':e.read()[:300].decode('utf-8','replace'),'sec':round(time.time()-t,1)}
  except Exception as e:return {'err':str(e)[:200]}
p=urllib.parse.quote('golden islamic geometric pattern background, emerald and gold, ornate, no text')
R['img_legacy']=get('https://image.pollinations.ai/prompt/'+p+'?width=768&height=1344&nologo=true&safe=true&seed=7');time.sleep(16)
R['img_legacy_turbo']=get('https://image.pollinations.ai/prompt/'+p+'?model=turbo&width=512&height=512&safe=true');time.sleep(16)
R['models']=get('https://image.pollinations.ai/models');time.sleep(5)
R['txt_get']=get('https://text.pollinations.ai/'+urllib.parse.quote('اكتب جملة واحدة بالعربية عن الصبر'));time.sleep(16)
R['txt_post']=get('https://text.pollinations.ai/openai',json.dumps({'model':'openai','messages':[{'role':'user','content':'Say hi in Arabic'}]}).encode(),{'Content-Type':'application/json'});time.sleep(5)
R['gen_nokey']=get('https://gen.pollinations.ai/image/'+p)
json.dump(R,open('sira/raw8/ai.json','w'),ensure_ascii=False,indent=1);print(json.dumps(R,ensure_ascii=False)[:3000])
