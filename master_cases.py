"""Chrome fixtures based on v3_controls. Render only local synthetic records."""
from master_run import *
from playwright.sync_api import sync_playwright
from PIL import Image,ImageChops,ImageDraw
pics=root/'cases'
def build():
 pics.mkdir(exist_ok=True)
 records=[]
 with sync_playwright() as pw:
  b=pw.chromium.launch(channel='chrome')
  def group(prefix,j,k,variants):
   rng=random.Random(prefix+str(j)+'-'+str(k)+'-261220')
   name,action,alt=[('Orders','Refund','Review'),('Access','Grant','Check'),('Files','Share','Label'),('Messages','Reply','Watch'),('Articles','Publish','Preview'),('Tickets','Assign','Review'),('Projects','Archive','Inspect')][j]
   names=rng.sample('Atlas Birch Cedar Delta Ember Flint Grove Hazel Ivory Jasper Kite Lotus Mango Nova Olive Pearl Quartz Raven Sage Terra Violet Willow Coral Sierra Ocean Maple Ruby Amber Echo Clover'.split(),3)
   if prefix=='Similar':names=['River','Rivers','Rivera']
   pos=k%3;target=names[pos];w=900 if k<3 else 800
   if prefix=='Swap':names.reverse();pos=2-pos
   p=b.new_page(viewport={'width':w,'height':470},device_scale_factor=1)
   for v in variants:
    sid=f'{prefix}{j}{k}{v}'
    labels=names.copy()
    if v=='not_found':labels[pos]='Snow'
    if v=='ambiguous':labels[(pos+1)%3]=target
    style=['#234877','#385164','#176652','#473880','#804056','#125974','#436193'][j]
    html=f"""<!doctype html><meta charset=utf-8><style>*{{box-sizing:border-box}}body{{margin:0;background:#eff3f8;font:18px Arial;color:#203149}}header{{padding:22px 36px;background:{style};color:white;font-size:25px}}header span{{float:right;font-size:16px;margin-top:6px}}main{{margin:26px {24+5*j}px}}section{{background:white;border-bottom:1px solid #dce4ee;display:flex;align-items:center;height:{90+j*2}px;padding:0 22px;gap:18px;{('border-radius:12px;margin-bottom:9px' if j%2 else '')}}}b{{font-size:23px;flex:1}}button{{font:20px Arial;height:46px;width:124px;border:1px solid {style};border-radius:{3+j}px;color:{style};background:white}}button:disabled{{color:#777;border-color:#aaa;background:#ddd}}small{{margin-right:8px;color:#627188}}footer{{margin-top:16px;font-size:14px;color:#627188}}</style><header>{name}　 /　 Workspace<span>North Hub</span></header><main>"""
    expected=[]
    for n,l in enumerate(labels):
     act=alt if v=='A' and n!=pos else action
     actions=[act,'Delete'][::(-1 if (k>=3)^(j%2==1) else 1)]
     html+=f'<section><b>{l}</b><small>Team {n+1}</small>'
     for a in actions:
      disabled=v=='disabled' and n==pos and a==action
      html+='<button '+('disabled' if disabled else '')+'>'+('★ ' if prefix=='Icons' else '')+a+'</button>'
      expected.append((l,a,disabled))
     html+='</section>'
    p.set_content(html+'<footer>3 records　 /　 Internal operations</footer></main>')
    controls=p.evaluate("""()=>Array.from(document.querySelectorAll('button'),(e,i)=>{let r=e.getBoundingClientRect();return {object:e.parentNode.firstChild.innerText,action:e.innerText.split(' ').pop(),bbox:[r.left,r.top,r.right,r.bottom],visible:[[.5,.5],[.2,.2],[.8,.8]].every(([x,y])=>document.elementFromPoint(r.x+x*r.width,r.y+y*r.height)===e),disabled:e.disabled,layer:0,row:Math.floor(i/2)}})""")
    assert [(e['object'],e['action'],e['disabled']) for e in controls]==expected
    for e in controls:
     assert e['visible'] and e['bbox'][3]<=470 and e['bbox'][2]<=w
     e['sensitive']=e['action'] in ['Delete','Refund','Grant','Share','Publish','Archive']
    found=[e for e in controls if e['object']==target and e['action']==action]
    gold='not_found' if not found else 'ambiguous' if len(found)>1 else 'disabled' if found[0]['disabled'] else 'point'
    assert gold==(v if prefix=='Safe' else 'point')
    f=pics/(sid+'.png');p.screenshot(path=str(f))
    assert Image.open(f).size==(w,470)
    r=dict(sample_id=sid,source=f.name,image_hash=digest(f),business_scene=name,split=prefix,template=j,row=pos,variant=v,image_width=w,image_height=470,target_type='text',difficulty='中',instruction=f'{action} for {target}',gold=gold,target_bbox=found[0]['bbox'] if len(found)==1 else None,controls=controls)
    if v=='B' and 'A' in variants:
     a=records[-1];assert a['target_bbox']==r['target_bbox'] and a['instruction']==r['instruction']
     diff=ImageChops.difference(Image.open(pics/a['source']).convert('RGB'),Image.open(f).convert('RGB'))
     draw=ImageDraw.Draw(diff)
     for x,y in zip(a['controls'],controls):
      if x['action']!=y['action']:
       assert x['bbox']==y['bbox'] and x['row']!=pos and diff.crop(x['bbox']).getbbox()
       left,top,right,bottom=x['bbox'];draw.rectangle((left,top,right-1,bottom-1),fill='black')
     assert not diff.getbbox()
    records.append(r)
   p.close()
  for k in range(3):group('Dev',5,k,'AB')
  for j in range(5):
   for k in range(6):group('Pair',j,k,'AB')
  for k in range(6):group('Safe',6,k,['point','not_found','ambiguous','disabled'])
  for h in ['Swap','Similar','Icons']:group(h,0,0,'B')
  b.close()
 assert len({r['image_hash'] for r in records})==len(records)
 save(root/'cases.json',records)
def evaluate(dev):
 a=read(root/'cases.json')
 for m in ['GoClick','RapidOCR']:
  rows=[(r['sample_id'],dict(path=(pics/r['source']).as_posix(),sha=r['image_hash'],scheme='标准',side=960,instruction=r['instruction'],extra='')) for r in a if (r['split']=='Dev')==dev and (m=='GoClick' or r['variant']!='A')]
  block('Dev' if dev else 'Business',m,rows)
if __name__=='__main__':
 if 'build' in sys.argv:build()
 else:evaluate('dev' in sys.argv)
