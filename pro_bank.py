from pro_data import *
from pro_score import point,loc
from v3_batch import image
import base64,io,re
from PIL import Image,ImageOps
def banks(home):
 a=read(root/'suite.json')
 if fingerprint(a['pages'])!=a['version'] or a['version']!=read(root/'protocol.json')['suite']:raise ValueError('题库哈希变化')
 pages={r['id']:dict(r,source='Studio 5',risk_marked=True,file=root/'pages'/(r['id']+'.png')) for r in a['pages']}
 hold=set(read('output/master/freeze.json')['ids'])
 for i,p in enumerate(read('output/v3/dataset-manifest.json')):
  if i>=100 and p['sample_id'] not in hold:continue
  key=p['sample_id']
  pages[key]=dict(id=key,scene=p['business_scene'],lang='英文',variant='base',split='历史' if i<100 else '独立复验 · 只读',size=[p['image_width'],p['image_height']],sha=p['image_hash'],difficulty=p['difficulty'],kind=p['target_type'],tasks={dims[2]:[p['instruction'],p['target_bbox']]},source='ScreenSpot-v2',file=image(p),sealed=i>=100)
 for r in read('output/master/cases.json'):
  i=r['sample_id'];k=dims[8] if r['split']=='Safe' else dims[5]
  pages[i]=dict(id=i,scene=r['business_scene'],lang='英文',variant=r['variant'],split='开发' if r['split']=='Dev' else '历史',size=[r['image_width'],r['image_height']],sha=r['image_hash'],difficulty='重复动作' if r['variant']=='B' else '常规',kind='文字按钮',tasks={k:[r['instruction'],r['target_bbox'] if r['gold']=='point' else r['gold']]},controls=r['controls'],risk_marked=True,source='业务对照 4',file=Path('output/master/cases')/r['source'])
 for r in read('output/v3/controls.json'):
  i=r['sample_id']
  pages[i]=dict(id=i,scene=r['business_scene'],lang='英文',variant='base',split='历史',size=[r['image_width'],r['image_height']],sha=r['image_hash'],difficulty='常规',kind='文字按钮',tasks={dims[5]:[r['instruction'],r['target_bbox']]},controls=r['controls'],source='业务对照 3',file=image(r))
 for r in read('bank/real.json')['rows']:
  i=r['id'];pages[i]=dict(id=i,scene={'gitlab':'后台管理','shop':'购物来源','forum':'论坛来源','tool':'工具来源'}.get(r['data_source'],r['data_source']),lang='英文',variant='base',split='开发',size=r['size'],sha=r['sha'],difficulty='开发',kind=r['data_type'],tasks={dims[2]:[r['instruction'],r['target']]},source='ScreenSpot-v2',file=Path('bank/local',i+'.png'))
 for f in (home/'datasets').glob('*.json'):
  data=read(f)
  if fingerprint(data)!=f.stem:raise ValueError('导入题库损坏')
  for r in data:pages[r['id']]=dict(r,file=home/'media'/(r['sha']+'.png'))
 return pages
def safe(name):
 if not isinstance(name,str) or not re.fullmatch(r'[\w \-]{1,36}',name):raise ValueError('名称仅允许中英文、数字与短横线')
 return name
