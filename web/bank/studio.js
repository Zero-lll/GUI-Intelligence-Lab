window.pairedWeb=[{"id":"P01","scene":"后台管理","type":"text","a":true,"validA":true,"timeA":10070.98,"b":true,"validB":true,"timeB":11390.6,"c":false,"validC":true,"timeC":11590.91},{"id":"P02","scene":"后台管理","type":"icon","a":true,"validA":true,"timeA":14151.76,"b":false,"validB":false,"timeB":6802.24,"c":false,"validC":true,"timeC":24942.22},{"id":"P03","scene":"购物来源","type":"text","a":true,"validA":true,"timeA":10875.52,"b":false,"validB":false,"timeB":5600.73,"c":false,"validC":true,"timeC":40199.45},{"id":"P04","scene":"购物来源","type":"icon","a":true,"validA":true,"timeA":11234.16,"b":false,"validB":false,"timeB":8081.09,"c":false,"validC":true,"timeC":32104.67},{"id":"P05","scene":"论坛来源","type":"text","a":false,"validA":true,"timeA":10128.65,"b":true,"validB":true,"timeB":6518.6,"c":false,"validC":true,"timeC":35649.65},{"id":"P06","scene":"论坛来源","type":"icon","a":false,"validA":true,"timeA":8625.73,"b":false,"validB":false,"timeB":16027.29,"c":false,"validC":true,"timeC":26635.78},{"id":"P07","scene":"工具来源","type":"text","a":true,"validA":true,"timeA":10358.42,"b":true,"validB":true,"timeB":15627.74,"c":false,"validC":true,"timeC":28976.05},{"id":"P08","scene":"工具来源","type":"icon","a":false,"validA":true,"timeA":9996.66,"b":false,"validB":false,"timeB":18564.44,"c":false,"validC":true,"timeC":26968.29},{"id":"P09","scene":"后台管理","type":"text","a":true,"validA":true,"timeA":10165.35,"b":true,"validB":true,"timeB":21889.86,"c":false,"validC":true,"timeC":19910.44},{"id":"P10","scene":"后台管理","type":"icon","a":false,"validA":true,"timeA":10361.93,"b":false,"validB":true,"timeB":17845.24,"c":false,"validC":true,"timeC":22163.85},{"id":"P11","scene":"购物来源","type":"text","a":true,"validA":true,"timeA":8655.79,"b":false,"validB":true,"timeB":6418.38,"c":false,"validC":true,"timeC":25527.31},{"id":"P12","scene":"购物来源","type":"icon","a":true,"validA":true,"timeA":9111.93,"b":false,"validB":true,"timeB":15201.3,"c":false,"validC":true,"timeC":32136.26}];
window.studio=function(host,page,live){
const D=window.RESULTS
if(!D){host.innerHTML='<p>报告资源未恢复，请从完整压缩包重新解压。</p>';return}
const $=id=>document.getElementById(id),esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'),n=(a,k)=>a.filter(x=>x[k]).length,unique=a=>[...new Set(a)],fmt=(h,t)=>t?h+'/'+t+' · '+(100*h/t).toFixed(1)+'%':'无样本',sec=x=>x==null?'未知':(x/1000).toFixed(2)+' s',select=(id,options,label)=>'<select aria-label="'+label+'" id="'+id+'">'+options.map(x=>'<option value="'+esc(x[0])+'">'+esc(x[1])+'</option>').join('')+'</select>',pic=id=>window.PICTURES?.[id]||window.casePath?.(id)||'',link=(to,title,strong=false)=>'<a class="'+(strong?'cta':'')+'" href="#6'+(to?'/'+to:'')+'">'+title+'</a>',panel=(s)=>'<div class="panel">'+s+'</div>',split=(a,b)=>'<div class="split">'+panel(a)+panel(b)+'</div>',heading=(a,b)=>'<div class="eyebrow">'+a+'</div><h2>'+b+'</h2>',btn=(id,label)=>'<button id="'+id+'">'+label+'</button>',meter=(label,h,t,b=false)=>'<div class="between"><span>'+label+'</span><b class="number">'+h+' / '+t+'</b></div><div class="meter"><div style="width:'+100*h/t+'%;'+(b?'background:#82a6ea':'')+'"></div></div>',table=(header,body)=>'<div class="scroll"><table><thead><tr>'+header.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+body.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const F=D.holdout,H=D.history,B=D.business,base=D.cases.filter(x=>x.group==='Pair'&&x.arm==='B'),spot=base.find(x=>x.base.label==='对象错误'&&x.policy.hit)||base.find(x=>!x.base.hit)||base[0]
if(page==='models'){
 page=''
 history.replaceState(null,'','#6')
}
const nav=[['','开始评测'],['datasets','数据集'],['compare','工作台'],['records','评测记录']]
document.body.classList.add('reading')
host.innerHTML='<div id="studio"><div class="mast"><a class="wordmark" href="#6"><span>◒</span> GUI Intelligence Lab</a><div class="bar">'+nav.map(([to,title])=>link(to,title,page===to||(to===''&&page==='configure'))).join('')+'</div></div><div id="desk"></div></div>'
const el=$('desk')
function download(filename,s){
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/plain;charset=utf-8'}));a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
function home(){
 const models={a:'GoClick Base',b:'RapidOCR',c:'SmolVLM 256M'}
 const ids={a:'GoClick',b:'RapidOCR',c:'SmolVLM'}
 const names={'购物来源':'电商购物','工具来源':'在线工具','后台管理':'后台管理','论坛来源':'社区论坛',Orders:'订单',Invoices:'发票',Tickets:'工单'}
 const scene=x=>names[x]||x
 const describe={a:'专项视觉模型，按指令找按钮或图标。',b:'识别文字再匹配位置，作为对照基线。',c:'轻量视觉语言模型。同题记录限 12 页。'}
 const q=window.guided ||= {mode:'review',step:1,keys:['a','b'],pool:'history',scope:'',kind:'',count:3}
 const pools={history:'历史网页 · 100 页',holdout:'独立复验 · 40 页',paired:'三种方法同题 · 12 页'}
 const data={history:H.rows,holdout:F.rows,paired:window.pairedWeb}
 const isRun=()=>q.mode==='run'
 const keys=()=>q.keys.map(k=>models[k])
 const act=(id,t,primary=false)=>'<button type="button" id="'+id+'" class="'+(primary?'cta':'quiet')+'">'+esc(t)+'</button>'
 const bind=(id,fn)=>{if($(id))$(id).onclick=fn}
 const change=(id,fn)=>{if($(id))$(id).onchange=fn}
 const hint=(s)=>'<p class="hint">'+s+'</p>'
 const field=(t,html)=>'<label class="field">'+t+html+'</label>'
 const note='<details class="rules"><summary>怎么算对？</summary><p>定位题只看预测点是否落在正确控件框内。模型返回 0–1000 的横、纵坐标，按原图宽高映射至像素，左上边界计入、右下边界不计入。每题 1 分，未命中、无坐标和超时记 0 分。</p><p>命中率 = 命中题数 ÷ 应评题数。有效坐标只代表格式合格。P50 为中位耗时，P95 表示约 95% 的任务用时在此以内。小样本仅供参考。</p><p>文字和图标都测“找到位置”。状态、语义等问答单独在本机受控页测，不能从定位分数推断。敏感误选只在有完整控件标注的自建网页上判断。</p></details>'
 let ver=0, busy=false
 function reset(){q.scope='';q.kind='';q.set='test';q.qa='';q.pool=q.keys.includes('c')?'paired':'history'}
 function step(i){
  if(busy||!el.isConnected)return
  q.step=i; ver++
  const steps=['选模型','选网页与任务',isRun()?'运行与结果':'看结果']
  el.innerHTML='<div class="flow"><div class="rail">'+steps.map((s,j)=>'<button id="st'+j+'" '+(j+1>=i?'disabled':'')+(i===j+1?' aria-current="step"':'')+'><i>'+(j+1)+'</i>'+s+'</button>').join('')+'</div><div id="leaf"></div></div>'
  for(let j=0;j<i-1;j++)bind('st'+j,()=>step(j+1))
  if(i===1)first()
  else if(i===2)second()
  else if(isRun())execute()
  else results()
  if(i>1)window.scrollTo(0,0)
 }
 function portable(){
  const label={Orders:'订单退款',Access:'后台权限',Files:'文件共享',Messages:'社交回复',Articles:'内容管理'}
  const signature='gui-pair-b-'+D.controls
  const packet=()=>({suite:signature,format:'Return center as JSON [x,y] from 0 to 1000. One prediction per id.',tasks:base.map(r=>({id:r.id,scene:label[r.scene],instruction:r.question,image:pic(r.id)}))})
  bind('exportTasks',()=>download('GUI-tasks.json',JSON.stringify(packet())))
  bind('exampleFormat',()=>download('GUI-predictions.json',JSON.stringify({suite:signature,model:'填写模型与版本',rows:base.map(r=>({id:r.id,point:null}))},null,2)))
  change('predFile',async e=>{
   const box=$('externalScores')
   try{
    const file=e.target.files[0]
    if(!file)return
    if(file.size>262144)throw Error('结果文件不得超过 256 KB。')
    const obj=JSON.parse(await file.text())
    if(obj.suite!==signature||typeof obj.model!=='string'||!obj.model.trim()||obj.model.length>80||obj.model==='填写模型与版本')throw Error('请核对题库指纹和模型版本名。')
    if(!Array.isArray(obj.rows)||obj.rows.length!==base.length||new Set(obj.rows.map(x=>x.id)).size!==base.length)throw Error('需要 30 个不同的题号，不能删除未答的题。')
    const hits=base.map(r=>{
     const v=obj.rows.find(x=>x.id===r.id)
     if(!v)throw Error('缺少题号 '+r.id)
     const p=v.point
     if(p===null)return {...r,answer:'无回答',ok:false}
     if(!Array.isArray(p)||p.length!==2||!p.every(x=>Number.isFinite(x)&&x>=0&&x<=1000))throw Error('请检查 '+r.id+' 的坐标。')
     const [x,y]=p.map((v,i)=>Math.round(v*((i?r.h:r.w)-1)/1000)),[l,t,a,b]=r.box.map(Math.ceil)
     const ok=x>=l&&x<a&&y>=t&&y<b
     return {...r,answer:ok?'命中':'未中',ok}
    })
    const roll=(name,rs)=>[name,fmt(n(rs,'ok'),rs.length),fmt(rs.filter(x=>x.base.hit).length,rs.length)]
    box.innerHTML='<p>外部自报 · '+esc(obj.model)+'，未核实模型来源。仅本页计算，不进入实测档案。</p>'+table(['同名按钮','导入预测','GoClick'],[...Object.keys(label).map(s=>roll(label[s],hits.filter(r=>r.scene===s))),roll('全部',hits)])+
     '<details><summary>逐题明细</summary>'+table(['题号','任务','结果'],hits.map(r=>[r.id,esc(r.question),r.answer]))+'</details>'
   }catch(err){box.textContent='无法计分。'+err.message}
   finally{e.target.value=''}
  })
 }
 function first(){
  const run=isRun()
  $('leaf').innerHTML='<div class="intro"><div><h1>想测哪个模型？</h1><p>看它能否在网页上找到指定按钮。选一个看表现，选多个做对比。</p></div>'+landscape()+'</div>'+
   (live?'<div class="switcher">'+act('archiveMode','看已有成绩',!run)+act('runMode','在本机评测',run)+'</div>':'')+
   hint(run?'会调用本机模型。缺少权重时可以先看已有成绩。':'已保存的本机实测记录 · 查看无需调用模型'+(live?'':'。下载本地工作台可以重新测试。'))+
   '<div class="choices">'+Object.keys(models).map(k=>{
    const status=run?(q.local?.models[ids[k]]?(q.local.models[ids[k]].reason||'可运行'):'未接入'):({a:'100 页 + 40 页',b:'100 页 + 40 页',c:'12 页子集'})[k]
    return '<label class="choice"><input type="checkbox" value="'+k+'" id="pick'+k+'" '+(q.keys.includes(k)?'checked':'')+' '+(run&&status!=='可运行'?'disabled':'')+'><span><b>'+models[k]+'</b><small>'+describe[k]+'</small></span><em>'+esc(status)+'</em></label>'
   }).join('')+'</div><div class="actions"><span id="chosen" aria-live="polite"></span>'+act('next','下一步 · 选网页 →',true)+'</div>'+
   '<details class="cloud"><summary>云端模型　GPT-4.1 mini、Gemini 3.5 Flash-Lite</summary><p>这两个是候选接口，没有预置成绩。需要本地服务端授权和预算，仅用 3 张自建工单页做定位试测。与公开网页不混排。</p>'+
   (live?act('inspectCloud','检查配置与试测记录')+'<div id="cloudInfo"></div>':'<p>静态体验不上传图片、不收集密钥，也不会发起推理。</p>')+'</details>'+
   '<div class="shortcuts">'+link('study','查看真实实验　→')+link('pair','看看点错一行的例子')+(live?'<a href="#6/overview">实验档案</a>':'')+'</div>'
  if(!live){
   $('leaf').insertAdjacentHTML('beforeend','<details><summary>用其他模型答题 · 导入坐标评分</summary><p>另有 30 道自建网页定位题，涵盖订单、权限、共享、回复和内容管理。下载题包给你的视觉模型，按模板填入 0–1000 的 [x,y]，未答保留 null。导入后按场景与 GoClick 对照。</p><div class="actions">'+act('exportTasks','下载题包（含图）')+act('exampleFormat','下载作答模板')+'<label>导入作答 <input type="file" id="predFile" accept=".json"></label></div><div id="externalScores" aria-live="polite"></div></details>')
   portable()
  }
  bind('archiveMode',()=>{q.mode='review';q.keys=['a','b'];reset();step(1)})
  bind('runMode',async()=>{
   const b=$('runMode');b.disabled=true
   try{const info=await lx();if(!b.isConnected)return
    q.local=info;q.mode='run';q.keys=Object.keys(ids).filter(k=>info.models[ids[k]]&&!info.models[ids[k]].reason).slice(0,1);reset();step(1)
   }catch(e){b.disabled=false;$('chosen').textContent=e.message}
  })
  bind('inspectCloud',cloud)
  function sync(){
   q.keys=Object.keys(models).filter(k=>$('pick'+k).checked&&!$('pick'+k).disabled)
   $('chosen').textContent=q.keys.length?'已选 '+q.keys.length+' 项'+(!run&&q.keys.includes('c')?' · 限同题 12 页':''):run?'选择可用模型，或切换到已有成绩':'请至少选择一项'
   $('next').disabled=!q.keys.length
  }
  for(const k in models)change('pick'+k,sync)
  sync();bind('next',()=>{if(q.keys.length){reset();step(2)}})
 }
 async function cloud(){
  const box=$('cloudInfo')
  if(!box)return
  box.textContent='正在读取本地配置…'
  try{
   const rows=await lx({op:'cloudStatus'})
   if(!box.isConnected)return
   box.innerHTML=rows.map((r,i)=>'<h3>'+esc(r.model)+'</h3>'+hint(esc(r.state)+' · '+esc(r.issues.join('，')||'预检通过，供应商可用性待实测'))+
    (r.records.length?table(['工单','命中','时延'],r.records.map(x=>[esc(x.id),x.hit?'是':'否',sec(x.ms)])):'')+
    (r.ready?'<label><input type="checkbox" id="consent'+i+'"> 我确认向该供应商发送三张自建截图，预留 USD '+(r.worst/1e6).toFixed(6)+'</label>'+act('paid'+i,'确认并发起 3 题付费试测'):'')).join('')
   rows.forEach((r,i)=>bind('paid'+i,async()=>{
    if(!$('consent'+i).checked)return $('consent'+i).focus()
    $('paid'+i).disabled=true
    try{await lx({op:'cloudStart',provider:r.provider,model:r.model,amount:r.worst,confirm:true});await cloud()}
    catch(e){box.textContent=e.message}
   }))
   if(rows.some(r=>r.running))setTimeout(()=>{if(box.isConnected)cloud()},2500)
  }catch(e){box.textContent=e.message}
 }
 function second(){
  const run=isRun(),qa=run&&!!q.qa
  const rows=run?Object.values(q.local.samples).filter(x=>x.split===q.set).map(x=>({scene:x.business_scene,type:x.target_type})):data[q.pool]
  const scopes=unique(rows.map(x=>x.scene))
  const options=(id,title,list,value)=>field(title,select(id,list,title).replace('value="'+esc(value)+'"','value="'+esc(value)+'" selected'))
  const choose=run?options('bankSel','网页来源',[['test','公开网页 · 定位'],['control','自建网页 · 订单、发票、工单']],q.set):
   options('bankSel','网页来源',Object.entries(pools).filter(([k])=>!q.keys.includes('c')||k==='paired'),q.pool)
  const group=rows.filter(x=>!q.scope||x.scene===q.scope)
  const filtered=group.filter(x=>!q.kind||x.type===q.kind)
  $('leaf').innerHTML='<h1>在哪些网页上测？</h1>'+hint(esc(keys().join('  /  ')))+
   '<div class="fields">'+choose+options('scopeSel','网页类型',[['','全部类型'],...scopes.map(s=>[s,scene(s)+' · '+rows.filter(x=>x.scene===s).length+' 页'])],q.scope)+
   (q.set==='control'&&q.keys.join('')==='c'?options('taskSel','评测任务',[['','控件定位'],...['文字读取','图标语义','状态判断','空间关系','目标存在'].map(s=>[s,s])],q.qa):'')+
   (!qa?options('kindSel','找什么',[['','全部控件'],...unique(group.map(r=>r.type)).map(t=>[t,t==='icon'?'图标按钮':'文字控件'])],q.kind):'')+
   (run?field('样本量（最多 '+filtered.length+'）','<input id="howMany" type="number" min="1" max="'+filtered.length+'" value="'+Math.min(q.count,filtered.length)+'">'):'')+'</div>'+
   '<div class="explain"><b>'+ (qa?'看图回答问题':'根据一句指令，找到控件的位置')+'</b>'+hint(qa?'每页有五个 A/B 问题，五个选项都要合法，只计所选维度的答案。':'比如“找到购物车”。预测点落在目标框内得 1 分。'+(q.set==='test'?' 使用 ScreenSpot-v2 的网页截图，题库不含业务风险标注。':' 使用自建的重复控件网页。'))+note+'</div>'+
   (run?'<label><input id="again" type="checkbox" checked> 优先复用相同请求的缓存</label>':'')+
   '<p id="estimate" aria-live="polite"></p><div class="actions">'+act('back','← 重新选模型')+act('showScores',run?'开始本机评测':'查看结果 →',true)+'</div>'+
   (run?'<div class="shortcuts"><a href="#6/new">高级设置 · 种子与输入协议</a></div>':'')
  change('bankSel',e=>{if(run)q.set=e.target.value;else q.pool=e.target.value;q.kind=q.scope=q.qa='';step(2)})
  change('scopeSel',e=>{q.scope=e.target.value;q.kind='';step(2)})
  change('taskSel',e=>{q.qa=e.target.value;q.kind='';step(2)})
  change('kindSel',e=>{q.kind=e.target.value;step(2)})
  bind('back',()=>step(1))
  if(!run){$('estimate').textContent=filtered.length+' 张截图 · 每种方法 '+filtered.length+' 道题 · 读取归档';bind('showScores',()=>step(3));return}
  const nonce=crypto.randomUUID()
  async function preview(){
   const token=++ver,go=$('showScores'),line=$('estimate')
   go.disabled=true
   if(!$('howMany').value||!$('howMany').checkValidity()){line.textContent='请输入有效的样本量';return}
   q.count=Number($('howMany').value)
   const payload={set:q.set,models:q.keys.map(k=>ids[k]),scene:q.scope,kind:q.kind,count:q.count,dimension:q.qa,scheme:'标准',mode:'截图',seed:0,reuse:$('again').checked,nonce}
   try{
    const v=await lx({...payload,op:'preview'})
    if(token!==ver||!go.isConnected)return
    line.textContent=v.ready?v.n+' 页 · 最多 '+v.max_calls+' 次推理 · 预计 '+v.seconds+' 秒（不含加载） · 外部费用 ¥0':'缺少原图，请按 README 恢复。也可返回查看已有成绩。'
    go.disabled=!v.ready
    go.onclick=()=>{q.payload=payload;step(3)}
   }catch(e){if(token===ver)line.textContent=e.message}
  }
  $('howMany').oninput=preview;change('again',preview);preview()
 }
 async function execute(){
  const root=$('leaf')
  busy=true
  root.innerHTML='<h1>正在创建任务</h1><p id="sending">请稍候…</p>'
  try{
   const tasks=await lx({...q.payload,op:'start'})
   q.step=1
   if(!root.isConnected)return
   chosenRuns=new Set(tasks)
   const poll=async()=>{
    if(!root.isConnected)return
    try{
     const info=await lx()
     if(!root.isConnected)return
     const rs=tasks.map(id=>info.runs.find(r=>r.id===id))
     const active=rs.some(r=>r&&['排队','运行中','停止中'].includes(r.status))
     root.innerHTML='<h1>'+(active?'正在评测':'评测记录')+'</h1>'+table(['模型','状态','进度','报告'],rs.filter(Boolean).map(r=>[esc(r.model),esc(r.status),r.done+'/'+r.ids.length,'<a href="#6/report/'+esc(r.id)+'">查看结果</a>']))+'<div class="actions"><a href="#6/runs">任务管理与重试</a>'+(!active&&tasks.length>1?'<a class="cta" href="#6/report/'+tasks.join('/')+'">对比本批结果</a>':'')+'</div>'
     if(active)setTimeout(poll,1600)
     else if(rs.every(r=>r&&r.status==='已完成')){
      const detail=await lx({op:'compare',ids:tasks,limits:{}})
      if(!root.isConnected)return
      const groups=unique(detail.runs.flatMap(r=>r.rows.map(x=>x.scene)))
      const scores=groups.map(g=>[esc(scene(g)),...detail.runs.map(r=>{
       const rows=r.rows.filter(x=>x.scene===g)
       return fmt(n(rows,'hit'),rows.length)
      })])
      root.insertAdjacentHTML('beforeend','<h3>本批各类网页的成绩</h3>'+table(['网页类型',...detail.runs.map(r=>esc(r.model))],scores)+'<a href="#6">开始下一次评测</a>')
     }
    }catch(e){root.innerHTML=hint(esc(e.message))+'<a href="#6/runs">查看任务</a>'}
   }
   await poll()
  }catch(e){root.innerHTML=hint(esc(e.message))+'<a href="#6/runs">查看已有任务</a>'+act('redo','返回设置');bind('redo',()=>step(2))}
  finally{busy=false}
 }
 function results(){
  const list=data[q.pool].filter(r=>(!q.scope||r.scene===q.scope)&&(!q.kind||r.type===q.kind))
  const buckets=unique(list.map(x=>x.scene))
  const score=(rs,k)=>fmt(n(rs,k),rs.length)
  const line=(title,rs)=>[title,rs.length,...q.keys.map(k=>score(rs,k))]
  const rows=buckets.map(s=>line(esc(scene(s)),list.filter(r=>r.scene===s)))
  const times=(k,p)=>{
   const sorted=list.map(r=>r['time'+k.toUpperCase()]).filter(Number.isFinite).sort((a,b)=>a-b)
   if(!sorted.length)return '—'
   if(p===.95)return sec(sorted[Math.ceil(sorted.length*.95)-1])
   const i=(sorted.length-1)*p
   return sec(sorted[Math.floor(i)]+(sorted[Math.ceil(i)]-sorted[Math.floor(i)])*(i%1))
  }
  $('leaf').innerHTML='<h1>模型找对了多少次？</h1>'+hint('实测归档 · '+pools[q.pool]+' · '+(q.kind==='text'?'文字控件':q.kind==='icon'?'图标按钮':'全部控件')+' · 本地 CPU')+
   table(['网页类型','题数',...keys()],[...rows,line('合计',list)])+
   hint('每格显示命中数 / 应评题数和命中率。'+(buckets.some(s=>list.filter(x=>x.scene===s).length<5)?'不足 5 题的分类请只看个案，不能用于排名。':'')+(q.pool==='paired'?' 这 12 页来自历史百题，不能重复计入样本量。':''))+
   '<h3>按控件看差异</h3>'+table(['模型','文字','图标','坐标有效','P50','P95'],q.keys.map(k=>[models[k],score(list.filter(r=>r.type==='text'),k),score(list.filter(r=>r.type==='icon'),k),n(list,'valid'+k.toUpperCase())+'/'+list.length,times(k,.5),times(k,.95)]))+
   hint('P50 取中位数，P95 按升序取第 ⌈0.95×题数⌉ 个耗时，仅供同批参考。无效坐标计错，定位准确率不等于操作成功率。')+note+
   '<details><summary>逐题查看 · '+list.length+' 题</summary>'+table(['题号','场景','控件',...keys()],list.map(r=>[esc(r.id),esc(scene(r.scene)),r.type==='icon'?'图标':'文字',...q.keys.map(k=>r[k]?'命中':r['valid'+k.toUpperCase()]?'未中':'无效')]))+'</details>'+
   '<div class="actions">'+act('againBank','← 更换题库')+act('saveTable','导出表格')+act('resetLab','重新选择',true)+'</div>'+
   '<div class="shortcuts">'+link('pair','下一步 · 复核受控错例')+link('choose','独立复验选型助手')+'</div>'
  bind('againBank',()=>step(2));bind('resetLab',()=>step(1))
  bind('saveTable',()=>download('GUI-'+q.pool+'.csv','\uFEFF'+[['样本组','网页类型','控件','题数',...keys()],...[...rows,line('合计',list)].map(([s,...xs])=>[pools[q.pool],s,q.kind||'全部',...xs])].map(cols=>cols.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n')))
 }
 function landscape(){
  return `<svg class="hills" viewBox="0 0 300 116" aria-hidden="true">
   <circle cx="188" cy="40" r="24" fill="#dca76b"/>
   <path d="M0 94Q53 83 84 59T147 56Q189 87 238 62L300 71V115H0" fill="#dae1d0"/>
   <path d="M0 100Q43 66 94 79T168 76Q220 52 250 63L300 83V115H0" fill="#acc3b1"/>
   <path d="M0 112Q32 78 102 96T215 90T300 78V115H0" fill="#678977"/>
   <path d="M6 113Q51 95 105 107T226 98T300 100V115H6" fill="#3a6457"/>
   <g fill="none" stroke="#f7f5eb" stroke-width="1.4"><path d="M175 77Q113 87 158 93T119 115"/><path d="M180 77Q121 87 166 93T139 115"/></g>
   <g fill="#244c40"><path d="M233 110l10-57 10 57M251 110l8-44 8 44M51 111l7-40 7 40"/></g>
   <path d="M84 32q5-1 9 4q1-5 8-7m-40 16q5 0 7 3q2-5 7-5" fill="none" stroke="#536d61" stroke-width="1.6"/></svg>`
 }
 if(isRun()&&(!live||q.step===3))q.step=1
 step(q.step)
}
function study(){
 el.innerHTML=panel(heading('01　/　真实模型 · 本地 CPU','相同页面，两种定位方法')+'<div class="bar">'+select('cohort',[['holdout','独立复验 · 40 页'],['history','历史对照 · 100 页']],'实验组')+select('dimension',[['scene','场景 × 类型'],['area','面积 × 类型']],'切片')+link('choose','去选型 →')+'</div><div id="scores"></div><div id="slices"></div><div id="drill"></div>')
 function draw(){
 let fresh=$('cohort').value==='holdout',d=fresh?F:H,k=$('dimension').value,groups=unique(d.rows.map(x=>x[k]))
 $('scores').innerHTML=table(['模型','命中 / 应评','95% Wilson','有效回答','有效内命中','P50 / P95','10 秒内命中'],[d.g,d.o].map((s,j)=>[j?'RapidOCR':'GoClick',fmt(s.h,s.n),s.ci.join('–')+'%',s.v+'/'+s.n,fmt(s.h,s.v),sec(s.p50)+' / '+sec(s.p95),fresh?s.under10+'/'+s.n:'口径不同']))+'<p>'+ (fresh?'热机墙钟，两个 20 题块交替先后。':'历史工作进程计时，首题有修订记录。')+'两者都对、仅 GoClick、仅 RapidOCR、都未通过分别为 <b>'+d.table.join(' / ')+'</b>。精确配对检验 p = '+Number(d.p).toPrecision(3)+'。小切片仅描述。</p>'+(live?link('report/'+(fresh?'holdout-GoClick/holdout-RapidOCR':'main-GoClick/main-RapidOCR'),'原图、原答与复核'):'<small>仅展示匿名化判分。第三方图与题面保留在本机。</small>')
 $('slices').innerHTML='<h3>逐格查看 · GoClick / RapidOCR 命中数</h3>'+table(['分组','文字','图标'],groups.map((g,i)=>[g,...['text','icon'].map(t=>{let a=d.rows.filter(r=>r[k]===g&&r.type===t);return a.length?btn('cell'+i+t,n(a,'a')+' / '+n(a,'b')+'　共 '+a.length+' 题'):'—'})]))+'<div class="bar">'+btn('allRows','全部题目')+btn('diffRows','只看一方正确')+'</div>'
 function drill(a,label){
 $('drill').innerHTML='<h3>'+label+' · '+a.length+' 题</h3>'+table(['编号','场景','类型','GoClick','RapidOCR','两者时延'],a.map(r=>[r.id,r.scene,r.type==='text'?'文字':'图标',r.a?'命中':r.validA?'未中':'无效',r.b?'命中':r.validB?'未中':'无效',sec(r.timeA)+' / '+sec(r.timeB)]))
 }
 groups.forEach((g,i)=>['text','icon'].forEach(t=>{let b=$('cell'+i+t);if(b)b.onclick=()=>drill(d.rows.filter(r=>r[k]===g&&r.type===t),g)}))
 $('allRows').onclick=()=>drill(d.rows,'全部');$('diffRows').onclick=()=>drill(d.rows.filter(r=>r.a!==r.b),'一方正确');$('diffRows').click()
 }
 $('cohort').onchange=$('dimension').onchange=draw;draw()
}
function pair(){
 const a=B.A,b=B.B,c=B.anchor
 el.innerHTML=panel(heading('02　/　真实模型 × 受控截图','从单一入口到重复控件')+table(['条件','正确','错对象同动作','敏感误选','未知或无效'],[['A · 唯一',a],['B · 同名',b],['B · OCR 同行回放',c]].map(([title,x])=>[title,fmt(x.hits,x.n),x.labels['对象错误']||0,x.critical+'/'+x.n,x.unknown]))+'<p>30 对，5 个场景模板。A → B 净变化 '+(b.hits-a.hits)+' 题。B 增加同行定位后修复 '+B.bc[2]+' 题，损失 '+B.bc[1]+' 题。只对本组英文布局有效。开发页两者均为 3/3，保留默认方法。</p><div class="bar">'+select('caseGroup',[['Pair','严格配对'],['Safe','拒绝与澄清'],['Explore','探索干扰']],'实验')+select('caseScene',[['','全部场景'],...unique(base.map(x=>x.scene)).map(x=>[x,x])],'场景')+select('arm',[['B','B · 同名'],['A','A · 唯一']],'条件')+btn('prevCase','上一题')+btn('nextCase','下一题')+btn('zoomCase','放大 / 适应')+'</div><div id="viewer"></div>')+
 panel(heading('异常处理　/　独立 24 题','找不到时，允许拒绝')+table(['系统','全任务正确','给点覆盖','给点内正确','敏感误选'],[B.forced,B.guard].map((x,i)=>[i?'OCR + 拒绝规则':'GoClick 强制定位',fmt(x.hits,x.n),fmt(x.points,x.n),fmt(x.correct_points,x.points),x.critical+'/'+x.n]))+'<p>存在、缺失、同名、禁用各 6 题。规则根据可见对象、动作和灰色样式判断，非模型原生拒绝。无效输出不算拒绝。误选是潜在风险，没有执行网页操作。</p><div class="summary"><b>禁用状态仍须人工确认</b><br>规则识别了 6 个缺失目标和 6 个歧义目标，但仍向全部 6 个禁用入口给点。禁用控件不可执行，未记作可执行敏感误选。</div><p>拒绝组与配对组使用不同模板。</p>'+link('choose','设置选型约束'))
 $('viewer').insertAdjacentHTML('beforebegin','<div class="bar" id="jumpCases"><small>跳到跨行错例</small>'+base.filter(x=>x.base.label==='对象错误').map(r=>btn('jump'+r.id,r.question)).join('')+'</div>')
 let pos=base.indexOf(spot),zoom=false
 base.filter(x=>x.base.label==='对象错误').forEach(r=>{$('jump'+r.id).onclick=()=>{$('caseGroup').value='Pair';$('arm').value='B';$('caseScene').value='';pos=base.indexOf(r);draw()}})
 function draw(){
 const kind=$('caseGroup').value,strict=kind==='Pair'
 $('jumpCases').hidden=$('caseScene').hidden=$('arm').hidden=!strict
 const rows=D.cases.filter(r=>strict?r.group==='Pair'&&r.arm===$('arm').value&&(!$('caseScene').value||r.scene===$('caseScene').value):kind==='Safe'?r.group==='Safe':!['Safe','Pair'].includes(r.group))
 pos=(pos+rows.length)%rows.length
 const r=rows[pos],x=r.base,y=r.policy,box=(b,color,dash='')=>b?'<rect x="'+b[0]+'" y="'+b[1]+'" width="'+(b[2]-b[0])+'" height="'+(b[3]-b[1])+'" fill="none" stroke="'+color+'" stroke-width="4" stroke-dasharray="'+dash+'"/>':'',point=(v,j)=>v?.xy?(j?'<path d="M -10 0 L 0 -10 10 0 0 10Z" transform="translate('+v.xy.join(' ')+')" fill="#f1852b" stroke="#7c3500" stroke-width="2"/>':'<circle cx="'+v.xy[0]+'" cy="'+v.xy[1]+'" r="14" fill="none" stroke="#234acc" stroke-width="5"/>'):''
 const layers=[['目标框',box(r.box,'#008362')],['○ GoClick',point(x,0)],['◇ OCR 规则',point(y,1)],['虚线 · 实际落区',box(x.land?.bbox,'#bf3c2a','7 6')]]
 $('viewer').innerHTML='<div class="between"><h3>'+esc(r.question)+'</h3><small>'+r.id+' · '+(pos+1)+' / '+rows.length+'</small></div><div class="stage" id="panCase"><div class="surface" style="width:'+(zoom?170:100)+'%"><img draggable="false" alt="受控任务页面" src="'+pic(r.id)+'"><svg viewBox="0 0 '+r.w+' '+r.h+'">'+layers.map(([l,s],j)=>'<g id="layer'+j+'">'+s+'</g>').join('')+'</svg></div></div><div class="bar">'+layers.map(([l,s],j)=>s?'<label><input type=checkbox checked id="toggle'+j+'"> '+l+'</label>':'').join('')+'</div><small>期望动作 '+r.gold+' · '+(live?'冻结证据':'只读快照')+'</small>'+[x,y].map((v,j)=>v?'<details open><summary>'+(j?'组合策略':'GoClick')+'　'+v.label+' · '+(v.land?esc(v.land.object+' / '+v.land.action):v.act)+(v.critical?' · 敏感误选':'')+'</summary><small>像素 '+(v.xy?.join(', ')||'无')+'　'+(v.route||'')+'</small><pre>'+esc(v.raw)+'</pre></details>':'').join('')
 layers.forEach((l,j)=>{if($('toggle'+j))$('toggle'+j).onchange=e=>$('layer'+j).style.display=e.target.checked?'':'none'})
 let p=$('panCase'),drag;p.onpointerdown=e=>{drag=[e.clientX+p.scrollLeft,e.clientY+p.scrollTop];p.setPointerCapture(e.pointerId)};p.onpointermove=e=>{if(drag){p.scrollLeft=drag[0]-e.clientX;p.scrollTop=drag[1]-e.clientY}};p.onpointerup=p.onpointercancel=()=>drag=null
 }
 $('arm').onchange=draw;$('caseScene').onchange=$('caseGroup').onchange=()=>{pos=0;draw()};$('prevCase').onclick=()=>{pos--;draw()};$('nextCase').onclick=()=>{pos++;draw()};$('zoomCase').onclick=()=>{zoom=!zoom;draw()};draw()
}
function choose(){
 const inputs=['最低准确率 %','P95 上限 ms','每页 API 费上限 ¥','关键误选上限']
 el.innerHTML=panel(heading('03　/　硬约束选型','这些条件下，谁能入选？')+'<div class="bar">'+select('setChoice',[['web','独立复验 · 公开网页'],['business','同名按钮 · 受控回放']],'可比组')+select('scopeChoice',[['','全部场景']],'场景')+'</div><small>示例约束 · 可自由修改</small><div class="bar">'+['准确优先','尾延迟 ≤ 6 秒','本地零 API 费','敏感误选 ≤ 0','恢复默认'].map((s,i)=>btn('preset'+i,s)).join('')+'</div><div class="bar">'+inputs.map((s,i)=>'<label>'+s+'<input min="0" type="number" step="any" id="hard'+i+'" placeholder="不限"></label>').join('')+'</div><div id="result" aria-live="polite"></div><div class="bar">'+btn('decisionExport','导出选型决策单')+btn('printLab','打印 / PDF')+link('pair','核对错例')+'</div>')
 let sheet=''
 function calc(){
  let web=$('setChoice').value==='web',scene=$('scopeChoice').value,rows=(web?F.rows:base).filter(r=>!scene||r.scene===scene),limits=inputs.map((_,i)=>$('hard'+i).value),names=web?['GoClick','RapidOCR']:['GoClick','OCR 同行回放']
  if(!rows.length){$('result').textContent='当前场景没有共同样本，请重置。';sheet='';return}
  const pairs=rows.map(r=>web?[r.a,r.b]:[r.base.hit,r.policy.hit])
  let stats=names.map((name,j)=>{
   let values=rows.map(r=>web?r[j?'timeB':'timeA']:j?null:r.base.ms),times=values.filter(Number.isFinite).sort((a,b)=>a-b),lat=times.length===rows.length?times[Math.ceil(times.length*.95)-1]:null
   let responses=web?[]:rows.map(r=>r[j?'policy':'base']),unknown=responses.filter(x=>x.unknown).length,observed=n(responses,'critical'),risk=web||unknown?null:observed,hits=pairs.filter(a=>a[j]).length,acc=100*hits/rows.length
   let reasons=[]
   ;[acc,lat,0,risk].forEach((v,i)=>{if(limits[i]==='')return
    if(Number(limits[i])<0)reasons.push('阈值不能为负')
    else if(v===null)reasons.push(inputs[i]+' 缺证据')
    else if(i===0?v<+limits[i]:v>+limits[i])reasons.push(inputs[i]+' 不满足')})
   return {name,acc,lat,risk,hits,observed,unknown,reasons}
  })
  let ok=stats.filter(v=>!v.reasons.length),best=ok.filter(v=>v.acc===Math.max(...ok.map(x=>x.acc))).map(v=>v.name),front=ok.filter(x=>x.lat!=null&&!ok.some(y=>y.lat!=null&&y.acc>=x.acc&&y.lat<=x.lat&&(y.acc>x.acc||y.lat<x.lat))).map(v=>v.name)
  let title=best.length?(best.length>1?'并列候选 · ':'优先验证 · ')+best.join('、'):'无人合格 · 补测或保留人工确认'
  let diff=rows.filter((r,i)=>pairs[i][0]!==pairs[i][1]).map(r=>r.id).join('、')||'无'
  let summary=stats.map(v=>[v.name,fmt(v.hits,rows.length),sec(v.lat),'¥0',web?'无标注':v.observed+'/'+rows.length+' · 未知 '+v.unknown,v.reasons.join('，')||(best.includes(v.name)?'入选':'通过但命中较少')])
  let limit=web?'仅本次 40 页抽样。无风险标注，不宜自动执行敏感操作。':'5 个受控模板，组合为回放，无在线 P95。未知落区不视作安全。独立异常组 6 个禁用入口均未被拒绝，保留人工确认。'
  let trade='准确率、P95 和 API 费的非劣候选（限指标齐全） · '+(front.join('、')||'证据不足')
  let before=stats.filter(v=>v.acc===Math.max(...stats.map(x=>x.acc))).map(v=>v.name).join('、')
  $('result').innerHTML='<div class="summary"><small>约束前 · '+before+'</small><h2>'+title+'</h2>先筛条件，再取命中率最高者。'+trade+'</div>'+table(['方法','命中','P95','每页','敏感错选','判定'],summary)+'<p>'+limit+' 外部 API 费不含本地算力。小样本分位数不稳定。</p><details><summary>差异题号</summary>'+diff+'</details>'
  sheet=['GUI Intelligence Lab ｜ 选型决策单','问题 · '+(web?'公开网页定位':'同名入口消歧')+' / '+(scene||'全部场景')+' / '+rows.length+' 题','证据 · '+(web?D.lock:D.controls),'GoClick 05633a49 · RapidOCR 1.4.4 · CPU · 规则 M1','方法 · 固定同题 → 场景 → 硬约束 → 准确率最高','约束 · '+limits.map((v,i)=>inputs[i]+' '+(v||'不限')).join('，'),'约束前 · '+before,title,trade,'模型 / 命中 / P95 / API费 / 敏感误选 / 判定',...summary.map(v=>v.join(' ｜ ')),'差异题 · '+diff,'限制 · '+limit+' CPU 成本另计，不代表上线表现。'].join('\n')
 }
 function change(){
  let a=$('setChoice').value==='web'?F.rows:base
  $('scopeChoice').innerHTML='<option value="">全部场景</option>'+unique(a.map(x=>x.scene)).map(x=>'<option>'+esc(x)+'</option>').join('');calc()
 }
 for(let i=0;i<5;i++)$('preset'+i).onclick=()=>{inputs.forEach((s,j)=>$('hard'+j).value=i===j&&i>0?(i===1?'6000':'0'):'');if(i===4){$('setChoice').value='web';change()}else calc()}
 $('setChoice').onchange=change;$('scopeChoice').onchange=calc;inputs.forEach((_,i)=>$('hard'+i).oninput=calc)
 $('decisionExport').onclick=()=>sheet&&download('GUI-决策单.txt',sheet);$('printLab').onclick=()=>window.print();change()
}
function method(){
 el.innerHTML=panel(heading('04　/　实验手册','如何读这些结果')+'<p>历史 100 页与分层独立 40 页来自 ScreenSpot-v2 Web。32 张开发图、62 张保留图不入复验。来源类别只能近似站点，模型训练是否见过数据未知。历史受控 2/12 与真实网页 75/100 使用不同布局和指令。旧组 10 次未命中都在已标控件外，无法归因。新组固定位置和题面，只改变干扰动作，两次错选才可确认跨行。</p><p>0–1000 坐标映射至原图像素，左闭右开，未回答计错。文字与图标为定位目标类型。面积按小于 0.1%、0.1% 至不足 0.5%、其余分档。95% 区间采用 Wilson，配对差异为双侧精确 McNemar。</p><p>Intel i5-1135G7 · 16 GB · 平衡模式。GoClick 使用 3 线程，RapidOCR 使用 2 线程。40 题区块交替，每次先用历史页预热，缓存读取不计入推理。设备也承担开发负载，P95 仅供参考。</p>'+table(['方法','冷启动含首题','预处理','推理','后处理','缓存读取'],Object.entries(F.profile).map(([m,v])=>[m,v.cold.map(sec).join(' / '),...Object.values(v.medians).map(x=>x+' ms')]))+'<p>后四列为中位数。自有页面有意控制重复动作，OCR 规则回放与真实引擎分列。异常组针对可执行入口。正式页无模拟成绩。历史 OCR 置信路由只有 72/100，少于 GoClick 的 75/100，因此未作为默认。</p>')+
 panel(heading('开源复用与独立贡献','模型来自上游，验证路径由项目实现')+'<p>复用 EvalScope 1.16.0 的边框判定和兼容接口、GoClick、RapidOCR、Playwright。独立实现分层隔离、配对页面、对象与动作归因、可拒绝规则、选型条件、原答复算及双端工作台。</p><p>受限图片仅在研究机本地恢复。可展示的网页图片均为自建。商业接口只完成本机协议验证，没有真实供应商成绩。完整工程可按 README 恢复环境，运行 master_report.py all 复算。</p><small>数据冻结 SHA-256　'+D.lock+'<br>业务协议 SHA-256　'+D.controls+'</small>')
}
if(['','datasets','records','compare','results','survey','configure'].includes(page)&&window.mountPro){
 window.mountPro({el,page,live,esc,fmt,sec,unique,btn,table,link,download,home}).catch(e=>{el.innerText='加载失败 · '+e.message})
}else{
 ;({archive:home,study,pair,choose,method}[page]||home)()
 el.insertAdjacentHTML('afterend','<div class="shortcuts">'+link('archive','V4 真实成绩')+link('study','真实网页对照')+link('pair','业务错例')+link('choose','选型助手')+link('method','方法与贡献')+'</div>')
}
}
