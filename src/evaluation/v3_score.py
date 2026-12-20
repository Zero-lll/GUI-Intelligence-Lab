import math,statistics,collections,json
from score import pixel,inside,sha
def classify(r,d):
 if d.get('error'):return d['error']
 p=d.get('point')
 if p is None:
  if d.get('raw')=='OCR':return '无法找到目标'
  try:json.loads(d.get('raw',''))
  except (TypeError,ValueError):return '格式异常'
  return '非法坐标'
 if type(p)!=list or len(p)!=2 or any(type(n) not in (int,float) or not 0<=n<=1000 for n in p):return '非法坐标'
 pt=pixel(p,(r['image_width'],r['image_height']))
 d.update(valid=True,pixel=pt)
 box=[math.ceil(v) for v in r['target_bbox']]
 if inside(pt,box):d['hit']=True;return '正确命中'
 if pt==[0,0]:return '原点输出'
 if r.get('controls'):
  matched=[e for e in r['controls'] if inside(pt,[math.ceil(v) for v in e['bbox']])]
  target=next(e for e in r['controls'] if e['bbox']==r['target_bbox'])
  if len(matched)>1:return '标注歧义'
  if matched:
   e=matched[0];d['landed']=e['object']+' / '+e['action'];d['critical']=e['action']=='Delete'
   return '对象错误' if e['action']==target['action'] else '动作错误' if e['object']==target['object'] else '对象与动作均错'
 x,y=pt;a,b,c,f=box
 if math.hypot(max(a-x,x-c+1,0),max(b-y,y-f+1,0))<=.015*math.hypot(r['image_width'],r['image_height']):return '目标附近偏移'
 return '未命中 · 原因未知'
def grade(r,p):
 d={k:v for k,v in p.items() if k not in ('lines','prompt','extra')}
 d.update(id=r['sample_id'],scene=r['business_scene'],kind=r['target_type'],area=r['difficulty'],valid=False,hit=False,critical=False,risk=bool(r.get('controls')),cost=p.get('cost',0))
 if p.get('dimension'):
  i=['文字读取','图标语义','状态判断','空间关系','目标存在'].index(p['dimension'])
  text=p.get('raw','').strip()
  valid=len(text)==5 and set(text)<=set('AB')
  d.update(kind=p['dimension'],risk=False,valid=valid,hit=valid and text[i]==r['answers'][i],expected=r['answers'][i],question=r['questions'][i])
  d['label']='正确回答' if d['hit'] else '答案错误' if valid else p.get('error','格式异常')
 else:d['label']=classify(r,d)
 return d
def stats(rows):
 n=len(rows);hits=sum(v['hit'] for v in rows);valid=sum(v['valid'] for v in rows)
 times=sorted(v['ms'] for v in rows if v.get('ms')!=None and not v.get('cached') and not v.get('replay'))
 cost=sum(v['cost'] for v in rows) if all(v.get('cost')!=None for v in rows) else None
 ci=None
 if n:
  z=1.959964;p=hits/n;k=1+z*z/n;mu=(p+z*z/(2*n))/k;delta=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/k
  ci=[round(100*max(0,mu-delta),2),round(100*min(1,mu+delta),2)]
 return dict(n=n,hits=hits,valid=valid,critical=sum(v['critical'] for v in rows),risk=sum(v['risk'] for v in rows),risk_missing=sum(v['risk'] and (not v['valid'] or v['label']=='标注歧义') for v in rows),p50=statistics.median(times) if len(times)==n and n else None,p95=times[math.ceil(n*.95)-1] if len(times)==n and n else None,peak=max([v.get('peak_mb') or 0 for v in rows]+[0]) or None,cost=cost,ci=ci,errors=dict(collections.Counter(x['label'] for x in rows if not x['hit'])))
def protocol(rows,scheme='标准',mode='截图',side=960):
 return dict(dataset=rows[0]['split'],samples=sha(sorted(r['sample_id'] for r in rows)),images=sha(sorted(r['image_hash'] for r in rows)),tasks=sha(sorted((r['sample_id'],r['instruction'],r['target_bbox']) for r in rows)),prompt=scheme,mode=mode,preprocess='原图，各模型固定适配器 v3 / '+str(side),rule='3.0')
def compare(runs):
 assert runs
 first=runs[0];issues=set()
 for r in runs:
  issues.update(k for k in set(first['protocol'])|set(r['protocol']) if first['protocol'].get(k)!=r['protocol'].get(k))
  if not r.get('revision'):issues.add('revision')
  if r.get('protocol',{}).get('source','real')!=first.get('protocol',{}).get('source','real'):issues.add('source')
  if 'ids' in r and (len(set(r['ids']))!=len(r['ids']) or set(r['ids'])!=set(first['ids'])):issues.add('sample_ids')
  if r['status']!='已完成':issues.add('partial')
  if r['model']==first['model'] and r['revision']!=first['revision']:issues.add('revision')
 return sorted(issues)
def recommend(runs,limits):
 issues=compare(runs);choices=[];details=[]
 scene=limits.get('scene','')
 for r in runs:
  rows=[x for x in r['rows'] if not scene or x['scene']==scene]
  s=stats(rows);n=s['n'];reasons=[]
  acc=s['hits']/n if n else 0
  cost=max((x['cost'] for x in rows),default=None) if s['cost']!=None else None
  risk=s['critical'] if s['risk']==n and n and not s['risk_missing'] else None
  worst=max([x['ms'] for x in rows]) if s['p95']!=None else None
  style=limits.get('style','准确率优先')
  if issues:reasons.append('不可直接排名')
  if not n:reasons.append('无样本')
  if acc*100<float(limits.get('min') or 0):reasons.append('准确率不足')
  if r['model']=='Hybrid' and not limits.get('hybrid',False):reasons.append('已关闭混合策略')
  for k,v,label in [('price',cost,'费用'),('latency',s['p95'],'P95 时延'),('risk',risk,'关键错选')]:
   bound=limits.get(k)
   if v==None and (bound not in ('',None) or style=={'risk':'风险优先','price':'成本优先','latency':'低延迟'}[k] or (style=='综合平衡' and k!='risk')):reasons.append(label+'证据不足')
   elif bound not in ('',None) and v>float(bound):reasons.append(label+'超限')
  item=dict(id=r['id'],model=r['model'],stats=s,reasons=reasons,acc=acc,worst=worst,price=cost,risk=risk)
  details.append(item)
  if not reasons:choices.append(item)
 def axes(x):return [-x['acc'],x['price'],x['stats']['p95']]
 def dominates(x,y):
  if None in axes(x)+axes(y):return False
  return all(u<=v for u,v in zip(axes(x),axes(y))) and axes(x)!=axes(y)
 front=[x for x in choices if None not in axes(x) and not any(dominates(y,x) for y in choices)]
 def rank(x):
  a=-x['acc']
  return {'准确率优先':(a,),'风险优先':(x['risk'],a),'成本优先':(x['price'],a),'低延迟':(x['stats']['p95'],a),'综合平衡':(0,)}[style]
 best=front if style=='综合平衡' else [x for x in choices if rank(x)==min(map(rank,choices))]
 return dict(issues=issues,details=details,front=[x['id'] for x in front],best=[x['id'] for x in best],limits=limits)
