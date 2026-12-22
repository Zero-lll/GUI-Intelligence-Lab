"""Deterministic two-package release from explicit allow lists."""
from master_run import *
import base64,zipfile,re,shutil
dist=Path('dist')
site=dist/'pages'
def atomic(f,b):
 f.parent.mkdir(parents=True,exist_ok=True);tmp=f.with_suffix('.writing');tmp.write_bytes(b);os.replace(tmp,f)
def pages():
 from pro_report import checkpoint,catalogue,summary,banks,dims
 pro=checkpoint()
 assert pro==read('output/pro/archive.json')
 pro['models']=catalogue(Path('.v3/empty-release-directory'))
 pro['dims']=dims
 for k,r in pro['models'].items():
  hist=[v['id'] for v in pro['runs'] if v['model']==k]
  r.update(url='',ready=False,credentials=False,history=hist,last='2026-12-20' if hist else None,visual=bool(hist),reason='只读')
 d=read(root/'report.json');pictures={}
 kept={i for r in pro['runs'] for i in r['ids']}
 bank=banks(Path('.v3/empty-release-directory'))
 pro['pages']=summary({i:bank[i] for i in sorted(kept)})
 pro['catalog']=read('docs/pro/catalog.json')
 for i in sorted(kept):
  assert re.fullmatch('N[0-7][567][01]x?',i)
  f=Path('output/pro/pages',i+'.png')
  assert digest(f)==bank[i]['sha']
  pictures[i]='data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode()
 for group in ('history','holdout'):
  for j,r in enumerate(d[group]['rows']):
   r['id']=group[:2].upper()+str(j+1).zfill(3)
   for k in ('site','width'):r.pop(k)
 allow={r['sample_id']:r for r in read(root/'cases.json') if r['split']!='Dev'}
 assert digest(root/'cases.json')==read(root/'business-lock.json')['output/master/cases.json']
 for r in d['cases']:
  i=r['id'];assert re.fullmatch('(Pair|Swap|Similar|Icons|Safe)[0-6][0-5](A|B|point|not_found|ambiguous|disabled)',i)
  f=root/'cases'/(i+'.png')
  assert digest(f)==allow[i]['image_hash'] and r['question']==allow[i]['instruction']
  pictures[i]='data:image/png;base64,'+base64.b64encode(f.read_bytes()).decode()
  for v in [r['base'],r['policy']]:
   if v and v.get('raw') and len(v['raw'])>1000:raise ValueError('Unexpected raw field')
 def js(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
 ui=Path('bank/pro.js').read_text(encoding='utf8')
 ui=ui[:ui.index(' async function latest23()')]+ui[ui.index(' function matrix()'):]
 html="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'"><title>GUI Intelligence Lab · 只读体验</title><style>body{margin:0 auto;background:#f4f7fa;padding:clamp(12px,3vw,36px);max-width:1220px}.brand{font:bold 16px system-ui;color:#15374a;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:18px}.brand span{font-size:13px;color:#527083}
 """+Path('bank/lab.css').read_text(encoding='utf8')+Path('bank/pro.css').read_text(encoding='utf8')+ 'body.reading{background:#f9f8f2} .brand{display:none}'+"""</style><div class="brand">◩　GUI Intelligence Lab <span>实验快照 · 只读 · 无外部请求</span></div><main id="app"></main><script>window.PICTURES="""+js(pictures)+';window.PRO='+js(pro)+';' +ui+';window.RESULTS='+js(d)+';'+Path('bank/studio.js').read_text(encoding='utf8')+"""
 function show(){studio(document.getElementById('app'),location.hash.split('/')[1]||'',false);scrollTo(0,0)}
 addEventListener('hashchange',show);show()</script></html>"""
 assert not any(x in html for x in ['127.0.0.1','localhost','/lab/','fetch(','XMLHttpRequest','/api/','/case/','file:///','web_tpgtas','D:\\','API_KEY','http://','https://'])
 f=site/'index.html';atomic(f,html.encode());return {'index.html':f.read_bytes()}
def local():
 names="""README.md STATUS.md .env.example index.html start.cmd requirements.txt click-requirements.txt vision-requirements.txt
 app anchor commercial fetch_web generate infer_web local_vlm master_cases master_chain master_live master_report master_run master_tests mock release rescore verify_release route_probe restore_v3 score run_v3 v3_analyze v3_api v3_batch v3_browser v3_checks v3_clean v3_controls v3_data v3_engine v3_publish v3_qa_test v3_score v3_store v3_trials master_browser selfcheck preview browser_test real_test
 bank/index.json bank/experiments.json bank/real.json bank/real.js bank/v3.js bank/v3.css bank/version bank/lab.css bank/studio.js bank/results.js
 docs/Apache-2.0.txt docs/real.md docs/v3/click-files.json docs/v3/contribution.md docs/v3/reproduce.md docs/v3/dataset-card.md docs/v3/analysis.sql docs/v3/benchmark.md docs/v3/evaluation-protocol.md docs/v3/model-selection.md
 docs/product/brief.md docs/engineering/operations.md docs/engineering/pages.yml.example docs/evaluation/protocol.md docs/evaluation/metrics.sql docs/evaluation/results.md docs/evaluation/web.txt docs/evaluation/business.txt docs/portfolio/demo.md docs/qa/acceptance.md docs/qa/summary.txt
 output/v3/controls.json output/v3/dataset-manifest.json output/v3/dom.json output/v3/features.json output/v3/runs.json output/v3/paired.json output/v3/scores.csv output/v3/diagnosis-results.json output/v3/data-quality.csv output/v3/sql-results.json output/v3/resource-profile.json""".split()
 names=[i if '.' in i or '/' in i else i+'.py' for i in names]+['bank/P%02d.png'%i for i in range(1,31)]
 names+=['output/master/'+i+'.json' for i in 'route-probe freeze business-lock cases report metrics runs pilot Dev-GoClick Dev-RapidOCR Business-GoClick Business-RapidOCR E10-GoClick E10-RapidOCR E11-GoClick E11-RapidOCR'.split()]
 names+=['output/master/cases/'+r['sample_id']+'.png' for r in read(root/'cases.json')]
 names+=['docs/portfolio/'+s+'.png' for s in ['home','study','pair','choose','mobile','local']]
 names+=['audit.py','check.py','models.example.json','ability_check.py','element_limit_check.py','workbench_check.py','docs/pro/catalog.json','docs/pro/start26.png','docs/pro/board26.png','docs/pro/report26.png','docs/pro/workflow26.md']
 names+=['docs/pro/webclick.md','webclick_check.py','public_web.py','webclick_import.py','pro_elements.py','elements_browser.py','docs/pro/elements.json','docs/pro/web-scenes.md','backup_sites.py','collect_sites.py','review_sites.py','scene_check.py','site_pool.txt','bank/holdout.js','bank/sites.js','workflow_browser.py','report_browser.py','docs/pro/chart7.png','docs/pro/sites.json','survey_browser.py','Claude-Setup.ps1','bank/pro.css','bank/pro.js']+['pro_'+k+'.py' for k in 'ab api bank click registry data engine report score browser tests perf'.split()]+['restore_pro.py']
 names+=['output/pro/'+k+'.json' for k in 'archive suite protocol ab failed-ab failed-pilot trial-RapidOCR trial-GoClick trial-SmolVLM trial-LFM2.5-VL'.split()]
 for p in read('output/pro/suite.json')['pages']:
  f='output/pro/pages/'+p['id']+'.png';assert digest(Path(f))==p['sha'];names.append(f)
 names+=['docs/pro/'+k for k in 'protocol.md weights.json guide.md findings.md qa.md perf.json graphs6.png phone6.png home.png setup.png report.png proof.png mobile.png compare.png'.split()]
 names+=['report_sample.py','measure.py','review.py','docs/pro/requests35.json','docs/pro/five-models.json','docs/pro/v36/W196.json','server/gui-lab-live/pages.json']
 result={}
 for name in names:
  p=Path(name)
  assert p.resolve().is_relative_to(Path.cwd()) and not p.is_symlink()
  if re.fullmatch('output/master/E1.*json',name):
   d=read(name)
   for r in d.values():r.pop('lines',None)
   result[name]=json.dumps(d,ensure_ascii=False).encode()
  else:result[name]=p.read_bytes()
 return result
def pack(label,files):
 z=dist/(label+'.zip');temp=z.with_suffix('.partial')
 manifest={k:hashlib.sha256(v).hexdigest() for k,v in sorted(files.items())}
 atomic(dist/(label+'-manifest.json'),json.dumps(manifest,indent=2).encode())
 with zipfile.ZipFile(temp,'w') as f:
  for k,v in sorted(files.items()):
   assert '..' not in k and not Path(k).is_absolute() and not k.startswith(('.','/')) or k=='.env.example'
   assert not re.search(r'\.(db|sqlite|map|safetensors|gguf|log)$|^(state|bank/local)/|^models.json$',k)
   if not k.endswith('.png'):
    s=v.decode('utf-8-sig')
    found=re.search(r'(?i)[A-Z]:[\\/](?:Users|ai作品集)|sk-[A-Za-z0-9_-]{24,}|AIza[\w-]{30,}|github_pat_\w{20,}|LOCAL_SENTINEL_[a-f0-9]+',s)
    if found:raise ValueError('sensitive pattern in '+k)
   f.writestr(zipfile.ZipInfo(k),v,compress_type=zipfile.ZIP_DEFLATED)
 with zipfile.ZipFile(temp) as f:
  assert f.testzip() is None and sorted(f.namelist())==sorted(files)
  assert all(hashlib.sha256(f.read(k)).hexdigest()==h for k,h in manifest.items())
 os.replace(temp,z);print(z,len(files),z.stat().st_size,digest(z))
 return digest(z)+'  '+z.name
if __name__=='__main__':
 a=pack('GUI-Lab-Pages',pages())
 if 'pages' not in sys.argv:
  b=pack('GUI-Lab-Local',local())
  atomic(dist/'SHA256SUMS.txt',(a+'\n'+b+'\n').encode())
