"""Local WebClick test split. Distinguish screenshot IDs from per-instruction IDs."""
from webclick_import import root,revision,digest,groups
from pathlib import Path
import json
from collections import defaultdict
SOURCE='WebClick'
DIM='控件定位'
LOCK='496a5883bddabbc5439fc75fb152970576cf9d605aa76c1cb46c93d3dfb7eeca'
def attach(pages):
 path=root/'manifest.json'
 if not path.is_file():return {}
 data=path.read_bytes()
 if digest(data)!=LOCK:raise ValueError('WebClick 清单不符，请重建')
 manifest=json.loads(data)
 assert manifest['revision']==revision
 meta={}
 for x in manifest['items']:
  sid=x['id'];w,h=x['size'];a,b,c,d=x['box']
  area=(c-a)*(d-b)/(w*h)
  kind='未标注类型'
  parent=x['screen']
  item=dict(id=sid,scene=x['scene'],source=SOURCE,lang='英文',variant='base',split='公开测试',kind=kind,size=x['size'],sha=x['sha'],file=root/'images'/x['image'],tasks={DIM:[x['question'],x['box']]},difficulty='小' if area<.001 else '中' if area<.005 else '大')
  if sid!=parent:item['parent']=parent
  pages[sid]=item
  meta[sid]=dict(parent=parent,kind=kind,name=x['question'],host=SOURCE)
 return meta
def fine(p):
 a,b,x,y=p['tasks'][DIM][1]
 w,h=p['size']
 return (x-a)*(y-b)*500<w*h

def select(pages,x):
 if x.get('source')!=SOURCE or x.get('dim')!=DIM or x.get('count') not in (5,6,100):raise ValueError('请检查 WebClick 选题')
 out=[]
 for scene in sorted(set(x['scenes'])):
  if scene not in groups.values():raise ValueError('未知公开场景')
  by=defaultdict(list)
  for p in pages.values():
   if p['source']==SOURCE and p['scene']==scene and (x.get('ability')!='fine' or fine(p)) and p['file'].is_file():by[p['sha']].append(p)
  if x.get('ability')=='fine':
   rows=sorted(by.values(),key=len,reverse=True)
   n=x['count']
   subset=[t for v in rows for t in (v if n==100 else v[:5])]
   if not subset or (n!=100 and len(subset)<n):raise ValueError('该场景精细定位题不足')
   out.extend(subset if n==100 else subset[:n])
   continue
  first=next((v for v in by.values() if len(v)>=5),None)
  if not first or len(by)<2:raise ValueError('请恢复 WebClick 原始截图')
  if x['count']==100:out.extend(t for rows in by.values() for t in rows)
  else:
   out.extend(first[:5])
   if x['count']==6:out.append(next(v[0] for v in by.values() if v is not first))
 return out


def sample_pages(pages,x):
 # Rank by seeded digest, independent of file iteration, model and other scenes.
 from hashlib import sha256
 seed=x['page_seed']
 n=x['count']
 source=x['source']
 ability=x.get('ability','all')
 if type(seed)!=int or not 0<=seed<2**32 or n not in (5,15,30,100) or source not in ('ScreenSpot-v2',SOURCE) or x['dim']!=DIM:
  raise ValueError('请检查网页抽样设置')
 if ability not in ('all','fine','icon','text'):raise ValueError('未知能力')
 def rank(key):
  return sha256(f'pages-v1|{seed}|{source}|{key}'.encode()).digest()
 out=[]
 for scene in sorted(set(x['scenes'])):
  pool=defaultdict(list)
  for p in pages.values():
   if p['source']!=source or p.get('sealed') or p['scene']!=scene:continue
   if ability=='fine' and not fine(p):continue
   if ability in ('icon','text') and p['kind']!=ability:continue
   if not p['file'].is_file():raise ValueError('公开截图缺失，无法复现抽样')
   pool[p['sha']].append(p)
  if not pool:raise ValueError('该场景没有匹配的公开标注')
  for sha in sorted(pool,key=rank)[:None if n==100 else n]:
   out.extend(sorted(pool[sha],key=lambda t:rank(t['id']))[:5])
 return out
