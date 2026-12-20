"""Chrome acceptance test with real, downloadable Florence-2 weights."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, hashlib, tempfile
url=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:8937/'
profile=sys.argv[2] if len(sys.argv)>2 else tempfile.mkdtemp()
keys=sys.argv[3:] or ['base-ft','base']
with sync_playwright() as w:
 b=w.chromium.launch_persistent_context(str(Path(profile).resolve()),channel='chrome',viewport={'width':1440,'height':960})
 p=b.new_page()
 p.on('pageerror',lambda e:print(str(e),flush=True))
 p.on('console',lambda e:print(e.text[:160],flush=True) if e.type=='error' else None)
 p.goto(url)
 p.click('#browser31')
 p.wait_for_selector('#choices12')
 for box in p.locator('#choices12 input').all():
  box.set_checked(box.input_value() in keys)
 p.screenshot(path='dist/vision30.png')
 pool=p.evaluate("bank28.filter(p=>p.scene==='后台管理').map(p=>p.sha)")
 seed=next(i for i in range(1000) if min(pool,key=lambda k:hashlib.sha256(f'pages-v1|{i}|ScreenSpot-v2|{k}'.encode()).digest()).startswith('ee4786a126'))
 p.evaluate('seed=>lab27.seed=seed',seed)
 p.click('#goData')
 p.click('#chip0');p.click('#chip6');p.select_option('#scale','1')
 p.locator('#quote6 b').filter(has_text='1 张截图').wait_for()
 p.click('#launch6')
 for i in range(700):
  p.wait_for_timeout(2000)
  if not p.evaluate('!!lab27.job'):break
  if i%10==0:print(p.evaluate('lab27.job?.current+" "+lab27.job?.status'),flush=True)
 print(p.evaluate('lab27.error'),flush=True)
 d=p.evaluate('lab27.history[0]')
 assert d and len(d['models'])==len(keys) and d['rows'][0]['id']=='W037'
 print(d['rows'][0],flush=True)
 p.wait_for_selector('#save6')
 p.screenshot(path='dist/vision-result30.png')
 with p.expect_download() as download:p.click('#save6')
 assert download.value.failure() is None
 b.close()
 print('PASS')
