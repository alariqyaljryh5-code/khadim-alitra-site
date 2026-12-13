import urllib.request,re,json,os,time,concurrent.futures as cf
os.makedirs('sira/raw6',exist_ok=True)
def get(u):
  for k in range(3):
    try:return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 KhadimAlitra (noreply@anthropic.com)'}),timeout=40).read().decode('utf-8','replace')
    except Exception:time.sleep(2)
  return ''
def one(i):
  time.sleep(0.2);t=get('https://lib.eshia.ir/%d/1/1'%i)
  m=re.search(r'<title>(.*?)</title>',t,re.S);return i,(m.group(1).strip() if m else '')
R={}
ids=list(range(16000,16100))+list(range(86400,86700))+list(range(22000,22060))+list(range(15200,15240))+list(range(27000,27060))
with cf.ThreadPoolExecutor(4) as ex:
  for i,t in ex.map(one,ids):
    if t:R[i]=t
json.dump(R,open('sira/raw6/probe.json','w'),ensure_ascii=False,indent=0)
print(len(R))
