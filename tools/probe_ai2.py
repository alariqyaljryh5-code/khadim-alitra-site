import urllib.request,urllib.parse,json,time
def get(u,data=None,h=None):
  try:
    r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=dict({'User-Agent':'Mozilla/5.0','Origin':'https://appassets.androidplatform.net'},**(h or {}))),timeout=120)
    return {'s':r.status,'ct':r.headers.get('content-type'),'acao':r.headers.get('access-control-allow-origin'),'n':len(r.read())}
  except urllib.error.HTTPError as e:return {'s':e.code,'acao':e.headers.get('access-control-allow-origin'),'b':e.read()[:200].decode('utf-8','replace')}
  except Exception as e:return {'err':str(e)[:200]}
p=urllib.parse.quote('holy shrine golden dome at night, high quality, no watermark')
R={'img':get('https://image.pollinations.ai/prompt/'+p+'?width=768&height=1344&nologo=true&safe=true&private=true&referrer=khadim-alitra&seed=5')}
R['img_opts']=get('https://image.pollinations.ai/prompt/x',h={'Access-Control-Request-Method':'GET'})
R['txt']=get('https://text.pollinations.ai/openai?referrer=khadim-alitra',json.dumps({'model':'openai','private':True,'messages':[{'role':'user','content':'hi'}]}).encode(),{'Content-Type':'application/json'})
time.sleep(1);R['img2']=get('https://image.pollinations.ai/prompt/'+p+'?seed=9')
print('AIRES',json.dumps(R))
