from v3_batch import *
def hints(d):
 lines=sorted(d.get('lines',[]),key=lambda l:l[2],reverse=True)[:12]
 return ' Visible OCR: '+' | '.join(l[1][:32] for l in lines)
def trials():
 devs=dev()[:12];web=read('output/v3/dataset-manifest.json')[:100]
 with contextlib.closing(Worker('GoClick')) as wk:
  def query(r,scheme='标准',extra=''):
   t=payload(r,scheme,960,extra)
   res,cached=wk.run(t)
   print(r['split'],r['sample_id'],scheme,bool(extra),res.get('point'),res.get('ms'),res.get('peak_mb'),cached,flush=True)
   assert not res.get('error')
  for r in devs:query(r)
  for r in web[:12]:query(r)
  for r in read('output/v3/controls.json'):query(r)
  for r in devs[:4]:query(r,'意图')
  for r in web[:12]:
   path=Path('.v3/cache',key('RapidOCR',payload(r,'标准',960))+'.json')
   if path.exists():query(r,extra=hints(read(path)))
  for r in web[12:]:query(r)
if __name__=='__main__':trials()
