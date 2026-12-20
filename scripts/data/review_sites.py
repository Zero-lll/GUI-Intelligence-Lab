"""Local visual QA. Contact sheets show the proposed target in red; source screenshots are never annotated."""
from pathlib import Path
import hashlib,json,re,sys,collections,io,base64
from urllib.parse import urlsplit
from PIL import Image,ImageDraw,ImageFont,ImageStat,ImageChops
folder=Path('.v3/pool10')
catalog=Path('docs/pro/sites.json')
pool=Path('site_pool.txt').read_text('utf-8-sig').strip().splitlines()
def sha(b):return hashlib.sha256(b).hexdigest()
def score(item):
 text,box=item
 x,y,l,b=box
 if re.search(r'cookies?|privacy|accept|consent|reject|skip to|decline|language|sign in|log in|sign up|allow all|do not sell|close|menu|登入|注册|登录|隐私|同意|aria|toggle|^https?|^\W|@|[<>{}]',text,re.I):return -100
 if not 2<=len(text)<=30 or (l-x)<min(len(text)*5,120):return -100
 return min(b- y,34)*.4+min(110,l-x)*.08+(9 if y>120 else 0)+(4 if len(text)>5 else 0)-(15 if len(text)>22 else 0)
def candidate(i):
 scene,url=pool[i].split()
 f=folder/('R'+sha(url.encode())[:8]+'.json')
 if not f.exists():return
 d=json.loads(f.read_bytes())
 choices=sorted(d['controls'],key=score,reverse=True)
 focus={2:'AI Video',219:'证券交易',223:'Filters',230:'Trending now',249:'FUNCTION'}.get(i)
 if focus:choices=[c for c in choices if c[0]==focus]
 if not choices or score(choices[0])<0:return
 if re.search('Access denied|Verification|Just a moment|404|unavailable|captcha|blocked|Robot Check|安全验证|Error 403|Checking your browser',d['title'],re.I):return
 raw=f.with_suffix('.png').read_bytes()
 assert sha(raw)==d['sha'] and d['scene']==scene
 im=Image.open(io.BytesIO(raw)).convert('RGB')
 if im.size!=(1366,840) or im.convert('L').entropy()<.55:return
 for t,box in choices:
  if score((t,box))<0:break
  patch=im.crop(box).convert('L')
  if ImageStat.Stat(patch).stddev[0]>12 and patch.entropy()>.48:
   return d,im,t,box
def sheet(first,end):
 picks=[(i,v) for i in range(first,min(len(pool),end)) if (v:=candidate(i))]
 if not picks:return
 canvas=Image.new('RGB',(1040,166*((len(picks)+3)//4)),'#e3eaf5')
 font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',11)
 for j,(i,(d,im,t,box)) in enumerate(picks):
  x,y=(j%4)*260,(j//4)*166
  draw=ImageDraw.Draw(im);draw.rectangle(box,outline='#ff2455',width=6)
  im.thumbnail((254,139))
  canvas.paste(im,(x,y))
  ImageDraw.Draw(canvas).text((x,y+141),str(i)+' '+urlsplit(d['url']).hostname.removeprefix('www.')[:15]+' '+t[:17],font=font,fill='#142950')
 dest=folder.parent/f'qa{first}.jpg';canvas.save(dest,quality=88)
 print(len(picks),dest)
def sync():
 import urllib.request
 def api(**obj):
  req=urllib.request.Request('http://127.0.0.1:8768/pro',json.dumps(obj).encode(),{'Content-Type':'application/json'})
  return json.load(urllib.request.urlopen(req,timeout=90))
 live={r['sha'] for r in api(op='init')['pages']}
 entries=json.loads(catalog.read_bytes())
 missing=[r for r in entries if r['media'] not in live]
 if missing:
  r=min(missing,key=lambda r:Path('state/media',r['media']+'.png').stat().st_size)
  b=Path('state/media',r['media']+'.png').read_bytes()
  assert sha(b)==r['media']
  api(op='upload',name='真实站点采集',rows=[dict(image=base64.b64encode(b).decode(),tasks=r['tasks'],scene=r['scene'])])
 visible={r['sha'] for r in api(op='init')['pages'] if r['available']}
 assert all(r['media'] in visible for r in entries)
 print(len(entries),'live')
def install(approved):
 from pro_bank import banks,upload
 home=Path('state')
 pages=banks(home)
 entries=json.loads(catalog.read_bytes())
 known={e['id'] for e in entries}
 thumbs=[]
 for e in entries:
  file=home/'media'/(e['media']+'.png')
  if file.exists():
   with Image.open(file) as im:thumbs.append((e['host'],im.convert('L').resize((40,25))))
 for i in approved:
  d,im,t,box=candidate(i)
  if d['id'] in known:continue
  host=urlsplit(d['final']).hostname
  thumb=im.convert('L').resize((40,25))
  delta,near=min(((ImageStat.Stat(ImageChops.difference(thumb,v)).mean[0],k) for k,v in thumbs),default=(255,''))
  # Visually verified sparse pages on distinct domains have similar white backgrounds.
  if delta<7 and not (host!=near and i in (98,111,146)):
   print('similar',i,host,near,delta);continue
  if any(e['url'].rstrip('/')==d['url'].rstrip('/') for e in entries):continue
  data=io.BytesIO();im.save(data,format='PNG');b=data.getvalue()
  tasks={'控件定位':['Locate the visible '+t+' control',box]}
  if sha(b) not in {r['sha'] for r in pages.values()}:
   version=upload(home,dict(name='真实站点采集',rows=[dict(image=base64.b64encode(b),tasks=tasks,scene=d['scene'])]),pages)
   r=json.loads((home/'datasets'/(version+'.json')).read_bytes())[0]
   pages[r['id']]=r
  record=pages['U'+sha(b)[:20]]
  assert record['tasks']==tasks and record['scene']==d['scene']
  entries.append(dict(id=d['id'],scene=d['scene'],host=host,url=d['url'],sha=d['sha'],tasks=tasks,media=sha(b)))
  thumbs.append((host,thumb))
  known.add(d['id'])
  tmp=catalog.with_suffix('.writing')
  tmp.write_text(json.dumps(entries,ensure_ascii=False,indent=1),encoding='utf8')
  tmp.replace(catalog)
 print(collections.Counter(r['scene'] for r in entries))
 Path('bank/sites.js').write_text('window.GUI_SITES='+json.dumps({r['media']:r['host'] for r in entries},indent=1)+';\n',encoding='utf8')
if __name__=='__main__':
 if sys.argv[1]=='sync':sync()
 elif sys.argv[1]=='install':install([int(i) for i in sys.argv[2:]])
 else:sheet(*map(int,sys.argv[1:]))

