import subprocess,sys,os,json,asyncio,time,urllib.request
subprocess.run([sys.executable,'-m','pip','install','-q','playwright','pillow'],check=True)
subprocess.run([sys.executable,'-m','playwright','install','--with-deps','chromium'],check=True,stdout=subprocess.DEVNULL)
from playwright.async_api import async_playwright
os.makedirs('sira',exist_ok=True);OUT={'log':[]}
# صورة حقيقية: شعار ويكيميديا لقطة (صورة مفتوحة الترخيص)
for n,u in [('cat','https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Cat03.jpg/640px-Cat03.jpg'),('mosque','https://upload.wikimedia.org/wikipedia/commons/thumb/5/5b/Imam_Reza_shrine_Mashhad.jpg/640px-Imam_Reza_shrine_Mashhad.jpg')]:
  try:urllib.request.urlretrieve(u,'sira/'+n+'.jpg');OUT['log'].append('got '+n)
  except Exception as e:OUT['log'].append('noimg '+n+' '+str(e))
for m in ['onnx-community/Florence-2-base-ft','onnx-community/Florence-2-base']:
  try:
    j=json.load(urllib.request.urlopen('https://huggingface.co/api/models/'+m+'/tree/main/onnx'))
    OUT['log'].append(m+' files: '+', '.join('%s=%dMB'%(x['path'].split('/')[-1],x.get('size',0)//1048576) for x in j))
  except Exception as e:OUT['log'].append(m+' tree err '+str(e)[:100])
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await b.new_page()
    pg.on('console',lambda m:OUT['log'].append('c: '+m.text[:300]))
    await pg.goto('https://alariqyaljryh5-code.github.io/khadim-alitra-site/app/index.html');await pg.wait_for_timeout(2000)
    import base64
    for n in ['cat','mosque']:
      if not os.path.exists('sira/'+n+'.jpg'):continue
      b64=base64.b64encode(open('sira/'+n+'.jpg','rb').read()).decode()
      for dt in ['q4','q8'] if n=='cat' else ['q4']:
        t0=time.time()
        r=await pg.evaluate("""async([b64,dt])=>{try{const T=await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@4.3.2/dist/transformers.web.min.js');
          const id='onnx-community/Florence-2-base-ft';let bytes=0;
          const model=await T.Florence2ForConditionalGeneration.from_pretrained(id,{dtype:dt,progress_callback:p=>{if(p.status==='done')console.log('done '+p.file)}});
          const proc=await T.AutoProcessor.from_pretrained(id);const tok=await T.AutoTokenizer.from_pretrained(id);
          const img=await T.RawImage.fromURL('data:image/jpeg;base64,'+b64);const t1=performance.now();
          const out={};for(const task of ['<MORE_DETAILED_CAPTION>','<OCR>']){const pr=proc.construct_prompts(task);const inp=await proc(img,pr);const g=await model.generate({...inp,max_new_tokens:120});const txt=tok.batch_decode(g,{skip_special_tokens:false})[0];out[task]=proc.post_process_generation(txt,task,img.size)}
          out.ms=performance.now()-t1;return JSON.stringify(out)}catch(e){return 'ERR '+e.stack}}""",[b64,dt])
        OUT['log'].append('%s %s %.0fs: %s'%(n,dt,time.time()-t0,r[:800]))
    await b.close()
asyncio.run(m())
json.dump(OUT,open('sira/live_vis.json','w'),ensure_ascii=False,indent=1);print(json.dumps(OUT,ensure_ascii=False,indent=1)[:6000])
