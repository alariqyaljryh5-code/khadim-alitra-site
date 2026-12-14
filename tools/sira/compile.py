import json,re,os,sys
SRC='/tmp/sira'
BK={ # كتاب: (العنوان، المؤلف، الوفاة)
'16005':('الأنوار البهية في تواريخ الحجج الإلهية','الشيخ عباس القمي','ت ١٣٥٩هـ'),
'16001':('إعلام الورى بأعلام الهدى','الشيخ أبو علي الفضل بن الحسن الطبرسي','ت ٥٤٨هـ'),
'16052':('كشف الغمة في معرفة الأئمة','علي بن عيسى الإربلي','ت ٦٩٣هـ'),
'16020':('تاج المواليد','الشيخ الطبرسي','ت ٥٤٨هـ'),
'16047':('عيون المعجزات','الشيخ حسين بن عبد الوهاب','من علماء القرن الخامس'),
'86423':('إثبات الوصية','علي بن الحسين المسعودي','ت ٣٤٦هـ'),
'86572':('اللهوف على قتلى الطفوف','السيد ابن طاووس','ت ٦٦٤هـ'),
'16057':('لواعج الأشجان في مقتل الحسين','السيد محسن الأمين العاملي','ت ١٣٧١هـ'),
'86808':('عيون أخبار الرضا','الشيخ الصدوق','ت ٣٨١هـ'),
'27045':('كمال الدين وتمام النعمة','الشيخ الصدوق','ت ٣٨١هـ'),
'15220':('كتاب الغيبة','محمد بن إبراهيم النعماني','ت نحو ٣٦٠هـ'),
'11008':('بحار الأنوار','العلامة محمد باقر المجلسي','ت ١١١١هـ'),
'27035':('الإرشاد في معرفة حجج الله على العباد','الشيخ المفيد','ت ٤١٣هـ'),
'22030':('قصص الأنبياء','قطب الدين الراوندي','ت ٥٧٣هـ'),
'22029':('النور المبين في قصص الأنبياء والمرسلين','السيد نعمة الله الجزائري','ت ١١١٢هـ'),
}
M=['nabi','fatima','ali','hasan','husayn','sajjad','baqir','sadiq','kazim','rida','jawad','hadi','askari','mahdi']
# مراسي: (مفتاح الكتاب_المجلد، صفحة البداية، نمط داخل الصفحة أو None، الشخص) — القطعة تمتد إلى المرسى التالي في الكتاب نفسه
A={
'16005_1':[(25,None,'nabi'),(51,None,'fatima'),(65,None,'ali'),(83,None,'hasan'),(95,None,'husayn'),(105,None,'sajjad'),(131,None,'baqir'),(147,None,'sadiq'),(177,None,'kazim'),(207,None,'rida'),(248,None,'jawad'),(271,None,'hadi'),(301,None,'askari'),(333,None,'mahdi'),(386,None,None)],
'16001_1':[(33,None,'nabi'),(290,None,'fatima'),(306,None,'ali'),(402,None,'hasan'),(420,None,'husayn'),(480,None,'sajjad'),(498,None,'baqir'),(514,None,'sadiq'),(550,None,None)],
'16052_2':[(0,None,'ali'),(76,'فلنبدأ','fatima'),(136,'ذكر الامام الثاني','hasan'),(212,'ذكر الامام الثالث','husayn'),(285,'ذكر الامام الرابع','sajjad'),(328,'ذكر الامام الخامس','baqir'),(367,'ذكر الامام السادس','sadiq'),(430,'ذكر الإمام السابع','kazim'),(431,None,None)],
'16020_1':[(3,None,'nabi'),(11,'الباب الثاني','ali'),(20,'الباب الثالث','fatima'),(24,'الباب الرابع','hasan'),(28,'الباب الخامس','husayn'),(35,'الباب السادس','sajjad'),(38,'الباب السابع','baqir'),(42,'الباب الثامن','sadiq'),(45,'الباب التاسع','kazim'),(48,'الباب العاشر','rida'),(51,'ذكر الامام التاسع','jawad'),(54,'الباب الثاني عشر','hadi'),(57,'الباب الثالث عشر','askari'),(60,'ذكر الامام القائم','mahdi'),(80,None,None)],
'16047_1':[(2,None,'ali'),(46,None,'fatima'),(52,None,'hasan'),(56,None,'husayn'),(62,None,'sajjad'),(65,None,'baqir'),(76,None,'sadiq'),(86,None,'kazim'),(96,None,'rida'),(107,None,'jawad'),(118,None,'hadi'),(123,None,'askari'),(128,None,'mahdi'),(136,None,None)],
'86423_1':[(4,None,'anbiya'),(93,None,'nabi'),(138,'مولد علي','ali'),(157,None,'hasan'),(163,None,'husayn'),(168,None,'sajjad'),(176,'و قام بالأمر بعده أبو جعفر','baqir'),(183,None,'sadiq'),(189,None,'kazim'),(201,None,'rida'),(216,None,'jawad'),(228,None,'hadi'),(242,None,'askari'),(257,None,'mahdi'),(275,'الفهرست',None)],
'86572_1':[(1,None,'husayn'),(212,None,None)],
'16057_1':[(2,None,'husayn'),(259,None,None)],
'22029_1':[(26,None,'p-adam'),(71,None,'p-idris'),(79,None,'p-nuh'),(96,None,'p-hud'),(104,None,'p-salih'),(110,None,'p-ibrahim'),(153,None,'p-lut'),(162,None,'p-dhulqarnayn'),(182,None,'p-yusuf'),(227,None,'p-ayyub'),(242,None,'p-shuayb'),(247,None,'p-musa'),(367,None,'p-luqman'),(378,None,'p-dawud'),(405,None,'p-sulayman'),(435,None,'p-saba'),(444,None,'p-zakariya'),(453,None,'p-isa'),(476,None,'p-armiya'),(484,None,'p-yunus'),(495,None,'p-kahf'),(504,None,'p-ukhdud'),(510,None,'p-others'),(535,None,None)],
}
for extra in ['16001_2','16052_3','86808_1','86808_2','27045_1','27045_2','15220_1','11008_43','11008_46','11008_50','11008_11','11008_12','11008_13','11008_14','27035_1','27035_2','22030_1','11008_15','11008_16','11008_17','11008_18','11008_19','11008_20','11008_21','11008_22','11008_35','11008_42','11008_44','11008_45','11008_47','11008_48','11008_49','11008_51']:
  f=f'/home/claude/sira/anch_{extra}.json'
  if os.path.exists(f):A[extra]=[tuple(x) for x in json.load(open(f))]
