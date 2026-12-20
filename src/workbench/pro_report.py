from pro_bank import *
from pro_registry import *
from pro_score import grade,aggregate
def checkpoint(complete=True):
 protocol=read(root/'protocol.json');tasks={p['id']:dict(p,risk_marked=True) for p in read(root/'suite.json')['pages']}
 runs=[];pilot={};rows={}
 for m in revs:
  f=root/('trial-'+m+'.json')
  if not f.exists():continue
  log=read(f);pilot[m]=log.get('N000'+dims[5],{})
  for k in dims:
   if m in ('GoClick','RapidOCR') and k not in loc:continue
   ids=[i for i,d in protocol['plan'] if d==k and i!='N000']
   if not ids:continue
   if complete:assert all(i+k in log for i in ids),(m,k)
   run='P1-'+m+'-'+str(dims.index(k));a=[]
   for i in ids:
    z=log.get(i+k,dict(error='未执行'))
    a.append(grade(tasks[i],k,dict(z,fee=0)))
   rows[run]=a
   runs.append(dict(id=run,name=m,model=m,rev=revs[m],ids=ids,source='Studio 5',dim=k,status='完成' if not any(x['error'] for x in a) else '部分失败',type='正式实测',done=len(a),n=len(a),failed=sum(bool(x['error']) for x in a),date='2026-12-20',finger=fingerprint([protocol['suite'],ids,k,default]),stats=aggregate(a),options=default))
 if (root/'ab.json').is_file():
  test=read(root/'ab.json')
  assert hashlib.sha256(Path('pro_ab.py').read_bytes()).hexdigest()==test['protocol']['sha']
  k=dims[5];ids=test['protocol']['ids'][2:]
  for arm in [0,1]:
   run='AB-'+str(arm);a=[]
   for t in test['rows']:
    if t['arm']==arm and t['id'] in ids:
     x=grade(tasks[t['id']],k,dict(t,fee=0));x['sent_question']=t['instruction'];a.append(x)
   assert [x['id'] for x in a]==ids
   rows[run]=a
   runs.append(dict(id=run,name='GoClick · '+['原指令','短指令'][arm],model='GoClick',rev=revs['GoClick'],ids=ids,source='Studio 5',dim=k,status='完成',type='指令对照',done=len(a),n=len(a),failed=0,date='2026-12-20',finger=fingerprint([protocol['suite'],ids,k,default,'AB']),stats=aggregate(a),options=dict(default,arm=arm)))
 return dict(runs=runs,rows=rows,pilot=pilot)
if __name__=='__main__':
 d=checkpoint()
 for r in d['runs']:
  s=r['stats'];print(r['model'],r['dim'],s['h'],s['n'],s['valid'],s['p50'],s.get('paired',''))
 save(root/'archive.json',d)
