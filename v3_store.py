from pathlib import Path
import sqlite3,time,json,hashlib,os,socket,urllib.request,contextlib
from fastapi import HTTPException
def identity():
 return hashlib.sha256((str(Path.cwd())+' M4 '+str(os.environ.get('LAB_STATE','state'))).encode()).hexdigest()
@contextlib.contextmanager
def connect(f):
 with contextlib.closing(sqlite3.connect(f,timeout=5)) as db:
  db.execute('pragma busy_timeout=5000')
  with db:yield db
def migrate(f):
 with connect(f) as db:
  v=db.execute('pragma user_version').fetchone()[0]
  if v>1:raise RuntimeError('数据库版本过高，请更新工作台')
  if v==0 and db.execute("select count(*) from sqlite_master").fetchone()[0]:
   with connect(str(f)+'.bak') as out:db.backup(out)
  db.execute('pragma journal_mode=wal')
  db.execute('create table if not exists reviews(id integer primary key,scope text,tag text,note text,stamp real)')
  db.execute('create index if not exists scope_idx on reviews(scope,id)')
  db.execute('pragma user_version=1')
def install(app,home):
 f=home/'reviews.db'
 migrate(f)
 @app.get('/health')
 def health():return {'workspace':identity(),'version':4}
 @app.post('/review')
 def review(x:dict):
  scope=x.get('scope')
  if not isinstance(scope,str) or not 1<=len(scope)<=300:raise HTTPException(400,'无效记录')
  with connect(f) as db:
   if 'note' in x:
    if not isinstance(x['note'],str) or len(x['note'])>1000 or x.get('tag') not in ['已确认','疑似标注','待讨论']:raise HTTPException(400,'复核内容无效')
    db.execute('insert into reviews(scope,tag,note,stamp) values(?,?,?,?)',(scope,x['tag'],x['note'],time.time()))
   return [dict(id=i,tag=t,note=n,time=d) for i,t,n,d in db.execute('select id,tag,note,stamp from reviews where scope=? order by id desc limit 100',(scope,))]
 @app.get('/case/{sid}')
 def case(sid:str):
  from fastapi.responses import FileResponse
  import re
  if not re.fullmatch('Pair[0-4][0-5][AB]|Safe6[0-5](point|ambiguous|disabled|not_found)',sid):raise HTTPException(404)
  return FileResponse('output/master/cases/'+sid+'.png')
def launch():
 start=int(os.environ.get('LAB_PORT','8767'))
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
 for port in range(start,start+100):
  url='http://127.0.0.1:'+str(port)
  sock=socket.socket()
  if hasattr(socket,'SO_EXCLUSIVEADDRUSE'):sock.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
  try:sock.bind(('127.0.0.1',port))
  except OSError:
   sock.close()
   try:
    if json.load(opener.open(url+'/health',timeout=.6)).get('workspace')==identity():print('已运行',url);return
   except Exception:pass
   continue
  print('GUI Intelligence Lab',url,flush=True)
  Path('.address').write_text(url)
  import uvicorn,app
  uvicorn.Server(uvicorn.Config(app.app,access_log=False)).run(sockets=[sock]);return
 raise RuntimeError('未找到可用端口')
if __name__=='__main__':launch()
