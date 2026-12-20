"""Locked secondary comparison, same Chinese pixels. No access to the target when rewriting."""

from pro_engine import *
def rewrite(q):
 name,action=re.fullmatch(r'指出 (.+) 的(.+?)按钮位置，即使禁用也定位',q).groups()
 return action+' button for '+name
def check(run=False):
 path=root/'ab.json';dim=dims[5]
 ids=['N020','N320']+['N'+str(i)+'70' for i in range(8)]
 protocol=dict(ids=ids,sha=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),version=revs['GoClick'])
 if not path.exists() and run:save(path,dict(protocol=protocol,rows=[]))
 a=read(path);assert a['protocol']==protocol
 pages={p['id']:p for p in read(root/'suite.json')['pages']}
 with adapter('GoClick') as call:
  for i in ids:
   r=pages[i];q=r['tasks'][dim][0]
   for arm,instruction in enumerate([q,rewrite(q)]):
    if any(x['id']==i and x['arm']==arm for x in a['rows']):continue
    assert run
    t=time.perf_counter()
    try:z=call(root/'pages'/(i+'.png'),r['sha'],instruction,dim,default)
    except Exception as e:z={'error':type(e).__name__}
    a['rows'].append(dict(id=i,arm=arm,instruction=instruction,wall=round((time.perf_counter()-t)*1000,2),**z))
    save(path,a)
    if z.get('error'):raise RuntimeError('worker interrupted')
    print(i,arm,z.get('point'),z.get('error'),flush=True)
 from pro_score import grade
 assert len(a['rows'])==20
 for sample in (ids[:2],ids[2:]):
  print('N',len(sample),'plain vs short',[sum(grade(pages[x['id']],dim,x)['hit'] for x in a['rows'] if x['arm']==j and x['id'] in sample) for j in [0,1]])
if __name__=='__main__':check('run' in sys.argv)
