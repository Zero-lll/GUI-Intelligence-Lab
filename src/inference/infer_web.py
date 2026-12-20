"""Local inference only. Frozen inputs contain no boxes or answers."""
import base64,json,time,hashlib,sys,urllib.request as url,re,io
from pathlib import Path
from PIL import Image
root=Path('.web')
template='Locate the UI element in this screenshot for this instruction: {}. Give its center point as [x,y]. Coordinates are normalized from 0 to 1000, from the top left to the bottom right. Output only the point.'
grammar=r'''root ::= "[" num "," num "]"
num ::= "1000" | [1-9] [0-9] [0-9] | [1-9] [0-9] | [0-9]'''
def vision(img,instruction):
 im=Image.open(io.BytesIO(img)).convert('RGB')
 im.thumbnail((1024,1024),Image.Resampling.LANCZOS)
 stream=io.BytesIO();im.save(stream,format='PNG')
 data='data:image/png;base64,'+base64.b64encode(stream.getvalue()).decode()
 body=dict(model='SmolVLM-256M',messages=[dict(role='user',content=[dict(type='image_url',image_url=dict(url=data)),dict(type='text',text=template.format(instruction))])],temperature=0,max_tokens=24,seed=42,grammar=grammar,stream=False)
 req=url.Request('http://127.0.0.1:18766/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 res=json.load(url.build_opener(url.ProxyHandler({})).open(req,timeout=120))
 raw=res['choices'][0]['message']['content']
 try:pt=json.loads(raw)
 except ValueError:pt=None
 return dict(raw=raw,point=pt,usage=res['usage'],sent_size=im.size,finish=res['choices'][0]['finish_reason'])
def words(s):
 return set(re.findall('[a-z0-9]+',s.lower()))-set('my the it i a on with to of this by for in an click show view open check enter change choose switch go get icon button'.split())
def ocr(img,instruction):
 lines,_=engine(img)
 target=words(instruction)
 best=0;pt=None
 w,h=Image.open(io.BytesIO(img)).size
 for box,text,conf in lines or []:
  terms=words(text)
  sim=len(target&terms)/max(1,len(target|terms))*float(conf)
  if sim>best:
   best=sim
   pt=[round(sum(z)/4*1000/(length-1),4) for z,length in zip(zip(*box),(w,h))]
 return dict(point=pt,raw=lines or [],similarity=best)
def main():
 global engine
 mode=sys.argv[1]
 assert mode in ('ocr','vlm')
 out=root/mode;out.mkdir(exist_ok=True)
 if mode=='ocr':
  from rapidocr_onnxruntime import RapidOCR
  engine=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1)
 if 'pilot' in sys.argv:
  print(vision(Path('output/pilot0.png').read_bytes(),'request refund on the second row'));return
 for line in json.loads((root/'input.json').read_text(encoding='utf8')):
  file=out/(line['id']+'.json')
  img=(root/(line['id']+'.png')).read_bytes()
  assert hashlib.sha256(img).hexdigest()==line['sha']
  fingerprint=hashlib.sha256(Path(__file__).read_bytes()+json.dumps(line).encode()).hexdigest()
  if file.exists():
   assert json.loads(file.read_text(encoding='utf8'))['fingerprint']==fingerprint
   continue
  start=time.perf_counter()
  res=(vision if mode=='vlm' else ocr)(img,line['instruction'])
  res.update(fingerprint=fingerprint,ms=round(1000*(time.perf_counter()-start),2),id=line['id'],timestamp=time.time(),model=mode)
  tmp=file.with_suffix('.tmp');tmp.write_text(json.dumps(res,ensure_ascii=False),encoding='utf8');tmp.replace(file)
  print(line['id'],res['point'],res['ms'],flush=True)
if __name__=='__main__':main()
