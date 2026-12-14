import urllib.request,json,time
SYS='أنت مصمّم جرافيك محترف لتطبيق إسلامي شيعي اسمه «خادم العترة». حوّل طلب المستخدم إلى خطة تصميم بصيغة JSON فقط، دون أي كلام آخر:\n{"prompt":"English prompt for the BACKGROUND image only (max 60 words): rich, beautiful, cinematic, no text, no letters, no people faces; keep a calm empty area for text at the chosen layout position","title":"عنوان عربي قصير وقوي، ٦ كلمات كحد أقصى","sub":"سطر عربي مكمّل، ١٦ كلمة كحد أقصى، أو فارغ","lay":"center|top|bottom|frame","col":"gold|white|dark","newimg":true}\nقواعد: لا تخترع حديثاً ولا آية ولا تنسب قولاً لأحد؛ إن كتب المستخدم نصاً بعينه فاستعمله حرفياً. استعمل الألقاب: النبي (صلى الله عليه وآله)، الإمام (عليه السلام)، السيدة الزهراء (عليها السلام). لا ترسم الأنبياء والأئمة والملائكة أبداً، بل الرموز: القباب والأضرحة والرايات والنور والزخارف. للأحزان والشهادة: ألوان داكنة وأسود وأحمر قاتم. للمواليد والأفراح: ألوان زاهية وذهبي وأخضر. إن لم يطلب المستخدم كتابة فاقترح عنواناً مناسباً. عند التعديل: غيّر ما طُلب فقط، واجعل newimg=false إن لم يتطلب التعديل تغيير الخلفية.'
for q in ['منشور لذكرى مولد الإمام الرضا عليه السلام','بطاقة تعزية بشهادة الإمام الحسين عليه السلام بألوان داكنة','خلفية جمعة مباركة']:
  t=time.time()
  try:
    r=urllib.request.urlopen(urllib.request.Request('https://text.pollinations.ai/openai?referrer=khadim-alitra',data=json.dumps({'model':'openai','private':True,'messages':[{'role':'system','content':SYS},{'role':'user','content':q}]}).encode(),headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'}),timeout=60)
    c=json.loads(r.read())['choices'][0]['message']['content']
  except Exception as e:c='ERR '+str(e)
  print('PLAN',round(time.time()-t,1),json.dumps(c,ensure_ascii=False));time.sleep(4)
