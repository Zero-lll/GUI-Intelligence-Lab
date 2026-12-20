from v3_batch import *
from v3_score import *
from v3_engine import words,match
from v3_trials import hints
import sqlite3,csv,collections,itertools,datetime
out=Path('output/v3')
web=read(out/'dataset-manifest.json')[:100]
control=read(out/'controls.json')
old={r['id']:r for r in read('bank/real.json')['rows']}
def get(r,m,scheme='标准',side=960,extra=''):
 f=Path('.v3/cache',key(m,payload(r,scheme,side,extra))+'.json')
 d=read(f)
 correction=Path('.v3/original-ocr.json')
 if r['sample_id']=='W037' and m=='RapidOCR' and side==960 and correction.exists():
  old=read(correction)
  assert d['point']==old['point']
  d.update(old)
  d.pop('created',None)
 return d
def feats(r,o):
 lines=o['lines'];w,h=o['size']
 a,b,c,d=r['target_bbox'];fw=r['image_width'];fh=r['image_height']
 tokens=words(r['instruction'])
 overlap=[bool(words(txt)&tokens) for box,txt,conf in lines]
 score=len(lines)*1e6/w/h
 return dict(density='低' if score<80 else '中' if score<180 else '高',position='边缘' if r['center_distance']>.4 else '内部',direct='有' if any(overlap) else '无',similar='多处' if sum(overlap)>1 else '至多一处',count=len(lines),per_megapixel=round(score,2),candidates=sum(overlap),neighbors=None)
def route(ocr,vlm):
 # Only observable confidence and predicted point. Never uses target metadata.
 fast=ocr.get('point')!=None and ocr.get('similarity',0)>=.45
 p=ocr if fast else vlm
 return dict(point=p['point'],raw=p['raw'],route='RapidOCR' if fast else 'GoClick',replay=True,estimated_ms=ocr['ms']+(0 if fast else vlm['ms']))
def build(cohort,model,tasks,preds,scheme='标准',mode='截图'):
 rows=[grade(r,p) for r,p in zip(tasks,preds,strict=True)]
 st=stats(rows)
 return dict(group=cohort,id=cohort+'-'+model,date=datetime.datetime.fromtimestamp(max([v.get('created',0) for v in preds]+[0]) or time.time()).isoformat(timespec='seconds'),model=model,revision=versions.get(model,'offline-.45-v1'),archive=True,calls=0 if model=='Hybrid' else len(rows),cache=0,failed=0,done=len(rows),ids=[v['id'] for v in rows],protocol=protocol(tasks,scheme,mode),rows=rows,stats=st,status='已完成',reason='离线回放' if model=='Hybrid' else '')
def paired(a,b):
 assert a['ids']==b['ids']
 diff=[int(x['hit'])-int(y['hit']) for x,y in zip(a['rows'],b['rows'])]
 g=diff.count(1);l=diff.count(-1);n=g+l
 return dict(a=a['id'],b=b['id'],only_a=g,only_b=l,n=len(diff),mcnemar_p=min(1,2*sum(math.comb(n,i) for i in range(min(g,l)+1))/2**n))
def table(file,rows):
 with (out/file).open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f);wr.writerows(rows)
def materialize(runs,features,file):
 db=sqlite3.connect(file)
 db.executescript('DROP TABLE IF EXISTS predictions;DROP TABLE IF EXISTS questions;CREATE TABLE predictions(cohort,model,id,scene,kind,area,density,valid,hit,label,critical,risk,ms,cost,replay,prompt,mode,primary key(cohort,model,id));CREATE TABLE questions(id,capability,plain,dom);')
 for run in runs:
  for x in run['rows']:
   db.execute('insert into predictions values('+','.join('?'*17)+')',[run['group'],run['model'],x['id'],x['scene'],x['kind'],x['area'],features.get(x['id'],{}).get('density'),x['valid'],x['hit'],x['label'],x['critical'],x['risk'],x.get('ms'),x['cost'],x.get('replay',False),run['protocol']['prompt'],run['protocol']['mode']])
 dom=read(out/'dom.json')
 delta=[]
 for r in control:
  a,b=[dom[r['sample_id']+mode] for mode in ['image','dom']]
  delta.append([b['ms']-a['ms'],b['usage']['prompt_tokens']-a['usage']['prompt_tokens']])
  for i,k in enumerate(['文字读取','图标语义','状态判断','空间关系','目标存在']):
   db.execute('insert into questions values(?,?,?,?)',[r['sample_id'],k,*[len(v['raw'])==5 and v['raw'][i]==r['answers'][i] for v in (a,b)]])
 db.commit()
 sql=Path('docs/v3/analysis.sql').read_text(encoding='utf8')
 results=[db.execute(statement).fetchall() for statement in sql.split(';') if statement.strip()]
 db.close()
 return results,delta