def upload(home,x,pages):
 rows=x['rows'];name=safe(x['name']);batch=[];media={}
 if not isinstance(rows,list) or not 1<=len(rows)<=50:raise ValueError('一次导入 1–50 张，合计 JSON 不超过 4 MiB')
 seen={r['sha'] for r in pages.values()}
 for n,row in enumerate(rows,1):
  try:
   data=base64.b64decode(row['image'],validate=True)
   im=Image.open(io.BytesIO(data))
   if im.format not in ('PNG','JPEG') or im.width*im.height>6000000 or min(im.size)<40 or getattr(im,'n_frames',1)!=1:raise ValueError()
   im=ImageOps.exif_transpose(im).convert('RGB');buf=io.BytesIO();im.save(buf,format='PNG');b=buf.getvalue();sha=hashlib.sha256(b).hexdigest()
   if sha in seen or hashlib.sha256(data).hexdigest() in seen:raise ValueError('重复截图')
   seen.add(sha);media[sha]=b
   tasks=row['tasks']
   if type(tasks)!=dict or not tasks:raise ValueError()
   for k,t in tasks.items():
    if type(t)!=list or len(t)!=2:raise ValueError()
    q,a=t
    if k not in dims or k==dims[9] or type(q)!=str or not 0<len(q.strip())<=512:raise ValueError()
    if k in loc or k==dims[8] and a not in ['disabled','ambiguous','not_found']:
     x1,y1,x2,y2=a
     if not (all(type(z)==int for z in a) and 0<=x1<x2<=im.width and 0<=y1<y2<=im.height):raise ValueError()
    elif k==dims[6]:
     if type(a)!=dict or not a or not all(type(v)==str and len(v)<256 for v in a.values()):raise ValueError()
    elif type(a)!=str or not 0<len(a.strip())<=512:raise ValueError()
   batch.append(dict(id='U'+sha[:20],scene=safe(row['scene']),lang='自定义',variant='base',split='私有',size=im.size,sha=sha,difficulty='自定义',kind='自定义',tasks=tasks,source='导入 · '+name))
  except Exception as e:raise ValueError('第 '+str(n)+' 行：'+('重复截图' if str(e)=='重复截图' else '请检查 PNG/JPEG、场景、题面和答案范围')) from None
 ver=fingerprint(batch)
 for h,b in media.items():
  path=home/'media'/(h+'.png');path.parent.mkdir(exist_ok=True);path.write_bytes(b)
 save(home/'datasets'/(ver+'.json'),batch)
 return ver
def match(pages,x):
 a=[r for r in pages.values() if all(not x.get(k) or r[k]==x[k] for k in ['source','lang','difficulty','split','kind','scene']) and (not x.get('dim') or x['dim'] in r['tasks'])]
 return a
def plan(pages,x):
 k=x['dim'];seed=x.get('seed',0);n=x.get('count',3)
 if k not in dims or type(seed)!=int or type(n)!=int or not 1<=n<=5000:raise ValueError('检查题量、种子或维度')
 a=[r for r in match(pages,x) if not r.get('sealed')]
 if len({p['source'] for p in a})>1:raise ValueError('一次选择一个数据集')
 if not a:raise ValueError('没有可运行题目，独立复验集只读')
 if x.get('scenes'):
  subset=[]
  for scene in sorted(set(x['scenes'])):
   pool=[p for p in a if p['scene']==scene and p['file'].is_file()]
   if not pool:raise ValueError('该场景没有可用原图')
   if k==dims[9]:
    lookup={p['id']:p for p in pool}
    pairs=[[p,lookup[p['id']+'x']] for p in pool if p['id']+'x' in lookup]
    if not pairs:raise ValueError('该场景缺少配对图')
    subset.extend(p for pair in pairs[:max(1,n//2)] for p in pair)
   else:
    # Round-robin visible text and icons, or the two languages on bilingual pages.
    groups={}
    for p in pool:groups.setdefault((p['kind'],p['lang']),[]).append(p)
    subset.extend([v[j] for j in range(max(map(len,groups.values()))) for v in groups.values() if j<len(v)][:n])
  return subset
 if k==dims[9]:
  a.sort(key=lambda r:r['id'])
  byid={r['id']:r for r in a};groups=[[r,byid[r['id']+'x']] for r in a if r['id']+'x' in byid]
  if not groups:raise ValueError('缺少宽窄配对')
  if seed:random.Random(seed).shuffle(groups)
  a=[r for g in groups[:max(1,n//2)] for r in g]
 else:
  if seed:random.Random(seed).shuffle(a)
  a=a[:n]
 return a
def summary(pages):
 out=[]
 for r in pages.values():
  out.append({**{k:r[k] for k in ['id','source','split','scene','lang','kind','variant','size','difficulty','sha']},'dims':list(r['tasks']),'available':r['file'].is_file(),'sealed':r.get('sealed',False)})
 return out
