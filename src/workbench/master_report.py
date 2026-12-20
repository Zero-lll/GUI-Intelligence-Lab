"""Build product data only from immutable evidence. No model dispatch."""
from master_run import *
import math,statistics,sqlite3,re
from anchor import pick
web={r['sample_id']:r for r in read('output/v3/dataset-manifest.json')}
cases={r['sample_id']:r for r in read(root/'cases.json')}
old={r['id']:r for r in read('output/v3/runs.json')}
frozen=read(root/'freeze.json')
def resolve(r,point):
 if not isinstance(point,list) or len(point)!=2 or not all(type(n) in [float,int] and 0<=n<=1000 for n in point):return None
 return [int(.5+n*(r['image_'+k]-1)/1000) for k,n in zip(('width','height'),point)]
def contains(p,b):return bool(p and b and b[0]<=p[0]<b[2] and b[1]<=p[1]<b[3])
def audit(r,d):
 p=d.get('point')
 if d.get('raw','').startswith('</s>'):
  m=re.findall('<loc_([0-9]+)>',d['raw']);assert (list(map(int,m)) if len(m)==2 else None)==p
 xy=resolve(r,p)
 assert bool(xy)==d['valid'] and contains(xy,r['target_bbox'])==d['hit'],r['sample_id']
def paired(a,b):
 assert len(a)==len(b)>0
 t=[sum(x==i and y==j for x,y in zip(a,b)) for i,j in [(1,1),(1,0),(0,1),(0,0)]]
 n=t[1]+t[2]
 return dict(table=t,p=min(1,2*sum(math.comb(n,i) for i in range(min(t[1:3])+1))/2**n))
def q(a,p=.95):return sorted(a)[math.ceil(p*len(a))-1] if a else None
def summary(rows):
 n=len(rows);h=sum(x['hit'] for x in rows);v=sum(x['valid'] for x in rows)
 times=[x.get('wall',x.get('ms')) for x in rows if x.get('ms') is not None]
 p=h/n;z=1.96;t=1+z*z/n;c=(p+z*z/(2*n))/t;err=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/t
 return dict(n=n,h=h,v=v,ci=[round(100*(c+i*err),1) for i in [-1,1]],p50=statistics.median(times) if times else None,p95=q(times),worst=max(times,default=None),under10=sum(x['hit'] and x.get('wall',1e10)<=10000 for x in rows),fail=sum('error' in x for x in rows))
def public(g,o):
 assert g['ids']==o['ids'] and g['protocol']==o['protocol']
 rows=[]
 for i,x,y in zip(g['ids'],g['rows'],o['rows'],strict=True):
  r=web[i];assert i==x['id']==y['id']
  for d in [x,y]:audit(r,d)
  rows.append(dict(id=i,scene=r['business_scene'],type=r['target_type'],area=r['difficulty'],site=r['source_group'],width=r['image_width'],a=x['hit'],b=y['hit'],validA=x['valid'],validB=y['valid'],timeA=x.get('wall',x.get('ms')),timeB=y.get('wall',y.get('ms'))))
 return dict(rows=rows,g=summary(g['rows']),o=summary(o['rows']),**paired([r['a'] for r in rows],[r['b'] for r in rows]))
def history():
 a,b,h=[old['main-'+k] for k in ['GoClick','RapidOCR','Hybrid']]
 data=public(a,b);assert data['table']==[30,45,5,20]
 for x,y,z in zip(a['rows'],b['rows'],h['rows'],strict=True):
  r=web[x['id']];audit(r,z)
  assert z['point']==(y if y.get('point') and y.get('similarity',0)>=.45 else x)['point']
  for m,d in [('GoClick',x),('RapidOCR',y)]:
   f=Path('.v3/cache',key(m,payload(r,'标准',960))+'.json')
   if f.exists():assert read(f)['point']==d['point']
 assert sum(x['hit'] for x in h['rows'])==72
 print('Historical',data['table'],data['g']['h'],data['o']['h'],data['o']['v'],flush=True)
 return data
