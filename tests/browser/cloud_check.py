"""Local simulated regression or explicit --live public 5-page Qwen test."""
from playwright.sync_api import sync_playwright
import json,sys,base64,hashlib
from pathlib import Path
live='--live' in sys.argv
url=next((x for x in sys.argv if x.startswith(('https://','http://127.0.0.1:'))),'http://127.0.0.1:8937/')
pages=json.loads(Path('server/gui-lab-live/pages.json').read_text('utf8'))
by_id={k:p for p in pages for k in p['targets']}
calls=[]
def mock(route):
 d=route.request.post_data_json
 if d.get('check'):
  route.fulfill(json=dict(costs=[3,1,25,8,25],enabled=True,states={},remaining=725))
  return
 assert set(d)=={'model','ids','webp'}
 keys=d['ids']
 page=by_id[keys[0]]
 assert 1<=len(set(keys))==len(keys)<=5 and all(k in page['targets'] for k in keys)
 assert hashlib.sha256(base64.b64decode(d['webp'])).hexdigest()==page['digest']
 calls.append((d['model'],tuple(keys)))
 if len(calls)==1 and '--failure' in sys.argv:
  route.fulfill(json=dict(state='failed'));return
 route.fulfill(json={'state':'done','cached':False,'data':{'points':{k:[500,500] for k in reversed(keys)},'fractions':[],'ms':200,'at':'2026-12-20'}})
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':960})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('console',lambda m: print(m.text[:150]) if m.type=='error' else None)
 if not live:p.route('**/gui-lab-live',mock)
 p.goto(url)
 p.wait_for_selector('#choices12')
 if live and '--pair' not in sys.argv:p.uncheck('input[value="deepseek-v4.1-flash-1017"]')
 p.click('#goData')
 def check(n):
  p.locator('#quote6 b').filter(has_text=str(n)+' 张截图').wait_for(timeout=18000)
  p.locator('#quote6').get_by_text('预计新请求',exact=False).wait_for(timeout=20000)
  print(p.inner_text('#quote6')[:96])
 check(15)
 p.click('#chip0');check(105)
 p.select_option('#scale','100');check(585)
 assert '1557 个元素' in p.inner_text('#quote6')
 if not live:assert p.is_disabled('#launch6')
 p.select_option('#scale','5');check(35)
 p.click('#chip5');check(5)
 p.eval_on_selector_all('#sample7 img','imgs=>Promise.all(imgs.map(img=>{img.loading="eager";return img.decode()}))')
 p.screenshot(path='dist/cloud32.png')
 n=int(p.inner_text('#quote6 b').split(' · ')[1].split(' ')[0])
 assert n>5
 p.click('#launch6')
 for _ in range(160):
  p.wait_for_timeout(1500 if live else 150)
  if not p.evaluate('!!lab27.job'):break
 print(p.evaluate('lab27.error'),errors)
 d=p.evaluate('lab27.history[0]')
 assert not errors and d and len(d['rows'])==n-(len(calls[0][1]) if '--failure' in sys.argv else 0)
 assert len({q['page'] for q in d['rows']})==(4 if '--failure' in sys.argv else 5)
 if not live:assert len(calls)==10 and len(set(keys for _,keys in calls))==5
 print('hits',[sum(row['hits'][i] for row in d['rows']) for i in range(len(d['models']))])
 if live:
  assert all(any(not q['invalid'][i] for q in d['rows']) for i in range(len(d['models'])))
  print('valid',[sum(not q['invalid'][i] for q in d['rows']) for i in range(len(d['models']))])
 with p.expect_download() as dl:p.click('#save6')
 assert not dl.value.failure()
 if live:dl.value.save_as('dist/cloud32-report.html')
 p.set_viewport_size({'width':390,'height':844})
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 b.close()
 print('PASS',live)
