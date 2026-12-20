import tempfile,shutil,subprocess,sys,time,os,json,urllib.request as u,csv,collections,threading,socket
from pathlib import Path
def step(n,detail):print(n,'PASS',detail,flush=True)
def local_server():
 import app
 cfg=app.uvicorn.Config(app.app,host='127.0.0.1',port=int(os.environ['LAB_PORT']),log_level='error')
 server=app.uvicorn.Server(cfg)
 t=threading.Thread(target=server.run,daemon=True);t.start()
 while not server.started:time.sleep(.05)
 print('READY',flush=True)
 input()
 server.should_exit=True;t.join()
if __name__=='__main__' and 'serve' in sys.argv:local_server();quit()
from score import *
import mock
p=json.loads(Path('bank/index.json').read_text())[0]
def unit():
 q=grade(p,mock.fixture(0,'Atlas'));fail=grade(p,'','超时')
 m=metrics(q+fail,[dict(cost=2),dict(error='超时',cost=0)])
 assert (m['correct'],m['n'],m['valid'],m['failed'],m['cost'])==(2,6,3,1,2)
 assert norm(' ００１.２ ' )=='001.2' and norm('-01')!='01'
 a=json.loads(mock.fixture(0,'Atlas'))['answers']
 def scores(v):return grade(p,dump({'answers':v}))
 assert sum(x['ok'] for x in scores(a[1:]))==2
 assert scores(a+[a[1]])[0]['label']=='重复题号'
 assert scores([{'id':'z'}])[0]['unknown']==['z']
 assert not scores([dict(id='P01C',choice='AB')])[1]['valid']
 assert not any(x['valid'] for x in grade(p,'bad'))
 assert not grade(p,'{"answers":[{"id":"P01P","point":[NaN,0]}]}')[2]['valid']
 assert not any(x['ok'] for x in scores([dict(id='P01T',text='-'),dict(id='P01C',choice='B'),a[0]]))
 step('T08','2/6 valid 3/6 valid accuracy 2/3 failures 1')
 for x in (744,867,868,743):
  for y in (353,396,397,352):assert inside([x,y],[744,353,868,397])== (744<=x<868 and 353<=y<397)
 assert pixel([1000,0],[1100,640])==[1099,0] and pixel([500,500],[2,2])==[1,1]
 step('T09','half-open + pixel rounding')
 for pt,label in zip([[733,587],[733,383],[868,587],[868,383],[0,0],[1001,5]],['正确','错对象、同动作','同对象、错动作','对象与动作均错','未命中 · 原因不确定','坐标异常']):
  assert scores([dict(id='P01P',point=pt)])[2]['label']==label
 p['controls'].append(p['controls'][3])
 assert scores(a)[2]['label']=='重叠待复核'
 p['controls'].pop()
 step('T10','7 controlled outcomes')
 import app
 c=dict(demo=False,model='M',enabled=True,allow=['M'],base='https://example.org/v1',env='TEST_LAB_TOKEN',limit=2,budget=0,fixed=True,date='test',price=1,revision='1')
 os.environ['TEST_LAB_TOKEN']='placeholder'
 assert app.denial(c,0,0)=='预算不足' and app.denial(dict(c,price=None),0,0) and app.denial(c,2,0)=='请求上限' and app.denial(dict(c,budget=1),0,0)=='外发仅限受控素材专用入口' and not app.denial(dict(c,budget=1,base='http://127.0.0.1:9090/v1'),0,0)
 proto=app.protocol('v1',[p],c)
 r=dict(name='M',config=c,protocol=proto)
 assert app.cachekey(r,p)!=app.cachekey(dict(r,config=dict(c,demo=True)),p)
 step('T12','budget, unknown, cap, namespace')
def checkpilot():
 for name,score in [('A',5),('B',8)]:
  root=Path('output/raw')/name
  assert (root/'reports/report.html').exists()
  rows=[json.loads(l) for l in (root/f'reviews/{name}/labpilot_default.jsonl').read_text().splitlines()]
  assert len(rows)==3 and sum(r['sample_score']['score']['value'][k] for r in rows for k in ['text','choice','point'])==score
 step('T02','EvalScope native reviews A 5/9 B 8/9')
