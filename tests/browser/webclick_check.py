"""WebClick integrity, comparison boundaries and real browser checks. Never submits jobs."""
from public_web import *
from playwright.sync_api import sync_playwright
import requests,sys
base='http://127.0.0.1:8768/'
def api(**kw):
 r=requests.post(base+'pro',json=kw)
 r.raise_for_status()
 return r.json()
p={}
m=attach(p)
assert len(m)==1631
assert len(set((r['sha'],tuple(r['tasks'][DIM][1]))for r in p.values()))==1631
imgs={r['sha']:r['file']for r in p.values()}
assert len(imgs)==453 and all(digest(f.read_bytes())==sha for sha,f in imgs.items())
assert not set(imgs)&{t['sha']for t in api(op='init')['pages'] if t['source']!=SOURCE}
for n,total,pages in [(5,15,3),(6,18,6),(100,1631,453)]:
 data=api(op='survey',scope={SOURCE:list(groups.values()),'ScreenSpot-v2':['后台管理']},multi=True,count=n,models=['RapidOCR'])['groups']
 assert len(data)==2 and data[0]['source']!=data[1]['source']
 g=data[1]
 assert len(set(g['ids']))==total and len({m[i]['parent']for i in g['ids']})==pages
 print(n,total,pages,flush=True)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 t=b.new_page(viewport=dict(width=1440,height=1050))
 errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(base+'?v=15#6/datasets')
 t.locator('#dataFilters button',has_text='人工浏览').click()
 t.locator('.pub15 summary').first.click()
 t.locator('[data-target15]').first.click()
 t.wait_for_selector('.mark15')
 t.screenshot(path='dist/webclick.png')
 assert not t.locator('#useSet,#manifest5').count()
 t.goto(base+'#6/configure')
 t.wait_for_selector('#launch6:enabled')
 assert '15 张截图 · ' in t.inner_text('#quote6')
 t.locator('#chips7 button',has_text='日历操作').click()
 t.wait_for_selector('#launch6:enabled')
 assert '30 张截图 · ' in t.inner_text('#quote6')
 if len(sys.argv)>1:
  t.goto(base+'#6/survey/'+sys.argv[1])
  t.wait_for_selector('#save6')
  print(t.inner_text('.eStats'))
  assert '3 页 / 15 个元素' in t.inner_text('.eStats')
  with t.expect_download() as ev:t.click('#save6')
  ev.value.save_as('dist/webclick-report.html')
  t.click('#diff11')
  t.wait_for_selector('.eCard img')
  t.set_viewport_size(dict(width=390,height=840))
  assert t.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 b.close()
 print('PASS Chrome')
