import pro_elements as elements
import public_web
from pro_report import *
from pro_score import decision
import copy,uuid,shutil,threading
from fastapi.responses import FileResponse
from v3_batch import key,shared_click
from v3_engine import point as decode
SCREEN='ScreenSpot-v2'
ARCHIVE={'导入 · 真实站点采集','公开站点',elements.SOURCE,'真实网页'}
active={'排队','运行中','停止中'}
def metadata(run):return {k:v for k,v in run.items() if k not in {'config','signature','nonce','rows','prior'}}
def worker_cache(m,p,k,opt):
 if m not in ('GoClick','RapidOCR'):return False
 t=dict(path=p['file'].as_posix(),sha=p['sha'],scheme='标准',side=opt['side'],instruction=p['tasks'][k][0],extra='')
 return Path('.v3/cache',key(m,t)+'.json').is_file()
def opts(x):
 opt=dict(default,**{k:v for k,v in x.get('options',{}).items() if k in default})
 if opt['side'] not in (768,960,1024) or opt['template'] not in ('P1','P2') or type(opt['timeout'])!=int or not 10<=opt['timeout']<=240:raise ValueError('高级配置超出范围')
 return opt
def prepare(pages,x,models):
 if x.get('element_scope') and (x.get('source')!=elements.SOURCE or any(models[m]['cloud'] for m in x['models'])):raise ValueError('多元素定位仅允许本机评测')
 if x.get('ability')=='fine' and x.get('source')==SCREEN:
  pages={i:p for i,p in pages.items() if p['source']==SCREEN and public_web.fine(p)}
 if x.get('page_seed') is not None:items=public_web.sample_pages(pages,x)
 elif x.get('webclick'):items=public_web.select(pages,x)
 else:items=elements.plan_elements(pages,x) if x.get('element_scope') else plan(pages,x)
 opt=opts(x);k=x['dim'];ms=list(dict.fromkeys(x['models']))
 if not ms or len(ms)>8:raise ValueError('请选择 1–8 个模型')
 if any(not i['file'].is_file() for i in items):raise ValueError('图像缺失，请恢复数据或换用 Studio 5')
 quote=0
 for m in ms:
  r=models[m]
  if m not in revs and opt['side']!=960:raise ValueError('兼容接口固定发送原图')
  if not r['ready'] or k not in r['dims']:raise ValueError(m+' 不可用或不支持这项任务')
  if m in ('GoClick','RapidOCR') and opt['template']!='P1' or m=='GoClick' and opt['side']!=960:raise ValueError('专项引擎只支持 P1，GoClick 固定原生分辨率，请恢复默认')
  if r['cloud']:
   if len(ms)>1 or x['source']!='Studio 5' or x.get('split')!='开发' or len(items)>3 or opt['side']!=960:raise ValueError('云端仅单模型、最多三张 Studio 5 开发图，原图发送')
   quote=int(os.getenv('LAB_QUOTE','0'))*len(items)
   if quote//len(items)>int(os.environ['LAB_TASK']) or quote>int(os.environ['LAB_BATCH']) or quote>int(os.environ['LAB_TOTAL']):raise ValueError('超出预算')
 ids=[p['id'] for p in items]
 fp=fingerprint([[(p['sha'],p['tasks'][k]) for p in items],ids,k,opt,'5.0'])
 return dict(ids=ids,models=ms,n=len(ids),calls=len(ids)*len(ms),options=opt,quote=quote,finger=fp)
def external_rows(packet,items,k,fp):
 if packet['finger']!=fp:raise ValueError('题集指纹不同')
 pred=packet['rows'];byid={r['id']:r for r in pred}
 if len(byid)!=len(pred) or set(byid)-{r['id'] for r in items}:raise ValueError('重复或未知题号')
 result=[]
 for p in items:
  t=byid.get(p['id']);raw=t.get('raw',t.get('point')) if t else None
  if raw is not None and not isinstance(raw,str):raw=json.dumps(raw,allow_nan=False)
  if raw and len(raw)>4096:raise ValueError('单题答复过长')
  result.append(grade(p,k,dict(raw=raw) if raw is not None else dict(error='缺答')))
 return result
