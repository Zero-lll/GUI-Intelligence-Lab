"""Exercise full sample selection, no inference and no account access."""
import collections,hashlib,json,sys,urllib.request
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
base='http://127.0.0.1:8768/'
def api(**x):
 req=urllib.request.Request(base+'pro',json.dumps(x).encode(),{'Content-Type':'application/json'})
 return json.load(urllib.request.urlopen(req,timeout=90))
catalog=json.loads(Path('docs/pro/sites.json').read_bytes())
index={r['media']:r for r in catalog}
assert len(index)==len(catalog)
data=api(op='init')
pool=[p for p in data['pages'] if p['available'] and not p['sealed'] and (p['source']=='ScreenSpot-v2' or p['sha'] in index)]
assert {p['sha'] for p in pool}>=index.keys()
counts=collections.Counter(p['scene'] for p in pool)
print(counts,len(pool),len({r['host'] for r in catalog}),flush=True)
assert len(counts)==9
assert len({p['sha'] for p in pool})==len(pool)
manifest=api(op='manifest',source='导入 · 真实站点采集')
for p in manifest:
 if p['sha'] not in index:continue
 item=index[p['sha']]
 assert item['tasks']==p['tasks'] and p['scene']==item['scene']
 path=Path('state/media',p['sha']+'.png')
 assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha']
 with Image.open(path) as im:
  w,h=im.size
  q,(x,y,l,b)=item['tasks']['控件定位']
  assert q and 0<=x<l<=w and 0<=y<b<=h
pool=[p for p in data['pages'] if p['available'] and not p['sealed'] and p['source'] in ('ScreenSpot-v2','WebClick')]
counts=collections.Counter(p['scene'] for p in pool)
assert len(counts)==7 and len(pool)==585
scope={p['source']:sorted({q['scene'] for q in pool if q['source']==p['source']}) for p in pool}
groups=api(op='survey',scope=scope,multi=True,count=100,models=['GoClick'])['groups']
ids=[i for g in groups for i in g['ids']]
assert len(set(ids))==1763 and {data['elements'].get(i,{}).get('parent',i) for i in ids}=={p['id'] for p in pool}
print('Verified all',len(ids),'in preview, no launch',flush=True)
if 'preview' not in sys.argv:assert min(counts.values())>=30
if 'browser' in sys.argv:
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome',args=['--disable-gpu'])
  p=b.new_page(viewport=dict(width=1440,height=1000))
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.goto(base+'#6');p.wait_for_selector('#goData')
  p.click('#goData');p.wait_for_selector('#launch6:enabled')
  def loaded():
   p.wait_for_function("Array.from(document.querySelectorAll('#sample7 img')).every(i=>i.complete && i.naturalWidth>0)")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  def verify_order(selector):
   names=p.locator(selector+' button').evaluate_all('(buttons)=>buttons.map(b=>b.firstChild.textContent.trim())')
   assert names==['日历操作','智能体浏览','在线工具','电商购物','人工浏览','后台管理','社区论坛','全部场景'],names
  verify_order('#chips7')
  def defaults():
   p.wait_for_selector('#launch6:enabled')
   selected=p.locator('#chips7 button[aria-pressed=true]').all_inner_texts()
   assert len(selected)==1 and '人工浏览' in selected[0],selected
   assert p.input_value('#scale')=='15' and '15 张截图 · ' in p.inner_text('#quote6')
  defaults()
  loaded()
  p.screenshot(path='dist/default-scene.png')
  p.locator('#chips7 button',has_text='后台管理').click()
  p.locator('#chips7 button',has_text='人工浏览').click()
  p.select_option('#scale','100')
  p.wait_for_selector('#launch6:enabled')
  assert str(counts['后台管理'])+' 张截图' in p.inner_text('#quote6')
  p.evaluate("document.querySelectorAll('#sample7 img').forEach(i=>i.loading='eager')")
  loaded()
  p.screenshot(path='dist/scene-public.png')
  before=p.locator('#sample7 img').first.get_attribute('src')
  p.click('#nextSamples')
  assert p.locator('#sample7 img').first.get_attribute('src')!=before
  p.click('#prevSamples')
  assert p.locator('#sample7 img').first.get_attribute('src')==before
  p.locator('#chips7 button',has_text='日历操作').click()
  p.wait_for_selector('#launch6:enabled')
  assert str(counts['后台管理']+counts['日历操作'])+' 张截图' in p.inner_text('#quote6')
  p.locator('#chips7 button',has_text='全部场景').click()
  p.wait_for_selector('#launch6:enabled')
  assert str(len(pool))+' 张截图' in p.inner_text('#quote6')
  p.set_viewport_size(dict(width=390,height=840))
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.goto(base+'#6')
  p.click('#new11');p.click('#goData')
  defaults()
  p.goto(base+'#6/datasets')
  p.wait_for_selector('#gallery5 img')
  verify_order('#dataFilters')
  assert '179 张' in p.inner_text('#archive16 summary')
  p.click('#archive16 summary')
  p.wait_for_selector('#archive16 img')
  p.click('#archive16Next')
  assert not p.locator('#archive16Prev').is_disabled()
  p.locator('#dataFilters button',has_text='后台管理').click()
  p.locator('#gallery5 summary').first.click()
  p.locator('#gallery5 [data-target15]').first.click()
  p.wait_for_selector('.mark15')
  assert not p.locator('#useSet,#manifest5').count()
  p.goto(base+'#6/configure')
  p.wait_for_selector('#launch6:enabled')
  p.locator('#chips7 button',has_text='全部场景').click()
  p.locator('#chips7 button',has_text='后台管理').click()
  p.wait_for_selector('#launch6:enabled')
  assert '15 张截图 · 15 个元素' in p.inner_text('#quote6')
  p.click('.order11 details:has(#advanced6) summary');p.click('#advanced6')
  assert '真实站点采集' not in p.inner_text('#source')
  assert not errors,errors
  b.close()
  print('Chrome OK')

