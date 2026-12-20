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
 p.on('response',lambda r:print(r.status,r.url[:90],flush=True))
 p.goto(url)
 print(p.inner_text('body')[:140],flush=True)
 p.click('#goData');p.wait_for_selector('#launch6')
 p.screenshot(path='dist/choose27.png')
 p.click('#launch6')
 p.locator('#save6, .hint:has-text("运行失败。")').first.wait_for(timeout=85000)
 print(p.inner_text('body')[:350],errors,flush=True)
 assert p.locator('#save6').count()
 print(p.evaluate("lab27.history[0].rows.map(x=>x.evidence.points)"))
 assert p.evaluate("lab27.history[0].rows.length===5 && lab27.history[0].rows.some(x=>x.evidence.points[0])")
 p.screenshot(path='dist/result27.png')
 with p.expect_download() as d:p.click('#save6')
 f=Path('dist/online-check.html').resolve()
 d.value.save_as(f)
 p.locator('.eTiles button').first.click()
 p.wait_for_selector('.eCard img')
 p.set_viewport_size(dict(width=390,height=844))
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.goto(f.as_uri());p.wait_for_selector('.eStats')
 assert not errors,errors
 b.close()
 print('PASS')

