import subprocess,sys,os,json,asyncio,time
subprocess.run([sys.executable,'-m','pip','install','-q','playwright','pillow'],check=True)
subprocess.run([sys.executable,'-m','playwright','install','--with-deps','chromium'],check=True,stdout=subprocess.DEVNULL)
from playwright.async_api import async_playwright
from PIL import Image,ImageDraw
os.makedirs('sira',exist_ok=True);OUT={'log':[],'req':[]}
Image.new('RGB',(800,600),(30,120,60)).save('sira/plain.jpg')
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch();pg=await (await b.new_context(viewport={'width':390,'height':844},user_agent='Mozilla/5.0 (Linux; Android 14; wv) AppleWebKit/537.36 Chrome/131 Mobile Safari/537.36')).new_page()
    pg.on('console',lambda m:OUT['log'].append(m.type+': '+m.text[:300]));pg.on('pageerror',lambda e:OUT['log'].append('ERR '+str(e)[:300]))
    pg.on('requestfailed',lambda r:OUT['log'].append('FAILREQ '+r.url[:150]+' '+str(r.failure)))
    def onreq(r):
      if 'pollinations' in r.url and r.method=='POST':OUT['req'].append(r.post_data[:3000])
    pg.on('request',onreq)
    await pg.add_init_script("try{if(!sessionStorage.getItem('i')){sessionStorage.setItem('i',1);localStorage.setItem('sakina-v1',JSON.stringify({cv:2,onb:true,city:0,x:{newsAt:Date.now(),qsHide:1}}))}}catch(e){}")
    await pg.goto('https://alariqyaljryh5-code.github.io/khadim-alitra-site/app/index.html?x=%d#x-aih'%time.time());await pg.wait_for_timeout(4000)
    await pg.set_content if False else None
    # صورة فيها نص عربي من صفحة مرسومة
    p2=await b.new_page(viewport={'width':900,'height':300});await p2.set_content('<div dir="rtl" style="font:44px Arial;padding:30px;background:#fff">بسم الله الرحمن الرحيم<br>العلم نور 2026</div>');await p2.screenshot(path='sira/ar.png')
    for f,q in [('sira/ar.png','ما المكتوب في الصورة؟'),('sira/plain.jpg','صف الصورة')]:
      t0=time.time();await pg.set_input_files('#aihcam',f);await pg.wait_for_timeout(2500)
      OUT['log'].append('ATT '+await pg.inner_text('.aihcomp'))
      await pg.fill('#aihq',q);await pg.click('[data-h=send]')
      try:await pg.wait_for_function("window.__kaAI.AIH.busy===false",timeout=150000)
      except Exception as e:OUT['log'].append('TIMEOUT '+str(e)[:100])
      OUT['log'].append('ANS %.0fs: '%(time.time()-t0)+await pg.locator('.aihm.ai').last.inner_text())
      OUT['log'].append('ATTSTATE '+json.dumps(await pg.evaluate("(()=>{const m=window.__kaAI.AIH.msgs.filter(x=>x.att&&x.att.length).pop();return m?m.att.map(a=>({k:a.kind,ocr:a.ocr})):null})()"),ensure_ascii=False))
    await pg.screenshot(path='sira/live.png',full_page=True)
    await b.close()
asyncio.run(m())
json.dump(OUT,open('sira/live_img.json','w'),ensure_ascii=False,indent=1)
print(json.dumps(OUT,ensure_ascii=False,indent=1)[:5000])
