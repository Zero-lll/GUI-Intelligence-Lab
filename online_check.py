"""Run actual browser OCR against the deployed release or local HTTP preview."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8937/'
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport=dict(width=1440,height=960))
 p.set_default_timeout(10000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda x:print(x.text[:155],flush=True) if x.type=='error' else None)
 p.on('pageerror',lambda e:print(str(e),flush=True))
 p.on('response',lambda r: print(r.status,r.url,flush=True) if r.status>=400 or 'browser-ocr' in r.url else None)
 p.goto(url)
 print(p.inner_text('body')[:140],flush=True)
 p.uncheck('input[value="base-ft"]');p.check('input[value="first"]')
 p.click('#goData');p.wait_for_selector('#launch6')
 p.locator('#quote6').get_by_text('15 张截图',exact=False).wait_for()
 p.click('#chip0')
 def count(n):
  p.locator('#quote6 b').filter(has_text=str(n)+' 张截图').wait_for()
 count(105)
 for scale,n in [('100',585),('5',35),('1',7)]:
  p.select_option('#scale',scale)
  count(n)
 p.click('#inspect280');p.locator('dialog img').wait_for();p.click('#close28')
 p.eval_on_selector_all('#sample7 img','imgs=>Promise.all(imgs.map(img=>{img.loading="eager";return img.decode()}))')
 p.screenshot(path='dist/choose28.png')
 p.click('#launch6')
 for _ in range(100):
  p.wait_for_timeout(2000)
  if p.locator('#save6').count() or p.evaluate('lab27.error'):break
 print(p.inner_text('body')[:350],errors,flush=True)
 assert p.locator('#save6').count()
 print(p.evaluate("lab27.history[0].rows.map(x=>x.evidence.points)"))
 assert p.evaluate("lab27.history[0].rows.length>=7 && new Set(lab27.history[0].rows.map(x=>x.scene)).size===7 && lab27.history[0].rows.some(x=>x.evidence.points[0])")
 p.screenshot(path='dist/result28.png')
 with p.expect_download() as d:p.click('#save6')
 f=Path('dist/online-check.html').resolve()
 d.value.save_as(f)
 p.locator('.eTiles button').first.click()
 p.wait_for_selector('.eCard img')
 p.set_viewport_size(dict(width=390,height=844))
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.goto(url.split('#')[0]+'#6/datasets')
 p.locator('#filter28').wait_for()
 p.click('#chip1');p.click('#next28');p.click('#inspect280')
 p.locator('dialog img').wait_for()
 assert p.evaluate('document.querySelector("dialog img").decode().then(()=>true)')
 p.goto(f.as_uri());p.wait_for_selector('.eStats')
 assert not errors,errors
 b.close()
 print('PASS')

