"""Restore open data and audited model files. Never execute downloaded installers."""
import argparse,hashlib,json,zipfile,subprocess
from pathlib import Path
def get(url,p,sha):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 if not p.exists():
  tmp=p.with_suffix(p.suffix+'.part')
  subprocess.run(['curl.exe','-fsSL','--retry','2','-C','-','--max-time','1200',url,'-o',str(tmp)],check=True)
  with tmp.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,p.name
  tmp.replace(p)
 with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha,p.name
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('--images',action='store_true');parser.add_argument('--goclick',action='store_true');parser.add_argument('--smol',action='store_true')
 args=parser.parse_args()
 if args.images:
  from v3_data import read,fetch,cache,download
  from fetch_web import BASE
  get(BASE+'screenspot_web_v2.json','.web/web.json','3e89e245d69f56a8e8f430917dc02f95b6fc36f8c8f2836c2cafe4dad10e823d')
  download()
  for r in read('output/v3/dataset-manifest.json'):
   assert hashlib.sha256((cache/r['source']).read_bytes()).hexdigest()==r['image_hash']
  print('202 independent images checked. V2 originals can be restored separately with fetch_web.py.')
 if args.goclick:
  for n,sha in json.loads(Path('docs/v3/click-files.json').read_text()).items():
   get('https://huggingface.co/HongxinLi/GoClick-Base/resolve/05633a495f9d2ce823372d0c7fd9b0b4bb67c6fa/'+n,'.weights/click/'+n,sha)
  print('GoClick Base pinned and verified')
 if args.smol:
  get('https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-win-cpu-x64.zip','.weights/llama.zip','6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f')
  if not Path('.weights/llama/llama-server.exe').exists():
   with zipfile.ZipFile('.weights/llama.zip') as archive:archive.extractall('.weights/llama')
  for prefix,sha in [('','2a31195d3769c0b0fd0a4906201666108834848db768af11de1d2cef7cd35e65'),('mmproj-','7e943f7c53f0382a6fc41b6ee0c2def63ba4fded9ab8ed039cc9e2ab905e0edd')]:
   n=prefix+'SmolVLM-256M-Instruct-Q8_0.gguf'
   get('https://huggingface.co/ggml-org/SmolVLM-256M-Instruct-GGUF/resolve/main/'+n,'.weights/'+n,sha)
  print('SmolVLM verified')
if __name__=='__main__':main()