def clean(l):
  l=re.sub(r'\[\s*[\d٠-٩]+\s*\]','',l);l=re.sub(r'\(\s*[\d٠-٩]+\s*\)\s*$','',l)
  l=l.replace('صلى‌الله‌عليه‌وآله‌وسلم','صلى الله عليه وآله وسلم').replace('عليه‌السلام','عليه السلام').replace('‌',' ')
  return re.sub(r'\s+',' ',l).strip()
def chunk(l,n=900):
  if len(l)<=n*1.4:return [l]
  out=[];cur=''
  for s in re.split(r'(?<=[.!؟])\s+',l):
    if len(cur)+len(s)>n and cur:out.append(cur);cur=s
    else:cur=(cur+' '+s).strip()
  if cur:out.append(cur)
  return out
ISH=re.compile(r'^\W{0,3}((الباب|باب|الفصل|فصل|القسم|النور|ذكر)\b.{0,110}|[^.]{0,90}\)?)$')
def seg_paras(d,a,ap,b,bp):
  """فقرات من (صفحة a بعد نمط ap) إلى قبل (صفحة b عند نمط bp)"""
  out=[]
  for p in range(a,b+1):
    L=d.get(str(p));
    if not L:continue
    L=[[k,l] for k,l in L]
    if p==b:
      if not bp:break
      t=[];hit=False
      for k,l in L:
        if hit:break
        i=l.find(bp)
        if i>=0:
          if i>0:t.append([k,l[:i]])
          hit=True
        else:t.append([k,l])
      L=t if hit else []
    if p==a and ap:
      t=[];hit=False
      for k,l in L:
        if hit:t.append([k,l]);continue
        i=l.find(ap)
        if i>=0:t.append([k,l[i:]]);hit=True
      L=t if hit else L
    out+=L
  res=[]
  for k,l in out:
    l=clean(l)
    if not l or l in('*','* *') or re.search(r'صفحه بعدی|برويد|بدون متن|فارغة في النسخة',l):continue
    if k=='h' or (len(l)<120 and re.match(r'^\W{0,3}(الباب|باب|الفصل|فصل|النور ال|ذكر |\* ?\()',l)):res.append(['h',l.strip('*() ')])
    else:res+= [['p',x] for x in chunk(l)]
  return res
STARTS=('والإمام','والامام','وكان','وكانَ','كان','كانَ','فكان','وَكانَ','وكانت','ولمّا','ولما')
def merge_lines(P):
  out=[];cur='';i=0
  def flush():
    nonlocal cur
    if cur.strip():out.extend(['p',x] for x in chunk(cur.strip()))
    cur=''
  while i<len(P):
    k,l=P[i]
    if k=='h' and l.startswith('فصل'):
      flush();w=l.split(' ',1);out.append(['h','فصل']);cur=w[1] if len(w)>1 else '';i+=1;continue
    if k=='h' or l.strip('ُ ')=='باب' or (i==0 and len(P)>1 and P[1][0]=='h'):
      flush();h=[l];i+=1
      while i<len(P) and len(h)<7 and not P[i][1].startswith(STARTS) and len(' '.join(h))<240:h.append(P[i][1]);i+=1
      out.append(['h',' '.join(h)]);continue
    cur=(cur+' '+l).strip();i+=1
    if l.rstrip().endswith(('.','؟','!','».','.»')) and len(cur)>220:flush()
  flush()
  while out and out[-1][0]=='h' and len(out[-1][1])<14:out.pop()
  return out
PERS={}
for bv,anch in A.items():
  f=f'{SRC}/p_{bv}.json'
  if not os.path.exists(f):continue
  d=json.load(open(f));b=bv.split('_')[0]
  for i in range(len(anch)-1):
    p,pat,who=anch[i];q,qpat,_=anch[i+1]
    if not who:continue
    paras=seg_paras(d,p,pat,q,qpat)
    if b in ('27035','11008','15220','16001','27045','86423'):paras=merge_lines(paras)
    PERS.setdefault(who,[]).append({'b':b,'v':bv.split('_')[1],'from':p,'to':q,'p':paras})
json.dump(PERS,open('/home/claude/sira/out/_pers.json','w'),ensure_ascii=False)
if __name__=='__main__':
 for k,v in PERS.items():
  n=sum(len(x[1]) for s in v for x in s['p'])
  print(f'{k:14} {len(v)} مصادر  {n:8} حرف  ≈ {n//1500} صفحة')
