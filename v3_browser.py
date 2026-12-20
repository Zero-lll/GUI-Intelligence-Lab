"""Exercise the live workbench. Fresh mode explicitly runs one uncached OCR image."""
from playwright.sync_api import sync_playwright
import json,os,time,sys,urllib.request as u,csv
from pathlib import Path
root='http://127.0.0.1:'+os.getenv('LAB_PORT','8767')
out=Path('.v3/regression');out.mkdir(exist_ok=True,parents=True)
def list3():return json.load(u.urlopen(root+'/lab',timeout=45))['runs']
def count():return sum(x['calls'] for x in list3())
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':1000});p.set_default_timeout(30000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(root+'/#6/overview');p.wait_for_selector('#labHistory')
 if 'live' in sys.argv:
  start=count()
  p.get_by_text('＋ 新建真实评测').click()
  p.fill('#num3','1');p.uncheck('#cache3')
  p.get_by_text('开始真实评测').click()
  p.wait_for_selector('#labHistory tr:nth-child(2)')
  p.reload()
  for i in range(100):
   run=next(x for x in list3() if not x.get('archive'))
   if run['status'] not in ['排队','运行中']:break
   time.sleep(2)
  assert run['status']=='已完成' and run['calls']==1 and count()==start+1,run
  p.reload();p.locator('#labHistory button').first.click();p.wait_for_selector('#rows3 .row')
  print('T09 real OCR',run['id'],run['done'],run['calls'],run['stats'],flush=True)
  p.locator('#rows3 .row').first.click();p.wait_for_function("document.querySelector('#zoom3 img').naturalWidth>0")
  p.keyboard.press('Escape')
  p.goto(root+'/#6/new');p.wait_for_selector('#num3')
  p.fill('#num3','2');p.check('[name=vm][value=GoClick]');p.get_by_text('开始真实评测').click()
  p.wait_for_selector('#labHistory tr:nth-child(3)')
  for _ in range(30):
   recent=[x for x in list3() if not x.get('archive')][:2]
   if all(x['status']=='已完成' for x in recent):break
   time.sleep(1)
  assert all(x['cache']==2 for x in recent),recent
  print('T10 two-model queue, cached',[(x['model'],x['cache']) for x in recent])
 else:
  start=count()
  p.screenshot(path=out/'overview.png')
  p.get_by_text('查看对照 →').first.click()
  p.wait_for_selector('#rows3 .row')
  assert p.locator('#rows3 .row').count()==100
  p.screenshot(path=out/'comparison.png')
  p.select_option('#dimension3','目标面积');p.locator('.heat').first.click()
  assert 0<p.locator('#rows3 .row').count()<100
  p.get_by_text('清除下钻').click()
  p.select_option('#filter3','有命中差异')
  assert p.locator('#rows3 .row').count()>0
  p.locator('#rows3 .row').first.click()
  p.wait_for_function("document.querySelector('#zoom3 img').naturalWidth>0")
  p.get_by_text('放大 / 适应').click()
  p.mouse.move(700,400);p.mouse.down();p.mouse.move(250,400);p.mouse.up()
  assert p.evaluate("document.querySelector('#drag3').scrollLeft>0")
  p.locator('#modal .v3side input').first.click()
  p.keyboard.press('Escape')
  p.select_option('#style3','风险优先');p.wait_for_selector('text=无合格候选或证据不足')
  p.select_option('#style3','准确率优先');p.wait_for_selector('text=符合条件')
  p.select_option('#filter3','')
  for typ in ['CSV','JSON']:
   with p.expect_download() as ev:p.get_by_text('导出 '+typ,exact=True).click()
   f=ev.value.path()
   if typ=='CSV':assert len(list(csv.reader(open(f,encoding='utf-8-sig'))))==301
   else:
    rep=json.load(open(f,encoding='utf8'))
    assert len(rep['runs'])==3
    for r in rep['runs']:
     assert str(r['stats']['hits'])+'/100' in p.inner_text('#rank3')
  for width in [1280,390]:
   p.set_viewport_size({'width':width,'height':920});p.evaluate('scrollTo(0,0)')
   p.screenshot(path=out/f'lab{width}.png')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  p.reload();p.wait_for_selector('#rows3 .row')
  assert start==count()
  print('T12 T21 T22 T24 T25 T27 PASS history delta 0; exported 300 CSV rows + JSON, filters, drag, 1440/1280/390')
 assert not errors,errors
 b.close()
