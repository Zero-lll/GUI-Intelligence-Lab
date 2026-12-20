from master_cases import *
from anchor import pick
import importlib
def verify():
 for k,v in read(root/'business-lock.json').items():assert digest(k)==v,k
def pilot():
 from v3_score import grade
 g,o=[read(root/('Dev-'+m+'.json')) for m in ['GoClick','RapidOCR']]
 scores=[]
 for r in read(root/'cases.json'):
  if r['split']!='Dev' or r['variant']!='B':continue
  i=r['sample_id'];d=o[i];act,p=pick(r['instruction'],d['lines'],d['size'],pics/r['source'])
  scores.append([i,grade(r,g[i])['hit'],grade(r,dict(point=p or g[i]['point']))['hit'],act,d['ms']])
 print(scores,flush=True)
 save(root/'pilot.json',dict(scores=scores,improved=sum(b-a for _,a,b,*_ in scores)>0,policy=digest('anchor.py')))
if __name__=='__main__':
 verify()
 if 'wait' in sys.argv:
  while 'E11 GoClick '+read(root/'freeze.json')['ids'][-1]+' ' not in Path('.v3/e1.log').read_text(encoding='utf8'):time.sleep(5)
  time.sleep(4)
 evaluate(True);pilot();verify();evaluate(False)
