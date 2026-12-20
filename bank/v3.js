let lab,labIds=[],report3,tab3,labTimer,labKey,labRows=[],proofPos=0,labFilter={},chosenRuns=new Set()
const lx=async x=>{let res=await fetch('/lab',x?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(x)}:{cache:'no-store'});if(!res.ok)throw Error((await res.json()).detail||'操作失败');return res.json()}
const lv=k=>document.getElementById(k)?.value||'',labGo=s=>go('6/'+s),shortTime=t=>t==null?'未知':(t/1000).toFixed(2)+' s',mkTile=(a,b,c)=>'<div class=v3tile><span>'+a+'</span><b>'+b+'</b><span>'+c+'</span></div>',count3=a=>a.filter(v=>v.hit).length,ratio3=a=>a.length?count3(a)+'/'+a.length+' · '+pct(count3(a),a.length):'—'
const names3={dev:'开发集',test:'ScreenSpot · 独立集',control:'受控 · 对象消歧'},colors3=['#1769dd','#df590d','#8735c8','#097c6e','#b50b63']
async function labPage(parts){
 clearTimeout(labTimer)
 lab=await lx()
 if(view!=6)return
 tab3=parts[0]||'overview';labIds=parts.slice(1);labFilter={}
 body.innerHTML='<div id=v3main><div class=labhead><div><label>GUI INTELLIGENCE LAB　 /　 04</label><h1>实验中心</h1><p>本机真实推理　·　独立题库与历史对照</p></div>'+btn('＋ 新建真实评测',"labGo('new')",'primary')+'</div><div class=labs>'+['总览','数据与模型','任务与历史','实验对照'].map((s,i)=>btn(s,"labGo('"+['overview','data','runs','exp'][i]+"')",tab3==['overview','data','runs','exp'][i]?'primary':'')).join('')+'</div><div id=workspace3></div></div>'
 if(tab3=='new'){
  document.querySelector('.labhead h1').textContent='新建评测'
  document.querySelector('.labhead button')?.remove()
  create3()
  if(!all('[name=vm]:not(:disabled)').length)workspace3.insertAdjacentHTML('afterbegin','<section><h3>本机尚未安装推理模型</h3><p>归档和业务错例仍可使用。按 README 的环境与权重步骤恢复后刷新。</p><a href="#6/pair">查看可交互的受控案例</a></section>')
 }
 else if(tab3=='report')await open3()
 else if(tab3=='data')data3()
 else if(tab3=='exp')await experiments3()
 else{
  let web=Object.values(lab.samples).filter(p=>p.split=='test'),official=lab.runs.filter(r=>r.archive)
  workspace3.innerHTML=(tab3=='overview'?'<div class=v3grid>'+mkTile('独立网页',web.length,'已排除开发图与近重复')+mkTile('受控网页',Object.values(lab.samples).filter(p=>p.split=='control').length,'订单、发票、工单')+mkTile('正式方法',new Set(official.map(r=>r.model)).size,'含离线回放，分开标注')+mkTile('本机 API 费','¥0','不含硬件与耗电')+'</div>'+['main','paired','control'].map((g,i)=>{
   let rs=official.filter(r=>r.group===g)
   if(!rs.length)return ''
   return '<section><div class=v3bar><b>'+['主实验 · 独立网页定位','同题小样本 · 含视觉基线','业务风险 · 重复操作'][i]+'</b>'+tag(rs[0].ids.length+' 页')+btn('查看对照 →',"labGo('report/"+rs.map(r=>r.id).join('/')+"')",'push')+'</div><div class=v3grid>'+rs.map(r=>mkTile(esc(r.model)+(r.model=='Hybrid'?' · 回放':''),pct(r.stats.hits,r.stats.n),r.stats.hits+'/'+r.stats.n+' 命中 · '+shortTime(r.stats.p50))).join('')+'</div></section>'
  }).join(''):'')+'<section><div class=v3bar><h3>任务与历史</h3>'+select('model3',uniq(lab.runs.map(r=>r.model)),'全部模型','history3()')+select('histSet',['test','control','dev'],'全部题库','history3()').replace('>test<','>公开网页<').replace('>control<','>受控场景<')+select('histMode',uniq(lab.runs.map(r=>r.protocol.mode)),'输入模式','history3()')+btn('比较所选','compare3()','primary')+'</div><div id=labHistory></div></section>'
  history3();poll3()
 }
}
function history3(){
 let rs=lab.runs.filter(r=>(!lv('model3')||r.model==lv('model3'))&&(!lv('histSet')||r.protocol.dataset===lv('histSet'))&&(!lv('histMode')||r.protocol.mode===lv('histMode')))
 let pages=Math.ceil(rs.length/12);history3.page=Math.max(0,Math.min(history3.page||0,pages-1));rs=rs.slice(history3.page*12,history3.page*12+12)
 labHistory.innerHTML=rs.length?(pages>1?btn('上一页','history3.page--;history3()')+' '+(history3.page+1)+' / '+pages+' '+btn('下一页','history3.page++;history3()'):'')+'<div class=scroll><table><tr><th>运行</th><th>题库与模型</th><th>状态与进度</th><th>完成 / 失败 / 待处理</th><th>推理 / 缓存</th><th>操作</th></tr>'+rs.map(r=>{
 let live=['排队','运行中','停止中'].includes(r.status),eta=(r.ids.length-r.done)*({RapidOCR:10,SmolVLM:10,GoClick:11}[r.model]||0)
 return '<tr><td><input aria-label="选择 '+r.id+'" type=checkbox '+(chosenRuns.has(r.id)?'checked':'')+' onchange="mark3(this,\''+r.id+'\')"> '+r.id.slice(0,7)+'<br>'+esc(r.date.slice(0,16))+'</td><td><b>'+esc(r.model)+'</b><br>'+names3[r.protocol.dataset]+(r.protocol.source=='mock'?' · 模拟':r.archive?' · 归档':' · 本机')+'</td><td>'+tag(r.status)+' '+esc(r.reason)+'<br><progress max="'+r.ids.length+'" value="'+r.done+'"></progress> '+(live&&eta?'约 '+eta+' 秒':'')+'</td><td>'+(r.done-r.failed)+' / '+r.failed+' / '+(r.ids.length-r.done)+'</td><td>'+r.calls+' / '+r.cache+'</td><td>'+btn('报告',"labGo('report/"+r.id+"')")+(r.archive||r.status=='已完成'||r.status=='停止中'?'':btn(live?'停止':'继续 / 重试',"operate3('"+(live?'stop':'retry')+"','"+r.id+"')"))+'</td></tr>'}).join('')+'</table></div>':'暂无真实运行'
}
function mark3(e,k){if(e.checked)chosenRuns.add(k);else chosenRuns.delete(k)}
function compare3(){if(chosenRuns.size<2||chosenRuns.size>5)return notify('请选择 2～5 条运行');labGo('report/'+[...chosenRuns].join('/'))}
async function operate3(op,id){await lx({op,id});lab=await lx();history3();poll3()}
function poll3(){clearTimeout(labTimer);if(!lab.runs.some(r=>['排队','运行中','停止中'].includes(r.status)))return;labTimer=setTimeout(async()=>{if(view!=6||!$('#labHistory'))return;lab=await lx();if($('#labHistory')){history3();poll3()}},1600)}
function modelList(){return '<div class=v3models>'+Object.entries(lab.models).map(([n,m])=>'<label><input type=checkbox name=vm value="'+esc(n)+'" '+(n=='RapidOCR'?'checked':'')+(m.reason?' disabled':'')+' onchange=preview3()> <b>'+esc(n)+'</b><p>'+esc(m.provider)+' · '+esc(m.revision)+'<br>'+esc(m.reason||'已配置')+'</p></label>').join('')+'</div>'}
async function budgetCheck(){document.getElementById('preflight').innerText=(await lx({op:'check'})).map(x=>x.model+' · 供应商未验证 · '+(x.issues.join('，')||'配置齐全')).join('\n')}
function create3(){
 labKey=crypto.randomUUID()
 workspace3.innerHTML='<section><h3>选择真实推理方法</h3>'+modelList()+'<p>默认串行，每个模型独立归档。GoClick 首次加载可能较慢。受限网页仅本地使用。商业接口仅接受自有开发页，需单独授权。<button onclick=budgetCheck()>零费用预检</button><span id=preflight></span></p></section><section><h3>定义实验</h3><div class=v3form><label>数据集<select id=set3 onchange="scenes3()"><option value=test>ScreenSpot-v2 历史百题</option><option value=control>业务控件 · 受控网页</option></select></label><label>业务场景<div id=choices3></div></label><label>能力维度<select id=qa3 onchange="changeQA()"><option value="">控件定位</option><option>文字读取</option><option>图标语义</option><option>状态判断</option><option>空间关系</option><option>目标存在</option></select></label><label>定位类型<select id=kind3 onchange=preview3()><option value="">全部控件</option><option value=text>文字控件</option><option value=icon>图标控件</option></select></label><label>样本上限<input type=number min=1 max=100 id=num3 value=3 onchange=preview3()></label><label>随机种子 · 0 为冻结顺序<input type=number value=0 id=seed3 onchange=preview3()></label><label>指令方案'+select('scheme3',['标准','意图'],'','preview3()')+'</label><label>输入方式'+select('mode3',['截图','截图 + OCR','截图 + DOM'],'','preview3()')+'</label><label>复用同模型同输入<input type=checkbox checked id=cache3 onchange=preview3()></label></div><div class=v3info id=est3></div>'+btn('开始真实评测','start3(this)','primary')+' <span class=muted>受控多维问答与 DOM 对照见实验对照页。</span></section>'
 scenes3()
}
function scenes3(){choices3.innerHTML=select('scope3',uniq(Object.values(lab.samples).filter(p=>p.split==lv('set3')).map(p=>p.business_scene)),'全部场景','preview3()');preview3()}
function changeQA(){if(lv('qa3')){set3.value='control';kind3.value='';scheme3.value='标准';mode3.value='截图';all('[name=vm]').forEach(e=>e.checked=e.value=='SmolVLM');scenes3()}else{mode3.value='截图';preview3()}}
function form3(op){return {op,dimension:lv('qa3'),nonce:labKey,set:lv('set3'),scheme:lv('scheme3'),models:all('[name=vm]:checked').map(e=>e.value),scene:lv('scope3'),kind:lv('kind3'),count:+lv('num3'),seed:+lv('seed3'),mode:lv('mode3'),reuse:cache3.checked}}
let estimateSeq=0
async function preview3(){let seq=++estimateSeq,button=document.querySelector('[onclick*="start3("]');if(button)button.disabled=true;try{let p=await lx(form3('preview'));if(seq!==estimateSeq||!document.getElementById('est3'))return;if(button)button.disabled=!p.ready;est3.innerText=(p.ready?'CPU · ':'按 README 恢复原图后即可运行 · ')+('预计缓存 '+(p.cached??'未知')+' · ')+p.n+' 张 · 最多 '+p.max_calls+' 次推理 · 预计 '+(p.cached===p.max_calls?'命中缓存，仅读取结果':p.seconds?Math.round(p.seconds*.45)+'–'+Math.ceil(p.seconds*1.6)+' 秒':'未知')+' · 预计 API 费 ¥'+p.fee/100+'（按无缓存上界估算，不含加载）'}catch(e){if(seq===estimateSeq&&document.getElementById('est3'))est3.innerText=e.message}}
async function start3(e){e.disabled=true;try{let ids=await lx(form3('start'));chosenRuns=new Set(ids);labGo('runs')}finally{e.disabled=false}}
function data3(){
 workspace3.innerHTML='<section><h3>模型配置</h3>'+modelList()+'<p>这里只显示接入信息。到新建评测选择方法。</p></section><section><h3>数据清单</h3><p>ScreenSpot-v2 · 原始 437 条标注，251 个文件名。32 张开发图隔离。公开图仅标目标，业务风险仅在受控集判断。</p><div class="scroll v3scroll"><table><tr><th>题号</th><th>来源</th><th>目标</th><th>面积档</th><th>原图</th></tr>'+Object.values(lab.samples).map(p=>'<tr><td>'+p.sample_id+'</td><td>'+esc(p.business_scene)+'</td><td>'+esc(p.instruction)+'</td><td>'+p.difficulty+'</td><td><a target=_blank href="/lab/image/'+p.sample_id+'">'+p.image_width+' × '+p.image_height+'</a></td></tr>').join('')+'</table></div></section>'
}
async function experiments3(){
 let e=await fetch('/bank/experiments.json').then(r=>r.ok?r.json():null)
 workspace3.innerHTML=e?e.map(t=>'<section><h3>'+esc(t.title)+'</h3><p>'+esc(t.description)+'</p><div class=scroll><table>'+t.rows.map((row,i)=>'<tr>'+row.map(c=>i?'<td>'+esc(c)+'</td>':'<th>'+esc(c)+'</th>').join('')+'</tr>').join('')+'</table></div></section>').join(''):'正在等待实验归档'
}

