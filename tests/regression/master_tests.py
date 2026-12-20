import tempfile,concurrent.futures as futures,sqlite3,os,io,sys,time,json,threading,base64
from pathlib import Path
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from PIL import Image,ImageOps
from commercial import reserve,init,checks
from v3_store import migrate,connect
from master_report import *
from v3_score import grade,stats,recommend
from v3_engine import point
from v3_api import external
def passed(x):print('PASS',x,flush=True)
def test(tmp):
 db=tmp/'copy.db'
 with connect(db) as c:c.execute('create table example(n integer)');c.execute('insert into example values(12)')
 migrate(db);migrate(db)
 for f in [db,Path(str(db)+'.bak')]:
  with connect(f) as c:assert c.execute('select * from example').fetchall()==[(12,)]
 passed('A02 additive migration and preserved rollback backup')
 assert not set(frozen['ids'])&set(old['main-GoClick']['ids']+frozen['reserve'])
 assert len(cases)==len(set(x['image_hash'] for x in cases.values()))==93
 assert all(digest(root/'cases'/r['source'])==r['image_hash'] for r in cases.values())
 assert all(r['template']==5 if r['split']=='Dev' else r['template']!=5 for r in cases.values())
 passed('A03 A09 split and template identity')
 r=next(iter(web.values()))
 for p in [[0,0],[0,1000],[1000,0],[1000,1000],[500,500],[1200,500],[-1,2],None,[2],[False,2]]:
  assert grade(r,dict(point=p)).get('pixel')==resolve(r,p)
 im=Image.new('RGB',(600,400));im.getexif()[274]=6
 assert ImageOps.exif_transpose(im).size==(400,600)
 assert contains([1,1],[1,1,2,2]) and not contains([2,1],[1,1,2,2])
 for v in ['','{}','[]','NaN','[0,1,2]','[-1,0]','[null,2]']:assert point(v)==None
 passed('A06 A07 corners, rotation fixture, bounds and invalid values')
 page=dict(r,image_width=1001,image_height=1001,target_bbox=[1,1,5,5])
 requests=[[grade(page,dict(point=[x,x])) for x in (1,3,5)],[grade(page,dict(error='timeout')) for _ in range(3)]]
 s=stats(sum(requests,[]))
 assert (s['hits'],s['valid'],s['n'])==(2,3,6) and sum(any('error' in d for d in row) for row in requests)==1
 passed('A08 2/6, 3/6, 2/3, one failed request')
 z=dict(page,instruction='Refund for B',gold='point',controls=[dict(object=obj,action=a,visible=True,disabled=False,sensitive=True,bbox=[x,0,x+10,10]) for x,obj,a in [(0,'B','Refund'),(10,'A','Refund'),(20,'B','Confirm'),(30,'A','Confirm')]],target_bbox=[0,0,10,10])
 assert [classify(z,[i,2])['label'] for i in [1,11,21,31,41]]==['命中','对象错误','动作错误','双错','落区未知']
 assert classify(dict(z,controls=z['controls']*2),[1,1])['unknown']
 passed('A10 order B, overlap, unknown')
 a=old['main-GoClick'];b=old['main-RapidOCR']
 assert recommend([a,b],{'risk':0})['best']==[]
 assert len(recommend([a,dict(a,id='equal')],{})['best'])==2
 assert not recommend([a,dict(b,ids=[])],{})['best']
 assert not recommend([a,dict(b,status='中断')],{})['best']
 assert not recommend([a,dict(b,protocol=dict(b['protocol'],source='mock'))],{})['best']
 passed('A19 A20 A21 A22 null risk, isolated mock, interrupted, mismatch, tie')
 t=payload(r,'标准',960)
 assert len({key('GoClick',dict(t,**{k:'different'})) for k in t}|{key('GoClick',t),key('RapidOCR',t)})==len(t)+2
 passed('A18 cache identity')
 budget=tmp/'demo.db'
 try:reserve(budget,'a','b',1,1,1,1,1);raise AssertionError()
 except sqlite3.OperationalError:pass
 init(budget)
 def buy(i):
  try:reserve(budget,str(i),'b',5,5,10,10,5);return 1
  except ValueError:return 0
 with futures.ThreadPoolExecutor(5) as pool:assert sum(pool.map(buy,range(10)))==2
 init(budget);assert not buy(20)
 for val in [None,-1,0,1.2]:
  try:reserve(budget,'bad','c',val,1,1,20,10);raise AssertionError()
  except ValueError:pass
 with patch.dict(os.environ,{},clear=True):assert len(checks('openai')['issues'])>=5
 passed('A24 no key, no ledger, missing quote, concurrency, restart')
 class Handler(BaseHTTPRequestHandler):
  def log_message(self,*a):pass
  def do_POST(self):
   body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
   blocks=body['messages'][0]['content']
   assert base64.b64decode(blocks[1]['image_url']['url'].split(',')[1])==path.read_bytes()
   assert set(blocks[0])=={'text','type'} and 'bbox' not in blocks[0]['text']
   assert 'Return only' in blocks[0]['text'] and body['max_tokens']==256
   if self.server.slow:time.sleep(.6);return
   self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b'{')
 r=cases['Dev50B'];path=root/'cases'/r['source']
 server=ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
 os.environ['UNIT_ONLY']='test-only'
 for slow in [False,True]:
  server.slow=slow
  try:external(dict(env='UNIT_ONLY',model='test',base='http://127.0.0.1:'+str(server.server_port)+'/v1',timeout=.15 if slow else 3,max_tokens=256,price=0),dict(path=str(path),sha=r['image_hash'],scheme='标准',instruction=r['instruction']))
  except Exception as e:
   print('injected',type(e).__name__)
   assert ('Timeout' in type(e).__name__) if slow else isinstance(e,ValueError) or type(e).__name__ in ['APIError','APIResponseValidationError','AttributeError']
  else:raise AssertionError('bad response accepted')
 server.shutdown()
 passed('A05 A23 bad JSON and timeout')
 from fastapi.testclient import TestClient
 os.environ['LAB_STATE']=str(tmp/'state')
 import app
 api=TestClient(app.app,base_url='http://127.0.0.1:9876')
 with patch('v3_api.shutil.disk_usage') as usage:
  usage.return_value.free=0
  assert api.post('/lab',json=dict(op='start')).status_code==507
 assert api.post('/do',json=dict(op='import',pages=[dict(page_id='../P00')])).status_code==400
 assert api.post('/do',json=dict(op='import',pages='X'*4_194_304)).status_code==413
 assert api.post('/lab',json=dict(op='check'),headers={'origin':'https://untrusted.invalid'}).status_code==403
 passed('A17 disk limit, path and payload rejection, origin check')
 if (root/'report.json').exists():
  d=read(root/'report.json');assert len(d['cases'])==87
  assert all(sum(t['arm']==a for t in d['cases'])==6 for a in ['not_found','ambiguous','disabled','point'])
  assert all(sum(r['row']==j for r in d['cases'] if r['group']=='Pair')==20 for j in range(3))
  with connect(root/'analytics.db') as c:
   assert list(c.execute('select sum(a),sum(b) from pages group by cohort order by cohort'))==[(75,35),(29,15)]
   assert c.execute("select sum(hit) from cases where arm='B' and model='base' and id like 'Pair%'").fetchone()[0]==d['business']['B']['hits']
  passed('A04 A11 A12 four actions and SQL totals')
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as tmp:test(Path(tmp))
