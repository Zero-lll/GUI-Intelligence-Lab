"""Derive a new score snapshot without mutating any run or touching a model."""
from v3_batch import *
from v3_score import grade,stats,sha
from v3_engine import point
import re
def derive(run,cat):
 a=[]
 if run['status']!='已完成' or len(set(run['ids']))!=len(run['ids']) or len(run['rows'])!=len(run['ids']):raise ValueError('仅支持完整记录')
 for i,d in zip(run['ids'],run['rows']):
  if i!=d['id']:raise ValueError('顺序不一致')
  raw=d.get('raw','')
  if run['model']=='GoClick':
   found=re.findall(r'<loc_(\d+)>,?\s*<loc_(\d+)>',raw)
   pt=list(map(int,found[0])) if len(found)==1 else None
  elif run['model'] in ['RapidOCR','Hybrid']:pt=d.get('point')
  else:pt=point(raw)
  a.append(grade(cat[i],dict(raw=raw,point=pt,dimension=d.get('dimension'),cost=None)))
 return dict(parent=run['id'],origin=sha(run),rule=sha([Path(f).read_bytes().hex() for f in ['score.py','v3_score.py','rescore.py']]),calls=0,rows=a,stats=stats(a))
if __name__=='__main__':
 cat={r['sample_id']:r for f in ['dataset-manifest','controls'] for r in read('output/v3/'+f+'.json')}
 cat.update({r['sample_id']:r for r in dev()})
 for f in ['output/v3/runs.json','output/master/runs.json']:
  for r in read(f):
   d=derive(r,cat)
   assert d['stats']['hits']==r['stats']['hits'],r['id']
   save(Path('output/master/derived')/(r['id']+'-'+d['rule'][:10]+'.json'),d)
   print(r['id'],d['stats']['hits'],len(d['rows']),d['origin'][:10])
