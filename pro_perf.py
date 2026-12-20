"""Deterministic workload scale, synthetic predictions, no provider calls."""
from pro_api import *
from v3_engine import peak
from queue import Queue
import tempfile,statistics,concurrent.futures
def measure(n):
 p=read(root/'suite.json')['pages'][0];k=dims[5];jobs=Queue()
 def clock():return time.perf_counter()
 def ms(t):return round(1000*(clock()-t),3)
 t=clock()
 for j in range(n):jobs.put(dict(p,id='fixture'+str(j)))
 queued=[jobs.get() for i in range(n)];schedule=ms(t)
 t=clock();rows=[grade(x,k,dict(raw='[100,100]',ms=7,fee=0)) for x in queued];score=ms(t)
 t=clock();data=json.dumps(dict(stats=aggregate(rows),rows=rows),ensure_ascii=False);report=ms(t)
 times=[]
 for _ in range(50):
  t=clock();assert len([x for x in rows if x['scene']==names[0] and not x['hit']])==n;times.append(ms(t))
 ids=[y['id'] for y in rows[::max(1,n//100)]]
 t=clock();before=[next(y for y in rows if y['id']==i) for i in ids];scan=ms(t)
 t=clock();index={x['id']:x for x in rows};assert before==[index[i] for i in ids];mapped=ms(t)
 with tempfile.TemporaryDirectory() as tmp:
  db=Path(tmp)/'work.db'
  with connect(db) as c:c.executescript('pragma journal_mode=wal;create table batches(i integer primary key,model integer,s text)')
  def task(j):
   with connect(db) as c:
    c.executemany('insert into batches values(?,?,?)',((i,j,json.dumps(rows[i])) for i in range(j,n,4)))
  t=clock()
  with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(task,range(4)))
  batch=ms(t)
  with connect(db) as c:assert c.execute('select count(*) from batches where i%4=model').fetchone()[0]==n
 return dict(n=n,queue_ms=schedule,score_ms=score,per_sec=round(n*1000/score),report_ms=report,filter_med=round(statistics.median(times),3),filter_p95=sorted(times)[47],scan_ms=scan,index_ms=mapped,sqlite4_ms=batch,peak_MiB=peak())
if __name__=='__main__':
 rows=[measure(n) for n in [100,500,1000,5000]]
 print(rows);save('docs/pro/perf.json',dict(type='fixture',rows=rows))
