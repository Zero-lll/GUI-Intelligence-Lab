from v3_batch import *
import random,csv,collections
root=Path('output/master')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def freeze():
 assert not (root/'freeze.json').exists()
 data=read('output/v3/dataset-manifest.json');a=data[100:]
 seen={i for r in read('output/v3/runs.json')+[read(p) for p in Path('state/v3').glob('*.json')] for i in r['ids']}
 rms={v['id']:float(v['min_rms']) for v in csv.DictReader(open('output/v3/data-quality.csv',encoding='utf-8-sig')) if v['status']=='ok'}
 groups=collections.defaultdict(list)
 for r in a:
  i=r['sample_id']
  assert i not in seen and rms[i]>=6 and digest(image(r))==r['image_hash']
  assert not any(Path('.v3/cache',key(m,payload(r,'标准',960))+'.json').exists() for m in versions)
  groups[r['source_group'],r['target_type']].append(i)
 rand=random.Random(261220);ids=[]
 for k,v in sorted(groups.items()):ids.extend(rand.sample(v,(17 if len(v)==45 else max(1,int(len(v)*40/102+.5)))))
 rand.shuffle(ids);print(len(ids),ids)
 save(root/'freeze.json',dict(ids=ids,reserve=[r['sample_id'] for r in a if r['sample_id'] not in ids],models=versions,files={p:digest(p) for p in ['output/v3/dataset-manifest.json','v3_engine.py','infer_web.py','score.py','docs/evaluation/protocol.md','docs/v3/click-files.json','requirements.txt','vision-requirements.txt','click-requirements.txt']}))
def block(name,m,rows):
 f=root/(name+'-'+m+'.json')
 results=read(f) if f.exists() else {}
 if all(i in results for i,t in rows):return
 with contextlib.closing(Worker(m)) as worker:
  for i,t in [('warm'+str(len(results)),payload(read('output/v3/dataset-manifest.json')[0],'标准',960))]+rows:
   if i in results:continue
   start=time.perf_counter();d,c=worker.run(t,False);d['wall']=round((time.perf_counter()-start)*1000,2)
   start=time.perf_counter();worker.run(t,True) if not d.get('error') else None
   d['cache_ms']=round((time.perf_counter()-start)*1000,2)
   print(name,m,i,d.get('wall'),d.get('error'),flush=True)
   results[i]=d;save(f,results)
def run():
 a=read(root/'freeze.json');assert all(digest(k)==v for k,v in a['files'].items())
 web={r['sample_id']:r for r in read('output/v3/dataset-manifest.json')}
 for j,ms in enumerate([['GoClick','RapidOCR'],['RapidOCR','GoClick']]):
  for m in ms:block('E1'+str(j),m,[(i,payload(web[i],'标准',960)) for i in a['ids'][20*j:None if j else 20]])
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()

