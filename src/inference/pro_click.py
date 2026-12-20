"""Windows opt-in for the audited GoClick worker. Keep immutable F32 weights in a shared read-only file mapping."""
import v3_engine as engine
from pathlib import Path
import os,json,hashlib,sys,mmap,math
from unittest.mock import patch

def shared(path,is_quantized=False):
 import torch
 f=Path(path)
 if f.resolve()!=Path('.weights/click/model.safetensors').resolve() or is_quantized:raise ValueError('unexpected model')
 with f.open('rb') as src:
  if hashlib.file_digest(src,'sha256').hexdigest()!=json.loads(Path('docs/v3/click-files.json').read_text())['model.safetensors']:raise ValueError('weight mismatch')
  data=mmap.mmap(src.fileno(),0,access=mmap.ACCESS_READ)
 n=int.from_bytes(data[:8],'little');items=json.loads(data[8:8+n]);state={}
 for k,t in items.items():
  if k=='__metadata__':continue
  start,end=t['data_offsets'];count=math.prod(t['shape'])
  if t['dtype']!='F32' or end-start!=4*count or start<0 or end+8+n>len(data):raise ValueError('wrong layout')
  state[k]=torch.frombuffer(data,dtype=torch.float32,count=count,offset=start+8+n).reshape(t['shape'])
 return state
if __name__=='__main__':
 if sys.argv[1:]!=['GoClick']:raise SystemExit('GoClick only')
 from transformers import modeling_utils
 with patch.object(modeling_utils,'load_state_dict',shared):engine.main()
