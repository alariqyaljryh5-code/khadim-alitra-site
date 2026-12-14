"""يجمع طلبات اشتراك «بلس» وموافقات المالك الموقّعة من ntfy، ويكتب plus.json (بصمات الأجهزة المفعّلة وتاريخ الانتهاء) و plus_pending.json."""
import json,urllib.request,hashlib,os,time,re
REQ='khadim-alitra-plusreq-dd8990b06f';OK='khadim-alitra-plusok-b34af7d7a3'
import base64
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import ec,utils
PUB=serialization.load_pem_public_key(b'''-----BEGIN PUBLIC KEY-----
MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAExg6y3x5hghjTKPKx6rpMGKCJg1UF
iT0yFXV6BMacasEU6UPYsEhT/ZFczJ4vqda3Ax3Y5YIqd3cooN4Xxo/svA==
-----END PUBLIC KEY-----
''')
def sig_ok(h,u,s):
  try:
    r=base64.b64decode(s)
    if len(r)!=64:return False
    PUB.verify(utils.encode_dss_signature(int.from_bytes(r[:32],'big'),int.from_bytes(r[32:],'big')),(h+'|'+str(u)).encode(),ec.ECDSA(hashes.SHA256()));return True
  except Exception:return False
H=lambda s:hashlib.sha256(s.encode()).hexdigest()
now=int(time.time()*1000)
def poll(t):
  try:raw=urllib.request.urlopen(urllib.request.Request('https://ntfy.sh/%s/json?poll=1&since=24h'%t,headers={'User-Agent':'KhadimAlitra'}),timeout=60).read().decode()
  except Exception as e:print('poll',t,e);return []
  out=[]
  for l in raw.splitlines():
    try:
      m=json.loads(l)
      if m.get('event')=='message':out.append(json.loads(m.get('message','{}')))
    except Exception:pass
  return out
def load(f,d):
  try:return json.load(open(f))
  except Exception:return d
P=load('plus.json',{'v':1,'s':{}});Q=load('plus_pending.json',{'v':1,'r':{}})
for d in poll(REQ):
  i=str(d.get('id',''));l4=str(d.get('l4',''));t=int(d.get('t',0) or 0)
  if re.fullmatch(r'[0-9A-F]{16}',i) and re.fullmatch(r'\d{4}',l4) and abs(t-now)<3*864e5:
    Q['r'][i]={'l4':l4,'t':t,'h':H('khadim-alitra-sub:'+i)}
n=0
for d in poll(OK):
  h=str(d.get('h',''));u=int(d.get('u',0) or 0);s=str(d.get('s',''))
  if re.fullmatch(r'[0-9a-f]{64}',h) and now<u<now+400*864e5 and sig_ok(h,u,s):
    if P['s'].get(h,0)<u:P['s'][h]=u;n+=1
    for i in [i for i,r in Q['r'].items() if r.get('h')==h]:Q['r'].pop(i)
P['s']={h:u for h,u in P['s'].items() if u>now-7*864e5}
Q['r']={i:r for i,r in Q['r'].items() if r['t']>now-30*864e5 and P['s'].get(r['h'],0)<now}
P['at']=now;Q['at']=now
json.dump(P,open('plus.json','w'),separators=(',',':'));json.dump(Q,open('plus_pending.json','w'),separators=(',',':'))
print('active',sum(1 for u in P['s'].values() if u>now),'pending',len(Q['r']),'new approvals',n)
