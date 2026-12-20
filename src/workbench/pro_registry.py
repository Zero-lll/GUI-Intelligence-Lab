"""Static model cards plus server-managed endpoint profiles. No HTTP client accepts a URL from the browser."""
from pro_engine import *
from v3_store import connect
import base64,urllib.parse,urllib.request,datetime
from fastapi import HTTPException
from commercial import providers,ledger,reserve
cloud={**providers,'claude':('https://api.anthropic.com/v1','claude-haiku-4-5-20251001','ANTHROPIC_API_KEY'),'qwen':('https://dashscope.aliyuncs.com/compatible-mode/v1','qwen3-vl-plus','DASHSCOPE_API_KEY'),'glm':('https://open.bigmodel.cn/api/paas/v4','glm-4.6v-flash','ZHIPU_API_KEY')}
anthropic_ids={'claude','claude_opus','claude_sonnet'}
for name in ('opus','sonnet'):
 cloud['claude_'+name]=(cloud['claude'][0],'claude-'+name+'-5-5',cloud['claude'][2])
hf='https://huggingface.co/'
cards=[
 ('GoClick','ZJULiHongxin','GUI 专项','MIT','约 2 GB 工作集','https://github.com/ZJULiHongxin/GoClick'),
 ('RapidOCR','RapidAI','OCR 基线','Apache 2.0','约 0.3 GB 工作集','https://github.com/RapidAI/RapidOCR'),
 ('SmolVLM','Hugging Face','通用视觉','Apache 2.0','256M · CPU',hf+'HuggingFaceTB/SmolVLM-256M-Instruct'),
 (liquid,'Liquid AI','通用视觉','LFM 1.0 · 开放权重','CPU · 文件 332 MB',hf+'LiquidAI/LFM2.5-VL-450M-GGUF'),
 ('openai','OpenAI','通用视觉','商业','USD 0.40 / 1.60','https://platform.openai.com/docs/models/gpt-4.1-mini'),
 ('google','Google','通用视觉','商业','USD 0.30 / 2.50','https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite'),
 ('claude','Anthropic','通用视觉','商业','USD 1 / 5','https://platform.claude.com/docs/en/about-claude/pricing'),
 ('claude_opus','Anthropic','通用视觉','商业','USD 4 / 20','https://platform.claude.com/docs/en/about-claude/models/overview'),
 ('claude_sonnet','Anthropic','通用视觉','商业','USD 2 / 10','https://platform.claude.com/docs/en/about-claude/models/overview'),
 ('qwen','阿里云百炼','通用视觉','商业','按区域和档位，待核价','https://help.aliyun.com/zh/model-studio/model-pricing'),
 ('glm','智谱','通用视觉','商业','Flash 免费标称，需授权','https://docs.bigmodel.cn/cn/guide/models/vlm/glm-4.6v'),
 ('InternVL3_5-1B','OpenGVLab','通用视觉','开放权重','1B · 服务自备',hf+'OpenGVLab/InternVL3_5-1B'),
 ('MiniCPM-V-4_5','OpenBMB','通用视觉','开放权重','8B · 服务自备',hf+'openbmb/MiniCPM-V-4_5'),
 ('UI-TARS-1.5-7B','ByteDance','GUI 专项','开放权重','7B · 服务自备',hf+'ByteDance-Seed/UI-TARS-1.5-7B')]
def extra(home):
 f=home/'endpoints.json';d=read(f) if f.exists() else {}
 return {k:v for k,v in d.items() if re.fullmatch(r'local_[a-z0-9_]{1,32}',k) and re.fullmatch(r'http://127\.0\.0\.1:[1-9][0-9]{3,4}/v1',v.get('base','')) and v.get('allow')}
def enabled(m):
 req={'GoClick':['.click/Scripts/python.exe','.weights/click/model.safetensors'],'RapidOCR':['.vision/Scripts/python.exe'],'SmolVLM':['.weights/llama/llama-server.exe','.weights/SmolVLM-256M-Instruct-Q8_0.gguf','.weights/mmproj-SmolVLM-256M-Instruct-Q8_0.gguf'],liquid:['.weights/llama/llama-server.exe',*['.weights/'+k for k in read('docs/pro/weights.json')['files']]]}
 return all(Path(k).is_file() for k in req[m])
