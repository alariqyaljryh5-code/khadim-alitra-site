import json,urllib.request,os,time,base64
os.makedirs('sira',exist_ok=True);out={}
H={'Origin':'https://appassets.androidplatform.net','Content-Type':'application/json','User-Agent':'Mozilla/5.0 Chrome/131'}
def req(u,b=None,m=None):
  try:
    r=urllib.request.Request(u,data=json.dumps(b).encode() if b else None,headers=H,method=m or ('POST' if b else 'GET'))
    with urllib.request.urlopen(r,timeout=90) as f:return [f.status,f.headers.get('access-control-allow-origin'),f.read().decode('utf-8','replace')[:1500]]
  except urllib.error.HTTPError as e:return [e.code,e.headers.get('access-control-allow-origin'),e.read().decode('utf-8','replace')[:600]]
  except Exception as e:return ['x',None,str(e)[:200]]
M=[{'role':'user','content':'ما عاصمة العراق؟ أجب بكلمة.'}]
from PIL import Image,ImageDraw
im=Image.new('RGB',(200,200),(255,0,0));buf=__import__('io').BytesIO();im.save(buf,'JPEG');img='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
MV=[{'role':'user','content':[{'type':'text','text':'ما لون هذه الصورة؟ أجب بكلمة.'},{'type':'image_url','image_url':{'url':img}}]}]
out['llm7_models']=req('https://api.llm7.io/v1/models')
for mdl in ['default','fast','pro','gpt-4.1-nano-2025-04-14','gpt-4o-mini-2024-07-18']:
  out['llm7_'+mdl]=req('https://api.llm7.io/v1/chat/completions',{'model':mdl,'messages':M});time.sleep(4)
out['llm7_vision']=req('https://api.llm7.io/v1/chat/completions',{'model':'default','messages':MV})
out['llm7_stream']=req('https://api.llm7.io/v1/chat/completions',{'model':'default','messages':M,'stream':True})
out['llm7_opt']=req('https://api.llm7.io/v1/chat/completions',m='OPTIONS')
out['chat_at']=req('https://ch.at/v1/chat/completions',{'messages':M})
out['poll_models']=req('https://text.pollinations.ai/models')
open('sira/probe10.json','w').write(json.dumps(out,ensure_ascii=False,indent=1))
for k,v in out.items():print(k,v[0],v[1],v[2][:400].replace('\n',' '),flush=True)
