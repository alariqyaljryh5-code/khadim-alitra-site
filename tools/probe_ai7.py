import json,urllib.request,os
os.makedirs('sira',exist_ok=True);out={}
for model in ['openai-fast','openai','mistral','qwen-coder','llama']:
  for st in [False]:
    try:
      r=urllib.request.Request('https://text.pollinations.ai/openai?referrer=khadim-alitra',data=json.dumps({'model':model,'messages':[{'role':'user','content':'قل: أهلاً'}],'private':True}).encode(),headers={'Content-Type':'application/json','Origin':'https://appassets.androidplatform.net'})
      with urllib.request.urlopen(r,timeout=60) as f:out[model]=[f.status,f.read().decode()[:300]]
    except urllib.error.HTTPError as e:out[model]=[e.code,e.read().decode()[:300]]
    except Exception as e:out[model]=['x',str(e)[:200]]
    import time;time.sleep(20)
open('sira/probe7.json','w').write(json.dumps(out,ensure_ascii=False,indent=1));print(json.dumps(out,ensure_ascii=False,indent=1))
