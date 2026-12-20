"""Check automatic matching without launching any model."""
from playwright.sync_api import sync_playwright
import requests
base='http://127.0.0.1:8768/'
def api(**x):
 r=requests.post(base+'pro',json=x)
 r.raise_for_status()
 return r.json()
db=api(op='init')
meta=db['elements']
scope={s:sorted({r['scene'] for r in db['pages'] if r['source']==s and not r['sealed']}) for s in ['ScreenSpot-v2','WebClick']}
def draw(n,seed,models):
 groups=api(op='survey',scope=scope,page_seed=seed,multi=True,count=n,models=models)['groups']
 ids=[i for g in groups for i in g['ids']]
 pages=[meta.get(i,{}).get('parent',i) for i in ids]
 assert len(set(pages))=={5:35,15:105,100:585}[n]
 assert all(pages.count(i)<=5 for i in set(pages))
 assert len(ids)==len(set(ids))
 return ids
for n in (5,15,100):
 ids=draw(n,10,['RapidOCR'])
 assert ids!=draw(n,11,['RapidOCR'])
 if n!=100:assert ids==draw(n,10,['GoClick','RapidOCR'])
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':980})
 p.set_default_timeout(10000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(base+'?v=17#6/configure')
 def check(n):
  p.wait_for_selector('#launch6:enabled')
  assert f'{n} 张截图 · ' in p.inner_text('#quote6'),p.inner_text('#quote6')
  return p.locator('#sample7 .selected14').evaluate_all('(a)=>a.map(t=>t.dataset.shot)')
 first=check(15)
 assert first and not p.locator('#perPage17').count()
 p.reload();assert first==check(15)
 p.click('#shuffle20');assert first!=check(15)
 p.select_option('#scale','5');check(5)
 p.select_option('#scale','15');check(15)
 p.screenshot(path='dist/auto20.png')
 p.locator('#chips7 button',has_text='后台管理').click();check(30)
 p.locator('#chips7 button',has_text='人工浏览').click();check(15)
 p.set_viewport_size({'width':390,'height':844})
 p.locator('#chips7 button',has_text='全部场景').click();check(105)
 p.select_option('#scale','100');check(585)
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 b.close()
print('PASS')
