import json,re,sys
P=[('nabi',r'رسول الله|النبي|المصطفى'),('ali',r'أمير المؤمنين|امير المؤمنين|علي بن أبي طالب'),('fatima',r'فاطمة|الزهراء'),
('hasan',r'الحسن بن علي(?! بن)|الحسن عليه|المجتبى|معاوية'),('husayn',r'الحسين عليه|كربلاء|عاشوراء|يزيد|ابن زياد|الطف'),
('sajjad',r'علي بن الحسين|زين العابدين|السجاد'),('baqir',r'الباقر|محمد بن علي بن الحسين'),('sadiq',r'الصادق|جعفر بن محمد'),
('kazim',r'الكاظم|موسى بن جعفر|هارون'),('rida',r'الرضا|علي بن موسى|المأمون'),('jawad',r'الجواد|أبي جعفر الثاني|ابي جعفر الثاني|المعتصم'),
('hadi',r'الهادي|علي بن محمد|المتوكل|ابي الحسن الثالث|أبي الحسن الثالث'),('askari',r'العسكري|أبي محمد الحسن|ابي محمد الحسن|المعتمد'),('mahdi',r'المهدي|القائم|صاحب الزمان|صاحب الأمر|الغيبة|الحجة')]
if __name__=='__main__':
  f=sys.argv[1];d=json.load(open(f));runs=[]
  for p in sorted(d,key=int):
    t=' '.join(l for k,l in d[p]);sc=[len(re.findall(r,t)) for _,r in P]
    best=max(range(len(P)),key=lambda i:sc[i]) if max(sc)>0 else -1
    n=P[best][0] if best>=0 else '-'
    if runs and runs[-1][0]==n:runs[-1][2]=int(p)
    else:runs.append([n,int(p),int(p)])
  print(' '.join(f'{n}:{a}-{b}' for n,a,b in runs))
  