def integration():
 from playwright.sync_api import sync_playwright
 with tempfile.TemporaryDirectory() as tmp:
  root=Path(tmp)
  for f in ['app.py','v3_store.py','mock.py','score.py','index.html','check.py','start.cmd','requirements.txt']:shutil.copy(f,root)
  shutil.copytree('bank',root/'bank')
  s=socket.socket();s.bind(('127.0.0.1',0));port=s.getsockname()[1];s.close()
  base='http://127.0.0.1:'+str(port)
  def boot():
   global proc
   proc=subprocess.Popen([sys.executable,'-u','check.py','serve'],cwd=tmp,env={**os.environ,'LAB_STATE':'state','LAB_PORT':str(port)},stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
   while True:
    line=proc.stdout.readline()
    assert line
    if b'READY' in line:return
  def end():
   proc.communicate(b'\n',timeout=30)
   assert proc.returncode==0
  def api(path='/api',**kw):
   req=u.Request(base+('/do' if kw else path),dump(kw).encode() if kw else None,{'Content-Type':'application/json'})
   return json.load(u.urlopen(req,timeout=10))
  def get(id):return api('/api/'+id)
  def done(id):
   for _ in range(180):
    a=get(id)
    if a['status'] not in ['排队','运行中']:return a
    time.sleep(.08)
   raise AssertionError('timeout')
  def start(n,*names,**kwargs):return api(op='start',nonce=n,names=names,bank='标准 v1',**kwargs)
  boot()
  try:
   assert api()['runs']==[]
   step('T01','clean state, zero requests')
   with sync_playwright() as pw:
    browser=pw.chromium.launch(channel='chrome')
    page=browser.new_page()
    page.set_default_timeout(9000)
    page.goto(base)
    page.click('text=开始评测')
    page.wait_for_selector('#matrix table')
    aid=api()['runs'][0]['id'];a=done(aid)
    assert a['calls']==30 and a['stats']['correct']==80 and len(a['rows'])==90
    step('T03','Atlas single via Chrome 30 calls')
    page.reload();page.wait_for_selector('.row');page.locator('.row').first.click()
    note='中文,"复核"\n换行'
    page.fill('#note',note);page.click('text=保存复核');page.wait_for_selector('dialog',state='hidden')
    end();boot()
    bid=start('B','Birch')[0];b=done(bid)
    assert b['calls']==30 and get(aid)['rows']==a['rows']
    def calls():return sum(x['calls'] for x in api()['runs'])
    page.goto(base+'/#3/'+aid+'/'+bid);page.reload();page.wait_for_selector('#decision h2')
    assert 'Atlas' in page.inner_text('#decision')
    page.locator('input[type=number]').first.fill('0')
    assert 'Birch' in page.inner_text('#decision') and calls()==60
    step('T04','new process, no A key, +0 comparison calls')
    page.locator('input[type=number]').nth(1).fill('0')
    assert '无合格' in page.inner_text('#decision')
    assert '无法判断' in page.evaluate('judge({risk:0},[0])')
    page.evaluate('data[1]=data[0];limits={};render()')
    assert '并列' in page.inner_text('#decision')
    step('T11','unchanged, changed, none, unknown, tie')
    page.reload();page.wait_for_selector('#pair b')
    for typ in ['CSV','JSON']:
     with page.expect_download() as dl:page.click('text=导出 '+typ)
     file=dl.value.path()
     if typ=='CSV':assert list(csv.DictReader(open(file,encoding='utf-8-sig',newline='')))[0]['复核']==note
     else:
      data=json.load(open(file,encoding='utf8'))
      assert data['runs'][0]['notes']['P01T']==note
      for d,r in zip(data['metrics'],[a,b]):
       assert d['correct']==len([x for x in r['rows'] if x['ok']])
       assert d['critical']==len([x for x in r['rows'] if x.get('hits') and not x['ok'] and x['hits'][0]['risk_type']])
       assert d['price']==sum(v['cost'] for v in r['results'].values())/30
      for x,y in zip(a['rows'],b['rows']):
       assert data['comparison'][x['id']]==('缺题' if not x['valid'] or not y['valid'] else {(True,True):'双方正确',(False,True):'仅 B 正确',(True,False):'仅 A 正确',(False,False):'双方错误'}[x['ok'],y['ok']])
      page.select_option('#sc','电商购物')
      assert '%.1f%%'%(sum(x['ok'] for x in a['rows'][:18])/18*100) in page.inner_text('#cards')
    step('T13','notes roundtrip + independent paired export')
    custom=api(op='import',pages=[p])
    cid=api(op='start',nonce='C',bank=custom,names=['Atlas'])[0];assert done(cid)['cache']==1
    page.goto(base+'/#3/'+aid+'/'+cid);page.wait_for_selector('text=评测条件不同')
    for key in ['images','questions','rule','mode','prompt']:
     page.evaluate('(k)=>{let a=data[0];data[1]=structuredClone(a);data[1].protocol[k]="changed"}',key)
     assert page.evaluate('differences(data[0],data[1])')==[key]
    assert calls()==60
    step('T07','custom isolated, common invalid excluded, fields distinct')
    f,g=start('batch','Fault','Birch',reuse=False);assert done(f)['reason']=='鉴权失败' and done(g)['calls']==30 and done(g)['status']=='已完成'
    step('T05','auth failure isolated + fresh Birch')
    rid=start('resume','Atlas',reuse=False)[0]
    time.sleep(.2)
    assert start('resume','Atlas',reuse=False)==[rid]
    api(op='cancel',id=rid)
    time.sleep(.25);partial=get(rid)
    assert 0<partial['calls']<30
    end();boot()
    api(op='retry',id=rid);res=done(rid)
    assert res['calls']==30 and len(res['results'])==30
    step('T06','cancel, reload, dedup, resume')
    assert not any('Authorization' in f.read_text(encoding='utf8') for f in (root/'state').glob('*.json'))
    assert mock.Handler.calls==[]
    step('T14','mock input whitelist + local record header scan')
    browser.close()
  finally:
   if proc.poll()==None:end()
 step('T16','clean source copy + isolated state, shared locked interpreter')
if __name__=='__main__':
 unit()
 if 'quick' not in sys.argv:checkpilot();integration()


