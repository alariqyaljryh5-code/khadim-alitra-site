import gzip,json,re,html,glob,os,collections
os.makedirs('/tmp/sira/txt',exist_ok=True)
tags=collections.Counter()
for f in sorted(glob.glob('/tmp/sira/sira/raw/*_*.json.gz')+glob.glob('/tmp/sira3/sira/raw3/*_*.json.gz')+glob.glob('/tmp/sira4/sira/raw4/*_*.json.gz')+glob.glob('/tmp/sira5/sira/raw5/*_*.json.gz')+glob.glob('/tmp/sira7/sira/raw7/*_*.json.gz')+glob.glob('/tmp/sira10/sira/raw10/*_*.json.gz')):
  b,v=re.findall(r'(\d+)_(\d+)',f)[0];d=json.load(gzip.open(f,'rt'));out={}
  for p,t in d.items():
    m=re.search(r'id="book-page-content".*?</ul>\s*</div>(.*?)</td>',t,re.S)
    c=m.group(1) if m else ''
    for x in re.findall(r'<(\w+)[^>]*class="([^"]+)"',c):tags[x]+=1
    MAP={'7':'(عليه السلام)','8':'(عليهما السلام)','9':'(صلى الله عليه وآله)','1':'(رحمه الله)','2':'(رضي الله عنه)','/':'(رضي الله عنها)',':':'(عليهم السلام)'}
    c=re.sub(r'<span class="(?:rfd)?Alaem">\s*([^<]*?)\s*</span>',lambda m:' '+MAP.get(m.group(1),m.group(1) if not re.fullmatch(r'[0-9;]',m.group(1)) else '')+' ',c)
    out[int(p)]=c
  json.dump(out,open(f'/tmp/sira/txt/{b}_{v}.json','w'),ensure_ascii=False)
print(tags.most_common(20))
