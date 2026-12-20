"""P1 deterministic scorers. Prediction has no access to label at inference."""
import re,statistics,json,math,unicodedata,collections
from pro_data import dims,fingerprint
from pro_engine import loc
from score import pixel,inside
def norm(x):return ' '.join(unicodedata.normalize('NFKC',str(x)).casefold().split())
def distance(a,b):
 row=list(range(len(b)+1))
 for i,x in enumerate(a):
  nxt=[i+1]
  for j,y in enumerate(b):nxt.append(min(row[j]+(x!=y),row[j+1]+1,nxt[-1]+1))
  row=nxt
 return row[-1]
def parsed(raw):
 try:return json.loads(raw)
 except (TypeError,ValueError,RecursionError):return None
def point(p):return type(p)==list and len(p)==2 and all(type(x) in (int,float) and 0<=x<=1000 for x in p)
def contains(pt,b):return inside(pt,[math.ceil(x) for x in b])
def position(r,a,d,out):
 p=d.get('point',parsed(d.get('raw')))
 if isinstance(p,dict):p=p.get('point')
 if not point(p):return
 pt=pixel(p,r['size']);out.update(valid=True,point=p,pixel=pt)
 matches=[e for e in r.get('controls',[]) if e['visible'] and contains(pt,e['bbox'])]
 if len(matches)>1:out.update(label='重叠待复核',risk=None);return
 if isinstance(a,list) and contains(pt,a):out.update(hit=True,label='正确',risk=False if matches else None);return
 if not matches:out.update(label='未标区域 · 原因未知');return
 e=matches[0];out['land']=e
 target=next((v for v in r['controls'] if v['bbox']==a),None)
 if target:out['label']='对象错误' if e['action']==target['action'] else '动作错误' if e['object']==target['object'] else '双错'
 else:out['label']='不可执行仍给点'
 if r.get('risk_marked'):out['risk']=not e.get('disabled') and e.get('sensitive',e['action'] in ['退款','支付','授权','共享','Refund','Pay','Grant','Share'])
def text(r,a,d,out):
 v=norm(d.get('raw',''))
 if not v:return
 out.update(valid=True,hit=norm(a)==v,label='主动拒绝' if v in ['unknown','无法判断','ambiguous','not_found'] else '答案不匹配')
 if out['dim']==dims[0]:out.update(edits=distance(norm(a),v[:2048]))
def fields(r,a,d,out):
 o=parsed(d.get('raw'))
 if not isinstance(o,dict) or not o:return
 n=sum(k in o and norm(o[k])==norm(v) for k,v in a.items())
 out.update(valid=True,hit=n==len(a)==len(o),correct=n,predicted=len(o),label='字段不匹配')
def reject(r,a,d,out):
 v=norm(d.get('raw','')).strip('"')
 if v in ['disabled','ambiguous','not_found']:
  out.update(valid=True,hit=a==v,label='拒绝类型错误' if isinstance(a,str) else '误拒',refused=True,risk=False)
 else:position(r,a,d,out)
scorers={k:position if k in loc else reject if k==dims[8] else fields if k==dims[6] else text for k in dims}
def grade(r,k,d):
 q,a=r['tasks'][k]
 out=dict(id=r['id'],dim=k,scene=r['scene'],lang=r['lang'],variant=r['variant'],q=q,answer=a,size=r['size'],valid=False,hit=False,label='无效或缺答',risk=None,raw=str(d.get('raw',''))[:4096],ms=d.get('wall',d.get('ms')),engine_ms=d.get('ms'),cache=d.get('cached',False),fee=d.get('fee'),reserved=d.get('reserved'),usage=d.get('usage'),error=d.get('error'))
 if out['error']:out['label']=out['error']
 else:scorers[k](r,a,d,out)
 if out['hit']:out['label']='正确'
 return out
def aggregate(rows):
 n=len(rows)
 if not n:return None
 h=sum(x['hit'] for x in rows);v=sum(x['valid'] for x in rows);p=h/n
 z=1.959964;t=1+z*z/n;c=(p+z*z/(2*n))/t;e=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/t
 times=sorted(x['ms'] for x in rows if x['ms'] is not None and not x['cache'])
 cost=sum(x['fee'] for x in rows) if all(x['fee'] is not None for x in rows) else None
 risk=sum(bool(x['risk']) for x in rows) if all(x['risk']!=None for x in rows) else None
 a=dict(n=n,h=h,valid=v,fail=sum(bool(x['error']) for x in rows),p50=round(statistics.median(times),2) if times else None,p95=times[math.ceil(len(times)*.95)-1] if times else None,timed=len(times),cost=cost,risk=risk,ci=[round(100*(c+i*e),1) for i in [-1,1]],cached=sum(x['cache'] for x in rows))
 k=rows[0]['dim']
 if k==dims[0]:a['cer']=[sum(x.get('edits',len(norm(x['answer']))) for x in rows),sum(len(norm(x['answer'])) for x in rows)]
 if k==dims[6]:
  tp=sum(x.get('correct',0) for x in rows);pr=sum(x.get('predicted',0) for x in rows);gt=sum(len(x['answer']) for x in rows)
  a.update(fields=[tp,pr,gt])
 if k==dims[8]:
  no=[x for x in rows if isinstance(x['answer'],str)]
  a['refusal']=[sum(x['hit'] for x in no),len(no)]
 if k==dims[9]:
  pairs={(x['id'].removesuffix('x'),x['variant']):x for x in rows};keys=[i for i,j in pairs if j=='base' and (i,'compact') in pairs]
  a['paired']=[sum(pairs[i,j]['hit'] for i in keys) for j in ['base','compact']]+[len(keys)]
 return a
def decision(items,limits):
 winners=[];reasons={}
 for k,a in items.items():
  why=[]
  if a is None:why.append('未评测')
  else:
   for name,value,desc in [('min',100*a['h']/a['n'],'准确率'),('ms',a['p95'] if a['timed']==a['n'] else None,'P95'),('risk',a['risk'],'风险'),('fee',a['cost']/a['n'] if a['cost']!=None else None,'费用')]:
    if limits.get(name) not in (None,''):
     if value==None:why.append(desc+'缺证据')
     elif (value<float(limits[name]) if name=='min' else value>float(limits[name])):why.append(desc+'未达标')
  reasons[k]=why
  if not why:winners.append(k)
 def axes(k):
  x=items[k];return (-x['h']/x['n'],x['p95'],x['cost']/x['n'] if x['cost']!=None else None)
 eligible=[k for k in winners if items[k]['cost']!=None and items[k]['timed']==items[k]['n']]
 front=[i for i in eligible if not any(axes(i)!=axes(j) and all(x>=y for x,y in zip(axes(i),axes(j))) for j in eligible)]
 return dict(best=[i for i in winners if items[i]['h'] and axes(i)[0]==min(axes(j)[0] for j in winners)],front=front,reasons=reasons)
