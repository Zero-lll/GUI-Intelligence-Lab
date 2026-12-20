"""Fresh directory, disposable V3 server, ONLY local simulated protocol checks."""
import os,sys,shutil,tempfile,threading,json,urllib.request as u,socket,subprocess,time
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
from v3_batch import read,image
if 'serve' in sys.argv:
 import app
 srv=app.uvicorn.Server(app.uvicorn.Config(app.app,host='127.0.0.1',port=int(os.environ['LAB_PORT']),log_level='error'))
 t=threading.Thread(target=srv.run,daemon=True);t.start()
 while not srv.started:time.sleep(.1)
 print('READY',flush=True);input();srv.should_exit=True;t.join();quit()
events=[];started=threading.Event()
class Mock(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_POST(self):
  data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  m=data['model'];events.append(m)
  if m=='fail':self.send_error(401);return
  if m=='busy' and events.count('busy')==1:self.send_error(429);return
  if m=='slow':started.set();time.sleep(1.2)
  self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers()
  self.wfile.write(json.dumps(dict(id='loop',object='chat.completion',created=1,model=m,choices=[dict(index=0,message=dict(role='assistant',content='[100,100]'),finish_reason='stop')])).encode())
service=HTTPServer(('127.0.0.1',0),Mock)
threading.Thread(target=service.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp)
 for file in ['app.py','score.py','mock.py','index.html','infer_web.py','start.cmd','requirements.txt',*[f.name for f in Path('.').glob('v3*.py')]]:
  shutil.copy(file,root)
 shutil.copytree('bank',root/'bank',ignore=shutil.ignore_patterns('local'))
 shutil.copytree('output/v3',root/'output/v3',ignore=shutil.ignore_patterns('*.sqlite','*.png'))
 for r in read('output/v3/dataset-manifest.json')[:4]:
  dst=root/image(r);dst.parent.mkdir(exist_ok=True,parents=True);shutil.copy(image(r),dst)
 (root/'models.json').write_text(json.dumps({m:dict(enabled=True,model=m,env='LAB_DUMMY_ONLY',base=f'http://127.0.0.1:{service.server_port}/v1',allow=[m],fixed=True,price=0,budget=0,limit=10,date='local',revision='test') for m in ['fail','ok','slow','busy']}))
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 def boot():
  global proc
  proc=subprocess.Popen([sys.executable,'-u','v3_clean.py','serve'],cwd=root,env={**os.environ,'LAB_STATE':'state','LAB_PORT':str(port),'LAB_DUMMY_ONLY':'LOCAL_TEST_PLACEHOLDER'},stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  while True:
   line=proc.stdout.readline()
   if not line:raise RuntimeError(proc.stderr.read()[-500:])
   if b'READY' in line:return
 def end():
  _,err=proc.communicate(b'\n',timeout=45)
  assert proc.returncode==0 and b'LOCAL_TEST_PLACEHOLDER' not in err
 def api(**kw):
  req=u.Request(f'http://127.0.0.1:{port}/lab',json.dumps(kw).encode() if kw else None,{'Content-Type':'application/json'})
  return json.load(u.urlopen(req,timeout=30))
 def start(names):return api(op='start',nonce=names[0],models=names,set='test',scheme='标准',mode='截图',seed=0,count=3)
 def wait(rid):
  for i in range(100):
   a=next(r for r in api()['runs'] if r['id']==rid)
   if a['status'] not in ['排队','运行中']:return a
   time.sleep(.2)
  raise AssertionError('not completed')
 boot()
 try:
  assert len(api()['samples'])==214+len(__import__('v3_batch').dev()) and not events
  print('T26 PASS clean source directory, shared pinned interpreter, 214 test/control + dev metadata rows, no startup calls')
  a,b=start(['fail','ok'])
  assert wait(a)['failed']==1 and wait(b)['done']==3 and events==['fail','ok','ok','ok']
  assert [a,b]==start(['fail','ok'])
  assert len(events)==4
  k=start(['busy'])[0];assert wait(k)['failed']==1
  api(op='retry',id=k);assert wait(k)['done']==3 and events.count('busy')==4
  print('T10 PASS simulated 401 isolated, 429 explicit retry, dedup')
  k=start(['slow'])[0];assert started.wait(20)
  assert api(op='start',nonce='second-tab',models=['slow'],set='test',scheme='标准',mode='截图',seed=0,count=3)==[k]
  api(op='stop',id=k);time.sleep(2)
  assert wait(k)['done']==1
  end()
  conf=root/'models.json';original=json.loads(conf.read_text())
  conf.write_text(json.dumps({m:c for m,c in original.items() if m!='ok'}))
  boot()
  assert wait(k)['status']=='已停止'
  api(op='retry',id=k);assert wait(k)['done']==3 and events.count('slow')==3
  print('T11 PASS local protocol stop after one page + reboot + exactly two more calls')
  assert 'ok' not in api()['models']
  assert wait(b)['done']==3
  n=len(events)
  for _ in range(2):assert len(api(op='compare',ids=[b,k])['runs'])==2
  assert len(events)==n
  print('T12 PASS after restart delta=0')
  end()
  for model in ['onlyA','onlyB']:
   conf.write_text(json.dumps({model:dict(original['ok'],model=model,allow=[model])}))
   boot()
   rid=start([model])[0]
   assert wait(rid)['done']==3
   if model=='onlyA':
    aid=rid;end()
   else:
    assert 'onlyA' not in api()['models']
    n=len(events)
    result=api(op='compare',ids=[aid,rid])
    assert len(result['runs'])==2 and not result['decision']['issues'] and len(events)==n
    print('A14 PASS A-only then B-only, removed A, same protocol and no new calls')

 finally:
  if proc.poll()==None:end()
service.shutdown()
