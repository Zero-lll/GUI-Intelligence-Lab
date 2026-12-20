"""Closed by default. Monetary values in integer micro USD. CLI only, no outbound HTTP during checks."""
from v3_store import connect
import os,sqlite3,time,json,sys,hashlib
from pathlib import Path
from v3_batch import read,save
providers={'openai':('https://api.openai.com/v1','gpt-4.1-mini-2025-04-14','OPENAI_API_KEY'),'google':('https://generativelanguage.googleapis.com/v1beta/openai/','gemini-3.5-flash-lite','GEMINI_API_KEY')}
ledger=Path('state/budget.db')
def init(db=ledger):
 db.parent.mkdir(exist_ok=True,parents=True)
 with connect(db) as c:
  c.execute('pragma journal_mode=WAL')
  c.execute('create table if not exists hold(id text primary key,batch text,amount integer,stamp real,status text)')
def reserve(db,uid,batch,amount,task,cap,total,count):
 if not all(type(i)==int and 0<i<=10**12 for i in (amount,task,cap,total,count)) or amount>task:raise ValueError('单题价格未知或超限')
 if not db.is_file():raise sqlite3.OperationalError('账本不可用')
 with connect(db) as c:
  c.execute('begin immediate')
  n,spent,subtotal=c.execute('select count(*),coalesce(sum(amount),0),coalesce(sum(case when batch=? then amount else 0 end),0) from hold',(batch,)).fetchone()
  if n>=count or spent+amount>total or subtotal+amount>cap:raise ValueError('累计或批次超限')
  c.execute('insert into hold values (?,?,?,?,?)',(uid,batch,amount,time.time(),'pending'))
def config(k):
 base,model,env=providers[k]
 return dict(base=base,model=model,env=env,timeout=45,max_tokens=256,price=None)
def checks(k):
 c=config(k);issues=[]
 if not os.getenv(c['env']):issues.append('缺少凭据')
 if os.getenv('LAB_ALLOW')!=c['model']:issues.append('未授权型号')
 if os.getenv('LAB_ASSETS')!='synthetic-dev-only':issues.append('未授权素材')
 if not ledger.exists():issues.append('账本未初始化')
 vals=[]
 for field in ('QUOTE','TASK','BATCH','TOTAL','COUNT'):
  try:
   v=int(os.environ['LAB_'+field])
   if v<=0:raise ValueError()
   vals.append(v)
  except (KeyError,ValueError):issues.append(field+' 未知或为零')
 if not issues:
  amount,task,cap,total,count=vals
  try:
   with sqlite3.connect(ledger.resolve().as_uri()+'?mode=ro',uri=True) as db:
    n,spent=db.execute('select count(*),coalesce(sum(amount),0) from hold').fetchone()
   if count<n+3 or amount>task or 3*amount>min(cap,total-spent):issues.append('三题预留不足')
  except sqlite3.Error:issues.append('账本不可读')
 return dict(model=c['model'],issues=issues,worst=vals[0]*3 if len(vals)==5 else None,verified=False)
def run(k):
 from v3_api import external
 from v3_score import grade
 c=config(k);check=checks(k)
 if check['issues']:raise ValueError(check['issues'])
 root=Path('output/master');manifest=root/'cases.json'
 if hashlib.sha256(manifest.read_bytes()).hexdigest()!=read(root/'business-lock.json')[str(manifest.as_posix())]:raise ValueError('素材清单变化')
 for r in [v for v in read(manifest) if v['split']=='Dev' and v['variant']=='B']:
  i=r['sample_id'];uid=k+'-'+i;path=root/'cases'/(i+'.png')
  if i not in ['Dev50B','Dev51B','Dev52B'] or hashlib.sha256(path.read_bytes()).hexdigest()!=r['image_hash']:raise ValueError('未授权图片')
  vals=[int(os.environ['LAB_'+x]) for x in ('QUOTE','TASK','BATCH','TOTAL','COUNT')]
  reserve(ledger,uid,k,*vals)
  try:
   d=external(c,dict(path=str(path),sha=r['image_hash'],instruction=r['instruction'],scheme='标准'))
   save(Path('state/paid')/(uid+'.json'),dict(provider=k,model=c['model'],image=r['image_hash'],result=grade(r,d),reserved=vals[0]))
  except Exception as exc:raise RuntimeError('受理未知，停止 '+type(exc).__name__) from None
  with connect(ledger) as db:db.execute("update hold set status='answered' where id=?",(uid,))
  time.sleep(5)
if __name__=='__main__':
 if sys.argv[1:]==['init']:init()
 elif len(sys.argv)==3 and sys.argv[1]=='execute':run(sys.argv[2])
 else:print([checks(k) for k in providers])
