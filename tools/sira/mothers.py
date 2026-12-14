import json,re,glob,os
from compile import clean,BK
MO=[('m-amina','آمنة بنت وهب','أم رسول الله (ص)',r'آمنة|امنة بنت وهب|آمنه'),
('m-khadija','خديجة بنت خويلد','أم فاطمة الزهراء (ع)',r'خديجة'),
('m-fasad','فاطمة بنت أسد','أم أمير المؤمنين (ع)',r'فاطمة بنت أسد|فاطمة بنت اسد'),
('m-shahrbanu','شهربانويه (شاه زنان)','أم الإمام زين العابدين (ع)',r'شهربانو|شاه ?زنان|شاهزنان|سلافة|غزالة|بنت يزدجرد|بنت كسرى'),
('m-ummabdillah','فاطمة بنت الحسن (أم عبد الله)','أم الإمام الباقر (ع)',r'أم عبد الله بنت الحسن|ام عبد الله بنت الحسن|فاطمة بنت الحسن'),
('m-ummfarwa','أم فروة بنت القاسم','أم الإمام الصادق (ع)',r'أم فروة|ام فروة'),
('m-hamida','حميدة المصفّاة','أم الإمام الكاظم (ع)',r'حميدة'),
('m-najma','نجمة (تُكتَم)','أم الإمام الرضا (ع)',r'نجمة|تكتم|الطاهرة ام|خيزران المرسية|أروى'),
('m-sabika','سبيكة (الخيزران)','أم الإمام الجواد (ع)',r'سبيكة|خيزران|ريحانة'),
('m-samana','سمانة المغربية','أم الإمام الهادي (ع)',r'سمانة|سمانه'),
('m-hudayth','حُديث (سوسن)','أم الإمام العسكري (ع)',r'حديث(?=[^ا-ي]|$)|حديثة|سوسن|سليل'),
('m-narjis','نرجس','أم الإمام المهدي (عج)',r'نرجس|مليكة|صقيل|ريحانة')]
OWN={'m-khadija':['nabi','fatima'],'m-amina':['nabi'],'m-fasad':['ali','nabi'],'m-shahrbanu':['sajjad','husayn'],'m-ummabdillah':['baqir','hasan'],'m-ummfarwa':['sadiq'],'m-hamida':['kazim','sadiq'],'m-najma':['rida','kazim'],'m-sabika':['jawad','rida'],'m-samana':['hadi'],'m-hudayth':['askari'],'m-narjis':['mahdi','askari']}
P=json.load(open('/home/claude/sira/out/_pers.json'))
out={}
for k,name,sub,pat in MO:
  rx=re.compile(pat);secs=[]
  for who in OWN[k]:
    for s in P.get(who,[]):
      paras=s['p'];hits=[];inb=False
      for i,(t,l) in enumerate(paras):
        if t=='h':
          if re.match(r'^\W*(باب|أبواب|ابواب)',l) or len(l)<90:inb=bool(rx.search(l))
          if inb:hits.append('■ '+l)
          continue
        if inb:hits.append(l);continue
        if t!='p' or not rx.search(l):continue
        if len(l)>1200:   # فقرة طويلة: نافذة جمل حول الذكر
          S=re.split(r'(?<=[.!؟])\s+',l);idx=[j for j,x in enumerate(S) if rx.search(x)]
          keep=sorted({j for i2 in idx for j in range(max(0,i2-3),min(len(S),i2+6))})
          l=' '.join(S[j] for j in keep)
        hits.append(l)
      # دمج المتتالي وإزالة المكرر
      seen=set();H=[]
      for h in hits:
        key=h[:80]
        if key in seen:continue
        seen.add(key);H.append(h)
      if H:secs.append({'b':s['b'],'v':s['v'],'from':s['from'],'to':s['to'],'who':who,'p':[(['h',x[2:]] if x.startswith('■ ') else ['p',x]) for x in H]})
  out[k]={'t':name,'sub':sub,'secs':secs}
  print(k,len(secs),sum(len(x[1]) for s in secs for x in s['p'])//1500,'صفحة')
json.dump(out,open('/home/claude/sira/out/_mothers.json','w'),ensure_ascii=False)
