"""Pin official WebClick shards. Keep images local and retain source coordinates."""
from pathlib import Path
import json,hashlib,io,collections
from PIL import Image
root=Path('.v3/webclick')
revision='e1c3ddcd82387794b000b31e2d6cecf026783848'
checks=['7dcb01cb8e9b58a4b49663f817c46aa40a7c2343ce52ffa3708a21af89cc12f2','d816831a0e7f2f152731f21e368e5167d890f5c576ace19b0110d34cdcc0e0d7','322f862d90d1750fdb7d93a9e185cc32b2332148211a8912f7607fa1ddbcf3e0','69fc523c07633a6b31fd5be50538293181d4e51913eee7b4d9deb0edaadcf24d']
def fetch(i):
 import requests
 root.mkdir(exist_ok=True,parents=True)
 f=root/f'test-{i:05d}-of-00004.parquet'
 if not f.exists():
  t=f.with_suffix('.part')
  with requests.get('https://huggingface.co/datasets/Machivelli/WebClick/resolve/'+revision+'/'+f.name+'?download=true',stream=True,timeout=60) as response,t.open('wb') as out:
   response.raise_for_status()
   for b in response.iter_content(262144):out.write(b)
  if hashlib.sha256(t.read_bytes()).hexdigest()!=checks[i]:raise ValueError('Shard hash mismatch')
  t.replace(f)
 if hashlib.sha256(f.read_bytes()).hexdigest()!=checks[i]:raise ValueError('Unexpected file')
 return f
groups={'agentbrowse':'智能体浏览','humanbrowse':'人工浏览','calendars':'日历操作'}
def digest(data):return hashlib.sha256(data).hexdigest()
def prepare():
 import pyarrow.parquet as pq,math
 folder=root/'images';folder.mkdir(exist_ok=True,parents=True)
 seen={};items=[];rejected=[];refs=set()
 for i in range(4):
  offset=0
  for batch in pq.ParquetFile(fetch(i)).iter_batches(batch_size=12):
   for d in batch.to_pylist():
    sid=f'WC{i}-{offset:04d}';offset+=1
    raw=d['image']
    sha=digest(raw)
    im=Image.open(io.BytesIO(raw))
    w,h=im.size
    assert im.format in ['PNG','JPEG','WEBP'] and w*h<=6000000
    im.verify()
    q=d['instruction'].strip()
    x,y,l,b=d['bbox']
    coords=[math.ceil(a*n) for a,n in zip([x,y,l,b],[w,h,w,h])]
    ref=(sha,q.casefold())
    if not (0<=x<l<=1 and 0<=y<b<=1 and coords[2]>coords[0] and coords[3]>coords[1] and q and ref not in refs):
     rejected.append(dict(id=sid,reason='duplicate' if ref in refs else 'invalid',bbox=d['bbox']));continue
    refs.add(ref)
    filename=sha+'.'+im.format.lower()
    f=folder/filename
    if not f.exists():f.write_bytes(raw)
    if digest(f.read_bytes())!=sha:raise ValueError('Image hash mismatch')
    parent=seen.setdefault(sha,sid)
    items.append(dict(id=sid,screen=parent,scene=groups[d['bucket']],bucket=d['bucket'],sha=sha,size=[w,h],image=filename,question=q,original_box=d['bbox'],box=coords))
  print('shard',i,offset,flush=True)
 assert len(items)+len(rejected)==1639
 out=dict(revision=revision,items=items,rejected=rejected)
 temp=root/'manifest.new'
 temp.write_bytes(json.dumps(out,ensure_ascii=False,separators=(',',':')).encode())
 temp.replace(root/'manifest.json')
 print(len(items),len(seen),collections.Counter(r['scene']for r in items),collections.Counter(r['reason'] for r in rejected))
 print('manifest',digest((root/'manifest.json').read_bytes()))
if __name__=='__main__':prepare()

