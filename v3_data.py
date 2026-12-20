from fetch_web import *
from PIL import ImageChops,ImageStat
import csv,collections
out=Path('output/v3')
cache=Path('.v3/images')
def read(f):return json.loads(Path(f).read_text(encoding='utf8'))
def store(f,data):Path(f).write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
def download():
 cache.mkdir(exist_ok=True,parents=True)
 tail=Path('.weights/tail')
 if not tail.exists():
  tail.parent.mkdir(exist_ok=True);tail.write_bytes(fetch('screenspotv2_image.zip',1330800000,1331012232))
 z=zipfile.ZipFile(io.BytesIO(tail.read_bytes()))
 dev={r['img_filename'] for r in read('bank/real.json')['rows']}
 ls=list(dict.fromkeys(r['img_filename'] for r in read('.web/web.json') if r['img_filename'] not in dev))
 def one(name):
  f=cache/name
  item=z.getinfo('screenspotv2_image/'+name)
  if f.exists() and zlib.crc32(f.read_bytes())==item.CRC:return
  pos=item.header_offset+1330800000
  try:
   chunk=fetch('screenspotv2_image.zip',pos,min(1331012232,pos+item.compress_size+512))
   a=30+sum(struct.unpack_from('<HH',chunk,26))
   raw=chunk[a:a+item.compress_size]
   if item.compress_type==8:raw=zlib.decompress(raw,-15)
   assert zlib.crc32(raw)==item.CRC
   f.write_bytes(raw)
  except Exception as e:print(name,type(e).__name__,flush=True)
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(one,ls))
 print('files',len(list(cache.glob('*.png'))),len(ls))
if __name__=='__main__': download()
def prepare():
 from collections import defaultdict,deque
 import math,shutil
 dev=read('bank/real.json')['rows'];meta=read('.web/web.json')
 assert digest(Path('.web/web.json').read_bytes())=='3e89e245d69f56a8e8f430917dc02f95b6fc36f8c8f2836c2cafe4dad10e823d'
 seen={r['img_filename'] for r in dev};labels=set();group=defaultdict(deque)
 checks=[];hashes=set();thumbs=[]
 def thumb(f):
  gray=Image.open(f).convert('L')
  return gray.resize((32,18))
 for r in dev:
  thumbs.append(thumb('bank/local/'+r['id']+'.png'));hashes.add(r['sha'])
 for i,r in sorted(enumerate(meta),key=lambda x:digest(('v3-42-'+str(x[0])).encode())):
  name=r['img_filename'];f=cache/name;key='W%03d'%i;status='ok';dist=None
  if name in seen:status='development' if not f.exists() else 'shared_image'
  elif not f.exists():status='unavailable'
  elif r['instruction'] in ['log in by x account','check the weather news']:status='upstream_dispute'
  else:
   seen.add(name)
   a,b,u,v=r['bbox'];w,h=Image.open(f).size
   im=thumb(f)
   dist=min(ImageStat.Stat(ImageChops.difference(im,t)).rms[0] for t in thumbs)
   sha=digest(f.read_bytes())
   if not 0<=a<a+u<=w or not 0<=b<b+v<=h:status='bad_bbox'
   elif sha in hashes or dist<6:status='near_duplicate'
   else:
    thumbs.append(im);hashes.add(sha)
    site=r['data_source'];kind=r['data_type'];area=u*v/(w*h)
    scene={'gitlab':'后台管理','shop':'购物来源','forum':'论坛来源','tool':'工具来源'}.get(site,'Unknown')
    group[site,kind].append(dict(sample_id=key,page_id=key,dataset_name='ScreenSpot-v2',dataset_version=REV,split='test',website='Unknown',platform='Web',business_scene=scene,target_type=kind,instruction=r['instruction'],image_width=w,image_height=h,image_hash=sha,target_bbox=[a,b,a+u,b+v],target_area_ratio=area,element_density=None,difficulty='小' if area<.001 else '中' if area<.005 else '大',source=name,annotation_source='screenspot_web_v2.json#'+str(i),quality_status=status,source_group=site,center_distance=math.hypot((a+u/2)/w-.5,(b+v/2)/h-.5),words=len(r['instruction'].split())))
  checks.append([key,name,status,dist])
 rows=[]
 while any(group.values()):
  for site in ['gitlab','shop','forum','tool']:
   for kind in ['text','icon']:
    if group[site,kind]:rows.append(group[site,kind].popleft())
 print(len(rows),collections.Counter(q[2] for q in checks))
 assert len(rows)>=100 and len(checks)==437
 with (out/'data-quality.csv').open('w',encoding='utf-8-sig',newline='') as f:
  writer=csv.writer(f);writer.writerow(['id','image','status','min_rms']);writer.writerows(checks)
 target=out/'dataset-manifest.json'
 if target.exists():assert read(target)==rows
 else:store(target,rows)
if __name__=='__main__':prepare()
