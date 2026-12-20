from v3_batch import *
from playwright.sync_api import sync_playwright
import urllib.request as u
url='http://127.0.0.1:'+os.getenv('LAB_PORT','8767')
def runs():return json.load(u.urlopen(url+'/lab'))['runs']
before={r['id'] for r in runs()}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome')
 p=b.new_page(viewport={'width':1440,'height':960})
 p.goto(url+'/#6/overview');p.wait_for_selector('#labHistory')
 p.screenshot(path='.v3/quick.png')
 p.get_by_text('＋ 新建真实评测').click()
 p.fill('#num3','3');p.fill('#seed3','0');p.uncheck('#cache3');p.check('[name=vm][value=GoClick]');p.check('[name=vm][value=RapidOCR]')
 p.get_by_text('开始真实评测').click()
 for i in range(180):
  time.sleep(2)
  a=[r for r in runs() if r['id'] not in before]
  if i==2:p.reload()
  if i%4==0:print([(r['id'],r['status'],r['done']) for r in a],flush=True)
  if len(a)==2 and all(r['status']=='已完成' for r in a):break
 assert len(a)==2 and all(r['calls']==3 and r['done']==3 for r in a)
 for r in a:
  p.goto(url+'/#6/report/'+r['id']);p.reload();p.wait_for_selector('#rows3 .row')
  print(r['model'],r['ids'],r['stats'])
 b.close()
