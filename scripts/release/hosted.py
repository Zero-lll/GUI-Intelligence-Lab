"""Build the Pages edition from the standalone release plus local WebAssembly assets."""
from pathlib import Path
from hashlib import sha256
import json,shutil,base64
def split_pictures(src,site):
 # Only Pages can resolve separate files. Keep standalone releases self-contained.
 head,marker,tail=src.partition('window.PICTURES=')
 if not marker:raise ValueError('missing picture registry')
 pictures,end=json.JSONDecoder().raw_decode(tail)
 folder=site/'history'
 folder.mkdir(exist_ok=True)
 for key,uri in pictures.items():
  prefix,encoded=uri.split(',',1)
  if prefix!='data:image/png;base64':raise ValueError('unexpected archive format')
  raw=base64.b64decode(encoded,validate=True)
  path=folder/(sha256(raw).hexdigest()+'.png')
  path.write_bytes(raw)
  pictures[key]=path.relative_to(site).as_posix()
 return head+marker+json.dumps(pictures,separators=(',',':'))+tail[end:]

def build():
 site=Path('dist/hosted')
 site.mkdir(parents=True,exist_ok=True)
 src=Path('dist/pages/index.html').read_text('utf8')
 start=' function experiment(root,sets,state,host)'
 end=' function present(node,groups,drill=false,extra=[])'
 renderer=Path('bank/pro.js').read_text('utf8')
 from report_sample import build_sample
 src=src[:src.index(start)]+renderer[renderer.index(start):renderer.index(end)]+src[src.index(end):]
 entry=" if(page==='datasets')datasets()"
 assert src.count(entry)==1
 from hosted_bank import export
 data=json.dumps(export(site),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
 build_sample(site,renderer[renderer.index(start):renderer.index(end)])
 src=src.replace(entry,Path('bank/online.js').read_text('utf-8-sig').replace('/*PUBLIC_BANK*/[]',data)+'\n'+entry)
 src=src.replace("script-src 'unsafe-inline'", "script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'").replace("connect-src 'none'", "connect-src 'self' https://puny-constrictor-d4e04ky41bdc5c3-1564168487.ap-shanghai.app.tcloudbase.com/gui-lab-live; worker-src 'self'").replace("img-src data:", "img-src 'self' data: blob:")
 src=src.replace("link('compare','能力矩阵')","link('compare/examples','能力矩阵')")
 src=src.replace('GUI Intelligence Lab · 只读体验','GUI Intelligence Lab · 在线实测').replace('静态展示 · 运行队列仅在本地工作台可用','历史复验 · 与浏览器现场识别分开计分').replace("route('examples')","route('compare/examples')")
 (site/'vlm').mkdir(exist_ok=True)
 for n,h in json.loads(Path('browser-vlm/manifest.json').read_text('utf8')).items():
  srcfile=Path('browser-vlm')/n
  assert srcfile.name==n and sha256(srcfile.read_bytes()).hexdigest()==h
  shutil.copyfile(srcfile,site/'vlm'/n)
 shutil.copyfile('bank/vision.js',site/'vlm/vision.js')
 src=split_pictures(src,site)
 # Warm only the public gateway origin. No evaluation, budget or user data.
 origin=src.split("remote31='",1)[1].split('/gui-lab-live',1)[0]
 assert origin.startswith('https://') and origin.endswith('.tcloudbase.com') and len(origin)<150
 src=src.replace('<title>',f'<link rel="dns-prefetch" href="{origin}"><link rel="preconnect" href="{origin}" crossorigin><title>',1)
 (site/'index.html').write_text(src,'utf8',newline='\n')
 shutil.copyfile('browser-ocr/manifest.json',site/'manifest.json')
 for n,expected in json.loads(Path('browser-ocr/manifest.json').read_text('utf8')).items():
  assert Path(n).name==n
  p=Path('browser-ocr')/n
  assert sha256(p.read_bytes()).hexdigest()==expected
  (site/p.parent).mkdir(exist_ok=True)
  shutil.copyfile(p,site/p)
if __name__=='__main__':build()

