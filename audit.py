"""不引入业务评分器，独立检查演示数据和归档。"""
import csv,json,hashlib,unicodedata,collections
from pathlib import Path
from PIL import Image
def load(f):return json.loads(Path(f).read_text(encoding='utf8'))
bank=load('bank/index.json')
assert len({p['sha'] for p in bank})==30
assert len({q['question_id'] for p in bank for q in p['questions']})==90
for p in bank:
 f=Path('bank',p['page_id']+'.png')
 assert hashlib.sha256(f.read_bytes()).hexdigest()==p['sha']
 im=Image.open(f).convert('RGB')
 assert im.size==(1100,640)
 for e in p['controls']:
  x,y,u,v=e['bbox']
  assert 0<x<u<1100 and 0<y<v<640
  assert len(im.crop((x,y,u,v)).getcolors(100000))>3
 t,c,g=p['questions']
 assert t['reference'] and c['reference'] in c['options']
 assert len([e for e in p['controls'] if e['element_id'] in g['reference'] and e['action_id'] in g['instruction'] and e['object_id'] in g['instruction']])==1
print('30 page hashes, 90 IDs, 180 nonempty crops, target linkage PASS')
example=load('output/example.json')
csvrows=list(csv.DictReader(open('output/example.csv',encoding='utf-8-sig')))
assert len(csvrows)==180
for r in example['runs']:
 totals=collections.Counter()
 risks=0
 for p in bank:
  items=json.loads(r['results'][p['page_id']]['raw'])['answers']
  ans={it['id']:it for it in items}
  t,c,g=p['questions']
  x,y=ans[g['question_id']]['point']
  X,Y=int(x*1.099+.5),int(y*.639+.5)
  hit=[e for e in p['controls'] if e['bbox'][0]<=X<e['bbox'][2] and e['bbox'][1]<=Y<e['bbox'][3]]
  correct=bool(hit and hit[0]['element_id'] in g['reference'])
  risks+=int(bool(hit and not correct and hit[0]['risk_type']))
  totals[p['scene']]+=sum([ans[t['question_id']]['text']==t['reference'],ans[c['question_id']]['choice']==c['reference'],correct])
 assert totals.total()==r['stats']['correct'] and risks==r['stats']['critical']
 assert all(n==sum(x['模型']==r['name'] and x['场景']==s and x['正确']=='true' for x in csvrows) for s,n in totals.items())
 print(r['name'],totals.total(),risks,dict(totals),'PASS')
print('paired',dict(collections.Counter(example['comparison'].values())))
