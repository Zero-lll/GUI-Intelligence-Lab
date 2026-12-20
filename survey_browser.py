"""Local regression. Replay only if every selected prediction is already available."""
from master_browser import *
from PIL import Image
def check():
 Path('dist').mkdir(exist_ok=True);Path('.v3').mkdir(exist_ok=True)
 with sync_playwright() as w:
  b=w.chromium.launch(channel='chrome')
  p=b.new_page(viewport=dict(width=1440,height=1040));p.set_default_timeout(15000)
  errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
  def shot(name):
   p.evaluate("Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))")
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
   dest=Path('dist' if name in ['web6','choose6'] else 'docs/pro')/(name+'.png');p.screenshot(path=dest)
   a=Image.open(dest);a.thumbnail((760,620));a.save('.v3/'+name+'.png')
  p.goto(local+'#6/datasets');p.wait_for_selector('#gallery5 img')
  assert not p.locator('#fsource').count() and p.locator('#chip1').count()
  shot('web6')
  p.goto(local+'#6');p.wait_for_selector('#goData');p.click('#chooseModels12');p.check('#model1');p.click('#goData')
  p.wait_for_selector('#launch6:enabled');assert p.input_value('#scale')=='15'
  p.get_by_role('button',name='后台管理').click();p.select_option('#scale','15');p.wait_for_selector('#launch6:enabled')
  print(p.inner_text('#quote6'),flush=True)
  assert '张截图' in p.inner_text('#quote6')
  p.evaluate('scrollTo(0,0)');shot('choose6')
  if 'launch' in sys.argv:raise ValueError('Supply an archived batch ID for replay')
  else:p.goto(local+'#6/survey/'+sys.argv[1])
  p.wait_for_selector('#save6',timeout=60000);p.reload();p.wait_for_selector('#save6')
  print(p.url,p.locator('.totals6').all_inner_texts(),flush=True)
  assert p.locator('.chart6').count()==2
  shot('graphs6')
  expected=p.locator('.bar6,.column7').all_inner_texts()
  with p.expect_download() as event:p.click('#save6')
  dest=Path('dist/GUI-Recognition.html').resolve();event.value.save_as(dest)
  tab=b.new_page();tab.goto(dest.as_uri());assert tab.locator('.bar6,.column7').all_inner_texts()==expected
  assert not tab.locator('script').count()
  tab.pdf(path='dist/GUI-Recognition.pdf',format='A4',print_background=True,margin=dict(top='13mm',bottom='13mm',left='13mm',right='13mm'))
  p.set_viewport_size(dict(width=390,height=920));p.evaluate('scrollTo(0,0)');shot('phone6')
  p.locator('.chart6 button').first.click();p.wait_for_selector('#proof5 img')
  assert not errs,errs
  print('PASS real URLs, 2 datasets, charts, refresh, exported HTML, drilldown',flush=True)
if __name__=='__main__':check()