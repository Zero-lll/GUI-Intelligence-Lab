from pro_data import *
from v3_batch import Worker,versions
from infer_web import template,grammar
import contextlib,time,re,os
liquid='LFM2.5-VL'
revs={**versions,liquid:'450M-Q4_K_M-1abed04b'}
loc=[dims[i] for i in [2,5,9]]
def prompt(q,d,v='P1'):
 text=template.format(q) if d in loc else q+(' Coordinates if requested: [x,y] in 0 to 1000.' if d==dims[8] else '')+' Return the answer only.'
 return text if v=='P1' else 'Read the visible interface carefully. '+text
@contextlib.contextmanager
def adapter(m,c=None):
 if m in ('GoClick','RapidOCR'):
  with contextlib.closing(Worker(m)) as w:
   def call(path,sha,q,d,opt):
    t=dict(path=path.as_posix(),sha=sha,scheme='标准',side=opt['side'],instruction=q,extra='')
    result,_=w.run(t,True,opt['timeout'])
    return {k:v for k,v in result.items() if k not in ('lines','prompt')}
   yield call
 elif m in [liquid,'SmolVLM']:
  from local_vlm import ask,server
  with server(m==liquid) as port:
   def call(path,sha,q,d,opt):
    t=prompt(q,d,opt['template'])
    fmt=grammar if d in loc else ''
    if d==dims[8]:fmt=grammar.replace('root ::=','root ::= "not_found" | "disabled" | "ambiguous" |')
    r=ask(port,path,t,fmt,48 if d==dims[6] else 20,opt['side'],opt['timeout'],'liquid' if m==liquid else 'SmolVLM-256M')
    if d in loc:
     try:r['point']=json.loads(r['raw'])
     except ValueError:r['point']=None
    return r
   yield call
 else:
  from pro_registry import remote
  yield lambda path,sha,q,d,opt:remote(c,path,sha,prompt(q,d,opt['template']),opt)
default=dict(side=960,template='P1',timeout=150)
def run_one(call,r,path,d,opt):
 t=time.perf_counter()
 if hashlib.sha256(path.read_bytes()).hexdigest()!=r['sha']:raise ValueError('图像指纹变化')
 result=call(path,r['sha'],r['tasks'][d][0],d,opt)
 result['wall']=round((time.perf_counter()-t)*1000,2)
 return result
def trial(m):
 a=read(root/'protocol.json')
 suite=read(root/'suite.json')
 assert a['suite']==fingerprint(suite['pages']) and a['engine']==hashlib.sha256(Path('pro_engine.py').read_bytes()).hexdigest()
 pages={p['id']:p for p in suite['pages']}
 f=root/('trial-'+m+'.json')
 log=read(f) if f.exists() else {}
 plan=[(i,d) for i,d in a['plan'] if m not in ('GoClick','RapidOCR') or d in loc]
 if all(i+d in log for i,d in plan):return
 with adapter(m) as call:
  for i,d in plan:
   if i+d in log:continue
   r=pages[i]
   try:z=run_one(call,r,root/'pages'/(i+'.png'),d,default)
   except Exception as e:z=dict(error=type(e).__name__)
   print(m,i,d,z.get('raw','')[:50],z.get('ms'),z.get('error'),flush=True)
   log[i+d]=dict(id=i,dimension=d,**z)
   save(f,log)
   if z.get('error'):break
if __name__=='__main__':
 if 'freeze' in sys.argv:
  assert not (root/'protocol.json').exists()
  plan=[('N000',dims[5])]+[(f'N{j}5{lang}',dims[5]) for lang in range(2) for j in range(8)]+[(f'N{j}51',dims[k]) for k in (4,8) for j in range(8)]+[(f'N{j}61'+x,dims[9]) for j in (0,3) for x in ('','x')]+[('N751',dims[k]) for k in (0,1,2,3,6,7)]
  save(root/'protocol.json',dict(suite=read(root/'suite.json')['version'],engine=hashlib.sha256(Path('pro_engine.py').read_bytes()).hexdigest(),plan=plan,models=revs,options=default))
 else:
  for m in sys.argv[1:]:trial(m)
