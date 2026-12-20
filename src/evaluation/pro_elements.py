"""Question identities are independent from screenshot identities. No changes to historical trials."""
from pathlib import Path
import json,hashlib
from v3_engine import match as match_text
from v3_batch import key
SOURCE='真实网页 · 多元素'
DIM='控件定位'
def read(name):return json.loads(Path(name).read_bytes())
def attach(pages):
 targets=read('docs/pro/elements.json')
 result={}
 for p in list(pages.values()):
  spec=targets.get(p['sha'])
  if not spec or p.get('sealed') or not p['source']=='导入 · 真实站点采集':continue
  assert spec['scene']==p['scene'] and len(spec['targets'])==5 and p['size']==[1366,840]
  boxes=[]
  for j,t in enumerate(spec['targets'],1):
   x,y,l,b=t['box']
   assert 0<=x<l<=1366 and 0<=y<b<=840
   assert all(l<=u or x>=w or b<=v or y>=h for u,v,w,h in boxes)
   boxes.append(t['box'])
   sid=p['id']+'-E'+str(j)
   meta=dict(parent=p['id'],kind=t['kind'],name=t['name'],host=spec['host'])
   pages[sid]=dict(p,id=sid,source=SOURCE,kind=t['kind'],parent=p['id'],tasks={DIM:['Locate the '+t['name'],t['box']]})
   result[sid]=meta
 return result
def plan_elements(pages,x):
 n=x['count']
 if n not in (5,6,100) or x['dim']!=DIM:raise ValueError('多元素定位仅支持五题、六题或深入模式')
 scope=x['element_scope']
 sites={r['media']for r in read('docs/pro/sites.json')}
 selected=sorted({s for scenes in scope.values() for s in scenes})
 if not selected:raise ValueError('请选择场景')
 out=[]
 for scene in selected:
  pool=[p for p in pages.values() if p['scene']==scene and scene in scope.get(p['source'],[]) and not p.get('sealed') and p['file'].is_file() and (p['source']=='ScreenSpot-v2' or p['sha'] in sites)]
  primary=next((p for p in pool if p['id']+'-E1' in pages),None)
  if not primary:raise ValueError(scene+' 缺少多元素标注或原图，请恢复本机题库')
  focus=[pages[primary['id']+'-E'+str(j)] for j in range(1,6)]
  others=sorted((p for p in pool if p['sha']!=primary['sha']),key=lambda p:p['id'])
  if n==6 and not others:raise ValueError(scene+' 缺少第二张可用截图')
  out.extend(focus+(others if n==100 else others[:n-5]))
 return out
def replay_text(p,opt):
 # The OCR detector sees pixels only. Re-score its original regions for a new instruction.
 if not p.get('parent'):return
 if hashlib.sha256(p['file'].read_bytes()).hexdigest()!=p['sha']:raise ValueError('截图已变化')
 first=p['id'][:-1]+'1'
 if first==p['id']:return
 q='Locate the '+read('docs/pro/elements.json')[p['sha']]['targets'][0]['name']
 task=dict(path=p['file'].as_posix(),sha=p['sha'],scheme='标准',side=opt['side'],instruction=q,extra='')
 f=Path('.v3/cache',key('RapidOCR',task)+'.json')
 if f.exists():
  raw=read(f)
  if 'lines' in raw and 'size' in raw:
   return dict(**match_text(raw['lines'],p['tasks'][DIM][0],raw['size']),raw='OCR',cached=True,reused_regions=True)

