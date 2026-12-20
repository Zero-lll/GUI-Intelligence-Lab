"""Freeze the exact published WebP hashes and prompts, without labels."""
import hashlib,json
from pathlib import Path
data=json.JSONDecoder().raw_decode(Path('dist/hosted/index.html').read_text('utf8').split('window.bank28??=')[1])[0]
tasks=[]
for p in data:
 filename=p['sha']+'.webp'
 blob=(Path('dist/hosted/web')/filename).read_bytes()
 tasks.append(dict(file=filename,digest=hashlib.sha256(blob).hexdigest(),targets={q['id']:q['question'] for q in p['targets']}))
assert len(tasks)==585 and len({k for p in tasks for k in p['targets']})==1763
Path('server/gui-lab-live/pages.json').write_text(json.dumps(tasks,ensure_ascii=False,separators=(',',':')),'utf8')
