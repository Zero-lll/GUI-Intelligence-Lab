"""Verify grounding filters against original labels. Never starts inference."""
import requests
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8768/'
def api(**x):
 r=requests.post(base+'pro',json=x)
 r.raise_for_status()
 return r.json()
sources=['ScreenSpot-v2','WebClick']
rows={p['id']:p for s in sources for p in api(op='manifest',source=s) if not p.get('sealed')}
for k in ['fine','icon','text']:
 def eligible(p):
  a,b,x,y=p['tasks']['控件定位'][1]
  w,h=p['size']
  return (x-a)*(y-b)*500<w*h if k=='fine' else p['kind']==k
 expected={i for i,p in rows.items() if eligible(p)}
 scope={s:sorted({p['scene'] for p in rows.values() if p['source']==s}) for s in (sources if k=='fine' else sources[:1])}
 for n in (5,6,100):
  groups=api(op='survey',scope=scope,multi=True,count=n,models=['RapidOCR'],ability=k)['groups']
  ids={i for g in groups for i in g['ids']}
  assert ids<=expected
  if n==100:assert ids==expected
  else:assert len(ids)==n*sum(map(len,scope.values()))
 print(k,len(expected),flush=True)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport=dict(width=1440,height=965))
 p.set_default_timeout(10000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(base+'?v=19#6/configure')
 def check(k):
  p.wait_for_selector('#launch6:enabled')
  assert p.input_value('#ability19')==k
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 check('all')
 assert not p.is_visible('#advanced6')
 p.select_option('#ability19','fine');check('fine')
 p.reload();check('fine')
 p.locator('#chips7 button',has_text='全部场景').click();check('fine')
 assert '90 张截图' in p.inner_text('#quote6')
 p.locator('#chips7 button',has_text='后台管理').click();check('fine')
 p.select_option('#ability19','icon');check('icon')
 assert '12 张' in p.inner_text('#sample7')
 p.screenshot(path='dist/ability19.png')
 p.set_viewport_size(dict(width=390,height=844))
 p.select_option('#ability19','text');check('text')
 assert '18 张' in p.inner_text('#sample7')
 p.locator('#chips7 button',has_text='人工浏览').click();check('all')
 assert '切回' in p.inner_text('#abilityField19')
 p.click('.order11 details:has(#advanced6) summary')
 p.click('#advanced6');p.wait_for_selector('#source')
 assert not errors,errors
 b.close()
 print('PASS')

