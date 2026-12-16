import subprocess,sys,os,json,asyncio,urllib.parse,urllib.request
subprocess.run([sys.executable,'-m','pip','install','-q','playwright'],check=True)
subprocess.run([sys.executable,'-m','playwright','install','--with-deps','chromium'],check=True,stdout=subprocess.DEVNULL)
from playwright.async_api import async_playwright
os.makedirs('sira',exist_ok=True)
CH='E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM'
U={'localhost':'https://openrouter.ai/auth?'+urllib.parse.urlencode({'callback_url':'http://localhost:43123/cb','code_challenge':CH,'code_challenge_method':'S256','state':'abc'}),
   'nocb':'https://openrouter.ai/auth?'+urllib.parse.urlencode({'code_challenge':CH,'code_challenge_method':'S256','state':'abc'}),
   'scheme':'https://openrouter.ai/auth?'+urllib.parse.urlencode({'callback_url':'khadimalitra://auth','code_challenge':CH,'code_challenge_method':'S256'})}
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for k,u in U.items():
      pg=await b.new_page(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36')
      try:await pg.goto(u,timeout=40000);await pg.wait_for_timeout(5000)
      except Exception as e:print(k,'ERR',e)
      t=await pg.inner_text('body');print(k,pg.url[:150]);print('  ',t[:400].replace('\n',' | '))
      await pg.screenshot(path='sira/auth_'+k+'.png')
    await b.close()
asyncio.run(m())
for m,body in [('openai-fast',None)]:
  try:
    r=urllib.request.urlopen(urllib.request.Request('https://text.pollinations.ai/openai',data=json.dumps({'model':'openai-fast','messages':[{'role':'user','content':'hi'}]}).encode(),headers={'Content-Type':'application/json'}),timeout=60);print('poll',r.status,r.read()[:200])
  except urllib.error.HTTPError as e:print('poll',e.code,e.read()[:200])