def independent():
 from v3_analyze import build,route
 assert all(digest(k)==v for k,v in frozen['files'].items())
 ids=frozen['ids'];tasks=[web[k] for k in ids];runs=[];profile={}
 for m in ['GoClick','RapidOCR']:
  blocks=[read(root/('E1'+str(j)+'-'+m+'.json')) for j in range(2)]
  raw=[blocks[j//20][i] for j,i in enumerate(ids)]
  run=build('holdout',m,tasks,raw)
  for d in run['rows']:d['worker_ms']=d['ms'];d['ms']=d['wall']
  from v3_score import stats
  run.update(stats=stats(run['rows']),reason='独立复验 · 热机墙钟')
  runs.append(run)
  profile[m]=dict(cold=[d['wall'] for b in blocks for i,d in b.items() if i.startswith('warm')],load=[round(d['wall']-d['ms'],2) for b in blocks for i,d in b.items() if i.startswith('warm')],peak=max(d['peak_mb'] for d in raw),total=round(sum(d['wall'] for d in raw)),medians={k:round(statistics.median(d[k] for d in raw),2) for k in ['pre_ms','infer_ms','post_ms','cache_ms']})
 g,o=runs;data=public(g,o);data['profile']=profile
 h=[route(y,x) for x,y in zip(g['rows'],o['rows'])]
 data['replay']=dict(n=sum(d['route']=='RapidOCR' for d in h),**paired([x['hit'] for x in g['rows']],[contains(resolve(r,d['point']),r['target_bbox']) for r,d in zip(tasks,h)]))
 save(root/'runs.json',runs);print('Independent',data['table'],profile,flush=True)
 return data
def classify(r,p,act='point'):
 xy=resolve(r,p) if act=='point' else None
 if act=='point' and not xy:act='invalid'
 matches=[e for e in r['controls'] if contains(xy,e['bbox']) and e['visible']]
 e=matches[0] if len(matches)==1 else None
 hit=act==r['gold'] and (act in ['not_found','disabled','ambiguous'] or (e is not None and not e['disabled'] and contains(xy,r['target_bbox'])))
 obj=r['instruction'].split(' for ')[1];action=r['instruction'].split(' for ')[0]
 label='命中' if hit and xy else '正确拒绝' if hit else '无效' if act=='invalid' else '误拒或类别错' if not xy else '重叠待查' if len(matches)>1 else '落区未知' if not e else '禁用' if e['disabled'] else '歧义仍给点' if r['gold']=='ambiguous' else ('对象错误' if e['action']==action else '动作错误' if e['object']==obj else '双错')
 return dict(point=p,xy=xy,act=act,hit=hit,valid=act!='invalid',label=label,land=e,critical=bool(not hit and e and e['sensitive'] and not e['disabled']),unknown=bool((xy and not e) or act=='invalid'))
def business():
 g,o=[read(root/('Business-'+m+'.json')) for m in ['GoClick','RapidOCR']]
 items=[]
 for i,r in cases.items():
  if r['split']=='Dev':continue
  f=root/'cases'/r['source'];assert digest(f)==r['image_hash']
  x=g[i];d=classify(r,x.get('point'));d.update(raw=x.get('raw'),ms=x.get('wall'))
  y=None
  if i in o:
   l=o[i];act,p=pick(r['instruction'],l['lines'],l['size'],f,r['split']=='Safe')
   if act=='fallback':p=x.get('point')
   y=classify(r,p,'point' if act=='fallback' else act)
   y.update(route=act,ms=l['wall'],raw=' / '.join(t[1] for t in l['lines']))
  items.append(dict(id=i,scene=r['business_scene'],group=r['split'],row=r['row'],arm=r['variant'],w=r['image_width'],h=r['image_height'],question=r['instruction'],box=r['target_bbox'],gold=r['gold'],base=d,policy=y))
 def counts(a):
  return dict(n=len(a),hits=sum(v['hit'] for v in a),valid=sum(v['valid'] for v in a),points=sum(v['act']=='point' for v in a),correct_points=sum(v['act']=='point' and v['hit'] for v in a),unknown=sum(v['unknown'] for v in a),critical=sum(v['critical'] for v in a),labels=collections.Counter(v['label'] for v in a),wall=round(sum(v['ms'] for v in a)))
 a,b,c,force,guard=[[r[k] for r in items if r['group']==grp and (not v or r['arm']==v)] for grp,v,k in [('Pair','A','base'),('Pair','B','base'),('Pair','B','policy'),('Safe',None,'base'),('Safe',None,'policy')]]
 def cross(a,b):return paired([x['hit'] for x in a],[x['hit'] for x in b])['table']
 assert len(a)==len(b)==len(c)==30 and len(force)==len(guard)==24
 result=dict(A=counts(a),B=counts(b),anchor=counts(c),ab=cross(a,b),bc=cross(b,c),forced=counts(force),guard=counts(guard),pilot=read(root/'pilot.json'))
 print('Business',result,flush=True)
 return items,result
def sql(data):
 db=sqlite3.connect(':memory:')
 db.execute('create table pages(cohort,id,scene,type,area,site,width,a,b,va,vb,msA,msB,primary key(cohort,id))')
 for cohort in ['history','holdout']:
  for r in data[cohort]['rows']:db.execute('insert into pages values(?,?,?,?,?,?,?,?,?,?,?,?,?)',(cohort,*r.values()))
 db.execute('create table cases(id,scene,arm,pos,model,hit,valid,act,critical,unknown,label,ms,primary key(id,model))')
 for r in data['cases']:
  for model in ['base','policy']:
   v=r[model]
   if v:db.execute('insert into cases values(?,?,?,?,?,?,?,?,?,?,?,?)',(r['id'],r['scene'],r['arm'],r['row'],model,v['hit'],v['valid'],v['act'],v['critical'],v['unknown'],v['label'],v['ms']))
 proofs={}
 for statement in Path('docs/evaluation/metrics.sql').read_text(encoding='utf-8-sig').split(';'):
  if statement.strip():proofs[statement.strip()]=db.execute(statement).fetchall()
 save(root/'metrics.json',proofs)
 db.commit()
 f=root/'analytics.tmp'
 with sqlite3.connect(f) as target:db.backup(target)
 target.close();db.close();os.replace(f,root/'analytics.db')
def build_all():
 data=dict(history=history(),lock=digest(root/'freeze.json'),controls=digest(root/'business-lock.json'))
 if 'history' not in sys.argv:data['holdout']=independent()
 if 'all' in sys.argv:
  data['cases'],data['business']=business()
  from v3_analyze import materialize
  import tempfile
  with tempfile.TemporaryDirectory(dir=root) as work:
   temp=Path(work)/'history.db'
   legacy,_=materialize(list(old.values()),read('output/v3/features.json'),temp)
   assert json.loads(json.dumps(legacy))==read('output/v3/sql-results.json')
   destination=Path('output/v3/analytics.sqlite')
   if not destination.exists():os.replace(temp,destination)
   print('Verified 13 historical queries without private cache')
  sql(data)
  save(root/'report.json',data)
  Path('bank/results.js').write_text('window.RESULTS='+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+';',encoding='utf8')
if __name__=='__main__':build_all()
