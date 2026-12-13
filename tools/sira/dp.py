import json,re,sys
from seg import P
IDX={n:i for i,(n,_) in enumerate(P)}
def scores(d,pages):
  S=[[len(re.findall(r,' '.join(l for k,l in d[str(p)]))) for _,r in P] for p in pages]
  m=[sum(s[i] for s in S)/len(S) for i in range(len(P))]
  return [[(s[i]-m[i])/(m[i]+1) for i in range(len(P))] for s in S]
def seg(f,order,a,b):
  d=json.load(open(f));pages=[p for p in range(a,b+1) if str(p) in d]
  S=scores(d,pages);K=len(order);N=len(pages);NEG=-1e9
  best=[[NEG]*K for _ in range(N)];bk=[[0]*K for _ in range(N)]
  for k in range(K):best[0][k]=S[0][IDX[order[k]]] if k==0 else NEG
  for i in range(1,N):
    run=NEG;arg=0
    for k in range(K):
      if best[i-1][k]>run:run=best[i-1][k];arg=k
      best[i][k]=run+S[i][IDX[order[k]]]-(0 if arg==k else 1.5);bk[i][k]=arg
  k=max(range(K),key=lambda k:best[N-1][k]);lab=[0]*N
  for i in range(N-1,-1,-1):lab[i]=k;k=bk[i][k]
  segs=[]
  for i,p in enumerate(pages):
    n=order[lab[i]]
    if segs and segs[-1][0]==n:segs[-1][2]=p
    else:segs.append([n,p,p])
  return segs,d
if __name__=='__main__':
  f,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);order=sys.argv[4].split(',')
  segs,d=seg(f,order,a,b)
  for n,x,y in segs:
    print(f'{n:7} {x}-{y} | '+' '.join(l for k,l in d[str(x)])[:160])
