"""Private local snapshot of catalogued website items only. Never included in the Pages or public source ZIP."""
from pathlib import Path
import hashlib, json,zipfile
from pro_data import fingerprint
rows=json.loads(Path('docs/pro/sites.json').read_bytes())
wanted={r['media']:r for r in rows}
assert len(rows)==len(wanted)
files={}
for f in Path('state/datasets').glob('*.json'):
 batch=json.loads(f.read_bytes())
 if len(batch)!=1 or batch[0]['sha'] not in wanted:continue
 p=batch[0];key=p['sha']
 assert p['source']=='导入 · 真实站点采集' and p['tasks']==wanted[key]['tasks']
 assert p['scene']==wanted[key]['scene'] and f.stem==fingerprint(batch)
 pic=Path('state/media',key+'.png')
 assert hashlib.sha256(pic.read_bytes()).hexdigest()==key
 files[key]=(f,pic)
assert set(files)==set(wanted)
dest=Path('dist/PRIVATE-WebScenes.zip')
dest.parent.mkdir(exist_ok=True)
tmp=dest.with_suffix('.partial')
with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_STORED) as z:
 for key in sorted(files):
  for f in files[key]:z.write(f)
with zipfile.ZipFile(tmp) as z:
 assert len(z.namelist())==2*len(files) and z.testzip() is None
tmp.replace(dest)
print(dest,len(files),dest.stat().st_size)

