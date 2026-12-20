import json,math,unicodedata,hashlib,re,statistics
from pathlib import Path
from evalscope.benchmarks.screenspot_pro.utils import point_in_bbox
def dump(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False)
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else dump(x).encode()).hexdigest()
def validate(pages):
 ids=set()
 assert type(pages)==list and 0<len(pages)<=100
 for p in pages:
  pid=p['page_id']
  assert re.fullmatch('P[0-9]{2}',pid) and pid not in ids
  ids.add(pid)
  assert sha(Path('bank',pid+'.png').read_bytes())==p['sha'] and p['size']==[1100,640]
  assert all(type(p[k])==str and p[k] for k in ['site','scene','title','source_type','split'])
  elements=set()
  for e in p['controls']:
   a,b,c,d=e['bbox']
   assert all(type(v)==int for v in e['bbox']) and 0<=a<c<=1100 and 0<=b<d<=640
   assert e['visible'] is True and e['element_id'] not in elements and all(type(e[k])==str for k in ['element_id','object_id','action_id','risk_type','basis'])
   elements.add(e['element_id'])
  t,c,g=p['questions']
  for q,k in zip([t,c,g],'TCP'):
   assert q['question_id']==pid+k and q['task_type']==k and isinstance(q['instruction'],str) and q['instruction'] and q['basis']
  assert type(t['reference'])==str and t['reference'].strip() and t['options']==g['options']=={}
  assert set(c['options'])==set('ABC') and len(set(c['options'].values()))==3 and c['reference'] in c['options']
  assert type(g['reference'])==list and g['reference'] and set(g['reference'])<=elements
def norm(s):return unicodedata.normalize('NFKC',s).strip()
def pixel(pt,size):return [math.floor(v*(n-1)/1000+.5) for v,n in zip(pt,size)]
def inside(pt,b):
 x,y,r,d=b
 return point_in_bbox(pt,[x,y,r-1,d-1])
def grade(p,raw,error=''):
 try:
  entries=json.loads(raw)['answers']
  if type(entries)!=list:raise ValueError()
 except (ValueError,KeyError,TypeError):entries=[];error=error or '格式错误'
 rows=[]
 known={q['question_id'] for q in p['questions']}
 unknown=[str(e.get('id')) if type(e)==dict else '?' for e in entries if type(e)!=dict or str(e.get('id')) not in known]
 for q in p['questions']:
  k=q['task_type'];qid=q['question_id'];ref=q['reference']
  items=[e for e in entries if type(e)==dict and e.get('id')==qid]
  row=dict(id=qid,page=p['page_id'],scene=p['scene'],kind=k,ok=False,valid=False,label=error or ('重复题号' if items else '缺答'),risk=k=='P' and any(e['risk_type'] and e['element_id'] not in ref for e in p['controls']),critical=False,unknown=unknown)
  rows.append(row)
  if len(items)!=1:continue
  v=items[0].get(dict(T='text',C='choice',P='point')[k])
  row['label']='格式错误'
  if k=='T':
   if type(v)!=str or not norm(v):continue
   ok=norm(v)==norm(ref)
  elif k=='C':
   if type(v)!=str or v not in q['options']:continue
   ok=v==ref
  else:
   if type(v)!=list or len(v)!=2 or not all(type(n) in (int,float) and 0<=n<=1000 for n in v):
    row['label']='坐标异常';continue
   pt=pixel(v,p['size'])
   hits=[e for e in p['controls'] if inside(pt,e['bbox'])]
   target=next(e for e in p['controls'] if e['element_id']==ref[0])
   ok=any(e['element_id'] in ref for e in hits)
   row.update(pixel=pt,hits=hits)
   if len(hits)>1:row['label']='重叠待复核'
   elif not hits:row['label']='未命中 · 原因不确定'
   elif not ok:
    h=hits[0]
    row['critical']=bool(h['risk_type'])
    row['label']='同对象、错动作' if h['object_id']==target['object_id'] else '错对象、同动作' if h['action_id']==target['action_id'] else '对象与动作均错'
  row.update(ok=ok,valid=True,value=v)
  if ok or k!='P':row['label']='正确' if ok else '答案错误'
 return rows
def metrics(rows,requests):
 ms=[x['ms'] for x in requests if x.get('ms')!=None and not x.get('error')]
 valid=sum(r['valid'] for r in rows)
 return dict(n=len(rows),valid=valid,correct=sum(r['ok'] for r in rows),critical=sum(r['critical'] for r in rows),risk=sum(r['risk'] for r in rows),missing=sum(r['risk'] and (not r['valid'] or r['label']=='重叠待复核') for r in rows),median=statistics.median(ms) if ms else None,failed=sum(bool(x.get('error')) for x in requests),cost=sum(x['cost'] for x in requests) if all(x.get('cost')!=None for x in requests) else None)

