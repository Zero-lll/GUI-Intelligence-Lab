"""Collect only selected ZIP entries from ScreenSpot-v2, validate CRC and bounds."""
from pathlib import Path
import json,io,struct,hashlib,zipfile,subprocess,concurrent.futures,zlib
from PIL import Image
ROOT=Path('.web')
ROOT.mkdir(exist_ok=True)
REV='5efbb1f1b5463a575f2eb7bc30fe29e49c15f93c'
BASE='https://huggingface.co/datasets/OS-Copilot/ScreenSpot-v2/resolve/'+REV+'/'
def fetch(name,start=None,end=None):
 args=['curl.exe','-fsSL','--retry','2','--max-time','45']
 if start!=None:args+=['--range',f'{start}-{end}','--max-filesize',str(end-start+1)]
 return subprocess.check_output(args+[BASE+name])
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
 meta=fetch('screenspot_web_v2.json')
 (ROOT/'web.json').write_bytes(meta)
 assert digest(meta)=='3e89e245d69f56a8e8f430917dc02f95b6fc36f8c8f2836c2cafe4dad10e823d'
 records=json.loads(meta)
 archive='screenspotv2_image.zip'
 offset=1330800000
 z=zipfile.ZipFile(io.BytesIO(fetch(archive,offset,1331012232)))
 chosen=[];seen=set()
 for site in ['gitlab','shop','forum','tool']:
  for kind in ['text','icon']:
   available=[(i,r) for i,r in enumerate(records) if r['data_type']==kind and r['data_source']==site]
   for i,r in sorted(available,key=lambda v:digest(('lab-v2-'+str(v[0])).encode())):
    if r['img_filename'] in seen:continue
    seen.add(r['img_filename']);chosen.append(dict(r,index=i,id=f'W{i:03}'))
    if len(chosen)%4==0:break
 assert len(chosen)==32
 def one(r):
  item=z.getinfo('screenspotv2_image/'+r['img_filename'])
  path=ROOT/(r['id']+'.png')
  if not path.exists():
   pos=item.header_offset+offset
   chunk=fetch(archive,pos,pos+item.compress_size+512)
   assert chunk[:4]==b'PK\x03\x04'
   a=30+sum(struct.unpack_from('<HH',chunk,26))
   blob=chunk[a:a+item.compress_size]
   if item.compress_type==8:blob=zlib.decompress(blob,-15)
   assert zlib.crc32(blob)==item.CRC
   path.write_bytes(blob)
  raw=path.read_bytes()
  assert zlib.crc32(raw)==item.CRC
  w,h=Image.open(path).size
  x,y,dx,dy=r['bbox']
  assert 0<=x<x+dx<=w and 0<=y<y+dy<=h,(r,w,h)
  r.update(size=[w,h],sha=digest(raw),revision=REV)
  print(r['id'],w,h,flush=True)
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(one,chosen))
 assert len({r['sha'] for r in chosen})==32
 (ROOT/'index.json').write_text(json.dumps(chosen,indent=2),encoding='utf8')
 inputs=[{k:r[k] for k in ['id','instruction','sha']} for r in chosen]
 (ROOT/'input.json').write_text(json.dumps(inputs),encoding='utf8')
 import shutil
 public=Path('bank/local')
 public.mkdir(exist_ok=True)
 for r in chosen:
  target=public/(r['id']+'.png')
  if not target.exists():shutil.copyfile(ROOT/target.name,target)
  assert digest(target.read_bytes())==r['sha']
if __name__=='__main__':main()
