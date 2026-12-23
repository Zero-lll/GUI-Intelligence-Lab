const remote31='https://puny-constrictor-d4e04ky41bdc5c3-1564168487.ap-shanghai.app.tcloudbase.com/gui-lab-live'
const cloud31={'deepseek-v4.1-flash-1017':'DeepSeek V4.1 Flash','qwen3.5-flash':'千问 3.5 Flash','minimax-m4':'MiniMax M4','kimi-k2.5':'Kimi K2.5','glm-5.3-flash':'GLM 5.3 Flash'}
async function call31(body){
 const r=await fetch(remote31,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),credentials:'omit',redirect:'error',signal:AbortSignal.timeout(94000)})
 if(!r.ok)throw Error('云端暂时不可用')
 return r.json()
}
const slot32=(k,p)=>'v3-'+Object.keys(cloud31).indexOf(k)+'-'+p.targets.map(q=>q.id).sort().join('+')
function quote32(ids,methods,status){
 let cents=0,fresh=0,failed=0
 for(const p of ids)for(const k of methods){
  const state=status.states[slot32(k,p)]
  if(state==='failed')failed++
  if(!state){
   cents+=status.costs[Object.keys(cloud31).indexOf(k)]
   fresh++
  }
 }
 return {cents,fresh,failed}
}
async function image32(p){
 const r=await fetch(uri28(p))
 if(!r.ok)throw Error('读取公开图失败')
 const blob=await r.blob()
 return new Promise((ok,fail)=>{
  const reader=new FileReader()
  reader.onload=()=>ok(reader.result.split(',')[1])
  reader.onerror=()=>fail(Error('截图编码失败'))
  reader.readAsDataURL(blob)
 })
}
async function run31(job){
 const started=performance.now(),ledger=[]
 const review={version:'cloud-v3 / 36',ledger,taskMs:null}
 const safeCodes=new Set(['unprocessed','timeout','network','refusal','duplicate_id','parse_failure','invalid_coordinate','out_of_image','missing_target','upstream','empty_response','incomplete','limit','pending','image','service'])
 const safeCode=v=>safeCodes.has(v)?v:'unknown_failure'
 for(const p of job.ids)ledger.push({page:p.sha,scene:label(p.scene),ordinal:1,shared:false,requests:job.methods.map(()=>({
  state:'unprocessed',cached:null,targets:Object.fromEntries(p.targets.map(q=>[q.id,'unprocessed'])),events:[]
 }))})
 const rows=[],issues=[],stats=job.methods.map(()=>({cached:0,success:0,dates:[]}))
 job.total=job.methods.length*job.ids.length
 let converted=0,boxes=0,pages=0,nextStart=0
 const hits=new Map(),keys=[]
 for(const p of job.ids)for(const k of job.methods){
  const key=slot32(k,p)
  if(job.states[key]==='done')keys.push(key)
 }
 review.cacheBatches=[]
 if(job.batchSize===64&&keys.length>1){
  job.current='读取实测缓存';job.status='核对 '+keys.length+' 条记录';lab27.refresh?.()
  for(let n=0;n<keys.length&&!job.stop;n+=64){
   const batch=keys.slice(n,n+64)
   await new Promise(ok=>setTimeout(ok,Math.max(0,nextStart-performance.now())))
   if(job.stop)break
   const start=performance.now()
   nextStart=start+250
   const log={requested:batch.length,returned:0}
   review.cacheBatches.push(log)
   try{
    const response=await call31({batch})
    for(const key of batch){
     const data=response.batch?.[key]
     if(!data?.points||!key.slice(5).split('+').every(id=>Object.hasOwn(data.points,id)))continue
     hits.set(key,{state:'done',cached:true,data,waitMs:Math.round(performance.now()-start)})
     log.returned++
    }
   }catch{log.failed=true}
   log.waitMs=Math.round(performance.now()-start)
   if(log.returned===0)break
  }
 }
 async function process(p,k,i,getImage,rec){
  let result=hits.get(slot32(k,p))
  if(result){
   rec.cached=true;rec.at=result.data.at||null
   rec.events.push({attempt:1,code:'done',batch:true,waitMs:result.waitMs})
  }
  const ids=p.targets.map(q=>q.id)
  for(let attempt=0;attempt<24&&!job.stop&&(!result||result.state==='pending');attempt++){
   const body={model:k,ids}
   if(!attempt&&!job.states[slot32(k,p)])body.webp=await getImage()
   // Pace every gateway call, including cached reads and pending polls.
   // A retry uses the same page key; the server's atomic claim prevents double billing.
   for(let transport=0;transport<3;transport++){
    await admit()
    if(job.stop)throw Error('unprocessed')
    const since=performance.now()
    try{
     result=await call31(body)
     rec.events.push({attempt:rec.events.length+1,code:result.state==='done'?'done':safeCode(result.data?.code||result.state),waitMs:Math.round(performance.now()-since)})
     break
    }catch(e){
     const code=e.name==='TimeoutError'?'timeout':e.name==='TypeError'?'network':'service'
     rec.events.push({attempt:rec.events.length+1,code,waitMs:Math.round(performance.now()-since)})
     if(code!=='network'||transport===2)throw Error(code)
     nextStart=Math.max(nextStart,performance.now()+1000*(transport+1))
    }
   }
   rec.cached=result.cached??null
   rec.at=result.data?.at||null
   if(result.state!=='pending')break
   await new Promise(ok=>setTimeout(ok,3500))
  }
  if(result?.state==='limit'){job.stop=true;throw Error('额度不足')}
  if(result?.state!=='done')throw Error(safeCode(result?.data?.code||result?.state))
  const {points,ms,fractions,at,tokens}=result.data
  rec.ms=ms
  rec.tokens=tokens
  converted+=(fractions||[]).length;boxes+=result.data.boxes?.length||0
  stats[i].success++
  if(result.cached)stats[i].cached++
  stats[i].dates.push(at)
  return ids.map((id,j)=>{
   let point=points[id]
   if(!Array.isArray(point)||point.length!==2||!point.every(Number.isFinite)){
    rec.targets[id]=result.data.status?.[id]?safeCode(result.data.status[id]):'unknown_output'
    point=null
   }else if(point.some(v=>v<0||v>=1000)){
    rec.targets[id]='out_of_image';point=null
   }else{
    const [x,y]=[Math.floor(point[0]*p.w/1000),Math.floor(point[1]*p.h/1000)]
    const [l,t,r,b]=p.targets[j].box
    rec.targets[id]=x>=l&&x<r&&y>=t&&y<b?'hit':'outside_box'
   }
   return {point:point?[Math.min(p.w-1,Math.floor(point[0]*p.w/1000)),Math.min(p.h-1,Math.floor(point[1]*p.h/1000))]:null,ms:Math.round(ms/ids.length),pageMs:ms,tokens}
  })
 }
 // Index by input order. Out-of-order completion must never pair different pages.
 const queue=job.ids.map(()=>({page:{},image:null}))
 const order=Array.from({length:job.total},(_,n)=>n)
 const fromBatch=n=>hits.has(slot32(job.methods[n%job.methods.length],job.ids[Math.floor(n/job.methods.length)]))
 if(hits.size)order.sort((a,b)=>Number(fromBatch(b))-Number(fromBatch(a)))
 // Increase outstanding inference only for the standard pair. Gate actual
 // dispatch times so slow tabs cannot release multiple expired timers at once.
 const width=job.batchSize===64&&job.methods.length===2&&
  ['deepseek-v4.1-flash-1017','qwen3.5-flash'].every(k=>job.methods.includes(k))?10:4
 let gate=Promise.resolve()
 function admit(){
  gate=gate.then(async()=>{
   while(!job.stop&&nextStart>performance.now())
    await new Promise(ok=>setTimeout(ok,Math.ceil(nextStart-performance.now())))
   nextStart=performance.now()+(job.batchSize===64?250:440)
  })
  return gate
 }
 let cursor=0,completedTargets=0
 const partialHits=job.methods.map(()=>0)
 async function worker(){
  while(!job.stop&&cursor<job.total){
   const n=order[cursor++],pageIndex=Math.floor(n/job.methods.length),i=n%job.methods.length
   const p=job.ids[pageIndex],k=job.methods[i],slot=queue[pageIndex]
   const rec=ledger[pageIndex].requests[i],start=performance.now()
   job.current='并行评测';job.status=label(p.scene)+' · 批量复用 '+hits.size+' 次 · 同时最多 '+width+' 个请求'
   if(!fromBatch(n))lab27.refresh?.()
   try{
    slot.page[k]=await process(p,k,i,()=>slot.image??=image32(p),rec)
    rec.state='done'
    if(job.methods.every(m=>slot.page[m])){
     completedTargets+=p.targets.length
     entryScore()
     function entryScore(){
      ledger[pageIndex].requests.forEach((r,j)=>partialHits[j]+=Object.values(r.targets).filter(x=>x==='hit').length)
      job.preview='共同完成目标的暂时命中数 · '+job.methods.map((m,j)=>cloud31[m]+' '+partialHits[j]+'/'+completedTargets).join(' · ')
     }
    }
   }catch(e){
    rec.state=safeCode(e.message)
    for(const id of Object.keys(rec.targets))rec.targets[id]=rec.state
    issues.push(label(p.scene)+' / '+cloud31[k]+' '+(e.message==='额度不足'?'额度不足':rec.state==='parse_failure'?'响应解析失败':'未完成'))
   }finally{
    rec.waitMs=hits.get(slot32(k,p))?.waitMs??Math.round(performance.now()-start)
    job.done++
    if(ledger[pageIndex].requests.every(r=>r.state!=='unprocessed'))slot.image=null
    if(!fromBatch(n)||job.done===hits.size)lab27.refresh?.()
   }
  }
 }
 await Promise.all(Array.from({length:Math.min(width,job.total)},worker))
 for(const [pageIndex,p] of job.ids.entries()){
  const {page}=queue[pageIndex]
  if(job.methods.every(k=>page[k])){
   ledger[pageIndex].shared=true
   pages++
   p.targets.forEach((q,n)=>rows.push(score27(p,q,Object.fromEntries(job.methods.map(k=>[k,page[k][n]])),job.methods)))
  }
 }
 const count=stats.reduce((n,s)=>n+s.success,0),cached=stats.reduce((n,s)=>n+s.cached,0)
 review.taskMs=Math.round(performance.now()-started)
 const note='本轮等待 '+(review.taskMs/1000).toFixed(1)+' 秒 · 新推理成功 '+(count-cached)+' 次 · 复用实测 '+cached+' 次 · 共同完成 '+pages+'/'+job.ids.length+' 张网页、'+rows.length+' 个元素 · 预测框取中心 '+boxes+' 次 · 小数坐标换算 '+converted+' 次。耗时按同页目标均摊，未完成网页不计分。'
 lab27.error=(job.stop?'已停止。':'')+note+issues.slice(0,3).join('，')
 lab27.selected=0
 if(ledger.length){
  lab27.history.unshift({review,title:'云端同题 · '+new Date().toLocaleString('zh-CN')+' · '+pages+' 张 · '+rows.length+' 题',rows,models:job.methods.map((id,i)=>({id,name:cloud31[id],rev:id,date:stats[i].dates.sort().at(-1),cache:stats[i].cached,regions:0})),type:'CloseAI · 同页多目标',task:job.task,pageSeed:job.seed,finger:'cloud-v3 · '+job.seed,subsetNote:note})
  lab27.history.length=Math.min(10,lab27.history.length)
 }
 lab27.job=null;lab27.refresh?.()
}

