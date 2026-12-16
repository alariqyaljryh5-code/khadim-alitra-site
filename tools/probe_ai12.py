import json,urllib.request,urllib.parse
H={'User-Agent':'Mozilla/5.0 Chrome/131','Origin':'https://appassets.androidplatform.net'}
u='https://openrouter.ai/auth?'+urllib.parse.urlencode({'callback_url':'https://alariqyaljryh5-code.github.io/khadim-alitra-site/app/auth.html?app=android','code_challenge':'E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM','code_challenge_method':'S256','state':'abc','key_label':'خادم العترة'})
r=urllib.request.urlopen(urllib.request.Request(u,headers=H));print('auth',r.status,r.geturl()[:120],len(r.read()))
r=urllib.request.urlopen(urllib.request.Request('https://openrouter.ai/api/v1/models',headers=H));print('acao',r.headers.get('access-control-allow-origin'));j=json.load(r)
fr=[m for m in j['data'] if m['id'].endswith(':free')];print('free',len(fr))
for m in fr:print(' ',m['id'],m.get('architecture',{}).get('input_modalities'),m.get('context_length'))
try:
  r=urllib.request.urlopen(urllib.request.Request('https://openrouter.ai/api/v1/auth/keys',data=b'{"code":"x","code_verifier":"y","code_challenge_method":"S256"}',headers=dict(H,**{'Content-Type':'application/json'})))
except urllib.error.HTTPError as e:print('keys',e.code,e.headers.get('access-control-allow-origin'),e.read()[:200])
r=urllib.request.urlopen('https://alariqyaljryh5-code.github.io/khadim-alitra-site/app/auth.html');print('authpage',r.status)
