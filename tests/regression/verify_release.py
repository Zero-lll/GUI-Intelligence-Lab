"""Verify published bundles from an empty folder. Explicit path and digest checks before extracting."""
from pathlib import Path
import zipfile,json,sys,hashlib,tempfile,subprocess,os,socket,time,urllib.request
dist=Path('dist')
manifest=dict(line.split('  ')[::-1] for line in (dist/'SHA256SUMS.txt').read_text().splitlines())
def unpack(name,target):
 file=dist/(name+'.zip')
 assert hashlib.sha256(file.read_bytes()).hexdigest()==manifest[file.name]
 h=json.loads((dist/(name+'-manifest.json')).read_text())
 with zipfile.ZipFile(file) as z:
  assert sorted(h)==sorted(z.namelist()) and sum(i.file_size for i in z.infolist())<80*1024*1024
  for item in z.infolist():
   k=item.filename
   assert (target/k).resolve().is_relative_to(target.resolve()) and ':' not in k and '\\' not in k
   assert hashlib.sha256(z.read(k)).hexdigest()==h[k]
   z.extract(item,target)
 print('PASS',name,len(h),'paths, size, archive and per-file SHA-256',flush=True)
def check():
 with tempfile.TemporaryDirectory(prefix='工作台 核验 ') as tmp:
  folder=Path(tmp)/'工程副本';site=Path(tmp)/'公开体验'
  unpack('GUI-Lab-Local',folder);unpack('GUI-Lab-Pages',site)
  run=lambda args,cwd=folder:subprocess.run([sys.executable,*args],cwd=cwd,check=True)
  run(['pro_tests.py']);run(['pro_browser.py',(site/'index.html').as_uri()]);run(['selfcheck.py']);run(['rescore.py']);run(['master_report.py','all'])
  assert json.loads((folder/'output/master/report.json').read_bytes())==json.loads(Path('output/master/report.json').read_bytes())
  print('PASS recompute with no images and no model')
  run(['master_browser.py',(site/'index.html').as_uri()])
  with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
  proc=subprocess.Popen([sys.executable,'-u','v3_clean.py','serve'],env={**os.environ,'LAB_PORT':str(port),'LAB_STATE':'state'},cwd=folder,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
  try:
   while True:
    line=proc.stdout.readline()
    if not line:raise RuntimeError('No local service')
    if b'READY' in line:break
   run(['pro_browser.py',f'http://127.0.0.1:{port}/']);run(['master_browser.py','package',f'http://127.0.0.1:{port}/'])
  finally:
   if proc.poll()==None:proc.communicate(b'\n',timeout=60)
   assert proc.returncode==0
 print('PASS clean ZIP round trip')
if __name__=='__main__':check()
