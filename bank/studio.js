window.studio=function(host,page,live){
const D=window.RESULTS
if(!D){host.innerHTML='<p>报告资源未恢复，请从完整压缩包重新解压。</p>';return}
const $=id=>document.getElementById(id),esc=s=>String(s??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'),n=(a,k)=>a.filter(x=>x[k]).length,unique=a=>[...new Set(a)],fmt=(h,t)=>t?h+'/'+t+' · '+(100*h/t).toFixed(1)+'%':'无样本',sec=x=>x==null?'未知':(x/1000).toFixed(2)+' s',select=(id,options,label)=>'<select aria-label="'+label+'" id="'+id+'">'+options.map(x=>'<option value="'+esc(x[0])+'">'+esc(x[1])+'</option>').join('')+'</select>',pic=id=>window.PICTURES?.[id]||window.casePath?.(id)||'',link=(to,title,strong=false)=>'<a class="'+(strong?'cta':'')+'" href="#6'+(to?'/'+to:'')+'">'+title+'</a>',panel=(s)=>'<div class="panel">'+s+'</div>',split=(a,b)=>'<div class="split">'+panel(a)+panel(b)+'</div>',heading=(a,b)=>'<div class="eyebrow">'+a+'</div><h2>'+b+'</h2>',btn=(id,label)=>'<button id="'+id+'">'+label+'</button>',meter=(label,h,t,b=false)=>'<div class="between"><span>'+label+'</span><b class="number">'+h+' / '+t+'</b></div><div class="meter"><div style="width:'+100*h/t+'%;'+(b?'background:#82a6ea':'')+'"></div></div>',table=(header,body)=>'<div class="scroll"><table><thead><tr>'+header.map(h=>'<th>'+h+'</th>').join('')+'</tr></thead><tbody>'+body.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const F=D.holdout,H=D.history,B=D.business,base=D.cases.filter(x=>x.group==='Pair'&&x.arm==='B'),spot=base.find(x=>x.base.label==='对象错误'&&x.policy.hit)||base.find(x=>!x.base.hit)||base[0]
const nav=[['','研究首页'],['study','真实对照'],['pair','业务错例'],['choose','选型助手'],['method','方法与贡献']]
host.innerHTML='<div id="studio"><div class="bar">'+nav.map(([to,title])=>link(to,title,page===to)).join('')+'</div><div id="desk"></div></div>'
const el=$('desk')
function download(filename,s){
 let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([s],{type:'text/plain;charset=utf-8'}));a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
function home(){
 el.innerHTML='<div class="lead"><div><div class="eyebrow">GUI INTELLIGENCE LAB　 /　 '+(live?'本机工作台':'离线只读 · 实验快照')+'</div><h1>网页界面理解评测<br>与模型选型工作台</h1><p>模型能找到按钮，也能选对业务对象吗？从真实网页对照出发，逐题检查点错一行会带来什么风险。</p>'+link('study','查看真实实验　→',true)+link(live?'new':'method',live?'新建评测':'查看方法与数据')+'</div><div class="plot"><div class="eyebrow">独立复验　 /　 SCREENSPOT-V2 WEB</div>'+meter('GoClick',F.g.h,F.g.n)+meter('RapidOCR',F.o.h,F.o.n,true)+'<small>同图同题 · CPU 真推理 · 无效答案计错</small></div></div>'+
 split(heading('01　/　公开网页','优势来自哪里？')+'<p>历史百题中，GoClick 多命中 40 题，其中 33 题的净优势来自图标。独立复验另抽 40 张，按文字和图标核对变化。</p>'+meter('历史 · GoClick',75,100)+meter('历史 · RapidOCR',35,100,true)+link('study','查看同题差异'),heading('02　/　自有受控页面','同名按钮，选的是哪一行？')+'<div class="preview"><img alt="自建受控业务页面" src="'+pic(spot.id)+'"></div><p>同一目标，干扰按钮改成同名后，'+B.ab[1]+' 题由对转错，'+B.ab[2]+' 题由错转对。</p>'+link('pair','体验错例　→',true))+
 panel(heading('03　/　决策','先设硬约束，再看候选')+'<p>比较准确率、P95 和关键误选。公开网页缺少业务风险标注，设置敏感操作上限时将提示补测。</p>'+link('choose','生成选型决策单',true)+' '+link('method','查看实验限制'))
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
;({'':home,study,pair,choose,method}[page]||home)()
}