async function open3(){
 let a=lab.runs.find(r=>r.id==labIds[0]);if(!a)return labGo('runs')
 workspace3.innerHTML='<div class=v3bar>'+btn('← 历史运行',"labGo('runs')")+tag(names3[a.protocol.dataset])+tag(a.protocol.mode)+tag(a.protocol.dimension||'定位')+tag(a.protocol.source=='mock'?'模拟协议':'真实输入')+'<select aria-label=加入对照 onchange="if(this.value)labGo(\'report/\'+labIds.concat([this.value]).join(\'/\'))"><option value="">添加历史对照</option>'+lab.runs.filter(r=>!labIds.includes(r.id)).map(r=>'<option value="'+r.id+'">'+esc(r.model)+' · '+r.ids.length+'题 · '+r.id.slice(0,8)+'</option>').join('')+'</select></div><section id=decision3><div class=v3form><label>业务场景'+select('ls3',uniq(a.ids.map(k=>lab.samples[k].business_scene)),'全部场景','recalc3()')+'</label><label>选型偏好'+select('style3',['准确率优先','低延迟','成本优先','风险优先','综合平衡'],'','recalc3()')+'</label>'+['最低准确率 %','P95 上限 ms','单次 API 费上限（分）','关键错选上限（次）'].map((s,i)=>'<label>'+s+'<input type=number min=0 placeholder=不限 id=bound'+i+' onchange=recalc3()></label>').join('')+'</div><label><input type=checkbox id=hyb3 onchange=recalc3()> 纳入混合策略离线回放</label><div id=outcome></div></section><section id=rank3></section><div id=visual3></div><section><h3>能力边界</h3><div class=v3bar>'+select('dimension3',['业务场景','目标类型','目标面积','文字密度','分辨率','目标位置','直接线索','相似干扰'],'','heat3()')+btn('清除下钻','labFilter={};heat3();list3()')+'</div><div id=heatmap3 class=scroll></div></section><section id=cases3><h3>错例与证据</h3><div class="v3bar v3filters"><div id=fc3></div><input aria-label="检索题号或指令" id=search3 placeholder="题号 / 指令" oninput="list3()">'+btn('导出 CSV','export3(false)')+btn('导出 JSON','export3(true)')+'</div><div id=rows3></div></section><details><summary>运行日志和协议快照</summary><pre id=logs3></pre></details>'
 await recalc3()
}
function labscope(r){return r.rows.filter(x=>!lv('ls3')||x.scene==lv('ls3'))}
async function recalc3(){
 let limits={scene:lv('ls3'),style:lv('style3'),min:lv('bound0'),latency:lv('bound1'),price:lv('bound2'),risk:lv('bound3'),hybrid:hyb3.checked}
 report3=await lx({op:'compare',ids:labIds,limits})
 let {runs,decision:d}=report3,items=d.details,win=items.filter(v=>d.best.includes(v.id)).map(v=>esc(v.model))
 outcome.innerHTML='<h2>'+(d.issues.length?'仅作探索 · '+d.issues.join(' / '):win.length?(win.length>1?'并列候选 · ':'符合条件 · ')+win.join('、'):'无合格候选或证据不足')+'</h2><p>帕累托候选　'+(items.filter(x=>d.front.includes(x.id)).map(x=>esc(x.model)).join('、')||'缺少完整指标')+'</p><p>按准确率、单次费用和 P95 时延判断支配关系。综合平衡保留所有非劣解。风险未知不视作安全，缓存与回放不计实测时延。小样本结论限本次记录。</p>'
 rank3.innerHTML='<h3>方法对照</h3><div class=scroll><table><tr><th>方法</th><th>命中率</th><th>95% 区间</th><th>有效点</th><th>有效内命中</th><th>P50 / P95</th><th>关键错选</th><th>单次费用</th><th>筛选结果</th></tr>'+items.map((x,i)=>{
 let s=x.stats
 return '<tr><td style="color:'+colors3[i]+'">'+esc(x.model)+' '+(x.model=='Hybrid'?'回放':'')+'</td><td>'+s.hits+'/'+s.n+' · '+pct(s.hits,s.n)+'</td><td>'+(s.ci?.join('–')||'—')+'%</td><td>'+s.valid+'/'+s.n+'</td><td>'+s.hits+'/'+s.valid+'</td><td>'+shortTime(s.p50)+' / '+shortTime(s.p95)+'</td><td>'+(s.risk?s.critical+'/'+s.risk+' 待定 '+s.risk_missing:'无标注')+'</td><td>'+(x.price==null?'未知':x.price+' 分')+'</td><td>'+esc(x.reasons.join('、')||'保留')+'</td></tr>'}).join('')+'</table></div>'
 visual3.innerHTML='<section><div class=grid>'+['时延 P95 · 秒','单次费用 · 分'].map((label,i)=>scatter3(items,label,i)).join('')+'</div></section>'
 let errors=uniq(runs.flatMap(r=>labscope(r).map(x=>x.label)))
 fc3.innerHTML=select('filter3',['任一未命中','共同未命中','有命中差异','高风险错选',...errors,...runs.map(r=>'仅失败 · '+r.model)],'全部结果','list3()')
 let histogram=items.map(item=>'<div><b>'+esc(item.model)+'</b>　'+Object.entries(item.stats.errors).sort((a,b)=>b[1]-a[1]).map(([k,v])=>btn(esc(k)+' '+v,"filter3.value='"+k+"';list3();cases3.scrollIntoView()",'mini')).join(' ')+'</div>').join('')
 rank3.insertAdjacentHTML('beforeend','<details><summary>错误分布 · 点击筛选</summary>'+histogram+'</details>')
 logs3.innerHTML=json(runs.map(({rows,...other})=>other));labFilter={};heat3();list3()
}
function scatter3(items,label,k){
 let xs=items.map(x=>k?x.price:x.stats.p95==null?null:x.stats.p95/1000),max=Math.max(1,...xs)
 return '<div class=scroll><b>'+label+' × 命中率</b><svg class=v3scatter viewBox="0 0 420 180"><path d="M44 12V148H394 M44 80H394" stroke="#c6d2dd" fill="none"/><text x="0" y="21">100%</text><text x="18" y="150">0%</text><text x="42" y="170">0</text><text x="350" y="170">'+max.toFixed(1)+'</text>'+items.map((x,i)=>xs[i]==null?'':'<circle cx="'+(44+xs[i]/max*338)+'" cy="'+(148-130*x.acc)+'" r="7" fill="'+colors3[i]+'"><title>'+esc(x.model)+' · '+xs[i]+'</title></circle>').join('')+'</svg><p>'+items.map((x,i)=>'<span style="color:'+colors3[i]+'">● '+esc(x.model)+' '+(xs[i]==null?'未知':xs[i].toFixed(2))+'</span>').join('　')+'</p></div>'
}
function dimension(x,key){
 let r=lab.samples[x.id],f=r.features||{}
 return ({业务场景:x.scene,目标类型:x.dimension||(x.kind=='text'?'文字':'图标'),目标面积:x.area,文字密度:f.density,分辨率:r.image_width+'×'+r.image_height,目标位置:f.position,直接线索:f.direct,相似干扰:f.similar})[key]??'未采集'
}
function heat3(){
 let rs=report3.runs,dim=lv('dimension3'),keys=uniq(rs.flatMap(r=>labscope(r).map(x=>dimension(x,dim))))
 heatmap3.innerHTML='<table><tr><th>'+dim+'</th>'+rs.map(r=>'<th>'+esc(r.model)+'</th>').join('')+'</tr>'+keys.map((k,j)=>'<tr><td>'+esc(k)+'</td>'+rs.map(r=>{let sub=labscope(r).filter(x=>dimension(x,dim)==k);return '<td><button class=heat style="background:rgba(36,185,151,'+(.06+.47*count3(sub)/(sub.length||1))+')" data-index="'+j+'">'+ratio3(sub)+'</button></td>'}).join('')+'</tr>').join('')+'</table>'
 all('.heat').forEach(b=>b.onclick=()=>{labFilter={dim,value:keys[b.dataset.index]};list3();cases3.scrollIntoView()})
}
function list3(){
 let rs=report3.runs,q=lv('filter3'),base=labscope(rs[0])
 let paired=base.map(x=>rs.map(r=>r.rows.find(y=>y.id==x.id))).filter(g=>g.every(Boolean))
 labRows=paired.filter(g=>{
 if(lv('search3')&&!(g[0].id+' '+lab.samples[g[0].id].instruction).toLowerCase().includes(lv('search3').toLowerCase()))return false
 if(labFilter.dim&&dimension(g[0],labFilter.dim)!=labFilter.value)return false
 if(q.startsWith('仅失败'))return g.filter(x=>!x.hit).length==1&&q=='仅失败 · '+rs[g.findIndex(x=>!x.hit)].model
 return !q||({'任一未命中':g.some(x=>!x.hit),'共同未命中':g.every(x=>!x.hit),'有命中差异':g.some(x=>x.hit)&&g.some(x=>!x.hit),'高风险错选':g.some(x=>x.critical)})[q]||g.some(x=>x.label==q)
 })
 rows3.innerHTML='<p>共同题 '+paired.length+'/'+base.length+' · 当前 '+labRows.length+' 题　'+esc(labFilter.value||'')+'</p><div class=v3legend>'+rs.map((r,i)=>'<b style="color:'+colors3[i]+'">'+esc(r.model)+'</b>').join('')+'</div>'+labRows.map((g,j)=>'<button class=row onclick="proof3('+j+')"><b>'+g[0].id+'</b><span>'+esc(g[0].question||lab.samples[g[0].id].instruction)+'</span>'+g.map(x=>'<em class="'+(x.hit?'ok':'bad')+'">'+(x.critical?'⚑ ':'')+esc(x.label)+'</em>').join('')+'</button>').join('')
}
function proof3(i){
 proofPos=i
 let group=labRows[i],p=lab.samples[group[0].id],[a,b,c,d]=p.target_bbox,w=p.image_width,h=p.image_height
 modal.innerHTML='<div class=v3bar>'+btn('关闭 ×','modal.close()')+tag(p.split=='control'?'受控网页':'真实截图')+btn('上一题','proof3(Math.max(0,proofPos-1))')+btn('下一题','proof3(Math.min(labRows.length-1,proofPos+1))')+btn('放大 / 适应',"zoom3.classList.toggle('zoomed')")+'</div><h2>'+p.sample_id+'　'+esc(group[0].question||p.instruction)+'</h2><div class=proof><div><div id=drag3 class="scroll v3scroll"><div id=zoom3 class=v3img><img src="/lab/image/'+p.sample_id+'" alt="需按恢复文档还原本机图片"><svg viewBox="0 0 '+w+' '+h+'"><rect x="'+a+'" y="'+b+'" width="'+(c-a)+'" height="'+(d-b)+'" stroke="#00bf7d" stroke-width="'+w/320+'"/>'+group.map((x,j)=>x.pixel?'<circle id="marker'+j+'" cx="'+x.pixel[0]+'" cy="'+x.pixel[1]+'" r="'+w*(.009+.004*j)+'" stroke="'+colors3[j]+'" fill="'+colors3[j]+'33" stroke-width="'+w/340+'"/>':'').join('')+'</svg></div></div><p>绿色框为目标，圆环为预测点。放大后可拖动。未实际点击。</p></div><article class=v3side>'+group.map((x,j)=>'<div><label style="color:'+colors3[j]+'"><input type=checkbox checked onchange="document.getElementById(\'marker'+j+'\')?.toggleAttribute(\'hidden\',!this.checked);let m=document.getElementById(\'marker'+j+'\');if(m)m.style.display=this.checked?\'\':\'none\'">'+esc(report3.runs[j].model)+'</label><p>'+(x.critical?'⚑ 高风险 ':'')+esc(x.label)+' · '+esc(x.pixel?.join(', ')||'无点')+'</p>'+esc(x.landed||'')+'<details><summary>预测详情</summary><pre>'+json(x)+'</pre></details></div>').join('')+'<p>目标 xyxy '+p.target_bbox.join(', ')+'</p></article></div>'
 if(!group[0].dimension){
  let goal=zoom3.querySelector('rect')
  goal.setAttribute('fill','none')
  let toggle=document.createElement('input');toggle.type='checkbox';toggle.checked=true;toggle.setAttribute('aria-label','显示目标框');toggle.onchange=()=>goal.style.display=toggle.checked?'':'none';drag3.nextElementSibling.prepend(toggle)
  zoom3.querySelectorAll('circle').forEach((m,j)=>{if(j%2)m.setAttribute('stroke-dasharray','8 5')})
 }
 if(group[0].dimension){zoom3.querySelector('svg').remove();drag3.nextElementSibling.innerText='单页五题，当前参考选项 '+group[0].expected}
 let proofImage=zoom3.querySelector('img')
 const missing=()=>{zoom3.querySelector('svg')?.remove();proofImage.alt='图片未恢复。见 README 环境与权重，可继续查阅原答和判分。'}
 proofImage.onerror=missing;if(proofImage.complete&&!proofImage.naturalWidth)missing()
 let noteKey='v3-review-'+labIds.join('-')+'-'+p.sample_id
 modal.querySelector('.v3side').insertAdjacentHTML('beforeend','<label>本机复核意见<select id=reviewTag><option>已确认</option><option>疑似标注</option><option>待讨论</option></select><textarea id=reviewText maxlength=1000></textarea></label><button id=reviewSave>保存复核</button><details><summary>修订记录</summary><pre id=reviewLog></pre></details>')
 reviewText.value=localStorage.getItem(noteKey)||''
 let field=reviewText,saveButton=reviewSave,tagSelect=reviewTag,log=reviewLog
 async function revisions(write){
  let res=await fetch('/review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scope:noteKey,...(write?{note:field.value,tag:tagSelect.value}:{})})})
  if(!res.ok)throw Error('复核保存失败')
  let edits=await res.json()
  if(edits.length){
   log.textContent=edits.map(e=>new Date(e.time*1000).toLocaleString()+' '+e.tag+' '+e.note).join('\n')
   if(!write&&document.activeElement!==field){field.value=edits[0].note;tagSelect.value=edits[0].tag}
   localStorage.setItem(noteKey,edits[0].note);localStorage.setItem(noteKey+'-tag',edits[0].tag)
  }
 }
 revisions(false)
 saveButton.onclick=async()=>{await revisions(true);saveButton.textContent='已保存'}
 let drag;zoom3.onpointerdown=e=>{drag=[e.clientX+drag3.scrollLeft,e.clientY+drag3.scrollTop];zoom3.setPointerCapture(e.pointerId)}
 zoom3.onpointermove=e=>{if(drag){drag3.scrollLeft=drag[0]-e.clientX;drag3.scrollTop=drag[1]-e.clientY}};zoom3.onpointerup=zoom3.onpointercancel=()=>drag=null
 if(!modal.open)modal.showModal()
}
function export3(isJson){
 let a=document.createElement('a'),quote=v=>'"'+String(v??'').replace(/^[\s]*[=+@-]/,"'$&").replaceAll('"','""')+'"'
 let csv=[['运行','模型','题号','场景','命中','有效','落点','标签','时延ms','风险','费用分','类型','复核标签','意见'],...labRows.flatMap(g=>g.map((x,j)=>[report3.runs[j].id,report3.runs[j].model,x.id,x.scene,x.hit,x.valid,x.pixel,x.label,x.ms,x.risk?x.critical:'未知',x.cost,report3.runs[j].protocol.source||report3.runs[j].protocol.dataset,localStorage.getItem('v3-review-'+labIds.join('-')+'-'+x.id+'-tag'),localStorage.getItem('v3-review-'+labIds.join('-')+'-'+x.id)]))]
 let content=isJson?JSON.stringify({...report3,notes:Object.fromEntries(labRows.map(g=>[g[0].id,localStorage.getItem('v3-review-'+labIds.join('-')+'-'+g[0].id)])),evidence:labRows.map(g=>lab.samples[g[0].id])},null,2):'\uFEFF'+csv.map(row=>row.map(quote).join(',')).join('\r\n')
 a.href=URL.createObjectURL(new Blob([content]));a.download='GUI-V3-'+Date.now()+(isJson?'.json':'.csv');a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
