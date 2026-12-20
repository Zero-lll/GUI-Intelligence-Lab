"""Read-only preview and evidence checks. No model invocation."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import requests,sys,json
base='http://127.0.0.1:8768/'
def api(**x):
 res=requests.post(base+'pro',json=x)
 res.raise_for_status()
 return res.json()
db=api(op='init')
pages={p['id']:p for p in db['pages'] if p['available'] and not p['sealed']}
scope={s:sorted({p['scene']for p in pages.values() if p['source']==s}) for s in ('导入 · 真实站点采集','ScreenSpot-v2')}
targets={i:t for i,t in db['elements'].items() if t['host']!='WebClick'}
assert len(targets)==45
for op in ('survey','launch','preview','start','import','packet'):
 r=requests.post(base+'pro',json=dict(op=op,scope=scope,source='导入 · 真实站点采集',dim='控件定位',models=['RapidOCR'],count=6,multi=True))
 assert r.status_code==400 and ('归档' in r.text or '公开标注' in r.text or '只供参考' in r.text),r.text[:120]
scope={s:sorted({p['scene']for p in pages.values() if p['source']==s}) for s in ('WebClick','ScreenSpot-v2')}
for scale,total,images in [(5,35,23),(6,42,30),(100,1763,585)]:
 gs=api(op='survey',scope=scope,count=scale,models=['RapidOCR'],multi=True)['groups']
 ids=[i for g in gs for i in g['ids']]
 assert len(set(ids))==total and not targets.keys() & set(ids)
 assert len({db['elements'].get(i,{}).get('parent',i) for i in ids})==images
 print('Preview',images,total)
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':1050})
 p.set_default_timeout(15000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(base+'?v=14#6/configure')
 p.wait_for_selector('#launch6:enabled')
 assert '15 张截图 · ' in p.inner_text('#quote6')
 assert p.locator('#chips7 button').count()==8
 p.select_option('#scale','5')
 p.wait_for_selector('#launch6:enabled')
 assert '5 张截图 · ' in p.inner_text('#quote6')
 p.screenshot(path='dist/targets16.png')
 if len(sys.argv)>1:
  p.goto(base+'#6/survey/'+sys.argv[1])
  p.wait_for_selector('#diff11')
  print(p.inner_text('.eStats'))
  assert '3 / 5' in p.inner_text('.eStats') and '2 / 5' in p.inner_text('.eStats')
  with p.expect_download() as dl:p.click('#save6')
  dl.value.save_as('dist/element-report.html')
  p.screenshot(path='dist/element-report.png')
  p.click('#diff11')
  p.wait_for_selector('.eCard img')
  assert 'GitHub logo' in p.inner_text('.eCard:has(img)')
  p.click('#back11')
  p.select_option('[data-key=kind]','开关')
  assert '0 / 1' in p.inner_text('.eStats')
  p.set_viewport_size({'width':390,'height':840})
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.goto(Path('dist/element-report.html').resolve().as_uri())
  p.wait_for_selector('#diff11')
  assert '3 / 5' in p.inner_text('.eStats')
 assert not errors,errors
 print('PASS')
 b.close()

