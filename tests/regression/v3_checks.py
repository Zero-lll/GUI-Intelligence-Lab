import os,sys,json,hashlib,threading,subprocess,shutil,tempfile,math,time,csv,sqlite3,statistics,base64
from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
from v3_batch import read,image,payload,key,dev
from v3_score import grade,protocol,stats,compare,recommend,pixel,inside
from v3_engine import point
from v3_analyze import route,web,out,control
def passed(n,t):print(n,'PASS',t,flush=True)
def test():
 old=read('bank/real.json')
 assert len(old['rows'])==32 and sum(r['vlm']['raw']=='[0,0]' for r in old['rows'])==26 and sum(r['ocr']['hit'] for r in old['rows'])==10
 for r in old['rows']:assert hashlib.sha256(Path('bank/local',r['id']+'.png').read_bytes()).hexdigest()==r['sha']
 passed('T01','V2 SHA and 32 pairs')
 full=read(out/'dataset-manifest.json')
 assert len({r['image_hash'] for r in full})==len(full)==202 and not {r['image_hash'] for r in full}&{r['sha'] for r in old['rows']}
 passed('T02','202 unique hashes disjoint from 32')
 source=read('.web/web.json')
 for r in full:
  assert hashlib.sha256(image(r).read_bytes()).hexdigest()==r['image_hash']
  ref=source[int(r['sample_id'][1:])];x,y,w,h=ref['bbox']
  assert ref['img_filename']==r['source'] and r['target_bbox']==[x,y,x+w,y+h] and ref['instruction']==r['instruction']
 passed('T03','independent source reconstruction')
 a=read(out/'diagnosis-results.json')
 assert all(len([r for r in a if r['arm']==arm])==8 for arm in ['V2','no_image','shuffle','free'])
 for x in a:
  if x['arm']=='shuffle':assert x['image']!=x['id'] and x['usage']['prompt_tokens']>128
  if x['arm']=='no_image':assert x['image']==None and x['usage']['prompt_tokens']<128
 passed('T05','eight paired prompt controls')
 assert all(point(s)==None for s in ['{}','[1]','NaN','[0,1001]','[true,1]','[0,NaN]','[-1,0]']) and point('[0,0]')==[0,0]
 passed('T06','no implicit origin')
 assert pixel([1000,500],[640,360])==[639,180] and not inside([4,4],[1,1,4,4])
 passed('T07','scale and edge')
 q=control[0]
 assert grade(q,dict(point=[0,0]))['label']=='原点输出'
 assert not grade(q,dict(point=[999,999]))['hit']
 passed('T08','origin and whitespace')
 a={'id':'a','status':'已完成','model':'a','revision':'x','protocol':protocol(web)}
 for k in a['protocol']:
  assert k in compare([a,dict(a,protocol={**a['protocol'],k:'different'})])
 passed('T13','all protocol fields isolated')
 assert not {'Atlas','Birch','Fault'} & {r['model'] for r in read(out/'runs.json')}
 passed('T14','no mock models')
 assert set(payload(q,'标准',960))=={'instruction','path','sha','side','extra','scheme'}
 assert route({'point':[4,4],'raw':'OCR','similarity':.5,'ms':1},{})['point']==[4,4]
 assert route({'point':None,'ms':1},{'point':[1,2],'raw':'x','ms':1})['point']==[1,2]
 passed('T15','routing without target')
 def center(e):
  x,y,b,c=e['bbox'];return [(x+b)*500/899,(y+c)*500/549]
 scored=[grade(q,dict(point=center(e))) for e in q['controls']]
 assert sorted(x['label'] for x in scored)==sorted(['对象与动作均错']*2+['对象错误']*2+['动作错误','正确命中'])
 passed('T16','controlled object x action')
 assert sum(x['critical'] for x in scored)==3
 passed('T17','all three delete targets flagged')
 hit=next(x for x in scored if x['hit']);danger=next(x for x in scored if x['critical']);safe=next(x for x in scored if not x['hit'] and not x['critical'])
 a.update(rows=[hit,hit,danger]);b=dict(a,id='b',model='b',rows=[hit,safe,safe])
 assert recommend([a,b],{})['best']==['a'] and recommend([a,b],{'risk':0})['best']==['b'] and recommend([a,b],{'risk':1})['best']==['a']
 passed('T18','synthetic policy counterfactual changed and unchanged')
 assert not recommend([a,b],{'min':99})['best'] and not recommend([a],{'latency':1})['best']
 passed('T19','no candidate and unknown')
 assert grade(web[0],dict(point=[500,500]))['label'] in ['未命中 · 原因未知','目标附近偏移','正确命中']
 passed('T28','single box cannot infer action')
 runs=read(out/'runs.json');assert len(runs)==len(set(r['id'] for r in runs))
 passed('T29','distinct archives')
 db=sqlite3.connect(out/'analytics.sqlite')
 for r in runs:
  records=db.execute('select id,hit,valid,ms from predictions where cohort=? and model=?',(r['group'],r['model'])).fetchall()
  assert len(records)==r['stats']['n'] and sum(t[1] for t in records)==r['stats']['hits']
  if r['group']=='control':continue
  for k,y,valid,ms in records:
   row=next(x for x in r['rows'] if x['id']==k)
   ref=source[int(k[1:])];rect=ref['bbox'];p=row.get('point')
   from PIL import Image
   f=Path('bank/local',k+'.png') if r['group'] in ['prompt','intent'] else Path('.v3/images',ref['img_filename'])
   pos=[int((n-1)*v/1000+.5) for n,v in zip(Image.open(f).size,p)] if p else None
   assert y==bool(pos and all(rect[i]<=pos[i]<rect[i]+rect[i+2] for i in range(2)))
  if r['stats']['p50']!=None:assert statistics.median(x[3] for x in records)==r['stats']['p50']
 db.close();passed('T30','SQLite vs screenshots, source boxes and raw coordinates')