def analyze():
 inputs={};runs=[];features={};samples=dev()[:12]
 pilot=[['method','id','valid','hit','origin','ms','peak_process_mb','point']]
 for m in versions:
  for r in samples:
   d=old[r['sample_id']]['vlm'] if m=='SmolVLM' else get(r,m)
   v=grade(r,d);pilot.append([m,v['id'],v['valid'],v['hit'],v['pixel']==[0,0] if v['valid'] else False,v['ms'],v.get('peak_mb') or '',v['point']])
 table('model-pilot.csv',pilot)
 for r in web:features[r['sample_id']]=feats(r,get(r,'RapidOCR'))
 save(out/'features.json',features)
 for cohort,group in [('main',web),('paired',web[:12]),('control',control),('prompt',samples[:4]),('intent',samples[:4]),('assisted',web[:12])]:
  models=['RapidOCR','GoClick','Hybrid'] if cohort=='main' else ['RapidOCR','GoClick','SmolVLM','Hybrid'] if cohort=='paired' else ['GoClick']
  if cohort=='control' and all(Path('.v3/cache',key('RapidOCR',payload(r,'标准',960))+'.json').exists() for r in group):models=['RapidOCR','GoClick','Hybrid']
  for m in models:
   scheme='意图' if cohort=='intent' else '标准'
   preds=[]
   for r in group:
    if m=='Hybrid':d=route(get(r,'RapidOCR'),get(r,'GoClick'))
    else:
     d=get(r,m,scheme,extra=hints(get(r,'RapidOCR')) if cohort=='assisted' else '')
     if cohort=='assisted':d['ms']+=get(r,'RapidOCR')['ms']
    preds.append(d)
   run=build(cohort,m,group,preds,scheme,'截图 + OCR' if cohort=='assisted' else '截图')
   if m=='Hybrid':run['date']=runs[-1]['date']
   runs.append(run)
 save(out/'runs.json',runs)
 results,delta=materialize(runs,features,out/'analytics.sqlite')
 save(out/'sql-results.json',results)
 lookup={r['id']:r for r in runs}
 def hit(r):return str(r['stats']['hits'])+'/'+str(r['stats']['n'])
 experiments=[dict(title='受控网页 · 可见 DOM 对照',description='同一批 12 张图，五题共用一次请求。可见摘要平均增加 %.1f 输入 token，耗时变化 %+.2f 秒。'%(statistics.mean(x[1] for x in delta),statistics.mean(x[0] for x in delta)/1000),rows=[['维度','纯截图','截图 + DOM','错转对','对转错']]+[[k,f'{a}/{n}',f'{b}/{n}',g,l] for k,a,b,g,l,n in results[-1]])]
 def compare_row(label,a,b):return [label,hit(a),hit(b),paired(a,b)['only_b'],paired(a,b)['only_a']]
 experiments.append(dict(title='指令与辅助输入',description='提示词用开发集。OCR 辅助用固定 12 图，额外文本取置信度最高的 12 行。',rows=[['方法','基线','变化后','新增命中','新增错误'],compare_row('标准 → 意图',lookup['prompt-GoClick'],lookup['intent-GoClick']),compare_row('截图 → 加 OCR',lookup['paired-GoClick'],lookup['assisted-GoClick']),compare_row('GoClick → 混合回放',lookup['main-GoClick'],lookup['main-Hybrid'])]))
 scale=[['长边','命中','P50 ms','图像 token']]
 for side in [960,1440]:
  rs=[grade(r,get(r,'RapidOCR',side=side)) for r in samples[:6]]
  scale.append([side,str(stats(rs)['hits'])+'/6',round(stats(rs)['p50']),'不适用'])
 experiments.append(dict(title='开发集 · OCR 分辨率',description='相同六张图，每档一次。OCR 不使用语言模型 token。',rows=scale))
 save('bank/experiments.json',experiments)
 save(out/'paired.json',[paired(a,b) for a,b in itertools.combinations(runs,2) if a['group']==b['group']])
 table('scores.csv',[['cohort','model','n','hits','valid','p50','p95','peak_mb','ci','risk','critical']]+[[r['group'],r['model']]+[r['stats'][k] for k in ['n','hits','valid','p50','p95','peak','ci','risk','critical']] for r in runs])
 print(results[0])
if __name__=='__main__':analyze()