// Embedded only in the hosted edition, inside mountPro.
const lab27=window.lab27??={history:[],scenes:['人工浏览'],cloud:true,methods:['deepseek-v4.1-flash-1017','qwen3.5-flash'],scale:15,seed:32}
if(!lab27.methods.length)lab27.methods=lab27.cloud?Object.keys(cloud31).slice(0,2):['base-ft','pair']
const pool27=window.bank28??=/*PUBLIC_BANK*/[]
const vision30={'base-ft':278,base:278,'large-ft':833}
const methods27={...cloud31,'base-ft':'Florence-2 Base FT',base:'Florence-2 Base','large-ft':'Florence-2 Large FT',pair:'Tesseract · 短语匹配',first:'Tesseract · 首词匹配'}
const uri28=p=>'web/'+p.sha+'.webp'
const images28=new Map(pool27.flatMap(p=>p.targets.map(t=>[t.id,uri28(p)])))
function predict28(question,words,method){
 const skip=new Set('a an the and or on to at by for from of in with as this that click tap press select open navigate go find view button icon link section page you your website screen'.split(' '))
 const tokens=s=>(s.toLowerCase().match(/[a-z0-9]+/g)||[]).map(x=>x.replace(/^(\d+)(st|nd|rd|th)$/,'$1')).filter(x=>!skip.has(x))
 const keys=tokens(question),focus=tokens(question.match(/["'“]([^"'”]+)["'”]/)?.[1]||'')
 let best=-1,point=null
 words.forEach((w,i)=>{
  const at=keys.indexOf(w.word)
  if(at<0)return
  let score=0
  if(method==='pair'){
   score=w.word.length+(focus.includes(w.word)?30:0)+(/^\d{1,2}$/.test(w.word)?20:0)
   for(const dir of [-1,1]){
    const near=words[i+dir]
    if(near&&Math.abs(near.y-w.y)<15&&near.word===keys[at+dir])score+=15
   }
  }
  if(score>best){best=score;point=[w.x,w.y]}
 })
 return point
}
function score27(p,q,row,methods){
 const points=methods.map(k=>row[k].point)
 const [l,t,r,b]=q.box
 return {id:q.id,page:p.sha,scene:label(p.scene),site:p.source,kind:({text:'文字控件',icon:'图标'})[p.kind]||p.kind,area:q.fine?'小目标':'普通目标',target:q.question,
  hits:points.map(v=>!!v&&l<=v[0]&&v[0]<r&&t<=v[1]&&v[1]<b),
  invalid:points.map(v=>!v),times:methods.map(k=>row[k].ms),pageMs:methods.map(k=>row[k].pageMs),tokens:methods.map(k=>row[k].tokens),
  evidence:{box:q.box,q:q.question,size:[p.w,p.h],points}}
}
function cards28(root,list){
 let offset=0
 function paint(){
  const group=list.slice(offset,offset+9)
  root.innerHTML=line(btn('prev28','上一页')+'<span>'+ (1+offset/9)+' / '+Math.max(1,Math.ceil(list.length/9))+'</span>'+btn('next28','下一页'))+'<div class="grid7">'+group.map((p,i)=>'<figure class="selected14"><img loading="lazy" alt="'+label(p.scene)+'" src="'+uri28(p)+'"><figcaption>'+label(p.scene)+' · '+p.targets.length+' 个元素<small>'+p.source+'</small>'+btn('inspect28'+i,'查看原题与答案框')+'</figcaption></figure>').join('')+'</div>'
  $('prev28').disabled=!offset;$('next28').disabled=offset+9>=list.length
  on('prev28',()=>{offset-=9;paint()});on('next28',()=>{offset+=9;paint()})
  group.forEach((p,i)=>on('inspect28'+i,()=>{
   const dlg=document.createElement('dialog')
   dlg.style.cssText='width:min(1080px,95vw);border:0;border-radius:16px;color:inherit'
   dlg.innerHTML=line(btn('close28','关闭')+options('answer28',p.targets.map((q,n)=>[String(n),q.id]),'0','选择目标'))+'<p></p><div style="position:relative"><img style="width:100%;display:block" src="'+uri28(p)+'"><div style="position:absolute;outline:3px solid #00ac63;background:#00ac6326"></div></div>'
   el.append(dlg)
   function mark(){
    const q=p.targets[+val('answer28')],[x,y,r,b]=q.box
    dlg.querySelector('p').textContent=q.question
    Object.assign(dlg.querySelector('img').nextElementSibling.style,{left:x/p.w*100+'%',top:y/p.h*100+'%',width:(r-x)/p.w*100+'%',height:(b-y)/p.h*100+'%'})
   }
   dlg.onclose=()=>dlg.remove();on('close28',()=>dlg.close());on('answer28',mark,'onchange');mark();dlg.showModal()
  }))
 }
 paint()
}
function gallery28(){
 el.innerHTML='<h1>公开网页数据集</h1>'+hint('WebClick 与 ScreenSpot-v2 · 585 张真实网页截图 · 1,763 条公开标注。绿色框表示参考答案。')+'<a href="NOTICE.txt" target="_blank">来源与许可</a><div id="filter28"></div><div id="gallery28"></div>'
 const scenes=[...new Set(pool27.map(p=>p.scene))]
 const show=a=>cards28($('gallery28'),pool27.filter(p=>a.includes(p.scene)))
 selector('filter28',pool27,scenes,show);show(scenes)
}

