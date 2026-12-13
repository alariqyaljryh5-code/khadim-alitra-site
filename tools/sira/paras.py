import json,re,html,glob
def paras(c):
  c=c.split('<hr')[0]
  c=re.sub(r'<a[^>]*_ftn[^>]*>.*?</a>','',c,flags=re.S)
  c=re.sub(r'<p[^>]*class="(KalamateKhas2?|rfdToc\d|Heading\w*)"[^>]*>(.*?)</p>',lambda m:'\n§H§'+m.group(2)+'\n',c,flags=re.S)
  c=re.sub(r'<span[^>]*class="Heading\w*"[^>]*>(.*?)</span>',lambda m:'\n§H§'+m.group(1)+'\n',c,flags=re.S)
  c=re.sub(r'<(br|/p|p|tr|/tr|table)[^>]*>','\n',c)
  c=re.sub(r'</t[dh]>',' … ',c)
  c=html.unescape(re.sub(r'<[^>]+>','',c))
  out=[]
  for l in c.split('\n'):
    l=re.sub(r'[ \t ]+',' ',l).strip()
    if not l or re.fullmatch(r'[\d٠-٩\s\-–…]+',l) or 'هذه الصفحة فارغة' in l or 'بدون متن' in l:continue
    if l.startswith('§H§'):
      h=l[3:].strip()
      if h:out.append(['h',h])
    else:out.append(['p',l])
  return out
if __name__=='__main__':
  for f in sorted(glob.glob('/tmp/sira/txt/*.json')):
    d=json.load(open(f));o={int(k):paras(v) for k,v in d.items()}
    json.dump(o,open(f.replace('/txt/','/p_'),'w'),ensure_ascii=False)
