import json,os,re,sys,collections
B=sys.argv[1];OUT=sys.argv[2];os.makedirs(OUT,exist_ok=True)
for book in ['al-kafi','risalat-al-huquq','mujam-al-ahadith-al-mutabara']:
    ch=collections.OrderedDict();titles={}
    root=os.path.join(B,'books',book)
    for dp,dn,fn in os.walk(root):
        for f in fn:
            if not re.fullmatch(r'\d+\.json',f):continue
            p=os.path.join(dp,f)
            try:d=json.load(open(p,encoding='utf-8'))
            except Exception:continue
            if d.get('kind')!='verse_detail' and 'verse' not in d.get('data',{}):continue
            v=d['data']['verse'];cp=d['data'].get('chapter_path','')
            t=d['data'].get('chapter_title') or {}
            titles[cp]=t.get('ar') if isinstance(t,dict) else t
            txt=' '.join(v.get('text') or []).strip()
            ch.setdefault(cp,[]).append([int(v.get('local_index') or 0),txt,d['data'].get('source_url','')])
    out=[[cp,titles.get(cp),[x[1:] for x in sorted(L)]] for cp,L in ch.items()]
    def key(r):return [int(x) if x.isdigit() else 0 for x in re.split(r'[:/]',r[0]) if x]
    out.sort(key=key)
    json.dump(out,open(os.path.join(OUT,book+'.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print(book,len(out),sum(len(r[2]) for r in out))
