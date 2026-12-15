import urllib.request,json,time,base64
H={'User-Agent':'Mozilla/5.0','Content-Type':'application/json','Origin':'https://appassets.androidplatform.net'}
def req(u,body=None,raw=False,t=90):
  t0=time.time()
  try:
    r=urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(body).encode() if body else None,headers=H),timeout=t);b=r.read()
    return {'s':r.status,'sec':round(time.time()-t0,1),'ct':r.headers.get('content-type'),'body':b[:1500].decode('utf-8','replace')}
  except urllib.error.HTTPError as e:return {'s':e.code,'sec':round(time.time()-t0,1),'body':e.read()[:500].decode('utf-8','replace')}
  except Exception as e:return {'err':str(e)[:200]}
R={}
R['models']=req('https://text.pollinations.ai/models')
time.sleep(4)
# vision: small red square PNG
png=base64.b64encode(bytes.fromhex('89504e470d0a1a0a0000000d4948445200000010000000100802000000909168360000001849444154789c63f8cfc0f09f0118304001c6c0a0060600a3f80bf5d14b33c00000000049454e44ae426082')).decode()
R['vision']=req('https://text.pollinations.ai/openai?referrer=khadim-alitra',{'model':'openai','private':True,'messages':[{'role':'user','content':[{'type':'text','text':'What color is this image? one word'},{'type':'image_url','image_url':{'url':'data:image/png;base64,'+png}}]}]})
time.sleep(16)
R['stream']=req('https://text.pollinations.ai/openai?referrer=khadim-alitra',{'model':'openai','private':True,'stream':True,'messages':[{'role':'user','content':'عد من ١ إلى ٥ بالعربية'}]})
time.sleep(16)
R['long']=req('https://text.pollinations.ai/openai?referrer=khadim-alitra',{'model':'openai','private':True,'messages':[{'role':'user','content':'اشرح بالتفصيل قانون نيوتن الثاني مع مثال محلول ومعادلة بصيغة LaTeX'}]},t=120)
time.sleep(16)
for m in ['mistral','qwen-coder','deepseek','gemini','llama','openai-large','openai-fast','evil']:
  R['m_'+m]=req('https://text.pollinations.ai/openai?referrer=khadim-alitra',{'model':m,'private':True,'messages':[{'role':'user','content':'قل: مرحبا'}]})
  time.sleep(16)
print('AIRES5',json.dumps(R,ensure_ascii=False))
