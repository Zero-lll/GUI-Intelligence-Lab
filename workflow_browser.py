"""Acceptance for report loading, sample evidence and optional isolated cached replay."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
from PIL import Image
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':1000})
 errors=[];reports=[]
 p.set_default_timeout(24000)
 p.on('pageerror',lambda e:errors.append(str(e)))
 def record(r):
  if r.url.endswith('/pro') and r.post_data_json.get('op')=='report':reports.append(r.post_data_json['ids'])
 p.on('request',record)
 def shot(name):
  p.screenshot(path='dist/'+name+'.png')
  im=Image.open('dist/'+name+'.png');im.thumbnail((760,550));im.save('.v3/'+name+'.png')
 p.goto('http://127.0.0.1:8768/#6');p.wait_for_selector('#new11');shot('desk11')
 p.click('#demo11');p.wait_for_selector('#diff11')
 assert not reports
 p.click('#diff11')
 p.wait_for_selector('.eCard img')
 assert p.locator('.eCard svg rect[stroke]').count()==1
 assert not reports
 p.click('#back11')
 p.select_option('[data-key=index]','2')
 p.wait_for_function("!document.querySelector('.exp9').inert")
 assert len(reports)==1
 p.select_option('[data-key=index]','0')
 p.select_option('[data-key=index]','2')
 assert len(reports)==1
 print('Lazy details verified',flush=True)
 if 'pilot' in sys.argv or 'cached' in sys.argv:
  base='http://127.0.0.1:8768/#6'
  if 'pilot' in sys.argv:
   base='http://127.0.0.1:8781/#6'
   p.route('**/api',lambda route:route.fulfill(response=p.request.get('http://127.0.0.1:8768/api')))
  p.goto(base)
  p.wait_for_selector('#chooseModels12')
  if not p.locator('#model0').is_visible():p.click('#chooseModels12')
  for l in p.locator('#choices12 label').all():
   l.locator('input').set_checked(l.locator('b').inner_text().strip() in ['GoClick','RapidOCR'])
  p.click('#goData')
  if not p.locator('#chips7 button[aria-pressed=true]',has_text='金融服务').count():
   p.locator('#chips7 button',has_text='金融服务').click()
  if p.locator('#chips7 button[aria-pressed=true]',has_text='数据分析').count():
   p.locator('#chips7 button',has_text='数据分析').click()
  p.select_option('#scale','5')
  p.wait_for_selector('#launch6:enabled')
  print(p.inner_text('#quote6'),flush=True)
  assert '全部复用' in p.inner_text('#quote6') and '1 张截图' in p.inner_text('#quote6')
  p.click('#launch6');p.wait_for_selector('#diff11')
  p.reload();p.wait_for_selector('#diff11')
  with p.expect_download() as dl:p.click('#save6')
  dl.value.save_as('dist/finance-pilot.html' if 'pilot' in sys.argv else 'dist/finance-replay.html')
  p.click('#diff11')
  p.wait_for_selector('.eCard img')
  print(p.url,p.inner_text('.eCard:has(img)'),flush=True)
  if 'pilot' in sys.argv:
   assert p.locator('.eCard svg circle[stroke-width="6"]').count()==1
   assert '无效或缺答' in p.inner_text('.eCard:has(img)')
  p.evaluate("document.querySelector('.eCard:has(img)').scrollIntoView()")
  shot('proof11' if 'pilot' in sys.argv else 'replay11')
  p.goto(base)
  p.click('#repeat11');p.click('#goData');p.wait_for_selector('#launch6:enabled')
  assert '1 张截图' in p.inner_text('#quote6')
  print('Pilot OK',flush=True)
 print(errors)
 assert not errors
 b.close()