function onlineHome(){
 head(0)
 $('leaf').innerHTML='<div class="desk11"><div><small>GUI Intelligence Lab　 /　 公开网页实测 · V36</small><h1>网页理解评测</h1>'+hint('用 WebClick 和 ScreenSpot-v2 的真实网页截图与公开答案框，现场测试控件定位。无需密钥。')+line(action('next27','选择场景 →')+btn('demo11','看五模型选型报告'))+'</div><div class="recent11"><button id="case26"><small>在线实测 · 7 个场景</small><b>选择网页与任务 ↗</b></button><button id="sites26"><small>公开题库 · 7 个场景</small><b>585 张网页 · 1,763 道题 ↗</b></button></div></div>'+
 pane('<h2>选择参评模型</h2>'+line((lab27.cloud?action:btn)('cloud31','云端模型 · 5 款')+(lab27.cloud?btn:action)('browser31','浏览器本地推理'))+hint(lab27.cloud?'直接勾选模型，用相同的公开网页对比定位结果。访客无需密钥，首次请求由项目承担，重复选择复用实测。':'Florence-2 直接读取网页和指令。Base 与 Base FT 是同规模的不同权重，Large FT 更耗内存。Tesseract 两项共用英文 OCR，仅作基线。')+
 '<details id="picker12" open><summary id="chooseModels12">选择模型与定位方法</summary><div id="choices12">'+Object.entries(methods27).filter(([k])=>Boolean(cloud31[k])===lab27.cloud).map(([k,name])=>'<label><input type="checkbox" value="'+k+'" '+(lab27.methods.includes(k)?'checked':'')+'><b>'+name+'</b><small>'+(lab27.cloud?k:({'base-ft':'视觉语言模型 · 微调版 · 约 278 MB',base:'视觉语言模型 · 基础版 · 约 278 MB','large-ft':'视觉语言模型 · 大型微调版 · 约 833 MB',pair:'优先匹配指令中的连续词组和日期',first:'按阅读顺序取首个匹配的关键词'})[k])+'</small></label>').join('')+'</div></details>'+hint(lab27.cloud?'标准模式每场景 15 张。每张自动匹配 1 到 5 个已标注目标，同页合并推理。':'免费 · 无需密钥。首次启动从 Hugging Face 下载权重，浏览器可缓存。推荐电脑 Chrome，先选试用 1 张。截图和指令在设备内处理。')+line(action('goData','下一步 · 选择场景 →')+btn('archive27','查看四模型历史实验')))
 function change31(use){
  lab27.cloud=use;lab27.methods=use?Object.keys(cloud31).slice(0,2):['base-ft','pair']
  onlineHome()
 }
 on('cloud31',()=>change31(true));on('browser31',()=>change31(false))
 function sync(){
  lab27.methods=Array.from(el.querySelectorAll('#choices12 input:checked'),i=>i.value)
  $('case26').disabled=$('goData').disabled=$('next27').disabled=!lab27.methods.length
  $('chooseModels12').innerText=lab27.methods.length?lab27.methods.map(k=>methods27[k]).join(' + '):'请至少选择一种现场识别方法'
 }
 sync();on('choices12',sync,'onchange')
 for(const id of ['goData','next27'])on(id,()=>route('configure'))
 on('archive27',()=>route('compare/examples'));on('demo11',()=>location.assign('comparison.html?v=36'));on('case26',()=>route('configure'));on('sites26',()=>route('datasets'))
}
function configure27(){
 const cloud=lab27.cloud
 delete lab27.status32
 let status,quote

 head(1)
 $('leaf').innerHTML='<h1>选择评测场景</h1>'+hint('公开网页 · 每页自动匹配 1 到 5 个已标注目标。各方法共用同一批图片和指令。')+
 '<div class="work11"><div><div id="chips7"></div><div id="sample7"></div></div><div class="order11"><small>本次评测</small><h2>'+lab27.methods.map(k=>methods27[k]).join(' + ')+'</h2>'+
 line(options('scale',[['1','试用 · 每场景 1 张'],['5','快速 · 每场景 5 张'],['15','标准 · 每场景 15 张'],['100','深入 · 全部网页']],String(lab27.scale),'样本量')+
 options('ability19',[],'','评测能力'))+
 '<div id="quote6"></div>'+line(btn('shuffle20','重新抽样')+action('launch6',cloud?'开始云端评测 →':'开始浏览器实测 →')+btn('back5','重新选模型'))+'</div></div>'
 let selected=[],serial=0
 async function draw(){
  const version=++serial
  if(cloud)(lab27.status32??=call31({check:true})).catch(()=>{})
  $('launch6').disabled=true
  lab27.scale=+val('scale')
  const pool=pool27.filter(p=>lab27.scenes.includes(p.scene))
  const abilities={all:'控件定位',fine:'精细定位'}
  if(pool.every(p=>p.source==='ScreenSpot-v2'))Object.assign(abilities,{text:'文字控件定位',icon:'图标定位'})
  const prev=val('ability19')||lab27.arm
  lab27.arm=Object.hasOwn(abilities,prev)?prev:'all'
  $('ability19').innerHTML=Object.entries(abilities).map(([k,name])=>'<option value="'+k+'">'+name+'</option>').join('')
  $('ability19').value=lab27.arm
  const seed=lab27.seed
  async function rank(source,key){
   const bytes=new TextEncoder().encode(['pages-v1',seed,source,key].join('|'))
   return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),v=>v.toString(16).padStart(2,'0')).join('')
  }
  const cmp=(a,b)=>a.rank<b.rank?-1:a.rank>b.rank?1:0
  const ranked=await Promise.all(pool.map(async p=>{
   const filtered=p.targets.filter(t=>lab27.arm==='all'||(lab27.arm==='fine'?t.fine:p.kind===lab27.arm))
   const targets=await Promise.all(filtered.map(async t=>({...t,rank:await rank(p.source,t.id)})))
   return {...p,rank:await rank(p.source,p.sha),targets:targets.sort(cmp).slice(0,5)}
  }))
  if(version!==serial||!$('sample7'))return
  selected=lab27.scenes.flatMap(scene=>ranked.filter(p=>p.scene===scene&&p.targets.length).sort(cmp).slice(0,lab27.scale===100?Infinity:lab27.scale))
  cards28($('sample7'),selected)
  if(cloud){
   const total=selected.reduce((n,p)=>n+p.targets.length,0)
   const intro='<div class="summary">元素量 · 自动匹配<br><b>'+selected.length+' 张截图 · '+total+' 个元素</b><br>'+lab27.methods.length+' 个模型 · 每页合并一次推理</div>'
   $('quote6').innerHTML=intro+hint('正在核对全站额度与实测缓存…')
   try{
    status=await (lab27.status32??=call31({check:true}))
    if(version!==serial||!$('quote6'))return
    if(!status.costs)throw Error()
    quote=quote32(selected,lab27.methods,status)
    const {fresh,cents,failed}=quote
    const blocked=cents>status.remaining||(!status.enabled&&fresh>0)
    const money=n=>'¥'+(n/100).toFixed(2)
    $('quote6').innerHTML=intro+hint('预计新请求 '+fresh+' 次 · 访客费用 ¥0。项目预留 '+money(cents)+' / 全站剩余 '+money(status.remaining)+'。')+
     (blocked?'<p role="alert">本批次超出可用额度。可减少模型或场景、调整样本量，或切换浏览器本地推理。不会自动删减题目。</p>':'')+
     (failed?hint('包含 '+failed+' 次失败记录，未完成网页不计分。'):'')+
     hint('抽样编号 '+seed+' · 提交后将公开截图和题目发送至 CloseAI。WebClick 每页最多 5 题，ScreenSpot-v2 每页 1 题。')+
     '<details><summary>各场景覆盖</summary>'+lab27.scenes.map(scene=>{const a=selected.filter(p=>p.scene===scene);return '<p>'+label(scene)+' · '+a.length+' 张 / '+a.reduce((n,p)=>n+p.targets.length,0)+' 个元素</p>'}).join('')+'</details>'
    $('launch6').disabled=!!blocked||!selected.length
   }catch{delete lab27.status32;if($('quote6'))$('quote6').innerHTML=intro+hint('未获取额度，点击重新抽样重试。')}
   return
  }
  $('quote6').innerHTML='<div class="summary">元素量 · 自动匹配<br><b>'+selected.length+' 张截图 · '+selected.reduce((n,p)=>n+p.targets.length,0)+' 个元素</b><br>浏览器推理 · API 费用 ¥0<br>首次约 '+(lab27.methods.reduce((n,k)=>n+(vision30[k]||0),0)+(lab27.methods.some(k=>vision30[k])?23:0)+(lab27.methods.some(k=>!vision30[k])?8:0))+' MB</div>'+hint('抽样编号 '+seed+' · 符合条件的网页不足时全取。首次体验可选每场景 1 张。')
  $('launch6').disabled=!selected.length
 }
 selector('chips7',pool27,lab27.scenes,a=>{lab27.scenes=a;return draw()})
 draw();on('scale',draw,'onchange');on('ability19',draw,'onchange');on('shuffle20',()=>{lab27.seed=crypto.getRandomValues(new Uint32Array(1))[0];return draw()});on('back5',()=>route(''))
 on('launch6',()=>{
  if(lab27.job){route('compare');return}
  const job={ids:selected,methods:[...lab27.methods],rows:[],stop:false,done:0,seed:lab27.seed,task:$('ability19').selectedOptions[0].text}
  if(cloud){
   if(!quote||$('launch6').disabled)return
   job.states=status.states
   job.batchSize=status.batchSize
   delete lab27.status32
  }
  lab27.selected=0;lab27.job=job;lab27.error='';route('compare');if(cloud)run31(job);else run27(job)
 })
}
async function prepare27(q){
 const source=new Image();source.src=uri28(q);await source.decode()
 if(source.naturalWidth!==q.w||source.naturalHeight!==q.h)throw Error('image dimensions')
 const c=document.createElement('canvas'),scale=Math.min(1.5,2100/Math.max(q.w,q.h))
 c.width=Math.round(q.w*scale);c.height=Math.round(q.h*scale)
 c.getContext('2d').drawImage(source,0,0,c.width,c.height)
 return c
}

