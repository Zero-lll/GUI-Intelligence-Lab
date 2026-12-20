"""Standalone local inference workers. stdin is a whitelist of image + question."""
import os,sys,json,io,re,time,hashlib,contextlib,traceback,ctypes
from pathlib import Path
from PIL import Image
from infer_web import template,grammar,words
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',HF_MODULES_CACHE=str(Path('.v3/modules').resolve()))
def peak():
 class P(ctypes.Structure):
  _fields_=[('size',ctypes.c_ulong),('faults',ctypes.c_ulong),('peak',ctypes.c_size_t),('other',ctypes.c_size_t*12)]
 p=P();p.size=ctypes.sizeof(p)
 ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(p),p.size)
 return round(p.peak/1048576,1)
def point(raw):
 try:
  p=json.loads(raw)
  if isinstance(p,dict):p=p.get('point')
  if isinstance(p,list) and len(p)==2 and all(type(n) in [float,int] and 0<=n<=1000 for n in p):return p
 except (ValueError,TypeError):pass
def match(lines,instruction,size,fuzzy=False):
 from difflib import SequenceMatcher
 target=words(instruction);best=0;pt=None
 for box,text,conf in lines:
  terms=words(text)
  sim=len(target&terms)/max(1,len(target|terms))*float(conf)
  if fuzzy and terms and target:
   sim=max(sim,SequenceMatcher(None,' '.join(sorted(target)),' '.join(sorted(terms))).ratio()*float(conf)*.72)
  if sim>best:
   best=sim;pt=[round(sum(z)/4*1000/(n-1),4) for z,n in zip(zip(*box),size)]
 return dict(point=pt,similarity=best,regions=len(lines))
def get_engine(model,stack):
 if model=='GoClick':
  import torch
  from transformers import AutoModelForCausalLM,AutoProcessor
  torch.set_num_threads(3);torch.set_num_interop_threads(1)
  path=str(Path('.weights/click').resolve())
  for name,sha in json.loads(Path('docs/v3/click-files.json').read_text()).items():
   with open(Path(path,name),'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
  processor=AutoProcessor.from_pretrained(path,trust_remote_code=True,local_files_only=True)
  net=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,trust_remote_code=True,use_safetensors=True,low_cpu_mem_usage=True,torch_dtype=torch.float32).eval()
  def infer(path,instruction,scheme,side,extra):
   image=Image.open(path).convert('RGB')
   prompt=('Where is the '+instruction+' element? (Output the center coordinates of the target)' if scheme=='标准' else 'I want to '+instruction+'. Please locate the target element I should interact with. (Output the center coordinates of the target)')+extra
   with torch.inference_mode():
    features=processor(images=image,text=prompt,return_tensors='pt',do_resize=True)
    ready=time.perf_counter()
    output=net.generate(**features,do_sample=False,num_beams=1,max_new_tokens=16,use_cache=True)
   end=time.perf_counter()
   raw=processor.tokenizer.batch_decode(output,skip_special_tokens=False)[0]
   found=re.findall(r'<loc_(\d+)>,?\s*<loc_(\d+)>',raw)
   return dict(_times=(ready,end),point=list(map(int,found[0])) if len(found)==1 else None,raw=raw,prompt=prompt,tokens=len(output[0]))
 elif model=='RapidOCR':
  from rapidocr_onnxruntime import RapidOCR
  engine=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1)
  def infer(path,instruction,scheme,side,extra):
   im=Image.open(path).convert('RGB');im.thumbnail((side,side),Image.Resampling.LANCZOS)
   buf=io.BytesIO();im.save(buf,format='PNG')
   ready=time.perf_counter()
   lines,_=engine(buf.getvalue());lines=lines or []
   return dict(_times=(ready,time.perf_counter()),**match(lines,instruction,im.size),lines=lines,size=im.size,raw='OCR')
 elif model=='SmolVLM':
  from local_vlm import server,ask
  port=stack.enter_context(server())
  def infer(path,instruction,scheme,side,extra):
   if scheme=='问答':return ask(port,path,instruction+extra,'root ::= [AB] [AB] [AB] [AB] [AB]',14)
   prompt=template.format(instruction) if scheme=='标准' else 'Locate '+instruction+'. Return [x,y] in 0 to 1000.'
   ans=ask(port,path,prompt+extra,grammar,24,side)
   return dict(**ans,point=point(ans['raw']))
 else:raise ValueError('unsupported')
 return infer
def main():
 channel=sys.stdout
 with contextlib.redirect_stdout(sys.stderr),contextlib.ExitStack() as stack:
  infer=get_engine(sys.argv[1],stack)
  for line in sys.stdin:
   task=json.loads(line);start=time.perf_counter()
   try:
    assert set(task)=={'path','instruction','scheme','side','extra','sha'}
    path=Path(task.pop('path'))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==task.pop('sha')
    result=infer(path,**task)
    if '_times' in result:
     a,b=result.pop('_times')
     result.update(pre_ms=round(1000*(a-start),2),infer_ms=round(1000*(b-a),2),post_ms=round(1000*(time.perf_counter()-b),2))
    result.update(ms=round(1000*(time.perf_counter()-start),2),peak_mb=peak())
   except Exception as e:traceback.print_exc();result={'error':type(e).__name__}
   print(json.dumps(result),file=channel,flush=True)
if __name__=='__main__':main()


