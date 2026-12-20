"""Mock transport by default. --live uses the deployed W037 page, incurring charges for uncached calls."""
import sys,json
from playwright.sync_api import sync_playwright
live='--live' in sys.argv
url=next((s for s in sys.argv if s.startswith('https://')),'http://127.0.0.1:8937/')
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':960})
 errors=[];calls=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda msg:print(msg.text[:180],flush=True) if msg.type=='error' else None)
 def mock(route):
  data=route.request.post_data_json
  assert set(data)=={'model','id'}
  calls.append((data['model'],data['id']))
  route.fulfill(json={'state':'done','cached':True,'data':{'point':[500,500],'unit':'1000','ms':123,'at':'2026-12-20'}})
 if not live:p.route('**/gui-lab-live',mock)
 p.goto(url)
 p.wait_for_selector('#choices12')
 assert p.locator('#choices12 input').count()==5
 for c in p.locator('#choices12 input').all():c.check()
 p.screenshot(path='dist/cloud31.png')
 p.click('#goData');p.click('#chip0')
 assert p.locator('#sample7 figure').count()==7
 if live:p.click('#chip6')
 p.click('#launch6')
 for _ in range(300):
  p.wait_for_timeout(2000 if live else 100)
  if not p.evaluate('!!lab27.job'):break
  if live and _%5==0:print(p.evaluate('lab27.job?.current'),flush=True)
 print(p.evaluate('lab27.error'),errors,flush=True)
 assert not errors
 assert p.evaluate('lab27.history[0]?.rows.length')==(1 if live else 7)
 if not live:assert len(set(calls))==35
 p.wait_for_selector('#save6')
 if live:p.screenshot(path='dist/cloud31-result.png')
 with p.expect_download() as d:p.click('#save6')
 assert not d.value.failure()
 p.set_viewport_size({'width':390,'height':844})
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 b.close()
 print('PASS',live)
