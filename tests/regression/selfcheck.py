from master_run import *
import importlib.util,shutil
print('Python',sys.version.split()[0],'free GiB',shutil.disk_usage('.').free//2**30)
for m in ['evalscope','fastapi','uvicorn','httpx2','playwright']:
 print(m,bool(importlib.util.find_spec(m)))
for f in ['bank/index.json','bank/results.js','output/master/report.json','output/v3/runs.json','output/master/cases.json']:
 assert Path(f).is_file(),f
for k,v in read(root/'freeze.json')['files'].items():assert digest(k)==v,k
for k,v in read(root/'business-lock.json').items():assert digest(k)==v,k
print('Verified evidence. Available images:',sum(image(r).exists() for r in read('output/v3/dataset-manifest.json')))
for f in ['.vision/Scripts/python.exe','.click/Scripts/python.exe','.weights/click/model.safetensors','.weights/llama/llama-server.exe']:
 print(f,Path(f).is_file())
print('No inference requested')
