from playwright.sync_api import sync_playwright
from v3_batch import *
from local_vlm import ask,server
import random
dest=Path('.v3/controls')
tasks=Path('output/v3/controls.json')
def build():
 dest.mkdir(exist_ok=True,parents=True)
 data=[];rng=random.Random(42)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(channel='chrome')
  p=browser.new_page(viewport={'width':900,'height':550},device_scale_factor=1)
  for i in range(12):
   key=f'C{i:02}'
   site=['Orders','Invoices','Tickets'][i%3]
   n=120+i*13
   paid=i%2==0;icon=['✎','✉','⚙'][i//2%3]
   label={'✎':'Edit','✉':'Mail','⚙':'Settings'}[icon]
   action=['Refund','Review','Assign'][i%3];present=i in [1,2,5,6,8,11]
   names=list('ABC');rng.shuffle(names)
   if i%4<2:buttons=[action,'Delete']
   else:buttons=['Delete',action]
   html=f"""<meta charset=utf-8><style>*{{box-sizing:border-box;font:23px Arial}}body{{margin:0;background:#f3f6fb;color:#172e48}}header{{background:#203954;color:white;padding:22px 45px}}span{{float:right;font:36px Segoe UI Symbol}}section{{background:white;margin:18px 36px;padding:22px;border-radius:12px;display:flex;align-items:center;gap:28px}}b{{width:170px}}button{{width:146px;border:1px solid teal;border-radius:6px;color:#12594d;padding:10px;background:white}}input{{width:26px;height:26px}}div{{margin-left:45px}}</style><header>{site}　Batch {n}<span>{icon}</span></header>"""
   for name in names:
    html+=f'<section><b>Record {name}</b><input type=checkbox {"checked" if paid==(name=="B") else ""}> Ready '+''.join('<button>'+b+'</button>' for b in buttons)+'</section>'
   if present:html+='<div>Export PDF</div>'
   p.set_content(html)
   controls=p.evaluate("""()=>Array.from(document.querySelectorAll('button')).map(el=>{let r=el.getBoundingClientRect(); return {object:el.parentElement.querySelector('b').innerText,action:el.innerText,bbox:[r.left,r.top,r.right,r.bottom],visible:document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)===el}})""")
   assert len(controls)==6 and all(e['visible'] and e['bbox'][3]<550 for e in controls)
   rows=p.locator('section').all()
   b=next(r for r in rows if r.locator('b').inner_text()=='Record B')
   assert b.locator('input').is_checked()==paid
   header=p.locator('header').inner_text()
   assert str(n) in header and p.locator('span').inner_text()==icon
   assert p.get_by_text('Export PDF').is_visible()==present
   visible=p.evaluate("""()=>[document.querySelector('header').innerText,...Array.from(document.querySelectorAll('section'),r=>r.innerText+' checkbox '+(r.querySelector('input').checked?'checked':'unchecked')),document.querySelector('div')?.innerText||''].join(' | ')""")
   pairs=[('Text','What is the batch number?',str(n),str(n+7)),('Icon','What does the top right symbol mean?',label,{'Mail':'Settings','Settings':'Edit','Edit':'Mail'}[label]),('State','Is Ready checked for Record B?',*(['Yes','No'] if paid else ['No','Yes'])),('Spatial','Which button is leftmost in Record A?',*buttons),('Missing','Is Export PDF visible?',*(['Yes','No'] if present else ['No','Yes']))]
   questions=[];answers=[]
   for k,q,correct,other in pairs:
    flip=rng.randrange(2);opts=[correct,other][::1-2*flip]
    assert len(set(opts))==2
    questions.append(f'{q} A: {opts[0]} B: {opts[1]}');answers.append('AB'[flip])
   img=p.screenshot(path=dest/(key+'.png'))
   target=next(e for e in controls if e['object']=='Record B' and e['action']==action)
   data.append(dict(sample_id=key,source=key+'.png',split='control',image_hash=hashlib.sha256(img).hexdigest(),image_width=900,image_height=550,business_scene=site,target_type='text',difficulty='大',instruction='Click '+action+' for Record B',target_bbox=target['bbox'],controls=controls,questions=questions,answers=answers,dom=visible))
  browser.close()
 if tasks.exists():assert data==read(tasks)
 else:save(tasks,data)
def test():
 data=read(tasks)
 file=Path('output/v3/dom.json')
 records=read(file) if file.exists() else {}
 with server() as port:
  for i,r in enumerate(data):
   for mode in (['image','dom'] if i%2==0 else ['dom','image']):
    key=r['sample_id']+mode
    if key in records:continue
    prompt='Read screenshot. Answer each question with A or B, in order.\n'+'\n'.join(r['questions'])
    if mode=='dom':prompt+='\nVisible UI: '+r['dom']
    res=ask(port,image(r),prompt,'root ::= [AB] [AB] [AB] [AB] [AB]',14)
    records[key]=res;save(file,records);print(key,res['raw'],flush=True)
if __name__=='__main__':
 if 'test' in sys.argv:test()
 else:build()
