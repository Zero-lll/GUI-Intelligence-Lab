from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 errors=[]
 for live,url in enumerate([Path('dist/pages/index.html').resolve().as_uri(),'http://127.0.0.1:8768/']):
  p=b.new_page(viewport=dict(width=1440,height=1060))
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(url+('#6/compare/examples' if live else '#6/compare'))
  p.set_default_timeout(7000)
  try:p.wait_for_selector('#save6')
  except Exception:
   print(errors,p.inner_text('body')[:300]);raise
  print(p.inner_text('.eStats'),p.locator('[data-key=index] option').count())
  assert '29 / 40' in p.inner_text('.eStats') and '15 / 40' in p.inner_text('.eStats')
  if live:
   p.screenshot(path='docs/pro/experiment.png')
   im=Image.open('docs/pro/experiment.png');im.thumbnail((940,740));im.save('.v3/d9.png')
  with p.expect_download() as ev:p.click('#save6')
  path=Path('dist/experiment.html').resolve()
  ev.value.save_as(path)
  tab=b.new_page()
  tab.on('pageerror',lambda e:errors.append(str(e)))
  tab.goto(path.as_uri())
  assert tab.inner_text('.eStats')==p.inner_text('.eStats')
  tab.pdf(path='dist/experiment.pdf',format='A4',print_background=True,scale=.78)
  for t in [tab,p]:
   t.select_option('[data-key=kind]','图标')
   assert '9 / 14' in t.inner_text('.eStats') and '1 / 14' in t.inner_text('.eStats')
   t.locator('.eTiles button').first.click()
   assert t.locator('.eTiles button').count()==1
   t.click('#reset9')
  tab.select_option('[data-key=index]','1')
  assert '75 / 100' in tab.inner_text('.eStats')
  p.select_option('[data-key=index]','1')
  assert '75 / 100' in p.inner_text('.eStats')
  p.set_viewport_size(dict(width=390,height=840))
  for i in range(p.locator('[data-key=index] option').count()):
   p.select_option('[data-key=index]',str(i))
   p.wait_for_function("!document.querySelector('.exp9').inert")
   assert p.locator('[data-key=index]').input_value()==str(i)
   if p.locator('[data-key=a]').count():p.select_option('[data-key=a]','1')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),i
  tab.close();p.close()
 print(errors)
 assert not errors
 b.close()
