import json,urllib.request,os,math
os.makedirs('sira',exist_ok=True)
A=(44.3158,31.9960);B=(44.0324,32.6163)  # مرقد أمير المؤمنين ← مرقد الحسين (ع)
out={}
for prof in ['driving','foot']:
  u='https://router.project-osrm.org/route/v1/%s/%f,%f;%f,%f?overview=full&geometries=geojson'%(prof,A[0],A[1],B[0],B[1])
  try:
    j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'khadim-alitra/1.0'}),timeout=60))
    r=j['routes'][0];out[prof]={'dist':r['distance'],'n':len(r['geometry']['coordinates']),'coords':r['geometry']['coordinates']}
    print(prof,r['distance'],len(r['geometry']['coordinates']))
  except Exception as e:print(prof,'ERR',e)
json.dump(out,open('sira/arb_route.json','w'))
