"""End-to-end acceptance via Windows Google Chrome. No provider calls."""
import sys,os,json,csv,urllib.request as u,time,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('docs/portfolio');out.mkdir(exist_ok=True,parents=True)
local=Path('.address').read_text().strip()+'/' if Path('.address').exists() else 'http://127.0.0.1:8768/'
def visit(b,url,mode,shots=False):
 p=b.new_page(viewport={'width':1440,'height':990});p.set_default_timeout(12000)
 errors=[];traffic=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda req:traffic.append(req.url))
 def shot(s):
  if shots:p.screenshot(path=out/(s+'.png'))
 def go(route,marker):
  p.goto(url+'#6/'+route);p.wait_for_selector(marker)
 def check():
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(p.url,p.viewport_size)
 def click(t):p.get_by_text(t,exact=True).filter(visible=True).first.click()
 def clock():return time.perf_counter()
 def elapsed(start):return round(1000*(clock()-start))
 def calls():return sum(r['calls'] for r in json.load(u.urlopen(url+'lab'))['runs'])
 print(mode,url.split('/')[-1],flush=True)
 if mode!='static':before=calls()
 t=clock();p.goto(url+'#6/archive');p.wait_for_selector('#studio h1');t0=elapsed(t);check();shot('home')
 t=clock();p.reload();p.wait_for_selector('#studio h1');print('load ms',t0,elapsed(t))
 p.click('#next');p.click('#showScores')
 assert '75/100' in p.inner_text('#leaf') and '35/100' in p.inner_text('#leaf')
 p.click('#againBank');p.select_option('#bankSel','holdout');p.select_option('#scopeSel','购物来源');p.click('#showScores')
 assert '20/30' in p.inner_text('#leaf') and '10/30' in p.inner_text('#leaf')
 p.click('#resetLab');p.check('#pickc');p.click('#next');p.click('#showScores')
 assert '0/12' in p.inner_text('#leaf') and '8/12' in p.inner_text('#leaf')
 p.click('#resetLab')
 if mode=='static':
  p.locator('summary',has_text='用其他模型答题').click()
  packet=p.evaluate("""() => ({suite:'gui-pair-b-'+RESULTS.controls,model:'fixture',rows:RESULTS.cases.filter(r=>r.group==='Pair'&&r.arm==='B').map(r=>({id:r.id,point:r.base.point}))})""")
  p.set_input_files('#predFile',{'name':'answers.json','mimeType':'application/json','buffer':json.dumps(packet).encode()})
  p.wait_for_function("document.getElementById('externalScores').textContent.includes('28/30')")
 p.locator('#studio a[href="#6/study"]').first.click();p.wait_for_selector('#scores table')
 assert '29/40' in p.inner_text('#scores') and '15/40' in p.inner_text('#scores')
 shot('study');t=clock();p.locator('#slices button').first.click();print('slice ms',elapsed(t));p.select_option('#cohort','history')
 assert '75/100' in p.inner_text('#scores')
 click('业务错例');p.wait_for_selector('#viewer img');p.wait_for_function("document.querySelector('#viewer img').naturalWidth>0")
 shot('pair')
 p.click('#jumpPair20B');assert 'Share for Maple' in p.inner_text('#viewer')
 p.click('#jumpPair03B');assert 'Refund for Pearl' in p.inner_text('#viewer')
 p.uncheck('#toggle0');assert not p.locator('#layer0').is_visible()
 p.click('#zoomCase');p.click('#nextCase');p.click('#prevCase');p.select_option('#arm','A')
 p.select_option('#caseGroup','Safe');p.click('#nextCase')
 assert 'not_found' in p.inner_text('#viewer')
 p.reload();p.wait_for_selector('#viewer img');click('选型助手');p.wait_for_selector('#result')
 assert '优先验证' in p.inner_text('#result')
 p.click('#preset3');assert '无人合格' in p.inner_text('#result')
 p.select_option('#setChoice','business');shot('choose')
 p.click('#preset4');p.fill('#hard0','100');assert '无人合格' in p.inner_text('#result')
 p.click('#preset2')
 t=clock()
 with p.expect_download() as ev:p.click('#decisionExport')
 assert 'GoClick' in ev.value.path().read_text(encoding='utf8')
 print('export ms',elapsed(t))
 for w in (1440,1280,768,390):
  p.set_viewport_size({'width':w,'height':952})
  for route,marker in [('method','#studio h2'),('study','#cohort'),('pair','#viewer'),('choose','#decisionExport'),('','#studio h1')]:
   go(route,marker);check()
  if w==390:shot('mobile')
 p.set_viewport_size({'width':1280,'height':960})
 if mode=='static':
  assert all(x.split('#')[0]==url.split('#')[0] or x.startswith('data:') for x in traffic),traffic[:4]
 else:
  go('new','#num3');click('零费用预检');p.wait_for_function("document.getElementById('preflight').innerText.includes('供应商未验证')")
  go('runs','#labHistory');go('report/prompt-GoClick/intent-GoClick','#rows3 .row')
  go('report/holdout-GoClick/holdout-RapidOCR','#rows3 .row')
  p.wait_for_function("document.querySelectorAll('#rows3 .row').length===40")
  p.select_option('#filter3','有命中差异');assert p.locator('#rows3 .row').count()==18
  t=clock();p.locator('#rows3 .row').first.click()
  if mode=='local':
   p.wait_for_function("document.querySelector('#zoom3 img').naturalWidth>0");print('large image ms',elapsed(t))
  else:
   p.wait_for_function("document.querySelector('#zoom3 img').complete");assert p.locator('#zoom3 img').evaluate('e=>!e.naturalWidth')
   note='=验证 "含引号"\n中文,换行'
   p.fill('#reviewText',note);p.select_option('#reviewTag','待讨论');p.click('#reviewSave');p.wait_for_selector('text=已保存')
   p.keyboard.press('Escape');p.locator('#rows3 .row').first.click();p.wait_for_function("document.getElementById('reviewLog').textContent.includes('待讨论')")
   assert p.input_value('#reviewText')==note
  p.keyboard.press('Escape')
  with p.expect_download() as ev:click('导出 CSV')
  rows=list(csv.reader(open(ev.value.path(),encoding='utf-8-sig')))
  assert len(rows)==37
  if mode!='local':assert rows[1][-1]=="'"+note
  assert calls()==before
 assert not errors,errors
 print('PASS',mode,'4 widths, deep links, paired evidence, decision and export',flush=True);p.close()
if __name__=='__main__':
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome')
  if 'local' in sys.argv:visit(b,local,'local')
  elif 'package' in sys.argv:visit(b,sys.argv[2],'package')
  else:
   for i,url in enumerate([x for x in sys.argv[1:] if x!='--shots'] or [(Path('dist/pages/index.html').resolve().as_uri())]):visit(b,url,'static','--shots' in sys.argv)
  b.close()
