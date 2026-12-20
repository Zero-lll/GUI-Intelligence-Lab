import subprocess,sys,json,time,os,hashlib,contextlib,threading,queue
from pathlib import Path
from contextvars import ContextVar
shared_click=ContextVar('shared_click',default=False)
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def save(p,d):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 t=p.with_suffix('.tmp');t.write_text(json.dumps(d,ensure_ascii=False),encoding='utf8');os.replace(t,p)
def dev():
 return [dict(sample_id=r['id'],source=r['id']+'.png',image_hash=r['sha'],instruction=r['instruction'],split='dev',business_scene=r['data_source'],difficulty='开发',target_bbox=r['target'],image_width=r['size'][0],image_height=r['size'][1],target_type=r['data_type']) for r in read('bank/real.json')['rows'][::4]+read('bank/real.json')['rows'][1::4]]
def image(r):
 return Path({'test':'.v3/images','dev':'bank/local','control':'.v3/controls'}[r['split']])/r['source']
def payload(r,scheme,side,extra=''):
 return dict(path=image(r).as_posix(),sha=r['image_hash'],scheme=scheme,side=side,instruction=r['instruction'],extra=extra)
versions={'GoClick':'05633a49-greedy-768','SmolVLM':'Q8_0-b13368','RapidOCR':'1.4.4-ppv4'}
def key(m,t):return hashlib.sha256(json.dumps([versions[m],t],sort_keys=True).encode()).hexdigest()
class Worker:
 def __init__(self,m):self.m=m;self.proc=None
 def close(self):
  if self.proc:
   with contextlib.suppress(OSError):self.proc.stdin.close()
   try:self.proc.wait(15)
   except subprocess.TimeoutExpired:self.proc.terminate()
   self.log.close()
 def run(self,t,use=True,timeout=240):
  m=self.m;f=Path('.v3/cache',key(m,t)+'.json')
  if use and f.exists():return read(f),True
  if self.proc is None:
   exe={'RapidOCR':'.vision','GoClick':'.click','SmolVLM':'.lab'}[m]+'/Scripts/python.exe'
   self.log=open('.v3/'+m+'.log','a',encoding='utf8')
   script='pro_click.py' if m=='GoClick' and shared_click.get() else 'v3_engine.py'
   self.proc=subprocess.Popen([exe,'-u',script,m],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,encoding='utf8',env={**os.environ,'PYTHONUTF8':'1'})
  self.proc.stdin.write(json.dumps(t)+'\n');self.proc.stdin.flush()
  result=queue.Queue()
  threading.Thread(target=lambda:result.put(self.proc.stdout.readline()),daemon=True).start()
  try:line=result.get(timeout=timeout)
  except queue.Empty:
   self.proc.terminate()
   raise TimeoutError()
  if not line:raise RuntimeError('worker exited')
  d=json.loads(line)
  if not d.get('error'):
   d['created']=time.time()
   if f.exists():save(Path('.v3/repeats',f.stem+'-'+str(time.time_ns())+'.json'),d)
   else:save(f,d)
  return d,False
def batch(m,n,scheme='标准',side=960,split='test'):
 tasks=dev() if split=='dev' else read('output/v3/dataset-manifest.json')
 with contextlib.closing(Worker(m)) as worker:
  for i,r in enumerate(tasks[:int(n)]):
   t=payload(r,scheme,int(side));d,c=worker.run(t)
   print(i+1,r['sample_id'],d.get('point'),d.get('ms'),d.get('peak_mb'),d.get('error'),c,flush=True)
   if d.get('error'):break
if __name__=='__main__':batch(*sys.argv[1:])