async function run27(job){
 const outcomes=new Map(),issues=[]
 const ocr=job.methods.filter(k=>!vision30[k])
 const groups=[...job.methods.filter(k=>vision30[k]).map(k=>[k]),...(ocr.length?[ocr]:[])]
 job.total=groups.length*job.ids.length
 const status=s=>{job.status=s;lab27.refresh?.()}
 function request(worker,payload,limit){
  return new Promise((resolve,reject)=>{
   const timer=setTimeout(()=>end(null,'等待超时'),limit)
   function end(data,error){
    clearTimeout(timer);job.cancel=null
    if(error)reject(Error(error));else resolve(data)
   }
   job.cancel=()=>end(null,'停止')
   worker.onerror=e=>end(null,e.message||'组件加载失败')
   worker.onmessage=({data})=>{
    if(data.status)status(data.status)
    else end(data,data.error)
   }
   worker.postMessage(payload)
  })
 }
 for(const group of groups){
  if(job.stop)break
  const key=group[0],vision=vision30[key]
  let worker
  job.current=group.map(k=>methods27[k]).join(' / ')
  status('正在加载组件')
  try{
   if(vision){
    worker=new Worker('vlm/vision.js',{type:'module'})
    await request(worker,{key},600000)
   }else{
    const files=new URL('browser-ocr/',location.href)
    const url=f=>new URL(f,files).href
    if(!window.Tesseract)await new Promise((ok,fail)=>{const s=document.createElement('script');s.src=url('tesseract.min.js');s.onload=ok;s.onerror=fail;document.head.append(s)})
    worker=await timeout30(Tesseract.createWorker('eng',1,{workerPath:url('worker.min.js'),corePath:url('tesseract-core-lstm.wasm.js'),langPath:files.href.slice(0,-1),gzip:false,workerBlobURL:false,cacheMethod:'none',errorHandler:()=>{}}),60000)
    await worker.setParameters({tessedit_pageseg_mode:'11'})
   }
   for(const p of job.ids){
    if(job.stop)break
    status(label(p.scene)+' · 读取截图')
    let result
    if(vision){
     result=await request(worker,{url:new URL(uri28(p),location.href).href,questions:p.targets.map(t=>t.question)},300000)
    }else{
     const t=performance.now()
     const canvas=await timeout30(prepare27(p),30000)
     const {data}=await timeout30(worker.recognize(canvas),60000)
     const words=data.words.map(({text,bbox:b})=>({word:text.toLowerCase().replace(/[^a-z0-9]/g,''),x:Math.round((b.x0+b.x1)*p.w/(2*canvas.width)),y:Math.round((b.y0+b.y1)*p.h/(2*canvas.height))})).filter(x=>x.word)
     result={words,ms:Math.round((performance.now()-t)/p.targets.length)}
    }
    p.targets.forEach((q,i)=>{
     const row=outcomes.get(q.id)||{}
     for(const k of group)row[k]=vision?{point:result.points[i],ms:result.times[i]}:{point:predict28(q.question,result.words,k),ms:result.ms}
     outcomes.set(q.id,row)
    })
    job.done++;lab27.refresh?.()
   }
  }catch(e){
   if(!job.stop)issues.push(job.current+' 运行中断，检查模型下载网络或设备内存后重试。'+String(e.message||'').split('?')[0].slice(0,90))
  }finally{worker?.terminate()}
 }
 const rows=job.ids.flatMap(p=>p.targets.flatMap(q=>{
  const row=outcomes.get(q.id)
  if(!job.methods.every(k=>row?.[k]))return []
  return [score27(p,q,row,job.methods)]
 }))
 const pages=new Set(rows.map(r=>r.page)).size
 if(job.stop)issues.push('已停止')
 const partial=pages!==job.ids.length
 if(partial)issues.push('共同完成 '+pages+' / '+job.ids.length+' 张，未完成的网页不计分。')
 lab27.error=issues.join(' ');lab27.selected=rows.length?0:-1
 if(rows.length){
  const date=new Date().toLocaleString('zh-CN')
  lab27.history.unshift({title:'公开网页 · '+date+' · '+pages+'/'+job.ids.length+' 张 · '+rows.length+' 题',rows,models:job.methods.map(k=>({id:k,name:methods27[k],rev:vision30[k]?'Florence-2 Q8 · '+k:'Tesseract.js 5.1.1',date,cache:0,regions:0})),type:'浏览器现场推理 · 仅共同完成题',task:job.task,pageSeed:partial?null:job.seed,finger:'抽样编号 '+job.seed,subsetNote:partial?'部分样本 · 只统计共同完成的网页':''})
  lab27.history.length=Math.min(10,lab27.history.length)
 }
 lab27.job=null;lab27.refresh?.()
}
function timeout30(p,n){
 return new Promise((ok,fail)=>{const timer=setTimeout(()=>fail(Error('timeout')),n);p.then(ok,fail).finally(()=>clearTimeout(timer))})
}
function board27(){
 function repaint(){
  if(!el.isConnected)return
  const j=lab27.job
  el.innerHTML='<div class="head24"><h1>工作台</h1>'+line(link('','新建评测')+link('compare/examples','历史报告'))+'</div>'+
  pane('<h2>评测队列</h2>'+(j?'<p>'+(j.stop?'正在停止':esc(j.current+' · '+j.status))+' · '+j.done+' / '+j.total+' 页次</p><progress style="width:100%" max="'+j.total+'" value="'+j.done+'"></progress>'+hint(j.methods.map(k=>methods27[k]).join(' · '))+(j.preview?hint(esc(j.preview)):'')+btn('stop27','停止评测'):hint(esc(lab27.error)||'当前没有运行中的任务。'))+hint('浏览器测试记录保留在本标签页，刷新后清空。可下载报告留存。'))+'<div id="online27"></div>'
  on('stop27',()=>{j.stop=true;j.cancel?.();repaint()})
  if(!j&&lab27.history.length&&!(lab27.error&&lab27.selected<0))experiment($('online27'),lab27.history,{index:lab27.selected||0,a:0,b:1},{download,publicImages:(uri,attempt)=>fetch(uri,{cache:attempt?'reload':'default',signal:AbortSignal.timeout(attempt?15000:8000)}),image:id=>images28.get(id)})
  else if(!j)$('online27').innerHTML=line(action('start27','开始在线测试 →')+btn('sample27','查看 40 题公开复验'))
  on('start27',()=>route(''));on('sample27',()=>route('compare/examples'))
 }
 lab27.refresh=repaint;repaint()
}
if(page==='datasets')return gallery28()
if(page==='configure')return configure27()
if(page==='compare'&&!location.hash.includes('/examples'))return board27()
if(!page)return onlineHome()
if(page==='records'){
 records()
 el.insertAdjacentHTML('afterbegin',pane('<h2>本次浏览器实测</h2>'+hint('保留最近 10 次结果，刷新后清空。下方为项目归档记录。')+line(lab27.history.map((d,i)=>btn('open27'+i,esc(d.title))).join('')||link('','开始在线测试'))))
 lab27.history.forEach((d,i)=>on('open27'+i,()=>{lab27.selected=i;route('compare')}))
 return
}

