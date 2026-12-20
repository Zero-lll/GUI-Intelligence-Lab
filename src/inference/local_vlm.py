import json,base64,io,subprocess,urllib.request as u,time,socket,hashlib,os,sys
from pathlib import Path
from PIL import Image
from infer_web import grammar,template
from contextlib import contextmanager
@contextmanager
def server(liquid=False):
 prefix=Path('.weights')
 assert hashlib.sha256((prefix/'llama.zip').read_bytes()).hexdigest()=='6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f'
 name='SmolVLM-256M-Instruct-Q8_0.gguf'
 projector='mmproj-'+name
 if liquid:
  files=json.loads(Path('docs/pro/weights.json').read_text())['files']
  name,projector=files
  for file,h in files.items():
   with (prefix/file).open('rb') as stream:
    if hashlib.file_digest(stream,'sha256').hexdigest()!=h:raise ValueError('模型哈希不符')
 with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
 args=[str(prefix/'llama/llama-server.exe'),'-m',str(prefix/name),'--mmproj',str(prefix/projector),'--host','127.0.0.1','--port',str(port),'-ngl','0','-c','3072' if liquid else '2048','-t','3','-np','1','--alias','liquid' if liquid else 'SmolVLM-256M']
 proc=subprocess.Popen(args,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 try:
  for _ in range(90):
   if proc.poll()!=None:raise RuntimeError('llama exited')
   try:
    with u.build_opener(u.ProxyHandler({})).open(f'http://127.0.0.1:{port}/health',timeout=2):break
   except OSError:time.sleep(.5)
  yield port
 finally:
  proc.terminate();proc.wait(10)
def ask(port,path,prompt,fmt='',limit=32,size=1024,timeout=150,alias='SmolVLM-256M'):
 msg=[];start=time.perf_counter()
 if path:
  im=Image.open(path).convert('RGB');im.thumbnail((size,size),Image.Resampling.LANCZOS)
  buf=io.BytesIO();im.save(buf,format='PNG')
  msg.append(dict(type='image_url',image_url=dict(url='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())))
 msg.append(dict(type='text',text=prompt))
 params=dict(model=alias,messages=[dict(role='user',content=msg)],temperature=0,seed=42,max_tokens=limit,stream=False)
 if fmt:params['grammar']=fmt
 req=u.Request(f'http://127.0.0.1:{port}/v1/chat/completions',data=json.dumps(params).encode(),headers={'Content-Type':'application/json'})
 r=json.load(u.build_opener(u.ProxyHandler({})).open(req,timeout=timeout))
 return dict(prompt=prompt,raw=r['choices'][0]['message']['content'],usage=r['usage'],ms=round((time.perf_counter()-start)*1000,2),sent=im.size if path else None)
if __name__=='__main__':
 rows=json.loads(Path('bank/real.json').read_text(encoding='utf8'))['rows'][::4]
 file=Path('output/v3/diagnosis-results.json')
 log=json.loads(file.read_text()) if file.exists() else []
 with server() as port:
  for i,r in enumerate(rows):
   ins=r['instruction'];p=template.format(ins)
   if not any(x['id']==r['id'] for x in log):log.append(dict(id=r['id'],arm='V2',raw=r['vlm']['raw'],usage=r['vlm']['usage'],ms=r['vlm']['ms']))
   for arm,prompt,img,g in [('no_image',p,None,grammar),('shuffle',p,rows[(i+1)%8],grammar),('free','Where is the element to '+ins+'? Return [x,y] from 0 to 1000.',r,''),('pixel','Locate '+ins+' in the 1024x576 image in pixels. Return JSON {"x":number,"y":number}.',r,''),('unit','Give the point for '+ins+' as fractions from 0 to 1. Only [x,y].',r,''),('describe','Describe the page, read the first visible heading, then say whether this is present: '+ins,r,'')]:
    if i>=2 and arm in ('pixel','unit','describe'):continue
    if any(t['arm']==arm and t['id']==r['id'] for t in log):continue
    res=ask(port,Path('bank/local',img['id']+'.png') if img else None,prompt,g)
    log.append(dict(id=r['id'],arm=arm,image=img['id'] if img else None,**res))
    file.write_text(json.dumps(log,indent=1))
    print(r['id'],arm,res['raw'][:28],flush=True)

