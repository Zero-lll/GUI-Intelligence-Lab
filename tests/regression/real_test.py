from playwright.sync_api import sync_playwright
from pathlib import Path
import os,json,csv,sys,collections,statistics,hashlib
d=json.loads(Path('bank/real.json').read_text(encoding='utf8'))
rows=d['rows']
assert len(rows)==len(set(r['sha'] for r in rows))==32
assert set(collections.Counter((r['data_source'],r['data_type']) for r in rows).values())=={4}
if 'partial' not in sys.argv:
 for m in ('vlm','ocr'):
  hits=0
  for r in rows:
   q=r[m]
   raw=json.loads(Path('.web',m,r['id']+'.json').read_text(encoding='utf8'))
   assert q['point']==raw['point']
   if m=='vlm':
    assert json.loads(raw['raw'])==q['point'] and raw['usage']['prompt_tokens']>128
   if q['point'] is not None:
    x,y=[int((n-1)*coord/1000+.5) for n,coord in zip(r['size'],q['point'])]
    a,b,w,h=r['bbox']
    hits+=int(x in range(a,a+w) and y in range(b,b+h))
   assert hashlib.sha256(Path('bank/local',r['id']+'.png').read_bytes()).hexdigest()==r['sha']
  assert hits==d['summary']['all'][m]['hit']
  print(m,hits,'/32',d['summary']['all'][m])
with sync_playwright() as pw:
 browser=pw.chromium.launch(channel='chrome')
 page=browser.new_page(viewport={'width':1440,'height':1050})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_default_timeout(15000)
 page.goto('http://127.0.0.1:'+os.getenv('LAB_PORT','8768')+'/#0')
 page.click('text=查看真实评测')
 page.wait_for_selector('#witems .row')
 assert page.locator('#witems .row').count()==32
 assert page.locator('#wcards').inner_text().find('模拟')==-1
 print('UI',page.locator('#wcards').inner_text())
 for width in (1440,390):
  page.set_viewport_size({'width':width,'height':1050})
  page.evaluate('scrollTo(0,0)')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.screenshot(path=f'.v3/regression/web{width}.png')
  page.locator('#witems .row').first.click()
  page.wait_for_function("document.querySelector('#pic img').naturalWidth>0")
  page.click('text=放大 / 适应')
  assert page.locator('dialog rect').bounding_box()['width']>5
  page.click('text=下一题')
  page.click('text=上一题')
  page.keyboard.press('Escape')
 page.select_option('#wt','图标控件')
 page.select_option('#ws','论坛')
 assert page.locator('#witems .row').count()==4
 with page.expect_download() as dl:page.click('text=导出明细')
 assert len(list(csv.reader(open(dl.value.path(),encoding='utf-8-sig'))))==9
 page.reload();page.wait_for_selector('#witems .row')
 with page.expect_download() as dl:page.click('text=导出明细')
 dl.value.save_as('.v3/regression/real.csv')
 assert len(list(csv.reader(open('.v3/regression/real.csv',encoding='utf-8-sig'))))==65
 page.click('nav button:has-text("模拟记录")')
 page.wait_for_selector('#records',state='attached')
 assert 'SmolVLM' not in page.inner_text('#records')
 page.click('nav button:has-text("早期实验")')
 page.wait_for_selector('#witems .row')
 assert not errors,errors
 print('PASS split, independent score, overlay, navigation, desktop/mobile, filtered CSV, reload, history isolation')
 browser.close()
