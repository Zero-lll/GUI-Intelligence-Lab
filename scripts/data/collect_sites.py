from playwright.async_api import async_playwright
import asyncio,json,sys,hashlib
from pathlib import Path
out=Path('.v3/pool10');out.mkdir(exist_ok=True)
sites=Path(sys.argv[1] if len(sys.argv)>1 else 'site_pool.txt').read_text(encoding='utf-8-sig').strip().splitlines()
async def run():
 sem=asyncio.Semaphore(2)
 async with async_playwright() as w:
  b=await w.chromium.launch(channel='chrome',args=['--disable-gpu','--renderer-process-limit=3','--disable-extensions'])
  async def visit(i,s):
   async with sem:
    scene,url=s.split(' ',1);num='R'+hashlib.sha256(url.encode()).hexdigest()[:8]
    if (out/(num+'.json')).exists():return
    p=await b.new_page(viewport={'width':1366,'height':840},locale='en-US',accept_downloads=False)
    try:
     r=await p.goto(url,wait_until='domcontentloaded',timeout=9200)
     if not r or not r.ok:print(i,r.status if r else 'missing');return
     await p.wait_for_timeout(1250)
     await p.evaluate('()=>window.scrollTo(0,0)')
     await p.wait_for_timeout(300)
     a=await p.evaluate("""()=>{const list=[];for(const e of document.querySelectorAll('a,button,[role=button],[role=tab],input[type=submit]')){
     let t=(e.innerText||e.value||'').trim().replace(/\\s+/g,' '),r=e.getBoundingClientRect(),x=r.x,y=r.y,b=r.bottom,l=r.right
     if(t.length<2||t.length>45||x<0||y<0||l>innerWidth||b>innerHeight||r.width<22||r.width>380||r.height<14||r.height>85||!e.contains(document.elementFromPoint((x+l)/2,(y+b)/2))||e.disabled||getComputedStyle(e).opacity==0)continue
     list.push([t,[x,y,l,b].map(Math.round)])}
     return list.filter(([t])=>list.filter(z=>z[0].toLowerCase()==t.toLowerCase()).length===1)}""")
     if not a:print(i,'empty',await p.title());return
     f=out/(num+'.png')
     await p.screenshot(path=f,timeout=6000,animations="disabled")
     d=dict(final=p.url,id=num,scene=scene,url=url,title=await p.title(),sha=hashlib.sha256(f.read_bytes()).hexdigest(),controls=a)
     (out/(num+'.json')).write_text(json.dumps(d,ensure_ascii=False),encoding='utf8')
     print(i,num,len(a),d['title'][:30],flush=True)
    except Exception as e:print(i,str(e)[:75],flush=True)
    finally:await p.close()
  await asyncio.gather(*(visit(i,s) for i,s in enumerate(sites)))
  await b.close()
asyncio.run(run())
