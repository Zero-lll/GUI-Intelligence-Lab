"""Check the static report, including offline evidence review, with no inference."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1380,'height':1020})
 p.set_default_timeout(12000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 if len(sys.argv)>1:
  p.goto(sys.argv[1])
  p.click('#demo11')
 else:p.goto(Path('dist/hosted/comparison.html').resolve().as_uri())
 p.wait_for_selector('.hero34')
 p.context.set_offline(True)
 assert p.locator('.miss34').count()==4
 assert p.locator('.heat34 button').count()==5
 assert '96%' in p.inner_text('.hero34') and '86%' in p.inner_text('.hero34')
 assert '3.65 s' in p.inner_text('.hero34')
 assert '18 题全部命中' in p.inner_text('.hero34')
 p.screenshot(path='dist/report34.png')
 for i in range(4):
  p.locator('.miss34').nth(i).click()
  assert p.eval_on_selector('.eCard img','img=>img.decode().then(()=>img.naturalWidth>0)')
  assert p.locator('.eCard img + svg circle').count()==6
  p.click('#back11')
 p.locator('.heat34 button').nth(3).click()
 assert '4 个目标' in p.inner_text('.hero34')
 p.click('#all34')
 p.select_option('[data-key=area]',label='小目标')
 assert '22 个目标' not in p.inner_text('.hero34')
 p.click('#reset9')
 p.set_viewport_size({'width':390,'height':844})
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 b.close()
 print('PASS')
