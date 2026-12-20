"""Offline. Protocol fixtures never appear in user data."""
import tempfile,queue,threading,base64
from unittest.mock import patch
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from fastapi import FastAPI
import pro_api as api,pro_registry as reg,commercial
from pro_report import *
from pro_score import decision
def deny(f):
 try:f()
 except (ValueError,HTTPException,KeyError):return
 raise AssertionError('request should have failed')
def tests(home):
 a=banks(home);assert len(a)==len(set(r['sha'] for r in a.values()))==469
 assert sum(len(r['tasks']) for r in a.values())==1781
 for r in a.values():
  if r['file'].exists():assert hashlib.sha256(r['file'].read_bytes()).hexdigest()==r['sha'],r['id']
  for d,(_,v) in r['tasks'].items():
   def answer(x):
    if isinstance(x,list):
     w,h=r['size'];x=[500*(x[0]+x[2])/w,500*(x[1]+x[3])/h]
    return grade(r,d,dict(raw=x if isinstance(x,str) else json.dumps(x)))
   if r['source']=='Studio 5':
    assert answer(v)['hit'],(r['id'],d)
    for result in [{},{'error':'TimeoutError'}]:assert not grade(r,d,result)['hit']
    if d==dims[8]:assert not answer('[1001,1]')['hit']
    if d==dims[5]:assert {answer(c['bbox'])['label'] for c in r['controls']}=={'正确','动作错误','对象错误','双错'}
 assert fingerprint(read(root/'suite.json')['pages'])==read(root/'protocol.json')['suite']
 assert hashlib.sha256(Path('pro_engine.py').read_bytes()).hexdigest()==read(root/'protocol.json')['engine']
 assert checkpoint()==read(root/'archive.json')
 print('PASS bank integrity, labels, 10 graders, missing/timeouts, replay',flush=True)
 m=catalogue(home);assert len(m)==14 and sum(bool(r['adapter']) for r in m.values())==11
 cfg=dict(key='user_demo',action='save',model='fixture',rev='r1',endpoint='local_default')
 edit(home,cfg);assert not catalogue(home)['user_demo']['ready']
 deny(lambda:edit(home,dict(cfg,endpoint='http://127.0.0.1')))
 edit(home,dict(key='GoClick',action='toggle'));assert not catalogue(home)['GoClick']['ready']
 edit(home,dict(key='GoClick',action='toggle'))
 edit(home,dict(cfg,rev='r2'));assert catalogue(home)['user_demo']['rev']=='r2'
 x=dict(models=['RapidOCR'],source='Studio 5',split='验证',scene=names[0],dim=dims[5],count=2,nonce='first')
 assert len(plan(a,x))==2
 deny(lambda:api.prepare(a,dict(x,dim=dims[4]),dict(m,RapidOCR=dict(m['RapidOCR'],ready=True))))
 deny(lambda:plan(a,dict(x,source='ScreenSpot-v2',split='独立复验 · 只读',dim=dims[2])))
 blob=(root/'pages/N000.png').read_bytes()
 img=io.BytesIO();Image.new('RGB',(80,80),'tan').save(img,'PNG')
 row=dict(image=base64.b64encode(img.getvalue()).decode(),scene='验证',tasks={dims[2]:['确认',[10,10,40,40]]})
 pack=dict(rows=[row],name='样例')
 ver=upload(home,pack,a);a=banks(home);assert len(a)==470
 deny(lambda:upload(home,pack,a))
 deny(lambda:upload(home,dict(pack,rows=[dict(row,image='../../')]),a))
 f=home/'datasets'/(ver+'.json');original=f.read_bytes();f.write_bytes(b'[]');deny(lambda:banks(home));f.write_bytes(original)
 print('PASS profiles, filter, import, dedup, frozen version, compatibility',flush=True)
 hits=[];secret='DUMMY_TEST_ONLY'
 class Echo(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def result(self,o):
   self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps(o).encode())
  def do_GET(self):self.result({'data':[{'id':'fixture'}]})
  def do_POST(self):
   body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));part=body['messages'][0]['content'][0];hits.append(self.path)
   if self.path.endswith('messages'):
    assert self.headers['x-api-key']==secret and base64.b64decode(part['source']['data'])==blob
    self.result({'content':[{'text':secret}]})
   else:
    assert base64.b64decode(part['image_url']['url'].split(',')[1])==blob
    self.result(dict(id='local',object='chat.completion',created=1,model=body['model'],choices=[dict(index=0,message=dict(role='assistant',content=secret),finish_reason='stop')]))
 s=ThreadingHTTPServer(('127.0.0.1',0),Echo);threading.Thread(target=s.serve_forever,daemon=True).start()
 base='http://127.0.0.1:'+str(s.server_port)+'/v1'
 save(home/'endpoints.json',dict(local_default=dict(base=base,allow=['fixture']),local_bad=dict(base='http://10.0.0.1:4444/v1',allow=['fixture'])))
 assert list(extra(home))==['local_default'] and search(home,'local_default','fixture')==['fixture']
 db=home/'ledger.db';commercial.init(db)
 with patch.object(reg,'ledger',db):
  for j,k in enumerate(cloud):
   model=cloud[k][1];env=cloud[k][2]
   with patch.dict(cloud,{k:(base,model,env)}),patch.dict(os.environ,{env:secret,'LAB_ASSETS':'pro-synthetic-dev','LAB_ALLOW':model,**{'LAB_'+v:'1' for v in ['TASK','QUOTE']},**{'LAB_'+v:'7' for v in ['BATCH','TOTAL','COUNT']}}),patch.object(reg.time,'sleep',lambda n:None):
    def req():return remote(dict(id=k),root/'pages/N000.png',a['N000']['sha'],'test',dict(timeout=10,batch='dummy',quote=1))
    assert req()['raw']=='[redacted]'
    try:req();raise AssertionError('duplicate')
    except (ValueError,commercial.sqlite3.IntegrityError):pass
 assert len(hits)==7 and hits.count('/v1/messages')==3
 s.shutdown();s.server_close()
 print('PASS 7 loopback protocols, budget and secret masking, local discovery',flush=True)
 jobs=queue.Queue()
 def mount():
  app=FastAPI();api.install(app,home,jobs,threading.RLock())
  return next(r.endpoint for r in app.routes if r.path=='/pro')
 act=mount();pkt=act(dict(x,op='packet'));assert 'answer' not in pkt['rows'][0]
 imp=act(dict(x,op='import',packet=dict(pkt,name='自报')))
 assert act(dict(op='report',ids=imp))[0]['stats']['fail']==2
 def fixture(*args):return dict(raw='[1,2]',ms=1)
 with patch.object(api,'adapter',lambda *args:contextlib.nullcontext(fixture)),patch.object(api,'catalogue',lambda h:{**catalogue(h),'RapidOCR':dict(m['RapidOCR'],ready=True)}):
  request=dict(models=['RapidOCR'],scope={'Studio 5':[names[0],names[1]],'业务对照 4':['Orders']},count=2)
  deny(lambda:act(dict(request,op='survey')))
  request=dict(models=['RapidOCR'],scope={'ScreenSpot-v2':['后台管理','购物来源']},count=15,multi=True,page_seed=9)
  if sum(r['source']=='ScreenSpot-v2' and not r.get('sealed') and r['file'].is_file() for r in a.values())==132:
   preview=act(dict(request,op='survey'))
   assert len(preview['groups'])==1 and preview['groups'][0]['n']==30
  else:deny(lambda:act(dict(request,op='survey')))
  deny(lambda:act(dict(request,op='launch',stamp='mismatch',nonce='0'*36)))
  deny(lambda:act(dict(request,op='survey',models=['claude'])))
  start=dict(x,op='start');i=act(start)[0]
  assert act(dict(start,nonce='more'))==[i] and act(start)==[i] and jobs.qsize()==1
  act(dict(op='stop',id=i));jobs.get()();act(dict(op='retry',id=i));jobs.get()
  act=mount();assert act(dict(op='report',ids=[i]))[0]['status']=='中断'
  act(dict(op='retry',id=i));jobs.get()()
  result=act(dict(op='report',ids=[i]))[0];assert result['status']=='完成' and result['done']==2
  other=act(dict(start,models=['user_demo']))[0];jobs.get()()
  act(dict(cfg,op='edit',action='remove'));assert act(dict(op='report',ids=[other]))[0]['rev']=='r2'
  assert act(dict(start,op='preview'))['cached']==2
  assert act(dict(start,op='preview',seed=22,options={'side':768}))['finger']!=result['finger']
 d=checkpoint();stats={r['model']:r['stats'] for r in d['runs'] if r['type']=='正式实测' and r['dim']==dims[5]}
 assert decision(stats,{'min':40})['best']==['GoClick'] and not decision(stats,{'min':90})['best']
 print('PASS import, duplicate, stop, restart, retry, cache, history, constraints',flush=True)
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as tmp:tests(Path(tmp))
