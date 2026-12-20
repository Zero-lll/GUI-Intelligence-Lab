"""Read-only workbench smoke test plus synthetic queue responses in this browser only."""
from playwright.sync_api import sync_playwright
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(viewport=dict(width=1440,height=1000))
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(13000)
 p.goto('http://127.0.0.1:8768/?v=24#6/compare')
 p.wait_for_selector('.summary24')
 assert p.inner_text('.mast a[href="#6/compare"]')=='工作台'
 p.wait_for_selector('#examples23')
 p.screenshot(path='dist/workbench24.png')
 print('live',p.inner_text('#queue24')[:100],flush=True)
 p.evaluate("""()=>{
 const original=window.fetch
 window.queueFixture=1
 window.fetch=async (url,opts)=>{
  if(url!=='/pro'||JSON.parse(opts.body).op!=='list')return original(url,opts)
  const jobs=['运行中','排队','停止中'].map((status,i)=>({id:'fixture'+i,status,source:'Test',name:'Test '+i,date:'2026-01-0'+(i+1),done:i?0:window.queueFixture,n:10,failed:0}))
  return Response.json(window.queueFixture?jobs:[])
 }
 }""")
 p.click('#refresh24')
 p.wait_for_selector('.job24')
 assert p.locator('.job24').count()==3
 assert p.locator('.job24').first.locator('progress').get_attribute('value')=='1'
 p.evaluate('window.queueFixture=4')
 p.wait_for_selector('.job24 progress[value="4"]')
 p.set_viewport_size(dict(width=390,height=844))
 assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.evaluate('window.queueFixture=0')
 p.wait_for_selector('.job24',state='detached')
 assert '当前没有' in p.inner_text('#queue24')
 p.click('#examples23');p.wait_for_selector('#real6 .eStats')
 assert not errors,errors
 b.close()
 print('PASS')