def install(app,home,jobs,lock):
 folder=home/'pro';folder.mkdir(exist_ok=True);pages=banks(home);element_map=elements.attach(pages);element_map.update(public_web.attach(pages))
 fine_ids=[i for i,p in pages.items() if p['source'] in (SCREEN,public_web.SOURCE) and not p.get('sealed') and public_web.fine(p)]
 frozen=read(root/'archive.json') if (root/'archive.json').exists() else dict(runs=[],rows={},pilot={})
 db=folder/'history.db'
 with connect(db) as c:
  c.executescript('pragma journal_mode=wal; create table if not exists jobs(id text primary key,snapshot text);create table if not exists attempts(seq integer primary key,rid text,sid text,answer text);create index if not exists attempt_lookup on attempts(rid,sid,seq);')
  runs={i:json.loads(s) for i,s in c.execute('select * from jobs')}
 def write(r,row=None):
  with connect(db) as c:
   if row:c.execute('insert into attempts(rid,sid,answer) values(?,?,?)',(r['id'],row['id'],json.dumps(row,ensure_ascii=False)))
   c.execute('insert or replace into jobs values(?,?)',(r['id'],json.dumps(r,ensure_ascii=False)))
 for r in runs.values():
  if r['status'] in active:r.update(status='中断',done=len(r['rows']));write(r)
 def allmeta():
  if not frozen['runs'] and (root/'archive.json').is_file():frozen.update(read(root/'archive.json'))
  return [metadata(x) for x in reversed(list(runs.values()))]+frozen['runs']
 history=read('output/v3/runs.json')
 def models():
  a=catalogue(home)
  archives=history
  for m,r in a.items():
   done=[v for v in allmeta() if v['model']==m and v['rev']==r['rev'] and v['status']=='完成' and v['type']!='外部自报']
   old=[v for v in archives if v['model']==m and v['group'] in ['main','paired','control']]
   probe=frozen['pilot'].get(m,{})
   r.update(visual=bool(probe.get('raw') or old or any(y.get('stats',{}).get('valid') for y in done)),history=[v['id'] for v in done]+[v['id'] for v in old],last=done[0]['date'] if done else '2026-12-20' if probe.get('raw') or old else None)
  return a
 def enqueue(r):
  def work():
   with lock:
    if r['status']!='排队':return
    r['status']='运行中';write(r)
   m=r['model'];k=r['dim'];opts=r['options'];cfg=r['config']
   with contextlib.ExitStack() as stack:
    token=shared_click.set(os.name=='nt' and m=='GoClick' and os.getenv('LAB_ORIGINAL_CLICK')!='1');stack.callback(shared_click.reset,token)
    call=None;regions={}
    for sid in r['ids']:
     if sid in r['rows']:continue
     with lock:
      if r['status']=='停止中':break
      r['current']=sid;write(r)
     p=pages[sid]
     try:
      current=catalogue(home).get(m)
      if not current or not current['ready'] or current['rev']!=r['rev'] or current['model']!=cfg['model']:raise ValueError('配置变化')
      if m.startswith('user_') and extra(home)[current['endpoint']]['base']!=cfg['base']:raise ValueError('地址变化')
      cache=folder/'cache'/(fingerprint([m,cfg['model'],cfg.get('base'),r['rev'],p['sha'],p['tasks'][k][0],k,opts,'P1-5'])+'.json')
      if m in revs and cache.is_file():
       d=dict(read(cache),cached=True)
      elif m=='RapidOCR' and p['source']==public_web.SOURCE and p['sha'] in regions:
       lines,size=regions[p['sha']]
       d=dict(**elements.match_text(lines,p['tasks'][k][0],size),raw='OCR',cached=True,reused_regions=True)
       save(cache,d)
      else:
       if call is None:call=stack.enter_context(adapter(m,cfg))
       reused=worker_cache(m,p,k,opts)
       d=(elements.replay_text(p,opts) if m=='RapidOCR' and p['source']==elements.SOURCE else None) or run_one(call,p,p['file'],k,{**opts,'quote':r['quote']//r['n'],'batch':r['id']})
       if reused:d['cached']=True
       if m in revs and not d.get('error'):save(cache,d)
      if m=='RapidOCR' and p['source']==public_web.SOURCE and p['sha'] not in regions and not d.get('error'):
       task=dict(path=p['file'].as_posix(),sha=p['sha'],scheme='标准',side=opts['side'],instruction=p['tasks'][k][0],extra='')
       raw_file=Path('.v3/cache',key(m,task)+'.json')
       if raw_file.is_file():
        raw=read(raw_file)
        if 'lines' in raw and 'size' in raw:regions[p['sha']]=(raw['lines'],raw['size'])
      if m in revs:d['fee']=0
     except Exception as e:d=dict(error=type(e).__name__)
     row=grade(p,k,d)
     if d.get('reused_regions'):row['region_reuse']=True
     with lock:
      r['rows'][sid]=row;r['done']=len(r['rows']);r['failed']+=int(bool(d.get('error')));write(r,row)
     if d.get('error') and (m in cloud or m.startswith('user_') or d['error'] in ('RuntimeError','OSError','TimeoutError','BrokenPipeError')):
      with lock:
       for missing in r['ids']:
        if missing in r['rows']:continue
        row=grade(pages[missing],k,dict(error='引擎中断 · 未作答'));r['rows'][missing]=row;r['failed']+=1;r['done']=len(r['rows']);write(r,row)
      break
   with lock:
    r.update(status='已停止' if r['status']=='停止中' else '失败' if r['failed']==r['n'] else '部分失败' if r['failed'] else '完成',stats=aggregate(list(r['rows'].values())),current='');write(r)
  def recover(reason):
   with lock:
    r.update(status='中断',error=reason)
    try:write(r)
    except Exception:pass
  work.recover=recover;jobs.put(work)
 @app.get('/pro/image/{i}')
 def img(i:str):
  if i not in pages or not pages[i]['file'].is_file():raise HTTPException(404,'需恢复图片')
  f=pages[i]['file']
  if hashlib.sha256(f.read_bytes()).hexdigest()!=pages[i]['sha']:raise HTTPException(409,'图片版本变化')
  return FileResponse(f)
 @app.post('/pro')
 def act(x:dict):
  op=x.get('op')
  try:
   if op=='search':
    try:return search(home,x['source'],x['query'])
    except Exception:raise HTTPException(400,'目录查询失败或未授权，仍可使用本地目录')
   with lock:
    if op in ('survey','launch'):
     ms=list(dict.fromkeys(x['models']));scope=x['scope'];count=x.get('count',2)
     info=models()
     if not ms or len(ms)>8 or type(scope)!=dict or not scope or len(scope)>10 or count not in ((5,15,30,100) if x.get('page_seed') is not None else (2,5,6,100)):raise ValueError('请选择模型和场景')
     if any(m in cloud or not info[m]['ready'] for m in ms):raise ValueError('批量比较仅开放给就绪的本机模型')
     specs=[];est=[];covered=set()
     if set(scope)-{SCREEN,public_web.SOURCE}:raise ValueError('正式评测只接受公开标注题，其他来源请查看档案')
     if x.get('multi'):
      if not all(isinstance(a,list) and a and all(isinstance(t,str) for t in a) for a in scope.values()):raise ValueError('请选择场景')
      ability=x.get('ability','all')
      if ability not in ('all','fine','text','icon'):raise ValueError('请选择有效的评测能力')
      if public_web.SOURCE in scope and ability in ('text','icon'):raise ValueError('WebClick 未标注文字或图标类型，请选择控件定位或精细定位')
      if SCREEN in scope:
       spec=dict(source=SCREEN,dim=elements.DIM,scenes=scope[SCREEN],page_seed=x.get('page_seed'),ability=ability,kind=ability if ability in ('text','icon') else '',models=ms,count=count)
       specs.append(spec);est.append(act(dict(spec,op='preview')))
      if public_web.SOURCE in scope:
       spec=dict(source=public_web.SOURCE,dim=elements.DIM,scenes=scope[public_web.SOURCE],webclick=True,page_seed=x.get('page_seed'),ability=ability,models=ms,count=count)
       specs.append(spec);est.append(act(dict(spec,op='preview')))
      covered.update((d,s) for d in scope for s in scope[d])
     for source,scenes in ([] if x.get('multi') else scope.items()):
      if not scenes or not isinstance(scenes,list) or not all(isinstance(s,str) for s in scenes):raise ValueError('请为每个数据集选择场景')
      pool=[p for p in pages.values() if p['source']==source and not p.get('sealed') and p['file'].is_file() and (source!='Studio 5' or p['split']=='验证' or dims[9] in p['tasks'])]
      for k in dims:
       targets=sorted({p['scene'] for p in pool if k in p['tasks'] and p['scene'] in scenes})
       ready=[m for m in ms if k in info[m]['dims']]
       if not ready or not targets:continue
       spec=dict(source=source,dim=k,scenes=targets,models=ready,count=count,split='验证' if source=='Studio 5' and k!=dims[9] else '')
       specs.append(spec);est.append(act(dict(spec,op='preview')))
       covered.update((source,s) for s in targets)
     if any((d,s) not in covered for d in scope for s in scope[d]):raise ValueError('存在无兼容任务的场景，请调整模型或页面')
     if set(ms)!={m for s in specs for m in s['models']}:raise ValueError('部分模型没有适用任务')
     if len(specs)>40 or sum(e['calls'] for e in est)>2500:raise ValueError('本批超过 2500 次识别，请减少场景或模型，或改用标准模式。')
     stamp=fingerprint([[e['finger'],[(m,info[m]['rev'],info[m]['model']) for m in e['models']]] for e in est])
     if op=='survey':return dict(stamp=stamp,groups=[dict(**e,source=s['source'],dim=s['dim']) for e,s in zip(est,specs)])
     if x.get('stamp')!=stamp or not re.fullmatch('[a-f0-9-]{36}',x['nonce']):raise ValueError('配置变化，请重新预览')
     out=[]
     for s in specs:out.extend(act(dict(s,op='start',nonce=x['nonce'])))
     save(folder/('batch-'+x['nonce']+'.json'),dict(ids=out,stamp=stamp,page_seed=x.get('page_seed'),scale=count,ability=x.get('ability','all'),scope=scope,date=datetime.datetime.now().isoformat(timespec='seconds')))
     return out
    if op=='batches':return sorted([read(f) for f in folder.glob('batch-*.json')],key=lambda b:b['date'],reverse=True)
    if op=='init':return dict(catalog=read('docs/pro/catalog.json'),fineIds=fine_ids,models=models(),endpoints=list(extra(home)),runs=allmeta(),pages=summary({i:p for i,p in pages.items() if not p.get("parent")}),elements=element_map,dims=dims)
    if op=='list':return allmeta()
    if op=='edit':edit(home,x);return models()
    if op=='upload':
     ver=upload(home,x,pages);pages.update(banks(home));element_map.update(elements.attach(pages));return ver
    if op=='manifest':
     a=match(pages,x)
     return [{k:v for k,v in p.items() if k!='file'} for p in a]
    if op=='sample':return pages[x['id']]['tasks'][x['dim']][0]
    if op=='report':
     result=[]
     for i in x['ids'][:8]:
      r=next(v for v in allmeta() if v['id']==i)
      rows=frozen['rows'][i] if i in frozen['rows'] else list(runs[i]['rows'].values())
      result.append(dict(r,rows=rows))
     return copy.deepcopy(result)
    if op in ('retry','stop'):
     r=runs[x['id']]
     if op=='stop' and r['status'] in ('排队','运行中'):
      r['status']='停止中' if r['status']=='运行中' else '已停止';write(r)
     elif op=='retry' and r['status'] in ['已停止','失败','部分失败','中断'] and r['model'] in revs and r['type']=='本机实测':
      if r['source'] in ARCHIVE or any(pages[i]['source'] in ARCHIVE for i in r['ids']):raise ValueError('采集网页已归档，不能重试')
      r['rows']={i:t for i,t in r['rows'].items() if not t['error']};r.update(done=len(r['rows']),failed=0,status='排队',stats=None,error='');write(r);enqueue(r)
     else:raise ValueError('操作不可用，外部受理不明不重试')
     return True
    if op not in ['preview','start','import','packet']:raise ValueError('不支持的请求')
    if x.get('element_scope') or not x.get('source') or x['source'] in ARCHIVE:raise ValueError('采集网页只供参考，不参与评测')
    info=models();k=x['dim']
    if x.get('element_scope') and op not in ('preview','start'):raise ValueError('不支持此操作')
    if op in ('import','packet'):
     opt=opts(x);items=plan(pages,x);fp=fingerprint([[(p['sha'],p['tasks'][k]) for p in items],[p['id'] for p in items],k,opt,'5.0'])
     if op=='packet':return dict(finger=fp,dim=k,rows=[dict(id=p['id'],question=p['tasks'][k][0],sha=p['sha'],raw=None) for p in items])
     a=external_rows(x['packet'],items,k,fp);name=safe(x['packet']['name'])
     rid='imp-'+fingerprint(x['packet'])[:16]
     r=dict(id=rid,name=name,model=name,rev='用户声明',dim=k,type='外部自报',date=datetime.datetime.now().isoformat(timespec='seconds'),source=items[0]['source'],ids=[p['id'] for p in items],n=len(a),done=len(a),failed=sum(bool(t['error']) for t in a),rows={t['id']:t for t in a},status='已导入',finger=fp,stats=aggregate(a),options=opt)
     write(r);runs[rid]=r;return [rid]
    b=prepare(pages,x,info);ids=b['ids']
    if op=='preview':
     count=sum(worker_cache(m,pages[s],k,b['options']) or (folder/'cache'/(fingerprint([m,info[m]['model'],None,info[m]['rev'],pages[s]['sha'],pages[s]['tasks'][k][0],k,b['options'],'P1-5'])+'.json')).is_file() for s in ids for m in b['models'] if m in revs)
     return dict(**b,cached=count,question=pages[ids[0]]['tasks'][k][0])
    if b['quote'] and (x.get('approved')!=b['quote'] or x.get('finger')!=b['finger']):raise ValueError('请核对预留金额与素材')
    if shutil.disk_usage(folder).free<64*1024**2:raise ValueError('剩余空间不足')
    if not isinstance(x.get('nonce'),str) or not 1<=len(x['nonce'])<=100:raise ValueError('缺少提交标识')
    result=[]
    for m in b['models']:
     cfg=info[m].copy();cfg.pop('history',None)
     if m.startswith('user_'):cfg['base']=extra(home)[cfg['endpoint']]['base']
     sig=fingerprint([m,cfg['rev'],cfg['model'],b['finger']]);rid=fingerprint([x['nonce'],sig])[:20]
     rid=next((v['id'] for v in runs.values() if v.get('signature')==sig and v['status'] in active),rid)
     result.append(rid)
     if rid in runs:continue
     r=dict(id=rid,model=m,name=cfg['model'],rev=cfg['rev'],config=cfg,date=datetime.datetime.now().isoformat(timespec='seconds'),type='云端实测' if m in cloud else '本机实测',signature=sig,status='排队',current='',failed=0,done=0,rows={},source=pages[ids[0]]['source'],ability=x.get('ability','all'),page_seed=x.get('page_seed'),scale=x.get('count'),dim=k,stats=None,**b)
     write(r);runs[rid]=r;enqueue(r)
    return result
  except ValueError as e:raise HTTPException(400,str(e)[:120]) from None
  except (KeyError,TypeError,StopIteration,AttributeError,IndexError):raise HTTPException(400,'未知配置、数据集或记录') from None
