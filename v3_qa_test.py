from playwright.sync_api import sync_playwright
import os,json,time,urllib.request as u
root='http://127.0.0.1:'+os.getenv('LAB_PORT','8768')+'/'
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':1000})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(root+'#6/new')
 p.select_option('#qa3','状态判断')
 p.select_option('#mode3','截图 + DOM')
 p.fill('#num3','1')
 p.press('#num3','Tab')
 p.wait_for_timeout(500)
 p.screenshot(path='.v3/regression/new.png')
 p.get_by_text('开始真实评测').click()
 p.wait_for_selector('#labHistory')
 for i in range(100):
  r=next(x for x in json.load(u.urlopen(root+'lab'))['runs'] if x.get('protocol',{}).get('dimension')=='状态判断')
  if r['status'] not in ['排队','运行中']:break
  time.sleep(1)
 print(r['status'],r['done'],r['model'],r['calls'],r.get('reason'))
 assert r['status']=='已完成' and r['done']==1
 p.goto(root+'#6/report/'+r['id'])
 p.locator('#rows3 .row').first.click()
 p.wait_for_function("document.querySelector('#zoom3 img').naturalWidth>0")
 p.fill('#reviewText','本地验收')
 p.click('#reviewSave')
 p.keyboard.press('Escape')
 p.reload()
 p.locator('#rows3 .row').first.click()
 assert p.input_value('#reviewText')=='本地验收'
 p.keyboard.press('Escape')
 p.goto(root+'#6/report/control-GoClick/control-RapidOCR')
 p.wait_for_selector('#rows3 .row')
 p.locator('#rows3 .row').first.click()
 p.wait_for_function("document.querySelector('#zoom3 img').naturalWidth>0")
 p.screenshot(path='.v3/regression/control-proof.png')
 assert not errors,errors
 print('PASS controlled QA, screenshot+DOM, review persists, overlay')
 b.close()
