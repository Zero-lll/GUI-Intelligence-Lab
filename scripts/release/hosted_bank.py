from pathlib import Path
from hashlib import sha256
import shutil, json
from PIL import Image
from pro_bank import banks
import public_web

def export(site):
 import os
 if os.getenv('LAB_ARCHIVE_WEB'):
  from plan36 import catalog
  src=Path(os.environ['LAB_ARCHIVE_WEB'])
  data=list(catalog())
  (site/'web').mkdir(exist_ok=True)
  for r in json.loads(Path('server/gui-lab-live/pages.json').read_bytes()):
   raw=(src/'web'/r['file']).read_bytes()
   if sha256(raw).hexdigest()!=r['digest']:raise ValueError('unexpected WebP digest')
   (site/'web'/r['file']).write_bytes(raw)
  for name in ('NOTICE.txt','Apache-2.0.txt'):shutil.copyfile(src/name,site/name)
  return data
 pages=banks(Path('.v3/empty-release-directory'))
 public_web.attach(pages)
 out={}
 folder=site/'web'
 folder.mkdir(parents=True,exist_ok=True)
 for i,r in pages.items():
  if r['source'] not in ('ScreenSpot-v2','WebClick') or r.get('sealed'):continue
  q,box=r['tasks']['控件定位']
  w,h=r['size']
  key=r['sha']
  assert sha256(r['file'].read_bytes()).hexdigest()==key
  assert 0<=box[0]<box[2]<=w and 0<=box[1]<box[3]<=h
  page=out.setdefault(key,dict(scene=r['scene'],source=r['source'],kind=r['kind'],sha=key,w=w,h=h,targets=[]))
  assert page['scene']==r['scene']
  page['targets'].append(dict(id=i,question=q,box=box,fine=public_web.fine(r)))
  dest=folder/(key+'.webp')
  if not dest.exists():
   with Image.open(r['file']) as im:
    assert im.size==(w,h)
    im.convert('RGB').save(dest,'WEBP',quality=92,method=3)
 assert len(out)==585 and sum(len(x['targets']) for x in out.values())==1763
 shutil.copyfile('docs/Apache-2.0.txt',site/'Apache-2.0.txt')
 (site/'NOTICE.txt').write_text("""Public benchmark screenshots and annotations
WebClick https://huggingface.co/datasets/Machivelli/WebClick/tree/e1c3ddcd82387794b000b31e2d6cecf026783848
ScreenSpot-v2 https://huggingface.co/datasets/OS-Copilot/ScreenSpot-v2/tree/5efbb1f1b5463a575f2eb7bc30fe29e49c15f93c
Dataset cards list Apache-2.0. See Apache-2.0.txt.
GUI Intelligence Lab selects web tasks, groups annotations and converts screenshots to WebP at original dimensions for browser evaluation. Third-party website content belongs to its respective owners.
""",'utf8')
 return list(out.values())
if __name__=='__main__':
 from collections import Counter
 data=export(Path('dist/hosted'))
 print(Counter(p['scene'] for p in data),data[0])