def auth_state(k):
 _,m,env=cloud[k]
 values=[os.getenv('LAB_'+x,'0') for x in ('QUOTE','TASK','BATCH','TOTAL','COUNT')]
 return bool(os.getenv(env)),bool(os.getenv(env) and os.getenv('LAB_ALLOW')==m and os.getenv('LAB_ASSETS')=='pro-synthetic-dev' and ledger.is_file() and all(s.isascii() and s.isdigit() and 0<int(s)<=10**12 for s in values))
def catalogue(home):
 changes=read(home/'profiles.json') if (home/'profiles.json').exists() else {}
 profiles=extra(home);result={}
 for m,vendor,kind,license,info,url in cards:
  local=m in revs;provider=m in cloud;key,ok=auth_state(m) if provider else (False,local and enabled(m))
  rev=cloud[m][1] if provider else revs.get(m,m)
  result[m]=dict(id=m,model=rev if provider else m,rev=rev,vendor=vendor,kind=kind,license=license,resource='云端' if provider else info,price=info if provider else ('外部 API 费 0' if local else '未知'),url=url,adapter='原生' if local else ('Messages' if m in anthropic_ids else 'OpenAI 兼容') if provider else None,cloud=provider,credentials=key,ready=ok,dims=loc if m in ('GoClick','RapidOCR') else dims,reason='' if ok else '需恢复模型' if local else '凭据或预算未授权' if provider else '仅收录 · 需托管后注册',format='PNG',asof='2026-12-20')
 for k,v in changes.items():
  if k in result:result[k].update(disabled=v.get('disabled',False))
  else:
   profile=profiles.get(v['endpoint'],{})
   ok=v['model'] in profile.get('allow',[])
   result[k]=dict(**v,id=k,adapter='OpenAI 兼容',kind='通用视觉',license='自定义',cloud=False,credentials=False,resource='本机服务',price='外部 API 费 0',url='',ready=ok,dims=dims,reason='' if ok else '未获本机服务白名单授权',format='PNG',asof=v['updated'])
 for r in result.values():
  if r.get('disabled'):r.update(ready=False,reason='已禁用')
 return result
def edit(home,x):
 f=home/'profiles.json';old=read(f) if f.exists() else {};key=x.get('key')
 if not isinstance(key,str) or (key not in dict((a[0],1) for a in cards) and not re.fullmatch('user_[a-zA-Z0-9_-]{1,36}',key)):raise ValueError('标识应为 user_ 加英文或数字')
 if x['action']=='save':
  if not key.startswith('user_'):raise ValueError('内置型号请注册新版本')
  for field in ['model','rev','endpoint']:
   if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:/-]{0,95}',x.get(field,'')) or '://' in x[field] or x[field].startswith('sk-'):raise ValueError('配置字段非法')
  old[key]=dict(model=x['model'],rev=x['rev'],endpoint=x['endpoint'],vendor=x['endpoint'],updated=datetime.date.today().isoformat())
 elif x['action']=='remove':old.pop(key,None)
 elif x['action']=='toggle':
  if key not in catalogue(home):raise ValueError('模型不存在')
  row=old.setdefault(key,{});row['disabled']=not row.get('disabled')
 else:raise ValueError('操作错误')
 save(f,old)
