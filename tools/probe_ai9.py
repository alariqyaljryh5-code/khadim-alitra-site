import json,urllib.request,os,time
os.makedirs('sira',exist_ok=True);out={}
H={'Origin':'https://appassets.androidplatform.net','Content-Type':'application/json'}
def post(u,b):
  try:
    r=urllib.request.Request(u,data=json.dumps(b).encode(),headers=H)
    with urllib.request.urlopen(r,timeout=90) as f:return [f.status,f.read().decode('utf-8','replace')[:700]]
  except urllib.error.HTTPError as e:return [e.code,e.read().decode('utf-8','replace')[:700]]
  except Exception as e:return ['x',str(e)[:200]]
U='https://text.pollinations.ai/openai?referrer=khadim-alitra'
M=[{'role':'system','content':'أنت مساعد.'},{'role':'user','content':'قل أهلاً'}]
V=[('plain',{'model':'openai-fast','messages':M}),('private',{'model':'openai-fast','messages':M,'private':True}),('stream',{'model':'openai-fast','messages':M,'stream':True}),('stream_private',{'model':'openai-fast','messages':M,'stream':True,'private':True}),('noref_stream',None),('nomodel',{'messages':M})]
for name,b in V:
  if b is None:out[name]=post('https://text.pollinations.ai/openai',{'model':'openai-fast','messages':M,'stream':True})
  else:out[name]=post(U,b)
  print(name,out[name][0],out[name][1][:300],flush=True);time.sleep(50)
open('sira/probe9.json','w').write(json.dumps(out,ensure_ascii=False,indent=1))
