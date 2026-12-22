window.mountPro=async function({el,page,live,esc,fmt,sec,unique,btn,table,link,download,home}){
 const $=id=>el.querySelector('#'+id),val=id=>$(id)?.value||'',on=(i,f,e='onclick')=>{if($(i))$(i)[e]=async ev=>{try{await f(ev)}catch(e){message(e.message)}}}
 const api=window.proRequest,save=(name,a)=>download(name+'.json',JSON.stringify(a,null,2))
 const field=(s,h)=>'<label class="field">'+s+h+'</label>',options=(id,a,v,label)=>field(label,'<select id="'+id+'">'+a.map(s=>{let [k,l]=Array.isArray(s)?s:[s,s];return '<option value="'+esc(k)+'" '+(k===v?'selected':'')+'>'+esc(l)+'</option>'}).join('')+'</select>')
 const pick=(id,a,v,label)=>options(id,[['','全部'],...unique(a)],v,label)
 const input=(id,label,v='',type='text')=>field(label,'<input id="'+id+'" type="'+type+'" value="'+esc(v)+'">')
 const action=(i,s)=>'<button class="cta" id="'+i+'">'+s+'</button>'
 const pane=s=>'<section class="sheet">'+s+'</section>',line=s=>'<div class="actions">'+s+'</div>',hint=s=>'<p class="hint">'+s+'</p>'
 const msg=document.createElement('div');msg.setAttribute('role','status');msg.className='proMsg';el.before(msg)
 function message(v){msg.innerText=v;if(v)msg.scrollIntoView({block:'nearest'})}
 el.classList.add('proView');el.innerHTML=hint('正在读取本机目录…')
 let db=live?await api({op:'init'}):window.PRO
 if(!el.isConnected)return
 const storage='gui-pro-7-'+(live?'work':'offline')
 let state={}
 try{state=JSON.parse(sessionStorage.getItem(storage)||'{}')}catch{}
 const remember=()=>{try{sessionStorage.setItem(storage,JSON.stringify(state))}catch{}}
 let wizard=state.wizard||{models:['GoClick'],source:'Studio 5',dim:'对象消歧',count:3,split:'验证',side:960,template:'P1',seed:0,timeout:150}
 if(state.previous?.scale===30)delete state.previous
 if(state.repeat?.scale===30)delete state.repeat
 delete wizard.perPage
 if(state.previous?.perPage)delete state.previous
 if(state.repeat?.perPage)delete state.repeat
 wizard.models=wizard.models.filter(k=>live?db.models[k]?.ready:db.models[k])
 function resetSurvey(){
  wizard.scenes=['人工浏览']
  wizard.scale=15
  wizard.pageSeed=crypto.getRandomValues(new Uint32Array(1))[0]
  wizard.ability="all"
  delete wizard.scope
  delete state.repeat
 }
 if(!state.pages20){state.pages20=true;
  delete state.previous;delete state.repeat;wizard.single=false;state.public16=true
  resetSurvey();state.wizard=wizard;remember()
 }
 const img=i=>live?window.proImage(i):window.PICTURES?.[i]||''
 const rules=['按 NFKC、大小写与空白规范化后精确匹配，另计字符编辑距离 / 参考字符数。','只接受图标的标准名称，不按坐标打分。','坐标 0–1000 映射原图像素，左上含右下不含。越界或缺答计错。','按题面要求匹配相对方位。','比对启用或禁用状态。无法判断单列，仍计错。','以指定对象和动作的交叉控件为目标。即使禁用也定位，不执行。','按 JSON 键与规范化值做字段匹配，显示字段准确率、精确率、召回率及 F1。','精确比对页面功能标题，不推断操作成功率。','仅接受正确坐标或 not_found、ambiguous、disabled。无效坐标不算拒绝。','同一对象在宽窄视口配对，按命中率变化计算。']
 const active=r=>['排队','运行中','停止中'].includes(r.status)
 const showModel=k=>db.models[k]?.model||k
 const route=(k,ids)=>{if(ids){state.focus=ids;remember()}location.hash='6/'+k}
 const snap=()=>{state.wizard=wizard;remember()}
 const web='ScreenSpot-v2'
 const label=s=>({'购物来源':'电商购物','Orders':'订单','Tickets':'工单','Invoices':'发票','Access':'权限','Messages':'消息','Files':'文件','Articles':'文章','Projects':'项目','工具来源':'在线工具','论坛来源':'社区论坛','后台管理':'后台管理'}[s]||s)
 const sourceName=s=>s==='WebClick'?'公开标注 · WebClick':s==='真实网页 · 多元素'?s:s==='导入 · 真实站点采集'?'真实网站采集':s==='真实网页'?'真实网页':s===web?'真实网页 · ScreenSpot-v2':s.startsWith('导入')?s:'受控网页 · '+s
 const hosts7=window.GUI_SITES||{}
 for(const p of db.pages)if(hosts7[p.sha]){p.host=hosts7[p.sha];p.kind='文字控件'}
 // Show distinct sites before additional pages from the same host.
 const targets=db.elements||{}
 const parentId=id=>targets[id]?.parent||id
 const targetGroups=new Map()
 for(const [id,t] of Object.entries(targets)){
  if(!targetGroups.has(t.parent))targetGroups.set(t.parent,[])
  targetGroups.get(t.parent).push({...t,id})
 }
 const visitedSites=new Set()
 const wc='WebClick'
 const isPublic=p=>p.source===wc||p.source===web
 const fineIds=new Set(db.fineIds||[])
 const abilities={all:'控件定位',fine:'精细定位',text:'文字控件定位',icon:'图标定位'}
 const pageTargets=p=>(targetGroups.get(p.id)||[]).filter(t=>page!=='configure'||wizard.ability!=='fine'||fineIds.has(t.id))
 const wcLabel=p=>p.source===wc?'WebClick · '+pageTargets(p).length+' 题':''
 const publicDetails=p=>!live?'':p.source===web?'<details class="pub15"><summary>点题看框 · 1 题</summary><button data-target15="'+esc(p.id)+'" data-source="'+web+'">查看英文原题与答案框</button></details>':'<details class="pub15"><summary>点题看框 · '+pageTargets(p).length+' 题</summary><ol>'+pageTargets(p).map(t=>'<li><button type="button" data-target15="'+esc(t.id)+'">'+esc(t.name)+'</button></li>').join('')+'</ol></details>'
 const manifests=new Map()
 function bindPublic(node){
  node.onclick=async event=>{
   const choice=event.target.closest('[data-target15]')
   if(!choice)return
   const card=choice.closest('figure'),a=card.querySelector('a')
   const clear=()=>{card.querySelectorAll('[data-target15]').forEach(b=>b.setAttribute('aria-pressed','false'));a.querySelector('.mark15')?.remove()}
   const prev=choice.getAttribute('aria-pressed')==='true'
   clear()
   if(prev)return
   choice.setAttribute('aria-pressed','true')
   try{
    const source=choice.dataset.source||wc
    if(!manifests.has(source))manifests.set(source,api({op:'manifest',source}).then(rows=>new Map(rows.map(r=>[r.id,r]))))
    const r=(await manifests.get(source)).get(choice.dataset.target15)
    if(source===web)choice.innerText=r.tasks['控件定位'][0]
    if(!choice.isConnected||choice.getAttribute('aria-pressed')!=='true')return
    const [x,y,l,b]=r.tasks['控件定位'][1],[w,h]=r.size
    const box=document.createElement('span')
    box.className='mark15'
    box.style.cssText='left:'+100*x/w+'%;top:'+100*y/h+'%;width:'+100*(l-x)/w+'%;height:'+100*(b-y)/h+'%'
    a.classList.add('frame15');a.append(box)
   }catch{manifests.clear();clear();message('标注读取失败，请重新点选。')}
  }
 }
 const real=db.pages.filter(p=>p.source===wc||p.source===web||p.source==='公开站点'||p.source==='导入 · 真实站点采集'||hosts7[p.sha]).map(p=>{
  const key=p.scene+'|'+p.host
  const rank=p.source===wc?3:!p.host?2:visitedSites.has(key)?1:0
  visitedSites.add(key)
  return {p,rank}
 }).sort((a,b)=>a.rank-b.rank).map(item=>item.p)
 function selector(id,pool,chosen,change){
  const order=['日历操作','智能体浏览','在线工具','电商购物','人工浏览','后台管理','社区论坛']
  const rank=s=>order.includes(label(s))?order.indexOf(label(s)):order.length
  const scenes=unique(pool.map(p=>p.scene)).sort((a,b)=>rank(a)-rank(b))
  const chips=[...scenes,'']
  function paint(){
   $(id).innerHTML='<div class="scene7">'+chips.map((s,i)=>'<button id="chip'+(s?i+1:0)+'" aria-pressed="'+(s?chosen.includes(s):chosen.length===scenes.length)+'">'+esc(s?label(s):'全部场景')+' <small>'+pool.filter(p=>!s||p.scene===s).length+'</small></button>').join('')+'</div>'
   chips.forEach((s,i)=>on('chip'+(s?i+1:0),()=>{
    chosen=!s?scenes:chosen.length===scenes.length?[s]:chosen.includes(s)?chosen.filter(v=>v!==s):[...chosen,s]
    if(!chosen.length)chosen=id==='chips7'?[s]:scenes
    paint();change(chosen)
   }))
  }
  paint()
 }
 function survey(){
  if(wizard.single||wizard.models.some(m=>db.models[m].cloud))return setup()
  head(1)
  const usable=real.filter(p=>isPublic(p)&&p.available&&!p.sealed),all=unique(usable.map(p=>p.scene))
  let chosen=(wizard.scenes||[]).filter(g=>all.includes(g))
  if(!chosen.length)chosen=all.includes('人工浏览')?['人工浏览']:all.slice(0,1)
  let scope={'真实网页':chosen}
  if(![5,15,100].includes(wizard.scale))wizard.scale=15
  const nonce=crypto.randomUUID()
  let ticket=0,plan
  $('leaf').innerHTML='<h1>选择评测场景</h1>'+hint('已选 '+wizard.models.map(m=>esc(showModel(m))).join('、')+'。仅使用公开标注。各场景随机抽图，数量不足时全取。每页抽 1–5 个标注，所有模型共用同一批题。两套题库分开计分。')+
    '<div class="work11"><div id="packs"></div><div class="order11"><small>本次评测</small><h2>'+esc(wizard.models.map(showModel).join(' × '))+'</h2>'+line(options('scale',[[5,'快速 · 每场景 5 张'],[15,'标准 · 每场景 15 张'],[100,'深入 · 全部匹配网页']].map(([n,s])=>[String(n),s]),String(wizard.scale||15),'样本量')+'<div id="abilityField19" style="width:100%"></div>')+
    '<div id="quote6" role="status"></div>'+line(btn('shuffle20','重新抽样'))+line(action('launch6','开始真实评测 →')+btn('back5','重新选模型'))+'<details><summary>更多工具</summary>'+btn('advanced6','高级配置与预测文件')+'</details></div></div>'
  let previewPage=0,showAssigned
  function draw(){
   $('packs').innerHTML='<div id="chips7"></div><div id="sample7"></div>'
   selector('chips7',usable,chosen,a=>{chosen=a;previewPage=0;draw()})
   scope=Object.fromEntries(unique(usable.map(p=>p.source)).map(s=>[s,unique(usable.filter(p=>p.source===s&&chosen.includes(p.scene)).map(p=>p.scene))]).filter(([,a])=>a.length));wizard.scenes=chosen
   const allowed=Object.entries(abilities).filter(([key])=>!scope[wc]||['all','fine'].includes(key))
   const changed=wizard.ability&&!allowed.some(([key])=>key===wizard.ability)
   if(!wizard.ability||changed)wizard.ability='all'
   const k=wizard.ability
   $('abilityField19').innerHTML=options('ability19',allowed,k,'评测能力')+hint((changed?'新增场景未标注控件类型，已切回控件定位。':'')+(k==='fine'?'目标框小于整张截图面积的 0.2%。':k==='all'?'根据公开答案框判断落点是否命中。':'只抽取题库中标为'+(k==='icon'?'图标':'文字')+'的目标。'))
   on('ability19',()=>{wizard.ability=val('ability19');previewPage=0;draw()},'onchange')
   const groups=chosen.map(g=>{
    const pool=usable.filter(p=>p.scene===g&&(k==='all'||(k==='fine'?(p.source===wc?pageTargets(p).length:fineIds.has(p.id)):p.kind===k)))
    if(pool[0]?.source===wc){
     if(k==='fine')return pool.sort((a,b)=>pageTargets(b).length-pageTargets(a).length)
     const first=pool.find(p=>targetGroups.get(p.id)?.length>=5)
     return first?[first,...pool.filter(p=>p!==first)]:pool
    }
    const other=pool.filter(p=>!targetGroups.has(p.id)).map(p=>p.id).sort()[0]
    return [...pool.filter(p=>targetGroups.has(p.id)),...pool.filter(p=>p.id===other),...pool.filter(p=>!targetGroups.has(p.id)&&p.id!==other)]
   })
   const examples=Array.from({length:Math.max(0,...groups.map(a=>a.length))},(_,j)=>groups.map(a=>a[j]).filter(Boolean)).flat()
   const step=chosen.length>6?9:6
   function samples(){
    const total=examples.length,first=previewPage*step,last=Math.min(total,first+step)
    if(!total)return
    $('sample7').innerHTML=line('<b>可评测 '+total+' 张</b>'+hint('预览 '+(first+1)+'–'+last+' · 翻页不改变抽题')+btn('prevSamples','上一组')+btn('nextSamples','下一组'))+
     '<div class="grid7">'+examples.slice(first,last).map(p=>'<figure data-shot="'+esc(p.id)+'"><a href="'+img(p.id)+'" target="_blank" rel="noopener"><img loading="lazy" alt="'+esc(label(p.scene)+' · '+(p.host||p.id))+'" src="'+img(p.id)+'"></a><figcaption>'+esc(label(p.scene))+'<small>'+esc(wcLabel(p)||p.host||web+' · '+p.id)+'</small></figcaption>'+(isPublic(p)?publicDetails(p):targetGroups.has(p.id)?'<div class="kinds14">'+targetGroups.get(p.id).map(t=>'<span title="'+esc(t.name)+'">'+esc(t.kind)+'</span>').join('')+'</div>':'')+'</figure>').join('')+'</div>'
    bindPublic($('sample7'));$('sample7').syncCards?.()
    $('prevSamples').disabled=!first;$('nextSamples').disabled=last===total
    on('prevSamples',()=>{previewPage--;samples()})
    on('nextSamples',()=>{previewPage++;samples()})
   }
   showAssigned=assigned=>{
    examples.sort((a,b)=>Number(assigned.has(b.id))-Number(assigned.has(a.id)))
    previewPage=0;samples()
   }
   samples()
   if(usable.length)preview();else{$('quote6').innerText='请恢复真实网页原图。历史成绩仍可从模型对比查看。';$('launch6').disabled=true}
  }
  const request=()=>({scope,multi:true,page_seed:wizard.pageSeed,ability:wizard.ability,models:wizard.models,count:+val('scale'),nonce})
  async function preview(){
   let id=++ticket;plan=null;delete $('sample7').syncCards;$('sample7').querySelectorAll('.selected14').forEach(f=>f.classList.remove('selected14'));$('launch6').disabled=true;$('quote6').innerHTML=hint('正在核对题量与可用缓存…');wizard.scope=scope;wizard.scale=+val('scale');snap()
   $('quote6').innerText='正在核对截图和模型…'
   if(!Object.keys(scope).length){$('quote6').innerText='请选择场景。';return}
   try{
    const r=await api({op:'survey',...request()});if(id!==ticket||!el.isConnected)return
    const selection=JSON.stringify([scope,+val('scale'),...(wizard.ability==='all'?[]:[wizard.ability])])
    const sequence=JSON.stringify(r.groups.map(g=>[g.dim,g.source,g.ids]))
    if(state.repeat&&(state.repeat.selection!==selection||state.repeat.sequence!==sequence)){
     $('quote6').innerHTML=hint('题库或任务范围已变化，无法按原题比较。')+btn('unlock11','作为新实验')
     on('unlock11',()=>{delete state.repeat;remember();preview()});return
    }
    r.snapshot={selection,sequence,pageSeed:wizard.pageSeed,ability:wizard.ability,models:[...wizard.models],scenes:[...chosen],scale:+val('scale')}
    const calls=r.groups.reduce((t,g)=>t+g.calls-g.cached,0),screens=unique(r.groups.flatMap(g=>g.ids).map(parentId)).length
    const assigned=new Set(r.groups.flatMap(g=>g.ids).map(parentId))
    showAssigned(assigned)
    const syncCards=()=>$('sample7').querySelectorAll('figure').forEach(f=>f.classList.toggle('selected14',assigned.has(f.dataset.shot)))
    $('sample7').syncCards=syncCards
    syncCards()
    $('quote6').innerHTML='<div class="summary"><small>元素量 · 自动匹配</small><br><b>'+screens+' 张截图 · '+r.groups.reduce((t,g)=>t+g.n,0)+' 个元素 · 预计 '+calls+' 次新请求</b><br>'+(!calls?'全部复用已有真实推理 · 无新增费用':wizard.models.some(m=>m.startsWith('user_'))?'自定义服务耗时与费用未知':'本地推理 · API 费用 ¥0 · 约 '+calls+'–'+calls*25+' 秒，另计加载')+'</div><details><summary>已匹配 '+r.groups.length+' 组任务，查看题面与覆盖</summary>'+hint('抽样编号 '+wizard.pageSeed+' · 每页最多 5 个目标')+r.groups.map(g=>'<p><b>'+esc(g.source+' · '+abilities[wizard.ability]+' × '+g.n)+'</b>　'+esc(g.models.map(showModel).join('、'))+'<br>'+esc(g.question)+'</p>').join('')+'</details>'
    plan=r;$('launch6').innerText=calls?'开始真实评测 →':'复用实测结果，生成报告 →';$('launch6').disabled=false
   }catch(e){if(id===ticket&&el.isConnected){$('quote6').innerHTML=hint(esc(e.message))+btn('again11','重新核对');on('again11',preview)}}
  }
  on('shuffle20',()=>{delete state.repeat;wizard.pageSeed=crypto.getRandomValues(new Uint32Array(1))[0];previewPage=0;draw()})
  on('scale',preview,'onchange');on('advanced6',()=>setup());on('back5',()=>location.hash='6')
  on('launch6',async e=>{
   if(!plan)return
   const b=e.target;b.disabled=true
   try{const ids=await api({op:'launch',...request(),stamp:plan.stamp});state.previous=plan.snapshot;resetSurvey();snap();route('survey/'+ids[0],ids)}finally{b.disabled=false}
  })
  draw()
 }
 // The same renderer runs in the workbench and inside downloaded offline reports.
 function experiment(root,sets,state,host){
  const css=`:is(body,#studio) .exp9{font:13px/1.5 system-ui,sans-serif;font-variant-numeric:tabular-nums;color:#2b4168;padding:12px;background:#f1f5fc;border-radius:14px;overflow-wrap:anywhere}
:is(body,#studio) .exp9 *{box-sizing:border-box}
:is(body,#studio) .exp9 .eTitle,:is(body,#studio) .exp9 .ePick,:is(body,#studio) .exp9 .ePair{display:flex;align-items:center;flex-wrap:wrap;gap:10px}
:is(body,#studio) .exp9 .eTitle{margin-bottom:10px}
:is(body,#studio) .exp9>.eTitle b{font-size:18px}
:is(body,#studio) .exp9 .eTitle b{margin-right:auto}
:is(body,#studio) .exp9 small,:is(body,#studio) .exp9 .eFoot{font:12px/1.55 system-ui;color:#627897}
:is(body,#studio) .exp9 .ePick{align-items:end;margin:10px 0}
:is(body,#studio) .exp9 label{display:grid;gap:4px;font:12px/1.5 system-ui;color:#506689;flex:1 1 95px;min-width:0}
:is(body,#studio) .exp9 .ePick label:first-child{flex:3 1 280px}
:is(body,#studio) .exp9 select,:is(body,#studio) .exp9 button{font:13px system-ui;color:#304d80;cursor:pointer;border:1px solid #dce6f4;background:white;border-radius:6px;min-height:34px;padding:6px 9px;min-width:0;max-width:100%;margin:0}
:is(body,#studio) .exp9 select{width:100%}
:is(body,#studio) .exp9 button:hover{outline:2px solid #7797ee}
:is(body,#studio) .exp9 #save6{background:#486ade;color:white;border:0;padding:8px 16px}
:is(body,#studio) .exp9 .eStats,:is(body,#studio) .exp9 .eGrid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:10px;margin-bottom:10px}
:is(body,#studio) .exp9 .eStats{grid-template-columns:repeat(auto-fit,minmax(min(185px,100%),1fr))}
:is(body,#studio) .exp9 .eMetric,:is(body,#studio) .exp9 .eCard{background:white;border-radius:9px;min-width:0;padding:15px 17px;grid-column:span var(--cols);box-shadow:0 1px 3px #163c7106}
:is(body,#studio) .exp9 .eMetric{grid-column:auto;background:color-mix(in srgb,var(--ink) 10%,white);color:#4a6186;font-size:12px}
:is(body,#studio) .exp9 .eMetric strong{display:block;color:color-mix(in srgb,var(--ink) 77%,#102242);font:bold 29px/1.45 system-ui}
:is(body,#studio) .exp9 em{font:13px system-ui}
:is(body,#studio) .exp9 .eKey:before{content:"";display:inline-block;width:9px;height:9px;margin-right:6px;background:var(--ink);border-radius:2px}
:is(body,#studio) .exp9 .eScroll{overflow:auto;max-height:315px}
:is(body,#studio) .exp9 svg{position:static!important;inset:auto;pointer-events:auto;width:100%;display:block;height:185px}
:is(body,#studio) .exp9 text{font:10px system-ui;fill:#556b8e;text-anchor:middle}
:is(body,#studio) .exp9 .eDonut{display:flex;gap:15px;min-height:165px;align-items:center;justify-content:center;flex-wrap:wrap}
:is(body,#studio) .exp9 .eDonut>div:first-child{border-radius:50%;display:grid;place-items:center;width:125px;height:125px}
:is(body,#studio) .exp9 .eDonut>div:first-child b{width:88px;height:88px;border-radius:50%;display:grid;place-items:center;text-align:center;background:white}
:is(body,#studio) .exp9 .eDonut>div+div{flex:1 1 112px}
:is(body,#studio) .exp9 .eDonut>div+div div{display:flex;justify-content:space-between;gap:6px;padding:5px 0}
:is(body,#studio) .exp9 .eTiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(48px,1fr));gap:4px;max-height:220px;overflow:auto;padding:3px}
:is(body,#studio) .exp9 .eTiles button,:is(body,#studio) .exp9 td button{padding:4px 2px;border:none;min-height:24px;font:11px/1.5 system-ui;border-radius:4px}
:is(body,#studio) .exp9 table{width:100%;border-collapse:collapse;margin:0;font:12px/1.5 system-ui;min-width:0;white-space:nowrap}
:is(body,#studio) .exp9 th,:is(body,#studio) .exp9 td{padding:8px;text-align:center;border:1px solid #edf1fa;font-size:12px;color:#2c466d;background:transparent}
:is(body,#studio) .exp9 .eScroll th{position:sticky;top:0;background:#ffead4!important;z-index:1}
:is(body,#studio) .exp9 tr:nth-child(even){background:#f5f8fe}
:is(body,#studio) .exp9 .eFoot img{display:block;max-width:100%;max-height:460px;margin:10px auto}
:is(body,#studio) .exp9 .eFoot button{float:right}
@media(max-width:950px){:is(body,#studio) .exp9 .eCard{grid-column:span 12}:is(body,#studio) .exp9 .eStats{grid-template-columns:1fr 1fr}:is(body,#studio) .exp9{padding:6px}:is(body,#studio) .exp9 .eCard,:is(body,#studio) .exp9 .eMetric{padding:10px}:is(body,#studio) .exp9 .eMetric strong{font-size:23px}}
@media print{:is(body,#studio) .exp9 *{print-color-adjust:exact}:is(body,#studio) .exp9 .eCard,:is(body,#studio) .exp9 tr{break-inside:avoid}:is(body,#studio) .exp9 .eScroll,:is(body,#studio) .exp9 .eTiles{max-height:none;overflow:visible}:is(body,#studio) .exp9 #reset9,:is(body,#studio) .exp9 #pdf9{display:none}:is(body,#studio) .exp9 .eCard:last-child{break-inside:auto}:is(body,#studio) .exp9 svg{min-width:0!important}}`
  const style34=`:is(body,#studio) .exp9{--slate:#152f54;background:#f1f5fa;color:var(--slate);padding:18px;border-radius:16px}
:is(body,#studio) .exp9 .eTitle>b{font-size:15px}
:is(body,#studio) .exp9 .eCard{border:1px solid #dfe7f1;border-radius:14px;padding:18px;box-shadow:0 3px 9px #1e457405}
:is(body,#studio) .exp9 .eScroll th{background:#eaf0fb!important}
:is(body,#studio) .exp9 .eGrid{gap:14px}
:is(body,#studio) .exp9 .hero34{background:linear-gradient(113deg,#112949,#243f79);color:white;border-radius:16px;padding:22px 24px;margin:0 0 14px;display:grid;grid-template-columns:1.4fr 1fr;align-items:center;gap:22px}
:is(body,#studio) .hero34 .tag34{color:#baccf8;font-size:12px;font-weight:600;letter-spacing:.08em}
:is(body,#studio) .hero34 h2{font:700 clamp(20px,2vw,29px)/1.4 system-ui;color:white;margin:9px 0}
:is(body,#studio) .hero34 p{color:#e2ecff;line-height:1.8;margin:6px 0;font-size:14px}
:is(body,#studio) .hero34 .rank34{padding:14px 16px;background:#ffffff0d;border:1px solid #ffffff29;border-radius:12px;display:grid;gap:11px}
:is(body,#studio) .hero34 .rank34 strong{font-size:18px;color:white}
:is(body,#studio) .exp9 .line34{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
:is(body,#studio) .exp9 .track34{display:flex;border-radius:5px;overflow:hidden;height:10px;background:#ffffff30;margin:5px 0}
:is(body,#studio) .exp9 .legend34{display:flex;flex-wrap:wrap;gap:8px 16px;font-size:12px;margin:8px 0}
:is(body,#studio) .exp9 .eKey{font-weight:600}
:is(body,#studio) .exp9 .miss34{display:flex;align-items:center;justify-content:space-between;gap:10px;text-align:left;width:100%;margin-top:5px;padding:10px;background:#f7faff;border:1px solid #e4ebf6;border-radius:8px}
:is(body,#studio) .exp9 .miss34 span{display:block}
:is(body,#studio) .exp9 .miss34 b{font-size:13px}
:is(body,#studio) .exp9 .err34{margin:14px 0}
:is(body,#studio) .exp9 .err34 .track34{height:15px}
:is(body,#studio) .exp9 .heat34{display:grid;grid-template-columns:repeat(auto-fit,minmax(142px,1fr));gap:8px;max-height:295px;overflow:auto}
:is(body,#studio) .exp9 .heat34 button{height:auto;padding:9px;text-align:left;line-height:1.6;background:#fafcff}
:is(body,#studio) .heat34 .line34{padding:4px 7px;border-radius:6px;margin-top:4px}
:is(body,#studio) .exp9 .heat34 small{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
:is(body,#studio) .exp9 .info34{padding:12px 16px;background:#e7eef9;border-radius:10px;margin:10px 0;color:#425d80}
:is(body,#studio) .exp9 details{margin:12px 0}
:is(body,#studio) .exp9 summary{cursor:pointer;font-weight:600}
@media(max-width:780px){:is(body,#studio) .exp9 .hero34{grid-template-columns:1fr;padding:16px;gap:10px}:is(body,#studio) .exp9 .eCard{padding:12px}:is(body,#studio) .exp9{padding:6px}}
@media print{.exp9 *{print-color-adjust:exact}.exp9 .eCard,.hero34{break-inside:avoid}.exp9 .eScroll,.exp9 .heat34{max-height:none!important;overflow:visible!important}}
`
  const E=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
  const colors=['#6685f8','#13b49f','#f47377','#a1bc48','#996dd6','#f7a545','#4d7397','#be5e91']
  const uniq=a=>Array.from(new Set(a)),sum=a=>a.reduce((i,j)=>i+j,0),round=n=>+n.toFixed(1)
  const pct=(h,n)=>round(100*h/n)+'%', each=(list,fn)=>list.map(fn).join('')
  const sel=(key,title,list,v)=>`<label>${title}<select data-key="${key}">${each(list,([k,l])=>`<option value="${E(k)}" ${String(k)===String(v)?'selected':''}>${E(l)}</option>`)}</select></label>`
  const presets36={
   live:{complete:100,wait:5,min:75,penalty:2,budget:'',weights:{}},
   batch:{complete:80,wait:15,min:60,penalty:1,budget:'',weights:{}}
  }
  let draftConfig=null,opinion36=null
  function decision36(d){
   const node=root.querySelector('#decision36')
   if(!node)return
   const a=d.review, ledger=a.ledger, models=d.models,rows=d.rows
   const scenes=uniq(ledger.map(p=>p.scene)),first=ledger.filter(p=>p.ordinal===1)
   const missing=scenes.filter(s=>!rows.some(q=>q.scene===s))
   const sceneRates=(s,i,arr=rows)=>{
    const items=arr.filter(q=>q.scene===s)
    const pages=uniq(items.map(q=>q.page))
    return pages.length?sum(pages.map(p=>{
     const qs=items.filter(q=>q.page===p)
     return sum(qs.map(q=>+q.hits[i]))/qs.length
    }))/pages.length:null
   }
   const tbl=(head,body)=>'<div class="eScroll"><table><thead><tr>'+each(head,x=>'<th>'+x+'</th>')+'</tr></thead><tbody>'+body+'</tbody></table></div>'
   const tr=xs=>'<tr>'+each(xs,v=>'<td>'+v+'</td>')+'</tr>'
   const frac=(h,n)=>n?h+'/'+n:'未验证'
   const base=models.map((m,i)=>{
    const calls=first.map(p=>p.requests[i])
    const targets=calls.flatMap(c=>Object.values(c.targets))
    const elapsed=uniq(rows.map(q=>q.page)).map(p=>rows.find(q=>q.page===p).pageMs?.[i])
    const tokens=uniq(rows.map(q=>q.page)).map(p=>rows.find(q=>q.page===p).tokens?.[i])
    const times=elapsed.length&&elapsed.every(v=>v>0)?elapsed.sort((x,y)=>x-y):null
    const rates=scenes.map(s=>sceneRates(s,i))
    const hits=sum(rows.map(q=>+q.hits[i]))
    return {id:m.id,name:m.name,primary:targets.filter(x=>x==='hit').length,planned:targets.length,
     completed:calls.filter(c=>c.state==='done').length,requests:calls.length,
     valid:rows.filter(q=>!q.invalid[i]).length,hits,n:rows.length,rates,
     macro:missing.length?null:sum(rates)/scenes.length,
     p50:times?times[Math.ceil(times.length/2)-1]:null,p90:times?times[Math.ceil(times.length*.9)-1]:null,
     tokenPerHit:hits&&tokens.every(t=>t>0)?sum(tokens)/hits:null,fen:a.cost?.[i]?.totalFen??null}
   })
   const leaveOut=scenes.map(scene=>{
    const sub=rows.filter(q=>q.scene!==scene)
    return {scene,n:sub.length,hits:models.map((_,i)=>sum(sub.map(q=>+q.hits[i])))}
   })
   const inputs=(name,label,value,step='any')=>`<label>${E(label)}<input type="number" step="${step}" min="0" name="${E(name)}" value="${E(value)}"></label>`
   let mode='live',draft=null
   const pagesByScene=scenes.map(scene=>({scene,groups:[]}))
   const buckets=new Map()
   for(const q of rows){
    if(!buckets.has(q.page)){
     const group=[]
     buckets.set(q.page,group)
     pagesByScene.find(x=>x.scene===q.scene).groups.push(group)
    }
    buckets.get(q.page).push(q)
   }
   const form=p=>inputs('wait','P50 上限 / 秒',p.wait)+inputs('min','首轮交付下限 %',p.min)+inputs('complete','请求完成下限 %',p.complete)+inputs('penalty','框外错误代价',p.penalty)+inputs('budget','首轮账单上限 / 分（可空）',p.budget)+
    '<details><summary>场景权重 · 自动归一化</summary><div class="controls36">'+each(scenes,(s,i)=>inputs('s'+i,s,p.weights[s]??1))+'</div></details>'
   const archive=!!a.sha256
   const source=archive?'历史实测 · 全批次复算':'当前任务 · 仅已记录请求'
   const fail=ledger.flatMap(p=>p.requests).filter(c=>c.state!=='done').length
   node.innerHTML=`<style>
   #decision36{background:#fff;border:1px solid #dce6f7;border-radius:16px;padding:18px;margin:10px 0 16px;line-height:1.65;color:#244163}
   #decision36 h2{font-size:21px;margin:0 0 4px;color:#112950}
   #decision36 p{margin:7px 0} #decision36 summary{cursor:pointer;font-weight:600;color:#3156aa;padding:7px 0}
   #decision36 table{width:100%;font-size:13px;white-space:nowrap}#decision36 td,#decision36 th{padding:6px 10px}
   #decision36 .controls36{display:flex;flex-wrap:wrap;align-items:end;gap:8px;margin:8px 0}
   #decision36 label{display:grid;gap:4px;max-width:100%}
   #decision36 input{max-width:100%;width:112px;padding:7px;border:1px solid #cedbf2;border-radius:7px;font:inherit}
   #decision36 .eScroll td:first-child{position:sticky;left:0;background:#edf4ff;color:#163467;font-weight:600}
   #decision36>.eScroll td:nth-child(5){background:#e1f8f4;color:#056852;font-weight:700}
   #decision36>.eScroll td:nth-child(2){font-weight:700;color:#164aa1}
   #decision36 .answer36{background:#edf4ff;padding:12px 16px;border-radius:12px;margin:8px 0}
   #decision36 button[aria-pressed=true],#decision36 #export36{background:#255bd5;color:white}
   #decision36 .warn36{color:#864510}
   #decision36 .eScroll{max-height:350px;overflow:auto}
   @media(max-width:600px){#decision36 .controls36{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
   #decision36 input{width:100%;min-width:0}#decision36 .controls36 details{grid-column:1/-1}
   #decision36 .eScroll td:first-child{min-width:120px;white-space:normal;overflow-wrap:normal}
   #decision36>.eScroll:first-of-type{max-height:none}
   #decision36>.eScroll table{font-size:12px;width:max-content}
   #decision36>.eScroll td,#decision36>.eScroll th{padding:6px}
   #decision36>.eScroll td:first-child{min-width:86px;width:86px}
   #decision36>.eScroll th:first-child{position:sticky;left:0;background:#edf4ff}#decision36{padding:10px}#decision36 h2{font-size:17px}}
   </style>
   <div class="eTitle"><h2>该先复验哪两款模型？</h2><small>${source} · 全批次口径，不随下方图表筛选</small></div>
   ${tbl(['模型','首轮交付','首轮请求完成','共同集有效点','共同集命中','场景等权'],each(base,b=>tr([E(b.name),frac(b.primary,b.planned),frac(b.completed,b.requests),frac(b.valid,b.n),frac(b.hits,b.n),b.macro==null?'未验证':round(b.macro*100)+'%'])))}
   <p>首轮缺答计未交付。共同集只比较全员返回的页面，缺坐标计错。等权分先按页、再按场景平均。${fail} 条未完成记录（含补测）。</p>
   <div class="ePair"><button id="live36">实时助手</button><button id="batch36">离线批处理</button><button id="export36">导出选型单 ↓</button></div>
   <div class="controls36" id="form36"></div>
   <div class="answer36" aria-live="polite"></div>
   <details id="why36"><summary>候选顺序、硬限制与计分方式</summary><div></div>
   <p>先检查原始单页推理 P50、首轮交付、请求完成和可选账单上限，未知不能通过。按业务权重平均各场景内的页均收益，命中 +1，框外扣错误代价，缺答扣 1。收益相同时依次看较低 P50 和每次命中的 Token 用量，仍相同沿用表序。Token 不能换算为货币。权重和门槛仅作演示。</p></details>
   <details id="leave36"><summary>逐场景剔除 · 仅作敏感性检查，不影响原榜</summary>
   ${tbl(['暂不计入',...models.map(m=>E(m.name))],each(leaveOut,r=>tr([E(r.scene),...r.hits.map(h=>frac(h,r.n))])))}
   <p>每行只改变一次目标分母。小样本不作显著性推断。</p></details>
   <details id="ledger36"><summary>查看分母、补测与逐目标状态 · ${ledger.length} 张网页</summary>
   <p>每个场景的首轮题与补测题分别保存。原始调用时间可能早于复用时间，归档无重试时刻及原文时无法归因。${archive?'缓存等待与整批等待未验证。':'整批等待 '+E(a.taskMs)+' ms。'}</p>
   ${each(ledger,p=>`<details><summary>${E(p.scene)} · ${p.ordinal===1?'首轮':'补测 #'+(p.ordinal-1)+' · 之前有模型未完成'} · ${p.shared?'进入共同集':'未进入共同集'} · ${E(p.page.slice(0,10))} · 未完成 ${E(p.requests.map((c,i)=>c.state==='done'?'':models[i].name).filter(Boolean).join('、')||'无')}</summary>${tbl(['模型','来源 / 状态','原始时间','原始耗时 ms','缓存等待 ms','题号与状态'],each(p.requests,(c,i)=>tr([E(models[i].name),E((c.cached==null?'未知':c.cached?'缓存':'非缓存')+' / '+c.state),E(c.at||'未验证'),E(c.ms??'未验证'),E(c.cached?c.waitMs??'未验证':'—'),each(Object.entries(c.targets),([id,v])=>E(id+' '+v)+'<br>')])))}</details>`)}
   <p>hit 框内 · outside_box 框外 · unknown_output 无有效点且原因不明 · unknown_failure 失败且原因不明。单页样本不足 10 时最近秩 P90 即最大值。</p></details>
   ${a.annotation?'<details><summary>W196 · 记录入口复核意见</summary>公开标注未改。'+E(a.annotation.source)+'<div class="controls36"><label>意见<select id="status36">'+each(a.annotation.allowed,s=>'<option>'+E(s)+'</option>')+'</select></label><label>判断来源（请勿填个人信息）<input id="source36" type="text" maxlength="120"></label></div>未审批，仅随选型单导出。<br>'+E(a.annotation.labelVersion)+'</details>':''}`
   const find=s=>node.querySelector(s)
   const config=find('#form36')
   function update(){
    draft=null
    const field=k=>config.querySelector('[name="'+k+'"]').value
    const weights=scenes.map((_,i)=>+field('s'+i)),total=sum(weights)
    const complete=+field('complete'),wait=+field('wait'),min=+field('min'),penalty=+field('penalty'),budget=field('budget')===''?null:+field('budget')
    const answer=find('.answer36')
    find('#export36').disabled=true
    if([...config.querySelectorAll('input')].some(e=>!e.validity.valid||(!e.value&&e.name!=='budget')||+e.value>1e8)||min>100||complete>100||!total){
     answer.textContent='请检查输入。所有数值必须非负，交付率不超过 100%，权重总和必须大于零。'
     find('#why36 div').textContent='参数无效';return
    }
    const ranking=base.map((b,i)=>{
     const reasons=[]
     if(missing.length)reasons.push('场景缺失 '+missing.join('、'))
     if(!b.requests||100*b.completed/b.requests<complete)reasons.push('请求完成不足')
     if(!b.planned||100*b.primary/b.planned<min)reasons.push('首轮交付未达标')
     if(b.p50==null||b.p50>wait*1000)reasons.push('耗时未知或超限')
     if(budget!=null&&(b.fen==null||b.fen>budget))reasons.push('账单未知或超限')
     const byScene=pagesByScene.map(({groups:pages})=>{
      return pages.length?sum(pages.map(group=>{
       return sum(group.map(q=>q.hits[i]?1:q.invalid[i]?-1:-penalty))/group.length
      }))/pages.length:null
     })
     const avg=vs=>missing.length?null:sum(vs.map((v,j)=>v*weights[j]))/total
     return {...b,reasons,utility:avg(byScene),weighted:avg(b.rates)}
    }).sort((x,y)=>Number(!!x.reasons.length)-Number(!!y.reasons.length)||y.utility-x.utility||x.p50-y.p50||(x.tokenPerHit??Infinity)-(y.tokenPerHit??Infinity))
    const picks=ranking.filter(r=>!r.reasons.length).slice(0,2).map(r=>r.name)
    const volatile=base.some((_,i)=>base.some((_,j)=>leaveOut.some(r=>r.hits[i]>r.hits[j])&&leaveOut.some(r=>r.hits[i]<r.hits[j])))
    const sparse=uniq(rows.map(q=>q.page)).length<30||scenes.some(s=>uniq(rows.filter(q=>q.scene===s).map(q=>q.page)).length<2)
    const changed=ranking.some((r,k)=>ranking.slice(k+1).some(t=>!r.reasons.length&&!t.reasons.length&&r.weighted>t.weighted&&r.macro<=t.macro))
    const warning=(changed?'当前业务权重改变了等权顺序，请对高权重场景补测。':'')+(missing.length?'缺少共同页：'+E(missing.join('、'))+'。先补齐同题请求。':'')+(volatile?'剔除场景会反转部分模型顺序。请按业务流量核对权重。':'')+(sparse?'独立网页不足，建议每场景至少补到 5 页，固定题另做重复测试。':'')
    const headline=picks.length?'优先复验 '+picks.map(E).join('、'):'无人达标，请先核查失败原因和硬限制。'
    answer.innerHTML='<b style="font-size:17px">'+headline+'</b><br>'+ (picks.length?'通过硬限制后按加权收益、速度和用量排序。':'')+'<span class="warn36">'+warning+'</span>'
    find('#why36 div').innerHTML=tbl(['模型','加权命中','页均收益','P50 秒','Token / 命中','硬限制'],each(ranking,r=>tr([E(r.name),r.weighted==null?'—':round(r.weighted*100)+'%',r.utility==null?'—':r.utility.toFixed(3),r.p50==null?'—':(r.p50/1000).toFixed(2),r.tokenPerHit==null?'—':round(r.tokenPerHit),E(r.reasons.join('、')||'通过')])))
    find('#why36').open=!picks.length||find('#why36').open
    draft={schema:'decision-36',source:a.version,sha256:a.sha256,seed:d.pageSeed,mode,wait,min,complete,penalty,budget,weights:Object.fromEntries(scenes.map((s,i)=>[s,weights[i]])),ranking,picks,warning,leaveOut,ledger,rows,taskMs:a.taskMs,pairs:a.pairs}
    find('#export36').disabled=false
   }
   function setMode(id){
    mode=id
    for(const k of ['live','batch'])find('#'+k+'36').setAttribute('aria-pressed',String(k===mode))
    config.innerHTML=form(presets36[id]);update()
   }
   if(a.annotation){
    if(opinion36){
     find('#status36').value=opinion36.status
     find('#source36').value=opinion36.source
    }
    find('#status36').onchange=find('#source36').oninput=()=>{opinion36={status:find('#status36').value,source:find('#source36').value}}
   }
   config.oninput=update
   for(const k of ['live','batch'])find('#'+k+'36').onclick=()=>setMode(k)
   setMode(draftConfig?.mode||'live')
   if(draftConfig){
    for(const el of config.querySelectorAll('input'))el.value=draftConfig.values[el.name]
    update()
   }
   config.addEventListener('input',()=>{draftConfig={mode,values:Object.fromEntries([...config.querySelectorAll('input')].map(el=>[el.name,el.value]))}})
   for(const k of ['live','batch'])find('#'+k+'36').addEventListener('click',()=>{draftConfig={mode:k,values:Object.fromEntries([...config.querySelectorAll('input')].map(el=>[el.name,el.value]))}})
   find('#export36').onclick=()=>{
    if(!draft)return
    const opinion=a.annotation?{...a.annotation,status:find('#status36').value,source:find('#source36').value.trim()||'未提供',approval:'未审批'}:null
    const link=document.createElement('a')
    link.href=URL.createObjectURL(new Blob([JSON.stringify({...draft,opinion},null,2)],{type:'application/json'}))
    link.download='decision-36.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),3000)
   }
  }
  function draw(){
   const d=sets[state.index],models=d.models,m=models.map((_,i)=>i),dims={scene:'网页场景',...(d.rows.some(r=>r.target)?{page:'网页'}:{}),kind:'视觉元素',area:'目标大小',id:'题目'}
   if(!d.rows.length){
    root.innerHTML='<style>'+css+style34+'</style><div class="exp9"><h2>无共同完成页，无法比较</h2><p>请先检查各页请求状态，再按原清单补测。</p><div id="decision36"></div></div>'
    if(d.review)decision36(d)
    return
   }
   const filter=(q,except)=>Object.keys(dims).every(k=>k===except||!state[k]||q[k]===state[k])
   const rows=d.rows.filter(q=>filter(q)),n=rows.length
   const pick=each(Object.entries(dims),([k,title])=>{
    if((k==='kind'||k==='area')&&d.rows.every(q=>q[k]==='未标注类型'||q[k]==='未标注'))return ''
    const values=uniq(d.rows.filter(q=>filter(q,k)).map(q=>q[k]))
    return sel(k,title,[['','全部'],...values.map(v=>[v,k==='page'?'P'+String(uniq(d.rows.map(q=>q.page)).indexOf(v)+1).padStart(2,'0')+' · '+d.rows.find(q=>q.page===v).site:k==='id'?(d.rows.find(q=>q.id===v)?.target||v):v])],state[k]||'')
   })
   const count=(a,i)=>sum(a.map(x=>+x.hits[i])),rate=(a,i)=>pct(count(a,i),a.length)
   const key=i=>`<span class="eKey" style="--ink:${colors[i]}">${E(models[i].name)}</span>`
   const panel=(title,note,body,span=6)=>`<div class="eCard" style="--cols:${span}"><div class="eTitle"><b>${title}</b><small>${note}</small></div>${body}</div>`
   const groups=k=>uniq(rows.map(q=>q[k])).map(v=>[v,rows.filter(q=>q[k]===v)])
   const multi=d.rows.some(q=>q.target),stats=m.map(i=>count(rows,i)),gap=Math.max(...stats)-Math.min(...stats)
   const metric=(title,value,note,c)=>`<div class="eMetric" style="--ink:${c}">${title}<strong>${value}</strong>${note}</div>`
   const kindsUnknown=()=>rows.every(q=>q.kind==='未标注类型')
   const sampled=d.pageSeed!=null
   const scenePages=groups('scene').map(([name,items])=>{
    const pages=new Map()
    for(const q of items){if(!pages.has(q.page))pages.set(q.page,[]);pages.get(q.page).push(q)}
    return [name,[...pages.values()]]
   })
   const mean=a=>sum(a)/a.length
   const balanced=(parts,i)=>mean(parts.map(([,pages])=>mean(pages.map(a=>count(a,i)/a.length))))
   const score20=(parts,i)=>{
    const point=balanced(parts,i)
    const radius=Math.sqrt(Math.log(40)*sum(parts.map(([,pages])=>1/pages.length))/(2*parts.length**2))
    const fmt=x=>round(x*100)+'%'
    return fmt(point)+'<br><small>'+fmt(Math.max(0,point-radius))+' – '+fmt(Math.min(1,point+radius))+'</small>'
   }
   const byPage=sampled&&!d.audit?panel('网页等权得分 · 95% 保守置信区间','抽样编号 '+E(String(d.pageSeed)),table(['场景','网页数',...m.map(key)],each([['综合',scenePages],...scenePages.map(part=>[part[0],[part]])],([name,parts])=>'<tr><td>'+E(name)+'</td><td>'+sum(parts.map(([,pages])=>pages.length))+'</td>'+each(m,i=>'<td>'+score20(parts,i)+'</td>')+'</tr>'))+'<small>先算每页命中率，再对网页和场景分别等权平均。区间按独立网页假设使用 Hoeffding 界，单项区间不代表模型差异显著。同站页面可能相关，结果仅供当前题库参考。下方图表按元素计分。</small>',12):''
   const header=()=>`<div class="eTitle"><b role="heading" aria-level="1">模型对比实验报告</b><small>${E(d.type)}　·　同题计分　 /　 ${n} 题</small>${host?'<button id="save6">下载交互报告 ↓</button>':'<button id="pdf9">打印 / PDF</button>'}</div>
    <div class="ePick">${sel('index','数据集 · 实验',sets.map((s,i)=>[i,s.title]),state.index)}${pick}<button id="reset9">重置</button></div>

    ${d.review&&n===d.rows.length&&!state.id?'<section id="decision36"></section>':''}
    ${hero34}
    <div class="eStats">${each(m,i=>metric(key(i),rate(rows,i),'逐题命中 · '+stats[i]+' / '+n+' 命中',colors[i]))}
    ${m.length>1?metric('逐题命中率极差',round(100*gap/n)+'<em> 个百分点</em>','最高与最低相差 '+gap+' 题','#ed7765'):''}
    ${metric('当前样本',multi?groups('page').length+'<em> 页 / '+n+' 个元素</em>':n+'<em> / '+d.rows.length+' 题</em>',groups('scene').length+' 个场景 · '+(kindsUnknown()?'上游未标类型':groups('kind').length+' 类元素'),'#516aaf')}</div>`
   function plot(parts,lines=false){
    const width=Math.max(360,parts.length*Math.max(78,32*m.length)),step=(width-40)/parts.length
    const X=j=>36+step*(j+.5),Y=h=>133-h*1.07
    return `<div class="eScroll"><svg viewBox="0 0 ${width} 172" style="min-width:${width*.78}px" role="img" aria-label="各模型命中率">
      ${each([0,25,50,75,100],p=>`<path d="M32 ${Y(p)} H${width}" stroke="#e6ecf6" style="stroke-width:1;fill:none"/><text x="14" y="${Y(p)+4}">${p}%</text>`)}
      ${each(parts,([v,a],j)=>`<text x="${X(j)}" y="149">${E(v)}</text><text x="${X(j)}" y="164">${a.length} 题</text>`)}
      ${each(m,i=>{
       const ys=parts.map(([,a])=>Y(100*count(a,i)/a.length)),w=Math.min(33,step*.84/m.length)
       return (lines?`<polyline points="${ys.map((y,j)=>X(j)+','+y).join(' ')}" stroke="${colors[i]}" stroke-width="2" fill="none"/>`:'')+each(parts,([v,a],j)=>{
        const x=X(j)+(lines?0:(i-(m.length-1)/2)*w),y=ys[j]
        return `<g fill="${colors[i]}"><title>${E(models[i].name+' · '+v+'　'+count(a,i)+'/'+a.length+'　'+rate(a,i))}</title>
         ${lines?`<circle cx="${x}" cy="${y}" r="4" stroke="white"/>`:`<rect x="${x-w*.41}" y="${y}" width="${w*.82}" height="${Math.max(.6,133-y)}" rx="2"/>`}
         ${m.length<=2?`<text style="fill:currentColor;font-size:9px" x="${x}" y="${y+(lines&&i===1&&Math.abs(ys[j]-Y(100*count(a,0)/a.length))<16?14:-7)}">${rate(a,i)}</text>`:''}</g>`
       })
      })}</svg></div>`
   }
   const scenes=groups('scene'),kinds=groups('kind'),areas=groups('area').sort(([a],[b])=>'小中大'.indexOf(a)-'小中大'.indexOf(b))
   const pair=[+state.a,+state.b],tones=['#4561b4',colors[pair[0]],colors[pair[1]],'#e1e8f7']
   const result=q=>(q.hits[pair[0]]?0:2)+(q.hits[pair[1]]?0:1)
   function overlap(){
    if(m.length<2)return ''
    const values=['共同命中','仅 '+models[pair[0]].name,'仅 '+models[pair[1]].name,'共同未中']
    let start=0
    const counts=values.map((_,i)=>rows.filter(q=>result(q)===i).length)
    const ring=counts.map((num,i)=>{let old=start;start+=num*100/n;return tones[i]+' '+old+'% '+start+'%'}).join(',')
    const choices=m.length<3?'':each(['a','b'],k=>sel(k,k==='a'?'甲':'乙',m.map(i=>[i,models[i].name]),state[k]))
    return panel('同题命中分布','按模型配对',`<div class="ePair">${choices}</div><div class="eDonut"><div style="background:conic-gradient(${ring})"><b>${counts[1]+counts[2]} 题<br>有分歧</b></div><div>${each(values,(v,i)=>`<div><span class="eKey" style="--ink:${tones[i]}">${E(v)}</span><b>${counts[i]}</b></div>`)}</div></div>`,4)
   }
   function table(head,body){
    return `<div class="eScroll"><table><thead><tr>${each(head,v=>'<th>'+v+'</th>')}</tr></thead><tbody>${body}</tbody></table></div>`
   }
   const cells=a=>each(m,i=>a.length?`<td style="background:rgba(95,135,235,${.04+.38*count(a,i)/a.length})">${rate(a,i)}　${count(a,i)}/${a.length}</td>`:'<td>—</td>')
   const cross=table(['场景','元素',...m.map(key)],each(scenes,([s,a])=>each(kinds,([v])=>`<tr><td>${E(s)}</td><td>${E(v)}</td>${cells(a.filter(q=>q.kind===v))}</tr>`)))
   const ids=rows.map(q=>q.id)
   const tiles=each(rows,(q,j)=>`<button data-page="${j}" title="${E([q.id,q.scene,q.kind,q.area,...m.map(i=>models[i].name+(q.hits[i]?' ✓':' ×'))].join(' · '))}" style="background:${m.length>1?tones[result(q)]:q.hits[0]?colors[0]:tones[3]};color:${(m.length>1?result(q)===3:!q.hits[0])?'#556788':'white'}">${E(multi?(q.target?(q.kind==='未标注类型'?q.id:q.kind):q.site):q.id)}</button>`)
   const ms=m.map(i=>rows.map(q=>q.times[i]).filter(t=>t>0).sort((a,b)=>a-b))
   const maximum=Math.max(...ms.map(a=>a.at(-1)||0))
   const speed=maximum?panel('响应耗时分布','秒 · 排除缓存与缺失值',table(['模型','样本','P50','P90','最大值'],each(m,i=>{
    const a=ms[i]
    return '<tr><td>'+key(i)+'</td><td>'+a.length+'</td>'+each([.5,.9,1],p=>{
     const t=a[Math.ceil(a.length*p)-1]
     return t?`<td style="background:linear-gradient(90deg,#dce7ff ${100*t/maximum}%,transparent 0)">${(t/1000).toFixed(2)}</td>`:'<td>—</td>'
    })+'</tr>'
   })),5):''
   const breakdown=table([multi?'目标':'网页题号','场景','视觉元素',multi?'网页':'大小',...m.map(key)],each(rows,(q,j)=>`<tr><td><button data-page="${j}">${E(multi?(q.target||q.id):q.id)}</button></td><td>${E(q.scene)}</td><td>${E(q.kind)}</td><td>${E(multi?q.site:q.area)}</td>${each(m,i=>`<td style="color:${q.hits[i]?'#00796b':'#b44541'}">${q.hits[i]?'✓ 命中':q.invalid[i]?'无效输出':'未命中'}</td>`)}</tr>`))
   const related=sets.filter(t=>t.rows&&t.task===d.task&&t.models.some(r=>models.some(x=>x.name===r.name&&x.rev===r.rev)))
   const across=related.length<2?'':panel('分数据集表现','仅对照已打开的同任务实验 · 各组独立计分',table(['实验','题量',...m.map(key)],each(related,s=>{
    const a=s.rows.filter(q=>filter(q,'id'))
    return `<tr><td>${E(s.title)}</td><td>${a.length}</td>${each(m,i=>{
     const j=s.models.findIndex(r=>r.name===models[i].name&&r.rev===models[i].rev)
     return j<0||!a.length?'<td>—</td>':`<td style="background:linear-gradient(90deg,#d6e4ff ${rate(a,j)},transparent 0)">${rate(a,j)} · ${count(a,j)}/${a.length}</td>`
    })}</tr>`
   })),12)
   const top=m.filter(i=>stats[i]===Math.max(...stats))
   const misses=rows.filter(q=>q.hits.some(v=>!v))
   const diff=misses.find(q=>q.hits.some(Boolean))||misses[0]
   function evidence(q){
    const src=host?.image(q.id)||d.pictures?.[q.page]
    const e=q.evidence
    const summary=each(m,i=>`<span>${key(i)}　${q.hits[i]?'命中':q.invalid[i]?'无效或缺答':'未命中'}${e?.points?.[i]?' · ('+e.points[i].join(', ')+')':''}</span>`)
    if(!src)return '<div class="eCard"><div class="eTitle"><b>'+E(q.target||q.id)+'</b></div><div class="ePair">'+summary+'</div><p>原图宽高 '+E(e?.size||'—')+' · 答案框 '+E(e?.box||'—')+'</p><small>该报告未内嵌截图。可凭题号 '+E(q.id)+' 回到工作台复核。</small></div>'
    let overlay=''
    if(e?.box&&e.size){
     const [x,y,x2,y2]=e.box
     overlay=`<svg style="position:absolute!important;inset:0;width:100%;height:100%;pointer-events:none" viewBox="0 0 ${e.size.join(' ')}"><rect x="${x}" y="${y}" width="${x2-x}" height="${y2-y}" fill="#12b88622" stroke="#0c9362" stroke-width="4"/>${each(e.points,(p,i)=>p?`<circle cx="${p[0]}" cy="${p[1]}" r="${15+7*i}" fill="none" stroke="white" stroke-width="10"/><circle cx="${p[0]}" cy="${p[1]}" r="${15+7*i}" fill="none" stroke="${colors[i]}" stroke-width="6"/><circle cx="${p[0]}" cy="${p[1]}" r="5" fill="${colors[i]}" stroke="white" stroke-width="2"/>`:'')}</svg>`
    }
    return `<div class="eCard"><div class="eTitle"><b>${E(e?.q||q.id)}</b><small>${overlay?'绿色方框为目标，彩色圆圈为有效落点':'仅展示原图，未记录可叠加的位置'}</small></div><div class="ePair">${summary}</div><div style="position:relative;margin:12px auto;max-width:940px"><img style="display:block;width:100%;height:auto;border-radius:0" alt="当前网页截图" src="${E(src)}">${overlay}</div></div>`
   }
   const pages34=groups('page'),cloud34=String(d.finger).startsWith('cloud-v3')
   const pageName34=v=>'P'+String(uniq(d.rows.map(q=>q.page)).indexOf(v)+1).padStart(2,'0')
   const totals34=m.map(i=>sampled?balanced(scenePages,i):stats[i]/n)
   const leaders34=m.filter(i=>Math.abs(totals34[i]-Math.max(...totals34))<1e-9)
   const edge34=round(100*(Math.max(...totals34)-Math.min(...totals34)))
   const hitAll34=rows.filter(q=>q.hits.every(Boolean)).length
   const missAll34=rows.filter(q=>!q.hits.some(Boolean)).length
   const split34=n-hitAll34-missAll34
   const sec34=t=>(t/1000).toFixed(2)+' s'
   const latency34=m.map(i=>pages34.map(([,a])=>a[0].pageMs?.[i]).filter(v=>v>0).sort((a,b)=>a-b))
   const full34=latency34.every(a=>a.length===pages34.length)
   const med34=full34?latency34.map(a=>a[Math.ceil(a.length/2)-1]):[]
   const fastest34=med34.indexOf(Math.min(...med34))
   const method34=sampled?'网页等权':'逐题'
   const title34=d.review?.ledger.some(p=>!d.rows.some(r=>r.scene===p.scene))?"缺少共同场景，仅展示已完成数据":m.length===1?E(models[0].name)+' · '+rate(rows,0):edge34===0?'本组'+method34+'得分持平':E(leaders34.map(i=>models[i].name).join('、'))+' 的'+method34+'得分最高'
   const legend34='<div class="legend34">'+each(m,key)+'</div>'
   const hero34=`<div class="hero34"><div><div class="tag34">同题对比　 /　${m.length} 个模型 · ${scenes.length} 个场景 · ${pages34.length} 张网页 · ${n} 个目标</div><h2>${title34}</h2>
   <p>${m.length>1?'最高与最低相差 '+edge34+' 个百分点。'+hitAll34+' 题全部命中，'+split34+' 题有分歧，'+missAll34+' 题全部未中。':stats[0]+' 题命中，'+(n-stats[0])+' 题未中。'}
   ${full34&&new Set(med34).size>1&&med34.filter(v=>v===med34[fastest34]).length===1?E(models[fastest34].name)+' 的每页耗时中位数最低，为 '+sec34(med34[fastest34])+'。':''}</p>
   <div class="tag34">${d.audit?E(d.subsetNote)+" ":""}${pages34.length<10?'网页样本较少，结果仅供复核，不足以推断总体优劣。':'仅反映当前筛选样本，同页目标并非独立观测。'}</div></div>
   <div class="rank34"><div class="tag34">${method34}得分</div>${each(m,i=>`<div><div class="line34"><b>${E(models[i].name)}</b><strong>${round(totals34[i]*100)}%</strong></div><div class="track34"><div style="width:${totals34[i]*100}%;background:${colors[i]}"></div></div></div>`)}</div></div>`
   function selection35(){
    if(!cloud34||!full34||!multi||state.id)return ''
    const small=rows.filter(q=>q.area==='小目标')
    const line=(i)=>{
     const times=latency34[i],tokens=pages34.map(([,qs])=>qs[0].tokens?.[i])
     const clean=pages34.filter(([,qs])=>count(qs,i)===qs.length).length
     const valid=rows.filter(q=>!q.invalid[i]).length
     const bar=v=>'<td style="background:linear-gradient(90deg,#d4e7ff '+v+'%,#f5f8fe '+v+'%)"><b>'+round(v)+'%</b></td>'
     return '<tr><td>'+key(i)+'</td>'+bar(totals34[i]*100)+bar(stats[i]*100/n)+
      each([valid+'/'+n,small.length?count(small,i)+'/'+small.length:'—',clean+'/'+times.length,sec34(med34[i]),sec34(times[Math.ceil(.9*times.length)-1]),stats[i]&&tokens.every(v=>v>0)?round(sum(tokens)/stats[i]):'—'],v=>'<td>'+v+'</td>')+'</tr>'
    }
    const score=panel('选型指标 · 共同样本','只统计当前筛选范围',table(['模型','等权分','命中率','有效点','小目标命中','全中页','P50','P90','Token / 命中'],each(m,line))+
     '<small>先算每页命中比例，再对场景等权。有效点只代表坐标可用。全中页要求该页所选目标全部命中。P50 / P90 按原始整页请求统计，少于 10 页时 P90 就是最大值。Token 按整页去重，除以命中数，仅反映用量。</small>',12)
    if(!d.audit||rows.length!==d.rows.length)return score
    const a=d.audit
    const original=panel('服务交付 · 首轮固定样本','失败保留在分母 · 与上表分开阅读',
      table(['模型','首轮请求完成','首轮交付命中','首轮交付率','所有失败记录（含补测）'],each(m,i=>{
       const s=a.stats[i]
       return '<tr><td>'+key(i)+'</td><td>'+s.primaryDone+'/'+a.originalPages+'</td><td>'+s.primaryHits+'/'+s.primaryN+'</td><td>'+pct(s.primaryHits,s.primaryN)+'</td><td>'+E(s.failed.join('、')||'无')+'</td></tr>'
      }))+'<small>'+E(d.subsetNote)+' 首轮交付率 = 首轮实际命中数 ÷ 原定目标数。请求失败代表没有交付，不归为点错。共 '+a.attempts+' 条模型网页记录，其中 '+a.cached+' 条来自已有记录（含失败）。</small>',12)
    const matrix=panel('场景 × 模型','每格为命中数 / 标注数 · 颜色越深命中率越高',
      table(['场景',...m.map(key)],each(scenes,([name,qs])=>'<tr><td>'+E(name)+'</td>'+each(m,i=>'<td style="background:rgba(37,99,235,'+(.03+.24*count(qs,i)/qs.length)+')"><b>'+count(qs,i)+' / '+qs.length+'</b></td>')+'</tr>')),12)
    return score+matrix+original
   }

   function insights34(){
    const errors=panel('定位结果构成','按目标计数 · 含无效输出',each(m,i=>{
     const bad=rows.filter(q=>q.invalid[i]).length
     const counts=[stats[i],n-stats[i]-bad,bad],labels=['命中','框外','无效或缺答'],palette=['#20af99','#f59c63','#b6c4dc']
     return '<div class="err34">'+key(i)+'<div class="track34">'+each(counts,(v,j)=>`<div title="${labels[j]} ${v}" style="background:${palette[j]};width:${v*100/n}%"></div>`)+'</div><div class="legend34">'+each(counts,(v,j)=>`<span class="eKey" style="--ink:${palette[j]}">${labels[j]} ${v}</span>`)+'</div></div>'
    }),5)
    const review=panel('优先复核','先看模型分歧，再看共同失误',misses.length?'<div class="eScroll">'+each([...misses.filter(q=>q.hits.some(Boolean)),...misses.filter(q=>!q.hits.some(Boolean))],q=>{
     const i=rows.indexOf(q)
     return `<button class="miss34" data-page="${i}"><span><small>${pageName34(q.page)} · ${E(q.scene)} · ${E(q.id)}</small><br><b>${E(q.target||q.id)}</b></span><span>${q.hits.some(Boolean)?each(m.filter(j=>q.hits[j]),key)+' 命中':'全部未中'} ↗</span></button>`
    })+'</div>':'当前筛选下所有目标都已命中。',7)
    const heat=panel('逐网页表现','每格显示命中数 / 目标数 · 点击筛选网页',legend34+'<div class="heat34">'+each(pages34,([v,a])=>`<button data-web34="${E(v)}"><b>${pageName34(v)} · ${E(a[0].scene)}</b><small>${E(a[0].site||a[0].id)}</small>${each(m,i=>`<div class="line34" style="background:color-mix(in srgb,${colors[i]} ${6+count(a,i)/a.length*30}%,white)"><span style="color:#24395b">${count(a,i)}/${a.length}</span><b>${rate(a,i)}</b></div>`)}</button>`)+'</div>',12)
    const perf=full34?panel('按页推理耗时','原始请求 · 包含复用结果的原始耗时',each(m,i=>{
     const a=latency34[i],limit=Math.max(...latency34.map(z=>z.at(-1))),p90=a[Math.ceil(.9*a.length)-1]
     return `<div class="err34"><div class="line34">${key(i)}<b>中位数 ${sec34(med34[i])}</b></div><div style="position:relative;height:15px;background:#eff3fa;border-radius:5px;margin:8px 0"><div style="border-radius:5px;height:100%;background:${colors[i]};width:${med34[i]/limit*100}%"></div><div style="position:absolute;left:${p90/limit*100}%;top:-2px;height:19px;border-left:3px solid #29446d"></div></div><small>P90 ${sec34(p90)}　·　最大 ${sec34(a.at(-1))}</small></div>`
    })+'<small>横条为中位数，竖线为 P90。筛选单个元素时仍使用整页耗时。</small>',6):''
    const usage=full34?panel('调用与用量','按网页去重 · 仅统计当前可见页',table(['模型','网页','总 Token','平均每页'],each(m,i=>{
     const a=pages34.map(([,g])=>g[0].tokens?.[i]),ok=a.every(v=>v>0)
     return '<tr><td>'+key(i)+'</td><td>'+a.length+'</td><td>'+(ok?sum(a).toLocaleString():'—')+'</td><td>'+(ok?round(mean(a)):'—')+'</td></tr>'
    }))+'<p>统计原始推理用量，复用记录不会再次扣费。各模型分词和图像计费不同，Token 数不能直接换算成费用。</p>',6):''
    function contrast34(){
     if(m.length<2||pages34.length<2)return ''
     const [a,b]=pair
     const items=pages34.map(([v,qs])=>({v,qs,gap:round((count(qs,b)-count(qs,a))*100/qs.length)}))
     const max=items.reduce((x,y)=>Math.abs(x.gap)>=Math.abs(y.gap)?x:y)
     const note=max.gap?'差异最大的是 '+pageName34(max.v)+'，'+E(models[max.gap>0?b:a].name)+' 多命中 '+Math.abs(count(max.qs,b)-count(max.qs,a))+' 个目标。':'当前两款模型在每张网页上的命中数都相同。'
     return panel('逐页命中率差值','百分点 · 点击对应网页',`<div class="line34">${key(a)} ← 左侧领先 <span>右侧领先 → ${key(b)}</span></div>
     <div class="eScroll" style="margin:12px 0">${each(items,({v,qs,gap})=>`<button data-web34="${E(v)}" style="width:100%;display:grid;grid-template-columns:46px 1fr 52px;align-items:center;border:0;text-align:left;gap:5px;margin-bottom:3px"><b>${pageName34(v)}</b><span style="position:relative;height:22px;background:repeating-linear-gradient(90deg,#eff3f9 0 1px,transparent 1px 25%)"><span style="position:absolute;inset:0 50% 0 auto;width:1px;background:#bac8dc"></span><span style="position:absolute;background:${gap>0?colors[b]:gap<0?colors[a]:'#9aaec7'};width:${gap?Math.abs(gap)/2+'%':'5px'};left:${gap?50+Math.min(gap,0)/2+'%':'calc(50% - 2px)'};top:4px;height:14px;border-radius:3px"></span></span><span style="text-align:right">${gap>0?'+':''}${gap}</span></button>` )}</div><small>${note}</small>`,7)
    }
    const agreement34=pages34.length>1&&m.length>1?panel('逐页领先次数','按每页命中数配对',(()=>{
     const [a,b]=pair
     const wins=[a,b].map((i,j)=>pages34.filter(([,qs])=>count(qs,i)>count(qs,pair[1-j])).length)
     const outcomes=[wins[0],pages34.length-sum(wins),wins[1]],labels=[key(a)+' 领先','持平',key(b)+' 领先'],palette=[colors[a],'#a7b8d4',colors[b]]
     return '<div class="track34" style="height:22px;margin:22px 0">'+each(outcomes,(v,j)=>`<div style="width:${v/pages34.length*100}%;background:${palette[j]}"></div>`)+'</div>'+each(outcomes,(v,j)=>`<div class="line34" style="margin:12px 0"><span>${labels[j]}</span><b>${v} 页</b></div>`)+'<small>同页多个目标可能相关。逐页领先次数与逐题命中数分别展示，帮助判断差距是否集中在少数页面。</small>'
    })(),5):''

    return errors+review+contrast34()+agreement34+heat+perf+usage
   }

   root.innerHTML=`<style>${css}${style34}</style><div class="exp9">${header()}
    <div class="ePair" style="margin:12px 0">${state.id?'<button id="back11">← 返回对比</button>':diff?'<button id="diff11">'+(diff.hits.some(Boolean)?'查看分歧题':'查看错例')+' →</button>':''}${state.page?'<button id="all34">全部网页</button>':''}<small>${E(d.task)}　·　${E(uniq(rows.map(q=>q.site).filter(Boolean)).slice(0,3).join(' / '))}　·　${sampled?'抽样编号 '+E(d.pageSeed):'当前实验'}</small></div>
    ${state.id?evidence(rows[0]):''}
    <div class="eGrid">
     ${selection35()}
     ${multi&&!state.id?insights34():''}
     ${panel('场景命中率','同一组网页 · 按场景拆分',legend34+plot(scenes),m.length>1?8:12)}${overlap()}
     ${kindsUnknown()?'':panel('视觉元素识别','按标注类型',legend34+plot(kinds),areas[0][0]==='未标注'?12:6)}
     ${areas[0][0]==='未标注'?'':panel('目标大小与命中率',areas.some(([name])=>name==='小目标'||name==='普通目标')?'小目标面积低于整图 0.2%':'按原数据集分档',legend34+plot(areas),kindsUnknown()?12:6)}
     ${panel(multi?'逐元素命中图':'逐页命中图','点击查看目标 · 颜色对应命中分布','<div class="eTiles" style="'+(multi?'grid-template-columns:repeat(auto-fit,minmax(90px,1fr))':'')+'">'+tiles+'</div>',speed&&!full34?7:12)}${full34?'':speed}
     ${byPage}
     ${kindsUnknown()?'':panel('场景 × 视觉元素','颜色越深命中率越高 · — 无样本',cross,12)}
     ${across}
     ${panel('逐题实验明细','缺答计错 · 小样本仅描述当前表现',breakdown,12)}
    </div>
    <div class="info34"><b>读数说明</b><p>${E(d.subsetNote||'')} 运行失败和未处理题不计入分母，缺答计错。筛选器只改变当前统计范围。</p>${cloud34?'同页目标联合提问。预测框取中心，落点在答案框内记为命中，左上边界计入，右下边界不计入。缓存次数按整轮网页请求计。':''}</div>
    <div class="eFoot">${host?.review&&!d.archive?'<button id="review9">逐题复核 →</button>':''}
     ${each(models,r=>E(r.name+' · '+r.rev+' · '+r.id+' · '+r.date+' · 缓存 '+r.cache+(cloud34?' 页':'/'+d.rows.length)+(r.regions?' · 其中 '+r.regions+' 题复用同图 OCR 区域后重新匹配':''))+'<br>')}
     ${!host&&d.pictures?'内嵌 '+Object.keys(d.pictures).length+' 张网页截图，其他网页保留答案框与坐标。<br>':''}协议 ${E(d.finger)}　·　耗时按最近秩计算　·　导出范围 ${d.archive?'两组历史归档':host?.batch?'本批次':'当前实验'}的指标与题号
    </div></div>`
   root.querySelectorAll('select').forEach(s=>s.onchange=async()=>{
    const k=s.dataset.key,prev=state[k]
    if(k==='index'){
     const index=+s.value
     if(sets[index].pending){
      const box=root.querySelector('.exp9')
      box.inert=true
      const note=document.createElement('div')
      note.setAttribute('role','status')
      note.textContent='正在读取本次实验…'
      box.before(note)
      try{await host.loadSet(index)}
      catch{note.textContent='读取失败，仍显示原实验。请重新选择重试。';box.inert=false;s.value=state.index;return}
      if(!box.isConnected)return
     }
     state={index,a:0,b:1}
    }
    else if(['a','b'].includes(k)){
     const other=k==='a'?'b':'a'
     state[k]=+s.value
     if(state[other]===state[k])state[other]=prev
    }else state[k]=s.value
    draw()
   })
   root.querySelectorAll('[data-web34]').forEach(b=>b.onclick=()=>{
    state.page=b.dataset.web34;state.id='';draw();root.querySelector('.hero34').scrollIntoView({block:'start'})
   })
   const all=root.querySelector('#all34')
   if(all)all.onclick=()=>{state.page='';state.id='';draw()}
   for(const name of ['diff11','back11']){
    const b=root.querySelector('#'+name)
    if(b)b.onclick=()=>{state.id=name==='back11'?'':diff.id;draw();root.querySelector('.eStats').scrollIntoView({block:'start'})}
   }
   root.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>{
    state.id=state.id?'':ids[b.dataset.page];draw()
    root.querySelector(state.id?'[data-key=id]':'.eTiles').scrollIntoView({block:'center'})
   })
   root.querySelector('#reset9').onclick=()=>{state={index:state.index,a:0,b:1};draw()}
   if(d.review)decision36(d)
   const review=root.querySelector('#review9')
   if(review)review.onclick=()=>host.review(models.map(r=>r.id))
   if(!host){root.querySelector('#pdf9').onclick=()=>window.print();return}
   root.querySelector('#save6').onclick=async ev=>{
    const exported=d.archive?sets.filter(t=>t.archive):host.batch?sets:[d]
    const button=ev.currentTarget
    if(host.publicImages&&multi){
     button.disabled=true;button.textContent='正在整理截图…'
     const pictures={}
     const uniquePages=[...new Map(d.rows.map(q=>[q.page,q])).values()]
     const selected=uniquePages.slice(0,20)
     let cursor=0
     async function collect(){
      while(cursor<selected.length){
       const q=selected[cursor++],uri=host.image(q.id)
       if(!/^web\/[a-f0-9]{64}\.webp$/.test(uri))continue
       for(let attempt=0;attempt<3;attempt++){
        try{
         const response=await host.publicImages(uri,attempt)
         if(!response.ok)continue
         const blob=await response.blob()
         const bitmap=await createImageBitmap(blob)
         bitmap.close()
         pictures[q.page]=await new Promise((ok,fail)=>{const r=new FileReader();r.onload=()=>ok(r.result);r.onerror=fail;r.readAsDataURL(blob)})
         break
        }catch{ /* Retry only public image reads. */ }
       }
      }
     }
     await Promise.all(Array.from({length:4},collect))
     const n=Object.keys(pictures).length
     if(n<uniquePages.length&&!confirm('共 '+uniquePages.length+' 张网页，离线报告将附带 '+n+' 张截图（最多 20 张）。成绩完整。继续下载？取消后可重试。')){
      button.disabled=false;button.textContent='重新下载报告 ↓';return
     }
     exported[0]={...d,pictures}
     button.disabled=false;button.textContent='下载交互报告 ↓'
    }
    const data=JSON.stringify([exported,{...state,index:host.publicImages?0:exported.indexOf(d)}],(k,v)=>k==='evidence'&&!host.publicImages?undefined:v).replaceAll('<','\\u003c')
    host.download('GUI-模型对比实验报告.html','<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GUI Intelligence Lab · 模型对比实验报告</title><body style="background:#f3f6fc;max-width:1280px;margin:auto"><main></main><script>('+experiment.toString()+')(document.querySelector("main"),...'+data+')<'+'/script></body></html>')
   }
  }
  draw()
 }
 function present(node,groups,drill=false,extra=[]){
  const pages=new Map(db.pages.map(p=>[p.id,p]))
  const sets=[]
  function normalize(reports){
   const a=reports[0]
   if(!a?.n||!reports.every(r=>(r?.status==='完成'||node.id==='common23')&&r.n===a.n&&r.n===r.rows.length&&r.finger===a.finger&&r.type===a.type&&r.rows.every((x,i)=>x.id===a.rows[i]?.id)))return null
   const archive=a.type==='历史实测'
   const rows=a.rows.map((x,i)=>{
    const t=targets[x.id],p=pages.get(parentId(x.id)),items=reports.map(r=>r.rows[i])
    const kind=t?.kind||({text:'文字',icon:'图标'})[x.type||p?.kind]||p?.kind||'未标注'
    return {id:x.id,page:parentId(x.id),site:p?.source===wc?'WebClick '+parentId(x.id):p?.host||parentId(x.id),target:t?.name||'',scene:label(x.scene),kind,area:x.area||(a.source===wc&&x.answer?(function(){const [l,t,r,b]=x.answer,v=(r-l)*(b-t)/(x.size[0]*x.size[1]);return v<.001?'小':v<.005?'中':'大'})():a.source===web?p?.difficulty:null)||'未标注',
     evidence:archive?window.HOLDOUT_POINTS?.[x.id]:{q:x.q,size:x.size,box:Array.isArray(x.answer)&&x.answer.length===4?x.answer:null,points:items.map(t=>t.pixel||null)},hits:items.map(t=>!!t.hit),times:items.map(t=>t.cache?null:t.ms),invalid:items.map(t=>t.valid===false)}
   })
   const models=reports.map(r=>({id:r.id,name:r.name,rev:r.rev,date:r.date,cache:r.rows.filter(x=>x.cache).length,regions:r.rows.filter(x=>x.region_reuse).length}))
   return {models,rows,archive,subsetNote:a.subsetNote,pageSeed:a.subsetNote?null:a.page_seed,scale:a.scale,task:archive?'控件定位':a.dim,type:a.type,finger:a.finger,title:sourceName(a.source)+' · '+(abilities[a.ability]||a.dim)+' · '+a.n+' 题'+(archive?'':' · '+a.type+' '+a.finger.slice(0,5))}
  }
  for(const reports of groups){
   const data=normalize(reports)
   if(data)sets.push(data)
  }
  for(const g of extra){
   const a=g[0]
   sets.push({title:sourceName(a.source)+' · '+(abilities[a.ability]||a.dim)+' · '+a.n+' 题 · '+a.type+' '+a.finger.slice(0,5),pending:g})
  }
  async function loadSet(index){
   const g=sets[index].pending
   const reports=live?await api({op:'report',ids:g.map(r=>r.id)}):g.map(r=>({...r,rows:db.rows[r.id]}))
   const data=normalize(reports)
   if(!data)throw Error('缺少可比的完整记录')
   sets[index]=data
  }
  if(!sets.length){node.innerHTML=hint('缺少完整同题证据，请查看任务明细。');return}
  experiment(node,sets,{index:0,a:0,b:1},{download,loadSet,batch:node.id==='batch6',image:id=>pages.get(parentId(id))?.available?img(parentId(id)):'',review:drill?ids=>route('results',ids):null})
 }

 async function overview(){
  const ref=location.hash.split('/')[2]
  let ids=ref?(await api({op:'batches'})).find(b=>b.ids[0]===ref||b.stamp.slice(0,16)===ref)?.ids||[]:state.focus||[],list=ids.map(id=>db.runs.find(r=>r.id===id))
  if(!ids.length||list.some(r=>!r))return records()
  const draw=async()=>{
   if(!el.isConnected)return
   let running=list.some(active)
   el.innerHTML='<h1>'+(running?'评测进行中':'网页识别报告')+'</h1>'+line(link('records','评测记录')+link('','开始新评测'))+'<div id="batch6"></div><details '+(running||list.some(r=>r.status!=='完成')?'open':'')+'><summary>任务明细 · '+list.filter(r=>r.status==='完成').length+'/'+list.length+' 已完成</summary>'+list.map((r,i)=>'<div class="runline">'+esc(r.name+' · '+r.source+' / '+r.dim+'　'+r.status+' '+r.done+'/'+r.n+'　失败 '+r.failed)+' '+btn('job'+i,'查看任务')+(active(r)?btn('halt'+i,'停止'):'')+'</div>').join('')+'</details>'
   list.forEach((r,i)=>{on('job'+i,()=>route('results',[r.id]));on('halt'+i,()=>api({op:'stop',id:r.id}))})
   const done=list.reduce((n,r)=>n+r.done,0),total=list.reduce((n,r)=>n+r.n,0)
   if(running)$('batch6').innerHTML='<div class="progress11"><b>已处理 '+done+' / '+total+' 次识别</b><progress value="'+done+'" max="'+total+'"></progress>可离开本页，稍后从工作台继续查看。</div>'
   else for(const [i,r] of list.entries())if(r.status!=='完成'){
    const row=$('job'+i).parentElement
    row.insertAdjacentHTML('beforeend',hint(esc(r.error||'任务未完成，查看任务可复核并重试。')))
   }
   if(running){setTimeout(async()=>{if(!el.isConnected)return;try{const all=await api({op:'list'});list=ids.map(i=>all.find(r=>r.id===i));await draw()}catch(e){message(e.message)}},1800);return}
   let rows=[]
   const finished=list.filter(r=>r.status==='完成').map(r=>r.id)
   for(let i=0;i<finished.length;i+=8)rows.push(...await api({op:'report',ids:finished.slice(i,i+8)}))
   if(el.isConnected)present($('batch6'),unique(rows.map(r=>r.finger)).map(f=>rows.filter(r=>r.finger===f)),true)
  }
  await draw()
 }
 async function historical(){
  const groups=['holdout','history'].map(key=>['a','b'].map((k,j)=>{
   const rows=window.RESULTS[key].rows
   return {id:key+'-'+k,name:['GoClick','RapidOCR'][j],source:web,type:'历史实测',dim:key==='holdout'?'独立复验 · 控件定位':'历史集 · 控件定位',status:'完成',rev:db.models[['GoClick','RapidOCR'][j]].rev,date:'V4 归档',finger:'V4 / '+key,n:rows.length,rows:rows.map(x=>({id:x.id,scene:x.scene,type:x.type,area:x.area,ms:x[j?"timeB":"timeA"],valid:x[j?"validB":"validA"],hit:x[k]}))}
  }))
  const target=$('real6')
  target.innerHTML=hint('正在核对同题实验记录…')
  const pools=new Map()
  for(const r of db.runs){
   if(![web,wc].includes(r.source)||!['正式实测','本机实测'].includes(r.type)||r.status!=='完成')continue
   const k=r.type+'|'+r.finger
   if(!pools.has(k))pools.set(k,[])
   const g=pools.get(k)
   if(!g.some(x=>x.model===r.model&&x.rev===r.rev)&&g.length<8)g.push(r)
  }
  const extra=[...pools.values()].filter(g=>g.length>1).sort((a,b)=>b[0].n-a[0].n)
  if(target.isConnected)present(target,groups,true,extra)

 }

 function head(i){
  el.innerHTML='<div class="flow"><div class="rail">'+['选模型','选网页与任务','运行与结果'].map((s,n)=>'<button id="step'+n+'" '+(n===i?'aria-current="step"':'')+(n>=i?' disabled':'')+'><i>'+(n+1)+'</i>'+s+'</button>').join('')+'</div><div id="leaf"></div></div>'
  on('step0',()=>location.hash='6');on('step1',()=>setup())
 }
 function catalog(manage=false){
  head(0)
  let target=$('leaf')
  const current=db.runs.find(r=>r.status==='运行中')||db.runs.find(r=>active(r)),recent=db.runs.find(r=>r.status==='完成'&&r.type!=='外部自报')
  const deck=document.createElement('div')
  deck.className='desk11'
  deck.innerHTML='<div><small>GUI Intelligence Lab　 /　 工作台</small><h1>网页理解评测</h1>'+hint('同题对照模型表现，回看落点与错例。')+line(action('new11','新建评测 →')+btn('demo11','示例报告')+'<a href="/review36" target="_blank" rel="noopener">五模型选型复验 ↗</a>'+(state.previous?btn('repeat11','复用上次选题'):''))+'</div><div class="recent11">'+[current,recent].map((r,i)=>r?'<button id="last11'+i+'"><small>'+(i?'最近完成':esc(r.status)+' · '+r.done+' / '+r.n)+'</small><b>'+esc(r.name+' · '+r.dim)+'</b><small>'+esc(r.source)+'　↗</small></button>':'').join('')+'</div>'
  if(!live){
   deck.innerHTML='<div><small>GUI Intelligence Lab　 /　 在线体验</small><h1>模型能点对网页上的目标吗？</h1>'+hint('用同一批网页对比模型，再从分歧题回看误判。这里展示真实实验快照，在线操作不会启动推理。')+line(action('demo11','查看 40 题同题对比 →')+btn('sites26','浏览公开题库'))+'</div><div class="recent11"><button id="case26"><small>受控实验 · 对象消歧</small><b>同名按钮，点对了哪一行？ ↗</b></button><button id="risk26"><small>选型助手</small><b>设置业务风险门槛 ↗</b></button></div>'
  }
  el.prepend(deck)
  on('sites26',()=>route('datasets'));on('case26',()=>route('pair'));on('risk26',()=>route('choose'))
  on('new11',()=>{resetSurvey();snap();target.scrollIntoView({block:'start'});$('picker12').open=true;$('chooseModels12').focus({preventScroll:true})})
  on('demo11',()=>route('compare/examples'))
  on('repeat11',()=>{state.repeat=state.previous;wizard.scenes=[...state.previous.scenes];wizard.scale=state.previous.scale;wizard.pageSeed=state.previous.pageSeed;wizard.ability=state.previous.ability||'all';wizard.models=state.previous.models.filter(k=>db.models[k]?.ready);snap();catalog();$('leaf').scrollIntoView();message('已恢复上次场景和题量。可更换模型，启动前会核对题号。')})
  for(const [i,r] of [current,recent].entries())if(r)on('last11'+i,async()=>{
   const batch=live&&(await api({op:'batches'})).find(b=>b.ids.includes(r.id))
   if(batch)route('survey/'+batch.ids[0],batch.ids)
   else route('results',db.runs.filter(x=>x.id===r.id||(i&&x.finger===r.finger&&x.type===r.type&&x.status==='完成')).slice(0,8).map(x=>x.id))
  })
  target.innerHTML='<h1>'+(live?'选择参评模型':'选择模型，查看真实评测')+'</h1>'+hint(live?(Object.values(db.models).some(m=>m.ready)?'选一个查看表现，选多个做同题对照。此步不会调用模型。':'当前没有就绪引擎。可直接打开模型对比查看实测成绩，或按 README 恢复权重。'):'只读实验快照 · 无需登录，不会调用模型。')+
   '<div class="select12"><details id="picker12"><summary id="chooseModels12"><span id="selection"></span><small>可多选</small></summary><div id="choices12" role="group" aria-label="参评模型"></div></details>'+action('goData',live?'下一步 · 选择场景 →':'查看对象消歧成绩 →')+'</div>'+
   '<details id="info12"><summary>模型详情与可用状态</summary><div id="modelRows"></div></details>'+
   (live?'<details id="manage8" '+(manage?'open':'')+'><summary>模型管理 · 注册、发现与重新扫描</summary>'+registration()+'</details>':'')+
   '<div class="shortcuts">'+link('archive','V4 历史向导')+link('study','真实网页对照')+link('pair','重复按钮案例')+link('method','评分方法')+(live?link('overview','原实验档案'):'')+'</div>'
  function render(){
   const list=Object.values(db.models)
   const usable=list.filter(m=>live?m.ready:db.runs.some(r=>r.model===m.id&&r.dim==='对象消歧'&&r.type==='正式实测'))
   wizard.models=wizard.models.filter(k=>usable.some(m=>m.id===k))
   $('choices12').innerHTML=usable.length?usable.map((m,i)=>'<label><input type="checkbox" id="model'+i+'" '+(wizard.models.includes(m.id)?'checked':'')+'><b>'+esc(m.model)+'</b><small>'+esc(m.vendor)+'</small></label>').join(''):hint('暂无可选模型，请查看模型详情。')
   usable.forEach((m,i)=>on('model'+i,e=>{
    wizard.models=e.target.checked?unique([...wizard.models,m.id]):wizard.models.filter(k=>k!==m.id)
    update()
   },'onchange'))
   $('modelRows').innerHTML=list.length?'<div class="proModels">'+list.map((m,i)=>{
    const enabled=live?m.ready:db.runs.some(r=>r.model===m.id)
    const result=db.runs.find(r=>r.model===m.id&&r.status==='完成'&&r.dim==='对象消歧')||db.runs.find(r=>r.model===m.id&&r.status==='完成')
    return '<div class="modelLine"><b>'+esc(m.model)+'</b><small>'+esc(m.vendor)+' · GUI 评测</small><span>'+esc(live?m.ready?(m.visual?'已有视觉回传':'可试测 · 待验证'):m.reason:enabled?'有实测归档':'未评测')+'</span><details><summary>详情</summary><div><p>'+esc(m.rev)+' · '+esc(m.license)+' · '+m.format+' · '+esc(m.resource)+'</p><p>接口 '+esc(m.adapter||'仅收录')+'　凭据 '+(m.cloud?(m.credentials?'已配置':'未配置'):'不需要')+'　最近实测 '+esc(m.last||'无')+'　归档 '+m.history.length+' 份 · V5 正式 '+db.runs.filter(r=>r.model===m.id&&r.type==='正式实测').length+' 份</p><p>支持或待验证任务 · '+m.dims.join('、')+'</p><p>输入 / 输出价格（每百万 token） · '+esc(m.price)+'</p>'+
     (m.url?'<a href="'+esc(m.url)+'" rel="noopener noreferrer" target="_blank">官方资料 ↗</a> ':'')+(result?btn('recent'+i,'查看历史成绩'):'')+
     (live&&m.ready?btn('probe'+i,'单图验证设置'):'')+(live?btn('toggle'+i,m.disabled?'启用':'禁用')+(m.id.startsWith('user_')?btn('edit'+i,'修改版本')+btn('remove'+i,'删除配置'):''):'')+'</div></details></div>'
   }).join('')+'</div>':hint('暂无模型。')
   list.forEach((m,i)=>{
    on('recent'+i,()=>route('results',[(db.runs.find(r=>r.model===m.id&&r.status==='完成'&&r.dim==='对象消歧')||db.runs.find(r=>r.model===m.id&&r.status==='完成')).id]))
    for(let cmd of ['toggle','remove'])on(cmd+i,async()=>{if(cmd==='remove'&&!confirm('删除本机模型配置？历史成绩将保留。'))return
     db.models=await api({op:'edit',action:cmd,key:m.id});wizard.models=wizard.models.filter(k=>db.models[k]?.ready);catalog(true)})
    on('probe'+i,()=>{wizard={single:true,models:[m.id],count:1,source:'Studio 5',split:'开发',dim:'对象消歧',seed:0,template:'P1',side:960,timeout:150};snap();route('configure')})
    on('edit'+i,()=>{$('manage8').open=true;let b=$('register');b.open=true;b.scrollIntoView();for(let k of ['model','rev','endpoint'])$('reg'+k).value=m[k];$('regkey').value=m.id})
   });update()
  }
  function update(){
   $('selection').innerText=wizard.models.length?wizard.models.map(showModel).join('、'):'请选择模型'
   $('goData').disabled=!wizard.models.length;snap()
  }
  on('picker12',e=>{if(e.key==='Escape'){$('picker12').open=false;$('chooseModels12').focus()}},'onkeydown')
  on('info12',()=>{if($('info12').open)$('picker12').open=false},'ontoggle')
  on('picker12',()=>{if($('picker12').open)$('info12').open=false},'ontoggle')
  on('goData',()=>{if(live){wizard.single=false;snap();route('configure')}else{const ids=db.runs.filter(r=>r.type==='正式实测'&&wizard.models.includes(r.model)&&r.dim==='对象消歧').map(r=>r.id);route('results',ids)}})
  if(live){
   on('saveProfile',async()=>{db.models=await api({op:'edit',key:val('regkey'),action:'save',model:val('regmodel'),rev:val('regrev'),endpoint:val('regendpoint')});catalog(true);message('已保存新版本。需通过真实图像验证后再判断可用性。')})
   on('discover',async()=>{let list=await api({op:'search',source:val('provider'),query:val('query')});$('discoverResult').innerText=list.length?'仅目录命中，未验证视觉能力\n'+list.join('\n'):'未找到候选'})
   on('scan',()=>location.reload())
  }
  render()
 }
 function registration(){return hint('Claude 系列共用 Anthropic Console 密钥。关闭旧服务后用 Claude-Setup.ps1 临时载入，付费执行仍锁定。')+'<details id="register"><summary>添加或修改自定义模型</summary>'+hint('只允许服务端 endpoints.json 预先授权的本机 OpenAI 兼容服务。此处不接收 URL 和密钥。')+'<div class="vFilters">'+input('regkey','标识','user_local')+input('regmodel','模型 ID')+input('regrev','版本')+input('regendpoint','服务别名',db.endpoints[0]||'local_default')+'</div>'+btn('saveProfile','保存配置')+'</details><details><summary>发现模型与重新扫描</summary>'+line(options('provider',['hf','ms','openai','google','claude','claude_sonnet','claude_opus','glm','qwen',...db.endpoints],'hf','HF / ModelScope / 渠道')+input('query','检索型号','InternVL')+btn('discover','检索目录')+btn('scan','重新扫描本机'))+'<pre id="discoverResult"></pre></details>'}
 function datasets(){
  if(db.catalog&&(!live||!real.some(p=>p.available&&isPublic(p)&&!p.sealed))){
   const pool=db.catalog.flatMap(x=>Array.from({length:x.images},()=>x))
   el.innerHTML='<h1>公开网页题库</h1>'+hint(live?'未恢复公开原图，当前仅展示题库规模。按 README 下载后重启本地服务。':'本地题库共 585 张网页截图，1,763 个标注目标。选择场景可估算普通定位的抽样规模。在线版展示汇总数据，不分发第三方截图。')+'<div id="dataFilters"></div><div id="gallery5"></div>'+line(btn('history26','查看历史复验 →')+btn('controlled26','查看受控网页错例'))
   const draw=a=>{
    const items=db.catalog.filter(x=>a.includes(x.scene))
    const sum=f=>items.reduce((n,x)=>n+f(x),0)
    $('gallery5').innerHTML=pane('<h2>'+sum(x=>x.images)+' 张网页 · '+sum(x=>x.questions)+' 道题</h2>'+hint('快速 '+sum(x=>Math.min(x.images,5))+' 张　 /　 标准 '+sum(x=>Math.min(x.images,15))+' 张　 /　 深入 '+sum(x=>x.images)+' 张，共 '+sum(x=>x.deep)+' 个目标。每页最多抽 5 题。')+table(['场景','来源','网页数','标注题数'],items.map(x=>[esc(label(x.scene)),esc(x.source),x.images,x.questions])))
   }
   const chosen=unique(pool.map(x=>x.scene));selector('dataFilters',pool,chosen,draw);draw(chosen)
   on('history26',()=>route('compare/examples'));on('controlled26',()=>route('pair'));return
  }
  el.innerHTML='<h1>网页数据集</h1>'+hint(live?'正式评测仅使用 WebClick 与 ScreenSpot-v2 公开标注。展开原题可查看目标框。自采网页在页末，仅供参考。':'真实站点目录 · 第三方截图仅在本机查看。')+'<div id="dataFilters"></div>'+(live?'':line(link('compare','查看对比')))+'<div id="gallery5"></div>'+(live?'<details><summary>创建私有评测集</summary>'+hint('批量导入 JSON，或选择一张 PNG / JPEG 配一道题。总请求上限 4 MiB。坐标框按原图左上、右下像素填写。')+line(input('setName','集合名','个人样本')+input('sceneName','业务场景','在线办公')+options('customDim',db.dims.slice(0,9),'控件定位','能力'))+line(input('question','问题')+input('truth','答案或 JSON 框')+'<input id="fileImg" aria-label="私有截图" type="file" accept="image/png,image/jpeg">'+btn('singleImport','导入截图'))+line(btn('template5','下载批量格式')+'<input type="file" id="fileData" aria-label="批量 JSON" accept=".json">')+'</details>':'')
  const visible=real.filter(p=>!live||p.available)
  const pool=visible.filter(p=>isPublic(p)&&!p.sealed)
  const archive=visible.filter(p=>!isPublic(p))
  const sealed=visible.filter(p=>p.sealed&&isPublic(p))
  const count=pool.reduce((n,p)=>n+(targetGroups.get(p.id)?.length||1),0)
  if(live)$('dataFilters').insertAdjacentHTML('beforebegin',hint('正式评测 · '+pool.length+' 张截图 · '+count+' 题'))
  function reference(list,title,id){
   if(!list.length)return
   el.insertAdjacentHTML('beforeend','<details id="'+id+'"><summary>'+esc(title)+' · '+list.length+' 张 · 不参与评测</summary><div></div></details>')
   let offset=0
   const draw=()=>{
    $(id).querySelector('div').innerHTML='<div class="grid7">'+list.slice(offset,offset+9).map(p=>'<figure><a target="_blank" rel="noopener" href="'+img(p.id)+'"><img loading="lazy" alt="'+esc(label(p.scene))+'" src="'+img(p.id)+'"></a><figcaption>'+esc(label(p.scene))+'<small>'+esc(p.host||p.id)+' · 只读</small></figcaption></figure>').join('')+'</div>'+line(btn(id+'Prev','上一页')+(1+offset/9)+' / '+Math.ceil(list.length/9)+btn(id+'Next','下一页'))
    $(id+'Prev').disabled=!offset;$(id+'Next').disabled=offset+9>=list.length
    on(id+'Prev',()=>{offset-=9;draw()});on(id+'Next',()=>{offset+=9;draw()})
   }
   $(id).ontoggle=()=>{if($(id).open)draw()}
  }
  if(live){reference(sealed,'独立复验存档','sealed16');reference(archive,'自采网页参考','archive16')}
  let chosen=unique(pool.map(r=>r.scene)),start=0,rows=[]
  selector('dataFilters',pool,chosen,a=>{chosen=a;start=0;render()})
  function render(){
   const sets=chosen.map(s=>pool.filter(p=>p.scene===s))
   rows=Array.from({length:Math.max(0,...sets.map(a=>a.length))},(_,j)=>sets.map(a=>a[j]).filter(Boolean)).flat()
   $('gallery5').innerHTML='<div class="grid7">'+rows.slice(start,start+9).map(r=>'<figure>'+(r.available?'<a target="_blank" rel="noopener" href="'+img(r.id)+'"><img alt="'+esc(label(r.scene))+'" src="'+img(r.id)+'"></a>':'')+'<figcaption>'+esc(label(r.scene))+'<small>'+esc(wcLabel(r)||r.host||web)+'</small></figcaption><small>'+esc(r.source===wc?'上游英文原题':r.host?'实景采集':r.id)+' · '+r.size.join(' × ')+(r.sealed?' · 只读':'')+'</small>'+(isPublic(r)?publicDetails(r):'')+'</figure>').join('')+'</div>'+line(btn('prev5','上一页')+(1+start/9)+' / '+Math.ceil(rows.length/9)+' · '+rows.length+' 张'+btn('next5','下一页'))
   bindPublic($('gallery5'))
   $('prev5').disabled=!start;$('next5').disabled=start+9>=rows.length
   on('prev5',()=>{start-=9;render()});on('next5',()=>{start+=9;render()})
  }
  async function upload(x){let id=await api({...x,op:'upload'});db=await api({op:'init'});datasets();message('已冻结版本 '+id.slice(0,12))}
  on('singleImport',async()=>{let f=$('fileImg').files[0];if(!f||f.size>2900000)throw Error('请选小于 2.9 MB 的图片')
   let data=await new Promise((ok,bad)=>{let r=new FileReader;r.onload=()=>ok(r.result.split(',')[1]);r.onerror=bad;r.readAsDataURL(f)})
   let a=val('truth');if(/^[\[{]/.test(a))a=JSON.parse(a)
   await upload({name:val('setName'),rows:[{scene:val('sceneName'),image:data,tasks:{[val('customDim')]:[val('question'),a]}}]})})
  on('fileData',async e=>{let f=e.target.files[0];if(f.size>4194304)throw Error('文件过大');await upload(JSON.parse(await f.text()))},'onchange')
  on('template5',()=>save('dataset',{name:'示例',rows:[{image:'填写 Base64 PNG',scene:'社交媒体',tasks:{控件定位:['点赞',[12,30,60,90]]}}]}))
  render()
 }
 function setup(){
  head(1);let id=crypto.randomUUID(),version=0
  let sources=unique(db.pages.filter(p=>!['导入 · 真实站点采集','公开站点','真实网页 · 多元素','真实网页'].includes(p.source)).map(p=>p.source));if(!sources.includes(wizard.source))wizard.source=sources[0]
  const pages=db.pages.filter(p=>p.source===wizard.source&&!p.sealed),ds=unique(pages.flatMap(p=>p.dims))
  if(!ds.includes(wizard.dim))wizard.dim=ds[0]
  const subset=pages.filter(p=>p.dims.includes(wizard.dim))
  let fields={scene:'业务场景'};wizard.lang=wizard.kind=wizard.difficulty='';wizard.split=wizard.source==='Studio 5'?(wizard.models.some(m=>db.models[m]?.cloud)?'开发':wizard.dim==='鲁棒性'?'测试':'验证'):''
  for(let k in fields)if(!subset.some(r=>r[k]===wizard[k]))wizard[k]=''
  let choices=subset.filter(p=>Object.keys(fields).every(k=>!wizard[k]||p[k]===wizard[k]))
  $('leaf').innerHTML='<h1>选择网页与任务</h1>'+hint('已选 '+wizard.models.map(x=>esc(showModel(x))).join('、')+' · '+choices.length+' 张符合条件')+
   '<div class="vFilters">'+options('source',sources,wizard.source,'数据集')+options('dim',ds,wizard.dim,'评测能力')+Object.entries(fields).map(([k,t])=>pick(k,subset.map(r=>r[k]),wizard[k],t)).join('')+input('count','样本上限',wizard.count,'number')+'</div>'+
   line(btn('quick5','快速 · 3')+btn('standard5','标准 · 30')+btn('deep5','深度 · 全量'))+
   '<details><summary>高级参数 · 单机串行，自动复用同输入缓存</summary><div class="vFilters">'+input('seed','随机种子 · 0 不乱序',wizard.seed,'number')+options('template',['P1','P2'],wizard.template,'提示词版本')+options('side',['768','960','1024'],String(wizard.side),'最长边 · 通用模型')+input('timeout','请求超时秒数',wizard.timeout,'number')+'</div>'+hint('默认 960 px，GoClick 固定原生尺寸。P2 增加可见界面提示。每个引擎并发 1，云端与自定义接口不读预测缓存。')+'</details>'+
   '<div id="sample5"></div><div id="estimate5" aria-live="polite"></div>'+line(btn('back5','重新选模型')+action('start5','开始真实评测'))+
   '<details><summary>外部预测文件</summary>'+hint('导出当前任务，填写 name 与各题 raw 后导入。缺失按错计，外部自报与实测分列。')+line(btn('packet5','导出题单')+'<input id="packetFile" aria-label="导入预测" type="file" accept=".json">')+'</details>'
  const payload=()=>({...wizard,nonce:id,options:{side:wizard.side,timeout:wizard.timeout,template:wizard.template}})
  let preview=null
  async function estimate(){
   const token=++version,b=$('start5');b.disabled=true;message('')
   if(!choices.length){$('estimate5').innerText='没有可用题目，请调整条件。';return}
   const r=choices[0],k=wizard.dim
   let q=await api({op:'sample',id:r.id,dim:k})
   if(!$('sample5')||token!==version)return
   $('sample5').innerHTML='<div class="sampleBlock">'+(r.available?'<img src="'+img(r.id)+'" alt="网页示例">':'<span>原图待恢复</span>')+'<div><b>示例 · '+esc(r.id)+'</b><p>'+esc(q)+'</p><small>'+rules[db.dims.indexOf(k)]+'</small></div></div>'
   try{
    let w=await api({op:'preview',...payload()})
    if(token!==version||!b.isConnected)return
    preview=w
    let requests=w.calls-w.cached,remote=w.models.some(i=>db.models[i].cloud||i.startsWith('user_'))
    $('estimate5').innerHTML='<div class="summary">'+unique(w.ids.map(parentId)).length+' 张图 · '+w.n+' 题 / 模型 · 预计 '+requests+' 次请求 · '+w.cached+' 次可用缓存<br>'+(remote?'耗时未知':'粗估 '+requests+'–'+requests*22+' 秒，另计首次加载')+' · '+(w.quote?'预留上限 '+w.quote+' 微美元，实际金额未知':remote?'本机服务计价待确认':'本地推理，外部 API 费 ¥0')+'</div>'
    b.disabled=false
   }catch(e){if(token===version&&b.isConnected)$('estimate5').innerText=e.message}
  }
  for(let k of ['source','dim',...Object.keys(fields),'count','seed','side','timeout','template'])on(k,e=>{
   wizard[k]=['count','seed','timeout','side'].includes(k)?Number(e.target.value):e.target.value
   if(k==='source')for(let p in fields)wizard[p]=''
   snap();if(['count','seed','timeout','side','template'].includes(k))estimate();else setup()
  },'onchange')
  for(let [k,n] of [['quick5',3],['standard5',30],['deep5',5000]])on(k,()=>{wizard.count=n;$('count').value=n;snap();estimate()})
  on('back5',()=>location.hash='6')
  on('packet5',async()=>save('作答包',{name:'外部模型',...await api({op:'packet',...payload()})}))
  on('packetFile',async e=>{let f=e.target.files[0];if(f.size>4194304)throw Error('预测文件过大');route('results',await api({op:'import',...payload(),packet:JSON.parse(await f.text())}))},'onchange')
  on('start5',async e=>{
   if(!preview||e.target.disabled)return
   if(preview.quote&&!confirm('授权仅本批自建开发素材，预留 '+preview.quote+' 微美元？'))return
   e.target.disabled=true
   try{let ids=await api({op:'start',...payload(),approved:preview.quote,finger:preview.finger});route('results',ids)}finally{e.target.disabled=false}
  });estimate()
 }
 function records(){
  let selected=new Set(),cursor=0
  el.innerHTML='<h1>评测记录</h1>'+line(pick('histModel',db.runs.map(r=>r.model),'','模型')+pick('histDim',db.dims,'','任务')+pick('histType',db.runs.map(r=>r.type),'','来源')+btn('histCompare','比较所选'))+'<div id="jobs5"></div><div class="shortcuts">'+link('archive','V4 真实成绩')+(live?link('runs','旧任务与复核')+link('new','旧版高级评测'):'')+'</div>'
  if(live)api({op:'batches'}).then(items=>{
   if(!el.isConnected||!items.length)return
   const block=document.createElement('div');$('jobs5').before(block)
   block.innerHTML='<details open><summary>多场景报告 · '+items.length+'</summary>'+items.map((b,i)=>btn('batch'+i,esc(b.date)+' · '+b.ids.length+' 项')).join(' ')+'</details>'
   items.forEach((b,i)=>on('batch'+i,()=>route('survey/'+b.ids[0],b.ids)))
  }).catch(e=>message(e.message))
  function draw(){
   const a=db.runs.filter(r=>(!val('histModel')||r.model===val('histModel'))&&(!val('histDim')||r.dim===val('histDim'))&&(!val('histType')||r.type===val('histType'))),slice=a.slice(cursor,cursor+12)
   $('jobs5').innerHTML=(a.length?table(['选择','模型 / 时间','来源','能力','进度','状态','报告'],slice.map((r,i)=>['<input aria-label="选取记录" type="checkbox" id="sel'+i+'" '+(selected.has(r.id)?'checked':'')+'>',esc(r.name)+'<br><small>'+esc(r.date)+'</small>',esc(r.type)+'<br>'+esc(r.source),r.dim,r.done+' / '+r.n+' · 失败 '+r.failed,r.status,btn('open'+i,'查看')])):hint('暂无匹配记录'))+line(btn('prevR','上页')+a.length+' 份 · 第 '+(1+cursor/12)+' 页'+btn('nextR','下页'))
   $('prevR').disabled=cursor===0;$('nextR').disabled=cursor+12>=a.length
   on('prevR',()=>{cursor-=12;draw()});on('nextR',()=>{cursor+=12;draw()})
   slice.forEach((r,i)=>{on('open'+i,()=>route('results',[r.id]));on('sel'+i,e=>e.target.checked?selected.add(r.id):selected.delete(r.id),'onchange')})
  }
  for(let k of ['histModel','histDim','histType'])on(k,()=>{cursor=0;draw()},'onchange')
  on('histCompare',()=>{if(new Set(db.runs.filter(r=>selected.has(r.id)).map(r=>r.finger+'-'+r.type)).size>1)throw Error('请仅选择同协议、同样本、同来源记录');if(!selected.size||selected.size>8)throw Error('请选择 1–8 条记录');route('results',[...selected])})
  draw()
 }
 async function latest23(){
  const box=$('latest23')
  const queue=$('queue24')
  const pageMap=new Map(db.pages.map(p=>[p.id,p]))
  let refreshing=false,lastPaint='',lastSnapshot
  function renderQueue(tasks,missing){
   const priority=['运行中','停止中','排队']
   const jobs=tasks.filter(active).sort((a,b)=>priority.indexOf(a.status)-priority.indexOf(b.status)||String(a.date).localeCompare(String(b.date)))
   const sig=JSON.stringify([missing,jobs.map(r=>[r.id,r.status,r.done,r.failed,r.current])])
   if(lastPaint===sig)return
   lastPaint=sig
   const counts=priority.map(s=>jobs.filter(r=>r.status===s).length)
   const cards=jobs.map((r,i)=>{
    const n=r.n??r.total??r.ids?.length??0,done=r.done||0
    const scenes=unique((r.ids||[]).map(id=>pageMap.get(parentId(id))?.scene).filter(Boolean)).map(label)
    const text=[r.source||r.bank||'实验中心',abilities[r.ability]||r.dim,scenes.join('、')].filter(Boolean).map(esc).join(' · ')
    return '<article class="job24"><div><b>'+esc(r.name||r.model)+'</b> <span class="state24 s'+priority.indexOf(r.status)+'">'+r.status+'</span><small>'+text+'</small><small>'+esc(String(r.date||'').replace('T',' ').slice(0,19))+'</small></div>'+
     '<div><b>'+done+' / '+n+' 题</b>　'+(n?Math.floor(100*done/n)+'%':'')+'<progress aria-label="'+esc(r.name||r.model)+' 处理进度" max="'+(n||1)+'" value="'+done+'"></progress><small>待处理 '+Math.max(0,n-done)+(r.failed!=null?' · 运行失败 '+r.failed:'')+'</small></div>'+btn('inspect24'+i,'查看详情')+'</article>'
   }).join('')
   queue.innerHTML='<div class="summary24">'+priority.map((s,i)=>'<span>'+s+' <b>'+counts[i]+'</b></span>').join('')+'</div>'+
    (missing?hint('部分任务状态暂时无法获取，正在重新连接。'):'')+
    (cards||(!missing?hint('当前没有进行中的评测。新任务会自动出现在这里。'):''))
   jobs.forEach((r,i)=>on('inspect24'+i,()=>{if(r.origin==='lab')route('report/'+r.id);else if(r.origin==='api')location.hash='3/'+r.id;else route('results',[r.id])}))
  }
  async function refreshQueue(){
   if(refreshing||!queue.isConnected)return
   refreshing=true
   try{
    const read=async path=>{
     const response=await fetch('/'+path,{cache:'no-store',signal:AbortSignal.timeout(8000)})
     if(!response.ok)throw Error()
     return (await response.json()).runs.filter(active).map(r=>({...r,origin:path}))
    }
    const sources=await Promise.allSettled([api({op:'list'}),read('lab'),read('api')])
    if(!queue.isConnected)return
    lastSnapshot=sources[0].value
    renderQueue(sources.flatMap(s=>s.value||[]),sources.some(s=>s.status==='rejected'))
    $('stamp24').innerText='最近刷新 '+new Date().toLocaleTimeString('zh-CN')
   }finally{refreshing=false}
  }
  on('refresh24',()=>refreshQueue())


  let reports=[],selected=new Set(),group=0,batch,signature='',paused=false
  const footer=()=>'<section class="sheet"><h2>历史示例与过往实验</h2>'+hint('独立复验 40 题 · GoClick 与 RapidOCR。同题历史成绩与最近一轮分开展示。')+line(btn('examples23','打开历史对比 →')+link('records','全部评测记录'))+'</section>'
  function render(){
   const keys=unique(reports.map(r=>r.finger))
   const runs=reports.filter(r=>r.finger===keys[group])
   const a=runs[0]
   if(!a)throw Error('缺少任务记录')
   const chosen=runs.filter(r=>selected.has(r.model))
   const valid=new Map(runs.map(r=>[r.id,new Map(r.rows.filter(x=>!x.error).map(x=>[x.id,x]))]))
   const ids=chosen.length?a.ids.filter(id=>chosen.every(r=>valid.get(r.id).has(id))):[]
   const complete=ids.length===a.n
   const comparable=chosen.length>=2&&ids.length>0
   const ready=runs.filter(r=>valid.get(r.id).size)
   const hasPair=ready.length>=2&&ready.length<runs.length&&a.ids.some(i=>ready.every(r=>valid.get(r.id).has(i)))
   const cards=runs.map((r,i)=>{
    const ok=valid.get(r.id),checked=selected.has(r.model),hits=ids.filter(id=>ok.get(id)?.hit).length
    const show=checked&&comparable,percent=show?(100*hits/ids.length).toFixed(1):''
    return '<label class="comp23 '+(checked?'picked':'')+'"><span><input type="checkbox" id="model23'+i+'" '+(checked?'checked':'')+'> '+esc(r.name)+'</span><small>'+esc(r.status)+' · 成功运行 '+ok.size+' / '+r.n+' 题</small><small>运行失败 '+r.failed+' · 未处理 '+Math.max(0,r.n-r.done)+'</small><strong>'+(show?percent+'%':'—')+'</strong><div class="meter23"><div style="width:'+(percent||0)+'%"></div></div><small>'+(show?'共同题命中 '+hits+' / '+ids.length:checked?'暂无可比成绩':'未参与对比')+'</small></label>'
   }).join('')
   const info=!chosen.length?'勾选至少两个模型开始对比。':runs.length===1?'这轮只有一个模型。新建评测时勾选多个模型，即可同题对比。':chosen.length===1?'再选一个模型，即可查看共同完成的题目。':!ids.length?'所选模型暂时没有共同完成的题。可取消勾选尚未答题的模型。':complete?'所有选中模型都已完成本组题目。':'当前仅比较共同完成的子集，结果可能有偏差，不能代表整轮表现。'
   box.innerHTML='<section class="sheet"><small>最近一次评测 · '+esc(batch.date.replace('T',' '))+'</small><h2>本轮模型对比</h2>'+
    (keys.length>1?options('group23',keys.map((k,i)=>[String(i),reports.find(r=>r.finger===k).source]),String(group),'题库 · 各组独立计分'):'')+
    hint(esc(a.source)+' · '+esc(abilities[a.ability]||a.dim)+' · '+esc((batch.scope?.[a.source]||[]).map(label).join('、')))+
    '<h2 id="count23">共同完成 '+ids.length+' / '+a.n+' 题</h2>'+hint('勾选要比较的模型。每道题使用相同截图和指令，落点进入答案框算命中。运行失败和未处理题排除，模型返回无效答案计错。')+
    '<div class="models23">'+cards+'</div>'+hint(info)+line((comparable?action('detail23','查看同题图表与错例 →'):hasPair? action('ready23','仅对比已作答的 '+ready.length+' 个模型 →'):'')+btn('batch23','查看整轮进度')+btn('refresh23','刷新结果'))+'</section><div id="common23"></div>'+footer()
   on('examples23',()=>route('compare/examples'))
   on('group23',()=>{group=+val('group23');paused=false;render()},'onchange')
   on('ready23',()=>{selected=new Set(ready.map(r=>r.model));paused=false;render()})
   on('batch23',()=>route('survey/'+batch.ids[0],batch.ids))
   on('refresh23',()=>{paused=false;return update(true)})
   runs.forEach((r,i)=>on('model23'+i,e=>{if(e.target.checked)selected.add(r.model);else selected.delete(r.model);paused=false;render()},'onchange'))
   on('detail23',()=>{
    paused=true
    $('refresh23').innerText='更新对比快照'
    const subset=chosen.map(r=>({...r,n:ids.length,rows:ids.map(id=>valid.get(r.id).get(id)),subsetNote:complete?'':'仅共同完成 '+ids.length+' / '+a.n+' 题 · 非完整样本'}))
    present($('common23'),[subset])
    $('common23').scrollIntoView({block:'start'})
   })
  }
  async function update(force=false){
   if(!box.isConnected||paused)return
   const batches=await api({op:'batches'})
   if(!box.isConnected||paused)return
   const next=batches[0]
   if(!next){
    box.innerHTML=pane('<h2>本轮模型对比</h2>'+hint('还没有评测记录。请在同一轮选择两个或更多模型。')+link('','新建评测'))+footer()
    on('examples23',()=>route('compare/examples'));return
   }
   const fresh=!batch||next.ids.join()!==batch.ids.join()
   const all=lastSnapshot||await api({op:'list'})
   const sig=JSON.stringify(next.ids.map(id=>{const r=all.find(t=>t.id===id);return [id,r?.done,r?.status,r?.failed]}))
   if(!fresh&&!force&&sig===signature)return
   const rows=[]
   for(let i=0;i<next.ids.length;i+=8)rows.push(...await api({op:'report',ids:next.ids.slice(i,i+8)}))
   if(!box.isConnected||paused)return
   reports=rows;batch=next;signature=sig
   if(fresh){group=0;selected=new Set(rows.map(r=>r.model))}
   render()
  }
  async function poll(){
   if(!box.isConnected)return
   try{if(!batch||!document.hidden){await refreshQueue();await update()}}catch{if(box.isConnected)$('stamp24').innerText='刷新未完成，将自动重试'}
   if(box.isConnected)setTimeout(poll,4000)
  }
  await poll()
 }


 function matrix(){
  if(live&&location.hash.split('/')[2]!=='examples'){
   el.innerHTML='<section class="sheet"><div class="head24"><h1>工作台</h1>'+line(link('','新建评测',true)+link('records','评测记录'))+'</div><div class="head24"><h2>评测队列</h2>'+line('<small id="stamp24">自动刷新</small>'+btn('refresh24','刷新队列'))+'</div><div id="queue24">'+hint('正在读取所有评测任务…')+'</div></section><div id="latest23">'+hint('正在核对最近一轮的共同题目…')+'</div>'
   return latest23()
  }
  const list=db.runs.filter(r=>r.type==='正式实测'),models=unique(list.map(r=>r.model))
  const linkCell=(a,k,m,d)=>a?'<button id="'+k+'">'+fmt(a.stats.h,a.stats.n)+'</button>':db.models[m].dims.includes(d)?'未评测':'不适用'
  el.innerHTML=(live?line(link('compare','← 返回工作台'))+'<h1>历史示例与过往实验</h1>':'<h1>工作台</h1>'+hint('静态展示 · 运行队列仅在本地工作台可用'))+'<div id="real6"></div><h2>受控网页 · 多维能力</h2>'+hint('Studio 5 · 真实 CPU 评测。按能力分别计分，各行题量不同。单击成绩查看逐题证据。')+
   table(['能力',...models],db.dims.map((k,i)=>[k,...models.map((m,j)=>linkCell(list.find(r=>r.model===m&&r.dim===k),'m'+i+'c'+j,m,k))]))+
   line(options('matrixDim',db.dims,'对象消歧','按维度选型')+action('compareDim','查看场景与错例 →'))+
   (db.runs.some(r=>r.id==='AB-1')?line(btn('ab5','复核中文指令实验 →')+'<span>同图像，原指令 2/8，短指令 5/8。独立于上表。</span>'):'')+'<div class="shortcuts">'+link('study','公开网页对照')+link('choose','V4 选型助手')+link('pair','业务错例')+link('method','方法与贡献')+'</div>'
  historical()
  db.dims.forEach((k,i)=>models.forEach((m,j)=>on('m'+i+'c'+j,()=>route('results',[list.find(r=>r.model===m&&r.dim===k).id]))))
  on('ab5',()=>route('results',['AB-0','AB-1']))
  on('compareDim',()=>route('results',list.filter(r=>r.dim===val('matrixDim')).map(r=>r.id)))
 }
 async function results(){
  let ids=state.focus||[]
  if(!ids.length||!ids.every(i=>db.runs.some(r=>r.id===i))){records();return}
  let reports=live?await api({op:'report',ids}):ids.map(i=>({...db.runs.find(r=>r.id===i),rows:db.rows[i]}))
  if(!el.isConnected)return
  let running=reports.some(active)
  const a=reports[0],compatible=reports.every(r=>r.finger===a.finger&&r.type===a.type&&r.status==='完成'&&r.rows.length===r.n)&&a.type!=='外部自报'
  el.innerHTML='<h1>'+(running?'正在评测':'评测结果')+'</h1>'+hint(esc(a.source)+' · '+a.dim+' · '+esc(a.type)+' · '+esc(a.finger.slice(0,12))+' · '+rules[db.dims.indexOf(a.dim)])+
   reports.map((r,i)=>'<div class="runline"><b>'+esc(r.name)+'</b> '+esc(r.status)+' · '+r.done+' / '+r.n+' · 失败 '+r.failed+' · 待处理 '+Math.max(0,r.n-r.done)+' '+esc(r.current||'')+' '+esc(r.error||'')+(active(r)?' · 约 '+((r.n-r.done)*10)+' 秒 '+(r.status!=='停止中'?btn('stop'+i,'停止'):''):r.type==='本机实测'&&!['真实网页 · 多元素','导入 · 真实站点采集','真实网页','公开站点'].includes(r.source)&&!r.model.startsWith('user_')&&r.status!=='完成'?btn('retry'+i,'恢复 / 重试'):'')+'</div>').join('')+
   (running?hint('可离开页面。停止后在途请求可能完成。'):'<div id="metrics"></div>')+line(link('records','全部记录')+link('compare','能力矩阵')+link('','开始评测'))
  reports.forEach((r,i)=>{for(let op of ['stop','retry'])on(op+i,async()=>{await api({op,id:r.id});message('任务状态已更新');if(!running)results()})})
  if(running){setTimeout(()=>{if(el.isConnected)results().catch(e=>message(e.message))},1600);return}
  if(compatible){
   const chart=document.createElement('div');chart.id='visual6';el.querySelector('.runline').before(chart)
   present(chart,[reports])
  }
  const count=(a,k)=>a.filter(x=>x[k]).length
  const scenes=unique(reports.flatMap(r=>r.rows.map(x=>x.scene)))
  const viewRows=r=>r.rows.filter(x=>(!val('scope5')||x.scene===val('scope5')))
  const ratios=rows=>fmt(count(rows,'hit'),rows.length)
  $('metrics').innerHTML=(compatible?'':hint('记录不完整、来源不同或协议不同。仅供独立查看，不参与推荐。'))+table(['网页场景',...reports.map(r=>esc(r.name))],scenes.map((g,i)=>[esc(g),...reports.map((r,j)=>{let subset=r.rows.filter(x=>x.scene===g);return subset.length?btn('sc'+i+'m'+j,ratios(subset)):'未评测'})]))+
   line(pick('scope5',scenes,'','场景')+btn('clear5','重置'))+'<div id="scores5"></div>'+
   '<details open><summary>选型条件</summary><div class="vFilters">'+['最低命中率 %','P95 上限 ms','关键误选上限','单题 API 费上限'].map((s,i)=>input('bound5'+i,s,'','number')).join('')+'</div><div id="verdict5"></div>'+btn('decision5','导出决策单')+'</details>'+
   line(pick('error5',unique(reports.flatMap(r=>r.rows.map(x=>x.label))),'','错误类型')+btn('json5','导出 JSON')+btn('csv5','导出 CSV'))+'<div id="proof5"></div>'
  const parent=$('metrics');parent.prepend($('scores5'));parent.prepend($('scope5').closest('.actions'))
  let index=0,dicts=reports.map(r=>new Map(r.rows.map(x=>[x.id,x]))),sheet=''
  const divide=(x,n)=>n?(x/n).toFixed(3):'不适用'
  function calc(){
   const bounds=[0,1,2,3].map(i=>val('bound5'+i))
   let stats=reports.map(r=>{
    let rows=viewRows(r),n=rows.length,h=count(rows,'hit'),v=count(rows,'valid'),times=rows.filter(x=>!x.cache&&Number.isFinite(x.ms)).map(x=>x.ms).sort((x,y)=>x-y),p95=times[Math.ceil(times.length*.95)-1],p50=times.length?(times[Math.floor((times.length-1)/2)]+times[Math.floor(times.length/2)])/2:null
    let risk=rows.every(x=>x.risk!=null)?count(rows,'risk'):null,fee=n&&rows.every(x=>x.fee===0)?0:null
    let p=h/n,z=1.96,t=1+z*z/n,c=(p+z*z/(2*n))/t,e=z*Math.sqrt((p*(1-p)+z*z/(4*n))/n)/t
    let ci=n?[(c-e)*100,(c+e)*100].map(x=>x.toFixed(1)).join('–')+'%':'—'
    let why=[]
    if(!compatible||!n)why.push('不可比或无样本')
    ;[p*100,times.length===n?p95:null,risk,fee].forEach((x,i)=>{if(bounds[i]==='')return;let l=['准确率','时延','风险','费用'][i];if(+bounds[i]<0)why.push('阈值无效');else if(x==null)why.push(l+'未知');else if(i===0?x<+bounds[i]:x>+bounds[i])why.push(l+'不满足')})
    return {r,rows,n,h,v,p,risk,fee,p95,p50,ci,why,measured:times.length===n&&fee!=null}
   })
   const acceptable=stats.filter(s=>!s.why.length),winners=acceptable.filter(s=>s.h>0&&s.p===Math.max(...acceptable.map(t=>t.p))),front=acceptable.filter(s=>s.measured&&!acceptable.some(o=>o.measured&&o.p>=s.p&&o.p95<=s.p95&&(o.p>s.p||o.p95<s.p95)))
   const rows=stats.map(s=>[esc(s.r.name),ratios(s.rows),s.ci,fmt(s.v,s.n),fmt(count(s.rows,'error'),s.n),sec(s.p50)+' / '+sec(s.p95),count(s.rows,'cache'),s.risk==null?'未知':s.risk+'/'+s.n,s.fee===0?'¥0 / '+(s.h?'¥0':'不适用'):'未知',s.why.join('、')||'通过'])
   $('scores5').innerHTML=table(['模型','命中','95% 区间','有效率','请求失败','P50 / P95','缓存','敏感错选','API / 每成功','约束'],rows)+hint('当前切片按已返回记录计算。覆盖 '+reports.map(r=>esc(r.name)+' '+r.done+'/'+r.n+' · '+esc(r.rev)).join('，')+'。小样本仅作观察。')+
    stats.map(s=>{
     let k=s.r.dim,a=s.rows,sum=f=>a.reduce((n,x)=>n+f(x),0),line=''
     if(k==='文字识别')line='字符错误率 '+sum(x=>x.edits??x.answer.length)+' / '+sum(x=>x.answer.length)
     if(k==='信息提取'){let t=sum(x=>x.correct||0),p=sum(x=>x.predicted||0),g=sum(x=>Object.keys(x.answer).length);line='字段匹配 '+t+'，预测 '+p+'，参考 '+g+' · 精确率 '+divide(t,p)+' · 召回率 / 字段准确率 '+divide(t,g)+' · F1 '+divide(2*t,p+g)}
     if(k==='异常拒绝')line='应拒绝题正确率 '+ratios(a.filter(x=>typeof x.answer==='string'))
     if(k==='鲁棒性')line='宽屏 '+ratios(a.filter(x=>x.variant==='base'))+' · 窄屏 '+ratios(a.filter(x=>x.variant==='compact'))
     return line?hint(esc(s.r.name)+'　'+line):''
    }).join('')
   const list=a=>a.map(s=>s.r.name).join('、')
   let conclusion=winners.length?'建议优先验证 '+list(winners):'证据不足或无人合格，请补测或人工确认'
   $('verdict5').innerHTML='<div class="summary">'+esc(conclusion)+'<br>帕累托候选 · '+esc(list(front)||'缺少可比指标')+'</div>'
   sheet=['GUI Intelligence Lab / 选型记录',a.source,a.dim,a.type,val('scope5')||'全部场景','阈值（准确率、P95、风险、成本） '+bounds.map(x=>x||'不限').join(' / '),conclusion,'非劣候选 '+list(front),...stats.map(s=>s.r.name+' '+s.r.rev+' '+s.r.finger+' '+s.h+'/'+s.n+' P95 '+sec(s.p95)+' '+(s.why.join('、')||'通过')),'仅限同题截图任务，不能推断真实操作安全。'].join('\n')
   index=0;proof()
  }
  const filtered=r=>viewRows(r).filter(x=>!val('error5')||x.label===val('error5'))
  function proof(){
   let keys=unique(reports.flatMap(r=>filtered(r).map(x=>x.id)))
   if(!keys.length){$('proof5').innerHTML=hint('当前条件没有对应记录。');return}
   index=(index+keys.length)%keys.length
   const i=keys[index],rows=dicts.map(d=>d.get(i)),x=rows.find(Boolean),b=x.answer,[w,h]=x.size
   let image=db.pages.find(p=>p.id===parentId(i))?.available?img(parentId(i)):'',colors=['#b43b22','#2264aa','#762989','#193b19']
   let marks=(Array.isArray(b)?'<rect x="'+b[0]+'" y="'+b[1]+'" width="'+(b[2]-b[0])+'" height="'+(b[3]-b[1])+'" fill="none" stroke="#008760" stroke-width="4"/>':'')+rows.map((v,j)=>v?.pixel?'<g id="dot'+j+'"><circle cx="'+v.pixel[0]+'" cy="'+v.pixel[1]+'" r="'+(11+j*4)+'" fill="none" stroke="'+colors[j%4]+'" stroke-width="5"/></g>':'').join('')
   $('proof5').innerHTML=line(btn('prevQ','上一题')+(index+1)+' / '+keys.length+btn('nextQ','下一题')+btn('zoomQ','放大 / 适应'))+'<h3>'+esc(i+' · '+x.q)+'</h3>'+hint('标准答案 '+esc(JSON.stringify(b)))+
    (image?'<div class="stage"><div class="surface" id="surface5"><img alt="还原原图后可浏览" src="'+image+'"><svg viewBox="0 0 '+w+' '+h+'">'+marks+'</svg></div></div>':hint('原图待恢复，原始回答与评分仍可查。'))+
    reports.map((r,j)=>'<details open><summary style="color:'+colors[j%4]+'">'+esc(r.name)+' · '+esc(rows[j]?.label||'未评测')+(rows[j]?.risk?' · 敏感误选':'')+'</summary>'+(rows[j]?.pixel?'<label><input id="mark5'+j+'" type="checkbox" checked>显示落点 '+rows[j].pixel.join(', ')+'</label>':'')+'<pre>'+(rows[j]?.sent_question?esc(rows[j].sent_question)+'<br>':'')+esc(rows[j]?.raw||'无回答')+' '+esc(rows[j]?.land?.object||'')+' '+esc(rows[j]?.land?.action||'')+'</pre></details>').join('')+
    (live?'<label>人工复核<textarea maxlength="1000" id="note5"></textarea></label>'+btn('noteSave','保存意见')+btn('history5','历史修订')+'<pre id="noteLog"></pre>':hint('静态复核只读，不能写回实验。'))
   reports.forEach((r,j)=>on('mark5'+j,e=>$('dot'+j).style.display=e.target.checked?'':'none','onchange'))
   if($('surface5'))$('surface5').querySelector('img').onerror=()=>$('surface5').innerText='原图缺失，请按 README 恢复。原答和判分仍可查。'
   on('zoomQ',()=>{if($('surface5'))$('surface5').style.width=$('surface5').style.width?'':'175%'})
   on('prevQ',()=>{index--;proof()});on('nextQ',()=>{index++;proof()})
   const scope='pro-'+ids.join('-')+'-'+i
   if(live){
    const field=$('note5')
    api({scope},true).then(log=>{if(log.length&&!field.value)field.value=log[0].note})
    on('noteSave',async()=>{await api({scope,note:field.value,tag:'已确认'},true);$('noteSave').innerText='已保存'})
    on('history5',async()=>{$('noteLog').innerText=(await api({scope},true)).map(x=>new Date(x.time*1000).toLocaleString()+' '+x.note).join('\n')||'暂无记录'})
   }
  }
  on('decision5',()=>download('选型单.txt',sheet))
  on('json5',()=>save('评测明细',reports.map(r=>({...r,rows:filtered(r),filtered:filtered(r).length}))))
  on('csv5',()=>{
   let a=[['运行','模型','题号','来源','场景','维度','答案','原答','判定','耗时ms'],...reports.flatMap(r=>filtered(r).map(x=>[r.id,r.name,x.id,r.type,x.scene,x.dim,JSON.stringify(x.answer),x.raw,x.label,x.ms]))]
   download('明细.csv','\uFEFF'+a.map(row=>row.map(s=>'"'+String(s??'').replace(/^\s*[=+@-]/,"'$&").replaceAll('"','""')+'"').join(',')).join('\r\n'))
  })
  for(let i of ['scope5'])on(i,calc,'onchange')
  on('error5',()=>{index=0;proof()},'onchange')
  for(let i=0;i<4;i++)on('bound5'+i,calc,'oninput')
  scenes.forEach((s,i)=>reports.forEach((r,j)=>on('sc'+i+'m'+j,()=>{$('scope5').value=s;$('error5').value='';calc();$('proof5').scrollIntoView()})))
  on('clear5',()=>{for(let id of ['scope5','error5','bound50','bound51','bound52','bound53'])$(id).value='';calc()})
  calc()
 }
 if(page==='datasets')datasets()
 else if(page==='records')records()
 else if(page==='results')await results()
 else if(page==='compare')matrix()
 else if(page==='configure'&&live)survey()
 else if(page==='survey'&&live)await overview()
 else catalog()
}