def search(home,source,q):
 if not re.fullmatch(r'[A-Za-z0-9._/-]{1,64}',q):raise ValueError('请用英文型号搜索')
 hdr={};needle=q.lower();q=urllib.parse.quote(q,safe='')
 if source=='hf':url='https://huggingface.co/api/models?pipeline_tag=image-text-to-text&limit=15&search='+q
 elif source=='ms':url='https://modelscope.cn/openapi/v1/models?page_number=1&page_size=15&search='+q
 else:
  if source in cloud:
   base,_,env=cloud[source]
   if os.getenv('LAB_CATALOG')!=source or not os.getenv(env):raise ValueError('目录同步未授权；使用离线目录')
   hdr={'x-api-key':os.environ[env],'anthropic-version':'2023-06-01'} if source in anthropic_ids else {'Authorization':'Bearer '+os.environ[env]}
  elif source in extra(home):base=extra(home)[source]['base']
  else:raise ValueError('服务不在白名单')
  url=base.rstrip('/')+'/models'
 import httpx2
 with httpx2.Client(timeout=10,trust_env=False,follow_redirects=False) as client:
  with client.stream('GET',url,headers=hdr) as res:
   res.raise_for_status();buf=bytearray()
   for b in res.iter_bytes():
    buf.extend(b)
    if len(buf)>2000000:raise ValueError('结果过大')
   obj=json.loads(buf)
 vals=obj if isinstance(obj,list) else obj.get('data',obj.get('Data',obj.get('models',[])))
 if isinstance(vals,dict):vals=vals.get('Models',vals.get('models',[]))
 names=[str(t.get('id') or t.get('name') or t.get('Name') or '') for t in vals if isinstance(t,dict)]
 return [s for s in names if re.fullmatch(r'[A-Za-z0-9._/-]{1,128}',s) and needle in s.lower() and not any(v in s for v in hdr.values() if len(v)>16)][:30]
def send(base,model,secret,blob,prompt,timeout,claude=False):
 import httpx2
 content=base64.b64encode(blob).decode()
 client=httpx2.Client(trust_env=False,follow_redirects=False,timeout=timeout)
 try:
  if claude:
   r=client.post(base+'/messages',headers={'x-api-key':secret,'anthropic-version':'2023-06-01'},json=dict(model=model,max_tokens=96,messages=[dict(role='user',content=[dict(type='image',source=dict(type='base64',media_type='image/png',data=content)),dict(type='text',text=prompt)])]))
   r.raise_for_status();a=r.json();raw=''.join(i.get('text','') for i in a['content'] if i.get('type','text')=='text');u=a.get('usage')
  else:
   from evalscope.models.openai_compatible import OpenAICompatibleAPI
   api=OpenAICompatibleAPI(model,base,secret or 'local-only',max_retries=0,timeout=timeout,http_client=client).client
   res=api.chat.completions.create(model=model,max_tokens=96,temperature=0,messages=[dict(role='user',content=[dict(type='image_url',image_url=dict(url='data:image/png;base64,'+content)),dict(type='text',text=prompt)])])
   raw=res.choices[0].message.content or '';u=res.usage.model_dump() if res.usage else {}
  return dict(raw=(raw.replace(secret,'[redacted]') if secret else raw)[:4096],usage={k:v for k,v in (u or {}).items() if type(v)==int and k in ['input_tokens','output_tokens','prompt_tokens','completion_tokens','total_tokens']})
 finally:client.close()
def remote(c,path,sha,prompt,opt):
 k=c['id'];blob=path.read_bytes()
 if hashlib.sha256(blob).hexdigest()!=sha:raise ValueError('图片版本变化')
 if k in cloud:
  base,m,env=cloud[k]
  if not auth_state(k)[1] or path.parent!=root/'pages' or not re.fullmatch('N[0-7][01][01].png',path.name):raise ValueError('未授权')
  if sha!=next(r['sha'] for r in read(root/'suite.json')['pages'] if r['id']==path.stem):raise ValueError('素材不匹配')
  vals=[int(os.environ['LAB_'+s]) for s in ('QUOTE','TASK','BATCH','TOTAL','COUNT')]
  if vals[0]!=opt['quote']:raise ValueError('单价变化')
  uid=fingerprint([k,sha,prompt,vals[0]])
  reserve(ledger,uid,opt['batch'],*vals)
  result=send(base,m,os.environ[env],blob,prompt,opt['timeout'],k in anthropic_ids)
  with connect(ledger) as db:db.execute("update hold set status='answered' where id=?",(uid,))
  time.sleep(3)
  return dict(**result,reserved=vals[0])
 return send(c['base'],c['model'],'',blob,prompt,opt['timeout'])
