import hashlib,json
from pathlib import Path
data=json.JSONDecoder().raw_decode(Path('dist/hosted/index.html').read_text('utf8').split('window.bank28??=')[1])[0]
tasks=[]
for key in ['WC0-0001','WC0-0000','W236','W367','WC0-0029','W037','W164']:
 p=next(p for p in data if p['targets'][0]['id']==key)
 filename=p['sha']+'.webp'
 blob=(Path('dist/hosted/web')/filename).read_bytes()
 tasks.append(dict(id=key,file=filename,digest=hashlib.sha256(blob).hexdigest(),question=p['targets'][0]['question']))
Path('server/gui-lab-live/tasks.json').write_text(json.dumps(tasks,ensure_ascii=False,indent=2),'utf8')
