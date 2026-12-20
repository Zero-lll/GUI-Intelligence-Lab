import time,datetime,os,random,uuid,copy,contextlib,hashlib,json,threading,math
from fastapi import HTTPException
from fastapi.responses import FileResponse
import shutil
from v3_batch import dev,key,Worker,read,save,image,payload,versions
from v3_score import protocol,stats,grade,recommend,sha
from v3_engine import point
from pathlib import Path
out=Path('output/v3')
def now():return datetime.datetime.now().isoformat(timespec='seconds')
def external(c,task):
 import httpx2
 from evalscope.models.openai_compatible import OpenAICompatibleAPI
 import base64
 secret=os.environ[c['env']]
 client=OpenAICompatibleAPI(c['model'],c['base'],secret,max_retries=0,timeout=c.get('timeout',45),http_client=httpx2.Client(trust_env=False,follow_redirects=False,timeout=c.get('timeout',45))).client
 try:
  blob=Path(task['path']).read_bytes()
  assert hashlib.sha256(blob).hexdigest()==task['sha']
  prompt=task['instruction']+' Return only a JSON [x,y] for its center from 0 to 1000.'
  if task['scheme']=='意图':prompt='I want to '+prompt
  msg=[dict(type='text',text=prompt),dict(type='image_url',image_url=dict(url='data:image/png;base64,'+base64.b64encode(blob).decode()))]
  start=time.perf_counter()
  res=client.chat.completions.create(model=c['model'],temperature=c.get('temperature',0),max_tokens=c.get('max_tokens',64),messages=[dict(role='user',content=msg)])
  raw=(res.choices[0].message.content or '').replace(secret,'[redacted]')
  return dict(point=point(raw),raw=raw,ms=round(1000*(time.perf_counter()-start),2),cost=c['price'],usage=res.usage.model_dump() if res.usage else None)
 finally:client.close()
