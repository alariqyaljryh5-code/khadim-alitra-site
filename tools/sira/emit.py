import json,os,re,hashlib,subprocess
os.chdir('/home/claude/sira')
subprocess.run(['python3','mothers.py'],check=True,capture_output=True)
from compile import BK
P=json.load(open('out/_pers.json'));MO=json.load(open('out/_mothers.json'))
ORD=['86423','15220','86808','27045','27035','16047','16001','16020','22030','86572','16052','11008','22029','16005','16057']
AR=lambda n:''.join('٠١٢٣٤٥٦٧٨٩'[int(c)] if c.isdigit() else c for c in str(n))
T={'nabi':('رسول الله محمد (ص)','خاتم الأنبياء والمرسلين'),'fatima':('فاطمة الزهراء (ع)','سيدة نساء العالمين'),'ali':('أمير المؤمنين علي بن أبي طالب (ع)','الإمام الأول'),
'hasan':('الإمام الحسن المجتبى (ع)','الإمام الثاني'),'husayn':('الإمام الحسين الشهيد (ع)','الإمام الثالث، سيد الشهداء'),'sajjad':('الإمام علي بن الحسين زين العابدين (ع)','الإمام الرابع'),
'baqir':('الإمام محمد الباقر (ع)','الإمام الخامس'),'sadiq':('الإمام جعفر الصادق (ع)','الإمام السادس'),'kazim':('الإمام موسى الكاظم (ع)','الإمام السابع'),'rida':('الإمام علي بن موسى الرضا (ع)','الإمام الثامن'),
'jawad':('الإمام محمد الجواد (ع)','الإمام التاسع'),'hadi':('الإمام علي الهادي (ع)','الإمام العاشر'),'askari':('الإمام الحسن العسكري (ع)','الإمام الحادي عشر'),'mahdi':('الإمام المهدي المنتظر (عج)','الإمام الثاني عشر'),
'anbiya':('سلسلة الأنبياء والأوصياء','من آدم (ع) إلى خاتم الأنبياء (ص)'),'p-adam':('آدم وحواء (ع)','أبو البشر وأولاده'),'p-idris':('إدريس (ع)',''),'p-nuh':('نوح (ع)','شيخ الأنبياء والطوفان'),'p-hud':('هود (ع)','وقوم عاد'),'p-salih':('صالح (ع)','وقوم ثمود والناقة'),
'p-ibrahim':('إبراهيم الخليل (ع)','وإسماعيل وإسحاق وبناء البيت'),'p-lut':('لوط (ع)','وقومه'),'p-dhulqarnayn':('ذو القرنين','ويأجوج ومأجوج'),'p-yusuf':('يعقوب ويوسف (ع)',''),'p-ayyub':('أيوب (ع)','الصابر'),
'p-shuayb':('شعيب (ع)','وأهل مدين'),'p-musa':('موسى وهارون (ع)','وفرعون والخضر وبنو إسرائيل'),'p-luqman':('لقمان الحكيم','وأشموئيل وطالوت وجالوت'),'p-dawud':('داود (ع)',''),'p-sulayman':('سليمان (ع)','وبلقيس'),
'p-saba':('قوم سبأ وأصحاب الرس','وشعيا وحيقوق'),'p-zakariya':('زكريا ويحيى (ع)',''),'p-isa':('عيسى ومريم (ع)',''),'p-armiya':('أرميا ودانيال وعزير',''),'p-yunus':('يونس (ع)','صاحب الحوت'),
'p-kahf':('أصحاب الكهف والرقيم',''),'p-ukhdud':('أصحاب الأخدود','وجرجيس وخالد بن سنان'),'p-others':('أنبياء آخرون','ما ورد بلفظ نبي من الأنبياء')}
GM=['nabi','fatima','ali','hasan','husayn','sajjad','baqir','sadiq','kazim','rida','jawad','hadi','askari','mahdi']
def src(seg):
  b=seg['b'];t,au,d=BK[b]
  if b in('86808','27045','16001','16052','11008','27035') and seg['v'] not in('1',) and b!='11008':t=t+' — الجزء '+{'2':'الثاني','3':'الثالث'}.get(seg['v'],seg['v'])
  elif b in('86808','27045','27035') :t=t+' — الجزء الأول'
  if b=='11008':t=t+' — الجزء '+AR(seg['v'])
  return {'t':t,'au':au,'d':d,'ref':f"lib.eshia.ir/{b}/{seg['v']} ص {AR(seg['from'])}–{AR(seg['to']-1)}",'p':seg['p'],'_o':ORD.index(b)}
items=[];os.makedirs('/home/claude/khadim-alitra-site/sira',exist_ok=True);tot=0
def put(k,t,sub,g,S):
  global tot
  S=[s for s in S if sum(len(x[1]) for x in s['p'])>300]
  S.sort(key=lambda s:(s['_o'],s['ref']))
  for s in S:s.pop('_o',None)
  if not S:return
  j={'k':k,'t':t,'sub':sub,'src':S};raw=json.dumps(j,ensure_ascii=False,separators=(',',':'))
  open(f'/home/claude/khadim-alitra-site/sira/{k}.json','w').write(raw);tot+=len(raw.encode())
  ch=sum(len(x[1]) for s in S for x in s['p'])
  items.append({'k':k,'t':t,'sub':sub,'g':g,'pg':max(1,round(ch/1350)),'ns':len(S),'v':hashlib.md5(raw.encode()).hexdigest()[:8]})
for k in GM+['anbiya']+[k for k in T if k.startswith('p-')]:
  if k in P:put(k,T[k][0],T[k][1],'m' if k in GM else 'p',[src(s) for s in P[k]])
for k,m in MO.items():
  S=[]
  for s in m['secs']:
    x=src(s);x['t']=x['t']+' — من '+T[s['who']][0];S.append(x)
  put(k,m['t'],m['sub'],'u',S)
books=[{'t':BK[b][0],'au':BK[b][1],'d':BK[b][2]} for b in ORD]
json.dump({'v':1,'mb':round(tot/1e6,1),'books':books,'items':items},open('/home/claude/khadim-alitra-site/sira/index.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(items),'books',round(tot/1e6,1),'MB');[print(i['g'],i['k'],i['pg'],i['ns']) for i in items if i['g']!='p']