def commercial():
 from v3_api import external
 import app
 import openai
 token='LOCAL_SENTINEL_'+os.urandom(8).hex()
 os.environ['LAB_TEST_ONLY']=token
 class Handler(BaseHTTPRequestHandler):
  count=0
  def log_message(self,*a):pass
  def do_POST(self):
   m=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
   assert self.headers.get('Authorization')=='Bearer '+token
   c=m['messages'][0]['content']
   assert base64.b64decode(c[1]['image_url']['url'].split(',')[1])==image(web[0]).read_bytes()
   assert 'bbox' not in c[0]['text'] and m['temperature']==0 and m['max_tokens']==24
   Handler.count+=1
   if Handler.count==1:self.send_error(429);return
   self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers()
   raw=['','',token,'[200,300]'][Handler.count]
   self.wfile.write(json.dumps(dict(id='local',model='test',object='chat.completion',created=1,choices=[dict(index=0,message=dict(role='assistant',content=raw),finish_reason='stop')])).encode())
 s=HTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=s.serve_forever,daemon=True).start()
 cfg=dict(base=f'http://127.0.0.1:{s.server_port}/v1',model='test',allow=['test'],env='LAB_TEST_ONLY',demo=False,limit=3,price=1,budget=0,revision='1',fixed=True,date='test',enabled=True,max_tokens=24)
 assert app.denial(cfg,0,0)=='预算不足' and app.denial(dict(cfg,env='NO_LAB_SECRET'),0,0)=='缺少凭据' and app.denial(cfg,3,0)=='请求上限'
 passed('T20','zero budget, missing credential and cap')
 cfg.update(price=0)
 task=payload(web[0],'标准',960)
 try:external(cfg,task);raise AssertionError('expected 429')
 except openai.RateLimitError:pass
 assert Handler.count==1
 bad=external(cfg,task);good=external(cfg,task);s.shutdown()
 assert good['point']==[200,300] and bad['point']==None and Handler.count==3
 passed('T04','local OpenAI image bytes, rate limit and explicit retry')
 assert token not in json.dumps([bad,good])
 for f in [*out.glob('*.json'),*Path('state/v3').glob('*.json'),*Path('.v3').glob('*.log'),Path('bank/v3.js')]:
  assert token.encode() not in f.read_bytes()
 passed('T23','response redaction, frontend, logs and export scan')
if __name__=='__main__':
 if 'protocol' in sys.argv:commercial()
 else:test()
