import urllib.parse
import urllib.request,json,time
O='https://appassets.androidplatform.net'
def req(u,body=None,method=None,h=None,t=90):
  hh={'User-Agent':'Mozilla/5.0','Content-Type':'application/json','Origin':O};hh.update(h or {})
  t0=time.time()
  try:
    r=urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(body).encode() if body else None,headers=hh,method=method),timeout=t);b=r.read()
    return {'s':r.status,'sec':round(time.time()-t0,1),'acao':r.headers.get('access-control-allow-origin'),'acah':r.headers.get('access-control-allow-headers'),'ct':r.headers.get('content-type'),'body':b[:700].decode('utf-8','replace')}
  except urllib.error.HTTPError as e:return {'s':e.code,'acao':e.headers.get('access-control-allow-origin'),'acah':e.headers.get('access-control-allow-headers'),'body':e.read()[:400].decode('utf-8','replace')}
  except Exception as e:return {'err':str(e)[:200]}
R={}
U='https://text.pollinations.ai/openai?referrer=khadim-alitra'
R['fast']=req(U,{'model':'openai-fast','private':True,'messages':[{'role':'user','content':'قل: مرحبا بك'}]});time.sleep(50)
R['fast_stream']=req(U,{'model':'openai-fast','private':True,'stream':True,'messages':[{'role':'user','content':'عد من ١ إلى ٣'}]});time.sleep(50)
R['gptoss']=req(U,{'model':'gpt-oss','private':True,'messages':[{'role':'user','content':'2+2=? answer only'}]});time.sleep(50)
R['nomodel']=req(U,{'private':True,'messages':[{'role':'user','content':'say hi'}]});time.sleep(50)
R['get']=req('https://text.pollinations.ai/'+urllib.parse.quote('قل مرحبا')+'?model=openai-fast')
# CORS preflights of key-based providers
for name,u in [('gemini','https://generativelanguage.googleapis.com/v1beta/openai/chat/completions'),('openrouter','https://openrouter.ai/api/v1/chat/completions'),('groq','https://api.groq.com/openai/v1/chat/completions'),('gen_poll','https://gen.pollinations.ai/v1/chat/completions')]:
  R['pre_'+name]=req(u,method='OPTIONS',h={'Access-Control-Request-Method':'POST','Access-Control-Request-Headers':'authorization,content-type'})
  R['post_'+name]=req(u,{'model':'x','messages':[{'role':'user','content':'hi'}]},h={'Authorization':'Bearer invalid'})
print('AIRES6',json.dumps(R,ensure_ascii=False))