def install(app,home,jobs,lock,models,denial):
 storage=home/'v3';storage.mkdir(exist_ok=True,parents=True)
 Path('.v3').mkdir(exist_ok=True)
 web=read(out/'dataset-manifest.json');controls=read(out/'controls.json')
 catalogue={p['sample_id']:p for p in web+controls+dev()}
 frozen={r['id']:r for r in read(out/'runs.json')} if (out/'runs.json').exists() else {}
 runs={r['id']:r for r in map(read,storage.glob('*.json'))}
 refresh_stamp=None
 def refresh():
  nonlocal refresh_stamp
  stamp=tuple(p.stat().st_mtime_ns if p.exists() else None for p in [out/'runs.json',out/'features.json',Path('output/master/runs.json')])
  if stamp==refresh_stamp:return
  refresh_stamp=stamp
  if (out/'runs.json').exists():
   frozen.update({r['id']:r for r in read(out/'runs.json')})
  if Path('output/master/runs.json').exists():frozen.update({r['id']:r for r in read('output/master/runs.json')})
  if (out/'features.json').exists():
   for sid,features in read(out/'features.json').items():catalogue[sid]['features']=features
 configs={k:v for k,v in models.items() if not v.get('demo') and k not in [*versions,'Hybrid']}
 names={**versions,**{k:v.get('revision') for k,v in configs.items()}}
 cloud_state={}
 def cloud_info(k):
  from commercial import checks,ledger,providers
  from v3_store import connect
  data=checks(k)
  state=cloud_state.get(k,'尚未实测')
  records=[]
  for sid in ('Dev50B','Dev51B','Dev52B'):
   path=Path('state/paid')/(k+'-'+sid+'.json')
   if not path.exists():continue
   saved=read(path)
   if saved.get('model')!=data['model']:continue
   row=saved['result']
   records.append(dict(id=sid,hit=row['hit'],ms=row.get('ms')))
  if ledger.is_file():
   try:
    with connect(ledger) as db:
     if db.execute('select 1 from hold where batch=? limit 1',(k,)).fetchone():
      data['issues'].append('账本已有记录，禁止重复扣费')
   except Exception:data['issues'].append('无法确认历史预留')
  running=state in ('排队','运行中')
  if records and not running:state=f'已记录 {len(records)}/3 题'
  return dict(**data,provider=k,records=records,state=state,running=running,
              ready=not running and not data['issues'] and not records)
 def cloud_action(x):
  from commercial import providers,run
  if x['op']=='cloudStatus':return [cloud_info(k) for k in providers]
  k=x.get('provider')
  if not isinstance(k,str) or k not in providers:raise HTTPException(400,'未知渠道')
  d=cloud_info(k)
  if (not d['ready'] or x.get('confirm') is not True or type(x.get('amount')) is not int
      or x['amount']!=d['worst'] or x.get('model')!=d['model']):
   raise HTTPException(409,'请重新检查授权、预留上限和模型')
  cloud_state[k]='排队'
  def execute_cloud():
   with lock:cloud_state[k]='运行中'
   try:
    run(k)
   except Exception:
    with lock:cloud_state[k]='试测中断，请核对本地账本与供应商记录'
   else:
    with lock:cloud_state[k]='已完成'
  jobs.put(execute_cloud)
  return True
 def enqueue(r):
  def task():execute(r)
  def recover(reason):
   with lock:
    r.update(status='中断',reason='存储或调度异常 '+reason)
    try:persist(r)
    except OSError:pass
  task.recover=recover
  jobs.put(task)
 def persist(r):save(storage/(r['id']+'.json'),r)
 for r in runs.values():
  r.update(done=len(r['rows']),failed=sum('error' in a for a in r['rows']))
  if r['status'] in ['排队','运行中','停止中']:
   r['status']='中断';persist(r)
 def public(r):
  return {k:v for k,v in r.items() if k not in ['rows','attempts','config_hash','previous']}
 def find(k):
  if k not in runs and k not in frozen:raise HTTPException(404,'找不到记录')
  return runs.get(k) or frozen[k]
 def info(model):
  if model in configs:return denial(configs[model],0,0)
  if model=='GoClick' and not Path('.click/Scripts/python.exe').is_file():return '需恢复推理环境'
  if not Path({'GoClick':'.weights/click/model.safetensors','RapidOCR':'.vision/Scripts/python.exe','SmolVLM':'.weights/llama/llama-server.exe'}[model]).exists():return '需恢复模型'
  return ''
 def select(x):
  if not isinstance(x.get('models'),list) or not all(isinstance(m,str) for m in x['models']):raise HTTPException(400,'无效模型列表')
  if x.get('set') not in ['control','test'] or type(x.get('count')) is not int or not 1<=x['count']<=202 or type(x.get('seed',0)) is not int:raise HTTPException(400,'请检查题库、正整数题量和种子')
  pool=[r for r in (controls if x.get('set')=='control' else web[:100]) if (not x.get('scene') or x['scene']==r['business_scene']) and (not x.get('kind') or x['kind']==r['target_type'])]
  seed=int(x.get('seed') or 0)
  if seed:random.Random(seed).shuffle(pool)
  rows=pool[:max(1,int(x.get('count') or 12))]
  if not rows:raise HTTPException(400,'无匹配样本')
  if x.get('dimension'):
   if x['dimension'] not in ['文字读取','图标语义','状态判断','空间关系','目标存在'] or x['models']!=['SmolVLM'] or x['set']!='control' or x['mode'] not in ['截图','截图 + DOM']:raise HTTPException(400,'问答仅支持受控网页与 SmolVLM')
   return rows
  if x.get('scheme') not in ['标准','意图'] or x.get('mode') not in ['截图','截图 + OCR']:raise HTTPException(400,'协议不支持')
  if not x['models'] or any(k not in names for k in x['models']):raise HTTPException(400,'请选模型')
  if x['mode']!='截图' and any(k!='GoClick' for k in x['models']):raise HTTPException(400,'OCR 辅助只适用于 GoClick')
  if 'RapidOCR' in x['models'] and x['scheme']!='标准':raise HTTPException(400,'RapidOCR 只支持标准词匹配')
  return rows
 def execute(r):
  from v3_trials import hints
  m=r['model'];cfg=configs.get(m)
  with lock:
   if r['status']!='排队':return
   r.update(status='运行中',reason='');persist(r)
  def run():
   with contextlib.ExitStack() as stack:
    if r['config_hash']!=sha(cfg or names.get(m)):raise ValueError('changed config')
    if not cfg:w=stack.enter_context(contextlib.closing(Worker(m)))
    if r['protocol']['mode']=='截图 + OCR':ocr=stack.enter_context(contextlib.closing(Worker('RapidOCR')))
    for sid in r['ids']:
     if sid in [v['id'] for v in r['rows']]:continue
     with lock:
      if r['status'] in ['已停止','停止中']:return
      r['inflight']=sid;persist(r)
     p=catalogue[sid];t=payload(p,r['protocol']['prompt'],960)
     if not Path(t['path']).exists() or hashlib.sha256(Path(t['path']).read_bytes()).hexdigest()!=t['sha']:r['reason']='原图未恢复';return
     if cfg:
      if r.get('pending'):r['reason']='上次受理未知，禁止重发';return
      block=denial(cfg,r['calls'],r['reserved'])
      if block:r['reason']=block;return
      r['pending']=sid;r['reserved']+=cfg['price'];r['calls']+=1;persist(r)
     stop=False
     try:
      if cfg:
       d=external(cfg,t);cached=False;r['pending']=None
      else:
       extra_ms=0
       if r['protocol'].get('dimension'):
        t.update(scheme='问答',instruction='Read screenshot. Answer each question with A or B, in order.\n'+'\n'.join(p['questions']),extra=('\nVisible UI: '+p['dom']) if r['protocol']['mode']=='截图 + DOM' else '')
       if r['protocol']['mode']=='截图 + OCR':
        aux,used=ocr.run(t,r['reuse'])
        if aux.get('error'):raise ValueError()
        t['extra']=hints(aux);extra_ms=aux.get('ms',0);r['aux']+=int(not used)
       d,cached=w.run(t,r['reuse'])
       if extra_ms:d['ms']+=extra_ms;d['aux_ms']=extra_ms
       r['calls']+=int(not cached)
      d['cached']=cached;r['cache']+=int(cached)
     except Exception as exc:
      status=getattr(exc,'status_code',0);stop=True
      if status in [401,403,429]:r['pending']=None
      reason='鉴权失败' if status in [401,403] else '请求限速' if status==429 else '推理超时' if 'Timeout' in type(exc).__name__ else '模型服务异常'
      d=dict(error=reason,cost=None if cfg else 0);r['reason']=reason
     with lock:
      if r['protocol'].get('dimension'):d['dimension']=r['protocol']['dimension']
      r.pop('inflight',None);row=grade(p,d);r['rows'].append(row);r['attempts'].append([sid,now(),row['label']]);r['done']=len(r['rows']);r['failed']=sum('error' in a for a in r['rows']);persist(r)
     if stop:return
  try:run()
  except Exception as e:r['reason']=type(e).__name__
  with lock:
   if r['status']=='停止中':r['status']='已停止'
   if r['status']!='已停止':r['status']='已完成' if r['done']==len(r['ids']) and not r['failed'] else ('部分失败' if r['done']>r['failed'] else '失败')
   r['stats']=stats(r['rows']);persist(r)
 @app.get('/lab')
 def catalogue_api():
  with lock:
   refresh()
   allruns=sorted([public(x) for x in [*runs.values(),*frozen.values()]],key=lambda x:x['date'],reverse=True)
   return dict(models={m:dict(revision=v,reason=info(m),price=configs.get(m,{}).get('price',0),provider=configs.get(m,{}).get('provider','本地 CPU')) for m,v in names.items()},runs=copy.deepcopy(allruns),samples=catalogue)
 @app.get('/lab/image/{sid}')
 def picture(sid:str):
  if sid not in catalogue or not image(catalogue[sid]).exists():raise HTTPException(404,'需恢复截图')
  if hashlib.sha256(image(catalogue[sid]).read_bytes()).hexdigest()!=catalogue[sid]['image_hash']:raise HTTPException(409,'图片版本变化')
  return FileResponse(image(catalogue[sid]))
 @app.post('/lab')
 def act(x:dict):
  with lock:
   op=x['op']
   if op in ('cloudStatus','cloudStart'):return cloud_action(x)
   if op=='check':
    from commercial import checks,providers
    return [checks(m) for m in providers]
   if op in ['start','retry'] and shutil.disk_usage(home).free<64*1024**2:raise HTTPException(507,'可用空间不足 64 MiB')
   if op=='compare':
    refresh()
    selected=[find(k) for k in x['ids']]
    if not selected:raise HTTPException(400,'请选择运行')
    snapshots=[]
    for r in selected:
     snap=copy.deepcopy(r)
     byid={d['id']:d for d in snap['rows']}
     snap['rows']=[byid.get(k) or grade(catalogue[k],{'error':'未执行','cost':None}) for k in r['ids']]
     snapshots.append(snap)
    if len(set(x['ids']))!=len(x['ids']):raise HTTPException(400,'请勿重复选择')
    return dict(runs=snapshots,decision=recommend(snapshots,x.get('limits',{})))
   if op in ['stop','retry']:
    r=runs.get(x['id'])
    if not r:raise HTTPException(400,'归档为只读')
    if op=='stop' and r['status'] in ['排队','运行中']:r['status']='停止中' if r['status']=='运行中' else '已停止'
    elif op=='retry' and r['status'] in ['失败','部分失败','已停止','中断']:
     if r['model'] not in names or r.get('pending') or r['config_hash']!=sha(configs.get(r['model'],names[r['model']])):raise HTTPException(400,'受理未知或配置变化')
     r.setdefault('previous',[]).extend(v for v in r['rows'] if v.get('error'))
     r['rows']=[v for v in r['rows'] if not v.get('error')];r.update(status='排队',done=len(r['rows']),failed=0)
     enqueue(r)
    else:raise HTTPException(400,'状态已改变')
    persist(r);return True
   rows=select(x);ms=list(dict.fromkeys(x['models']));n=len(rows)
   if op=='preview':
    cached=sum((Path('.v3/cache')/(key(m,payload(p,x['scheme'],960))+'.json')).exists() for m in ms if m in versions for p in rows) if x.get('reuse') and x['mode']=='截图' and not x.get('dimension') else None
    return dict(n=n,cached=cached,ready=all(image(p).exists() for p in rows),max_calls=n*(len(ms)+int(x['mode']=='截图 + OCR')),fee=sum((configs.get(m,{}).get('price') or 0)*n for m in ms),seconds=n*(sum({'RapidOCR':9.63,'GoClick':11,'SmolVLM':10}.get(m,0) for m in ms)+10*int(x['mode']=='截图 + OCR')) if not any(m in configs for m in ms) else None)
   if op!='start':raise HTTPException(400,'未知动作')
   for m in ms:
    if info(m):raise HTTPException(400,info(m))
   if not all(image(p).exists() for p in rows):raise HTTPException(409,'原图缺失，请按 README 恢复，历史报告仍可浏览')
   ids=[]
   for m in ms:
    signature=sha([m,[v['sample_id'] for v in rows],x['scheme'],x['mode'],x.get('dimension'),x.get('reuse',True)])
    rid=next((k for k,v in runs.items() if v.get('signature')==signature and v['status'] in ['运行中','排队','停止中']),sha([x['nonce'],m])[:20]);ids.append(rid)
    if rid in runs:
     if runs[rid].get('signature')!=signature:raise HTTPException(409,'重复提交内容不同，请刷新')
     continue
    r=dict(id=rid,signature=signature,model=m,revision=names[m],date=now(),status='排队',rows=[],ids=[v['sample_id'] for v in rows],config_hash=sha(configs.get(m,names[m])),protocol=protocol(rows,x['scheme'],x['mode']),seed=x.get('seed'),cache=0,reuse=x.get('reuse',True),calls=0,aux=0,done=0,failed=0,reserved=0,reason='',attempts=[])
    if m in configs:r['protocol']['source']='mock';r['protocol']['api_params']=sha([configs[m].get('temperature',0),configs[m].get('max_tokens',64),configs[m].get('timeout',45)])
    if x.get('dimension'):r['protocol'].update(dimension=x['dimension'],prompt='问答',tasks=sha([(a['questions'],a['answers'],a['dom']) for a in rows]))
    runs[rid]=r;persist(r);enqueue(r)
   return ids
