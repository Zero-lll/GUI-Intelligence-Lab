"""Chrome acceptance. Real runs only with explicit 'run' on local workstation."""
from master_browser import *
def check(url):
 local_ui=url.startswith('http://127.0.0.1:') and url.count('/')==3
 out=Path('docs/pro')
 with sync_playwright() as w:
  b=w.chromium.launch(channel='chrome')
  p=b.new_page(viewport=dict(width=1440,height=1000))
  p.set_default_timeout(16000);errors=[];traffic=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda req:traffic.append(req.url))
  def shot(name):
   if 'shots' in sys.argv:p.screenshot(path=out/(name+'.png'))
  def wait(sel):
   p.wait_for_selector(sel)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(sel,p.viewport_size,p.url)
  def visit(route,key):
   t=time.perf_counter();p.goto(url+'#6'+route);wait('#'+key);print(route or '/',round(1000*(time.perf_counter()-t)),flush=True)
  visit('','goData');shot('home')
  assert p.locator('#studio .mast .bar a').all_inner_texts()==['开始评测','数据集','工作台','评测记录']
  if local_ui:
   p.click('#manage8>summary');p.click('#register>summary');wait('#saveProfile')
   p.click('#manage8>summary')
  if 'run' in sys.argv:
   assert local_ui and url==local
   for seq in range(3):
    visit('','goData')
    p.click('#chooseModels12')
    for i in range(4):p.set_checked('#model'+str(i),i==1 or i==2 and seq>0)
    p.click('#goData');wait('#launch6:enabled');p.click('.order11 details:has(#advanced6) summary');p.click('#advanced6');wait('#start5:enabled')
    p.select_option('#scene','电商购物')
    p.fill('#count','1');p.press('#count','Tab');wait('#start5:enabled')
    if seq==1:shot('setup')
    t=time.perf_counter();p.click('#start5');wait('.runline');p.reload()
    p.wait_for_selector('#proof5 h3',timeout=240000)
    print('browser batch',seq,round((time.perf_counter()-t)*1000),p.inner_text('#scores5')[:260],flush=True)
    assert p.locator('.runline').count()==1+(seq>0) and '失败 0' in p.inner_text('.runline >> nth=0')
    assert all('完成' in i for i in p.locator('.runline').all_inner_texts())
    if seq==2:assert p.inner_text('#scores5').count('未知 / 未知')>=2
  for width in (1440,390,768):
   p.set_viewport_size(dict(width=width,height=1000))
   visit('','goData')
   if width==390:shot('mobile')
   visit('/models','chooseModels12');assert p.url.endswith('#6');assert not p.locator('#keyword').count()
   assert p.locator('#chooseModels12').count()==1
   p.click('#chooseModels12')
   if p.locator('#model1').count():
    wait('#model0');p.check('#model0');p.check('#model1');assert p.locator('#choices12 input:checked').count()>=2
    p.uncheck('#model1');p.press('#model0','Escape')
   elif p.locator('#model0').count():
    p.check('#model0');assert p.is_enabled('#goData');p.press('#model0','Escape')
   else:
    assert local_ui and '暂无可选模型' in p.inner_text('#choices12') and p.is_disabled('#goData')
    p.press('#chooseModels12','Escape')
   assert not p.locator('#choices12').is_visible()
   p.click('#info12>summary');assert 'Anthropic' in p.inner_text('#modelRows')
   visit('/datasets','chip1');p.click('#chip1');p.click('#chip2');assert p.locator('.scene7 [aria-pressed=true]').count()==2
   p.click('#chip0');assert p.locator('#gallery5 figure' if local_ui and p.locator('#gallery5 figure').count() else '#gallery5 table').count()>0
   visit('/records','open0');visit('/compare/examples','compareDim')
   if width==1440:shot('compare')
   p.click('#ab5');wait('#proof5');assert '5/8' in p.inner_text('#scores5');visit('/compare/examples','compareDim')
   t=time.perf_counter();p.click('#compareDim');wait('#surface5');print('report ms',round((time.perf_counter()-t)*1000))
   assert '8/16' in p.inner_text('#scores5'),p.inner_text('#scores5')
   if width==1440:
    p.evaluate('scrollTo(0,0)');shot('report')
   p.click('#sc0m0');wait('#surface5 svg rect');p.wait_for_function('document.querySelector("#surface5 img").naturalWidth>0')
   if width==1440:
    p.locator('#proof5').scroll_into_view_if_needed();p.evaluate('document.querySelector("#proof5").scrollIntoView()');shot('proof')
   p.click('#nextQ');p.click('#prevQ');p.click('#zoomQ');wait('#proof5');p.click('#clear5')
   p.fill('#bound50','99');assert '无人合格' in p.inner_text('#verdict5')
   if width==1440:
    for k in ('csv5','json5','decision5'):
     with p.expect_download() as dl:p.click('#'+k)
     f=dl.value.path();assert 'GoClick' in f.read_text(encoding='utf-8-sig')
     if k=='json5':assert len(json.loads(f.read_bytes()))==4
    p.reload();wait('#scores5')
  if not local_ui:assert all(s.split('#')[0]==url or s.startswith('data:') for s in traffic)
  assert not errors,errors
  b.close();print('PASS Chrome',flush=True)
if __name__=='__main__':check(sys.argv[1] if len(sys.argv)>1 and ':' in sys.argv[1] else local)
