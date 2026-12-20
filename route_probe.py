"""Low-memory serial probe. First three historical questions, no additional warmup."""
from master_run import *
from master_report import contains,resolve
tasks=read('output/v3/dataset-manifest.json')[:3]
f=root/'route-probe.json'
if f.exists():raise SystemExit('Probe already archived')
results=[]
start=time.perf_counter()
with contextlib.closing(Worker('RapidOCR')) as w:
 for r in tasks:
  t=time.perf_counter()
  a,_=w.run(payload(r,'标准',960),False)
  assert 'error' not in a
  results.append(dict(id=r['sample_id'],ocr=a['ms'],point=a['point'],model='RapidOCR' if a.get('point') and a.get('similarity',0)>=.45 else 'GoClick',ocr_wall=round(1000*(time.perf_counter()-t),2)))
  print(results[-1],flush=True)
with contextlib.closing(Worker('GoClick')) as w:
 for row,r in zip(results,tasks):
  if row['model']=='GoClick':
   t=time.perf_counter()
   a,_=w.run(payload(r,'标准',960),False)
   assert 'error' not in a
   row.update(point=a['point'],click=a['ms'],click_wall=round(1000*(time.perf_counter()-t),2))
  row['hit']=contains(resolve(r,row['point']),r['target_bbox'])
  print(row,flush=True)
save(f,dict(rows=results,total_ms=round(1000*(time.perf_counter()-start),2)))
