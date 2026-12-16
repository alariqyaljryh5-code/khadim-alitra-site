import json,urllib.request
j=json.load(urllib.request.urlopen(urllib.request.Request('https://api.llm7.io/v1/models',headers={'User-Agent':'Mozilla/5.0'})))
for x in j['data']:print(x['id'],x.get('tier'),x.get('model_type'),x.get('modalities',{}).get('input'),x.get('usage_based_only'),(x.get('context_window') or {}).get('tokens'))
