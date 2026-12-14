import urllib.request,urllib.parse,json,os,time
os.makedirs('sira/raw9',exist_ok=True)
P=[('a',"Create a rich, beautiful cinematic background for a joyful Shia Islamic celebration of Imam Reza's birth: a luminous golden dome and minarets with green banners, radiant festive lighting, elegant Islamic geometric ornament, vivid emerald and gold palette, no text, no letters, no people or faces. Leave calm empty space in the upper center for the title.",''),
('b','ornate islamic geometric arabesque pattern, gold leaf on deep emerald green, luxurious, intricate, symmetrical, high quality, no watermark, no text','' ),
('c','deep crimson and black mourning background, soft candle light, silhouette of a shrine dome, karbala, cinematic, high quality, no text','&enhance=true'),
('d','majestic mosque domes and minarets at golden hour, cinematic light, architectural photography, ultra detailed, 8k, no text','')]
for k,p,ex in P:
  u='https://image.pollinations.ai/prompt/'+urllib.parse.quote(p)+'?width=768&height=1344&nologo=true&safe=true&private=true&referrer=khadim-alitra&seed=42'+ex
  for t in range(3):
    try:
      r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=120);open('sira/raw9/%s.jpg'%k,'wb').write(r.read());print(k,'ok');break
    except urllib.error.HTTPError as e:print(k,e.code,e.read()[:120]);time.sleep(47)
  time.sleep(47)
