// Embedded only in the hosted edition, inside mountPro.
const lab27=window.lab27??={history:[],scenes:['Orders'],methods:['pair','base'],scale:5}
if(!lab27.methods.some(k=>k!=='base'))lab27.methods=['pair','base']
const pool27=window.RESULTS.cases.filter(r=>r.group==='Pair')
const methods27={pair:'Tesseract · 同行匹配',first:'Tesseract · 首次匹配',base:'GoClick · 历史实测'}
const scope27=()=>pool27.filter(r=>lab27.scenes.includes(r.scene))
function score27(q,words,ms,methods){
 const clean=x=>x.toLowerCase().replace(/[^a-z0-9]/g,'')
 const [verb,object]=q.question.split(' for ').map(clean)
 const actions=words.filter(x=>x.word===verb),name=words.find(x=>x.word===object)
 const aligned=name&&actions.find(x=>Math.abs(x.y-name.y)<19)
 const points=methods.map(k=>{if(k==='base')return q.base.xy
  const w=k==='pair'?aligned:actions[0]
  return w?[w.x,w.y]:null})
 const [l,t,r,b]=q.box
 return {id:q.id,page:q.id,scene:label(q.scene),site:q.id,kind:q.arm==='A'?'单一动作':'同名动作',area:'未标注',target:q.question,
  hits:points.map((p,i)=>methods[i]==='base'?q.base.hit:!!p&&l<=p[0]&&p[0]<r&&t<=p[1]&&p[1]<b),
  invalid:points.map(p=>!p),times:methods.map(k=>k==='base'?null:ms),
  evidence:{box:q.box,q:q.question,size:[q.w,q.h],points}}
}
function onlineHome(){
 head(0)
 $('leaf').innerHTML='<div class="desk11"><div><small>GUI Intelligence Lab　 /　 浏览器实测</small><h1>网页理解评测</h1>'+hint('在浏览器里识别截图，测试能否找到指定对象的按钮。无需密钥，图片留在本机。')+line(action('next27','选择场景 →')+btn('demo11','查看公开题库实测'))+'</div><div class="recent11"><button id="case26"><small>试一试 · 同名按钮</small><b>同一行的退款按钮在哪里？ ↗</b></button><button id="sites26"><small>公开题库 · 7 个场景</small><b>585 张网页 · 1,763 道题 ↗</b></button></div></div>'+
 pane('<h2>选择参评方法</h2>'+hint('两种定位方法共用一次 Tesseract 英文 OCR 现场识别。可选 GoClick 的同题历史结果作参照。')+
 '<details id="picker12" open><summary id="chooseModels12">选择模型与定位方法</summary><div id="choices12">'+Object.entries(methods27).map(([k,name])=>'<label><input type="checkbox" value="'+k+'" '+(lab27.methods.includes(k)?'checked':'')+'><b>'+name+'</b><small>'+({pair:'同时匹配对象名称和同行操作',first:'仅选第一个匹配的操作',base:'读取原始实测落点，不重新推理'})[k]+'</small></label>').join('')+'</div></details>'+hint('现场测试使用 60 张项目自建的英文业务页面，与公开网页成绩分开。首次启动需下载约 8 MB 的识别组件。')+line(action('goData','下一步 · 选择场景 →')+btn('archive27','查看四模型历史实验')))
 function sync(){
  lab27.methods=Array.from(el.querySelectorAll('#choices12 input:checked'),i=>i.value)
  $('goData').disabled=$('next27').disabled=!lab27.methods.some(k=>k!=='base')
  $('chooseModels12').innerText=lab27.methods.some(k=>k!=='base')?lab27.methods.map(k=>methods27[k]).join(' + '):'请至少选择一种现场识别方法'
 }
 sync();on('choices12',sync,'onchange')
 for(const id of ['goData','next27'])on(id,()=>route('configure'))
 on('archive27',()=>route('compare/examples'));on('demo11',()=>route('compare/examples'));on('case26',()=>route('pair'));on('sites26',()=>route('datasets'))
}
function configure27(){
 head(1)
 $('leaf').innerHTML='<h1>选择评测场景</h1>'+hint('受控业务网页 · 每张图定位一个目标。各方法使用相同图片与问题。报告中绿色框为正确答案。')+
 '<div class="work11"><div><div id="chips7"></div><div id="sample7"></div></div><div class="order11"><small>本次评测</small><h2>'+lab27.methods.map(k=>methods27[k]).join(' + ')+'</h2>'+
 line(options('scale',[['1','试用 · 每场景 1 张'],['5','快速 · 每场景 5 张'],['15','标准 · 每场景 15 张'],['100','深入 · 全部网页']],String(lab27.scale),'样本量')+
 options('ability19',[['all','控件定位'],['B','同名按钮消歧'],['A','单一动作定位']],lab27.arm||'all','评测能力'))+
 '<div id="quote6"></div>'+line(btn('shuffle20','重新抽样')+action('launch6','开始浏览器实测 →')+btn('back5','重新选模型'))+'</div></div>'
 let selected=[]
 function draw(){
  lab27.scale=+val('scale');lab27.arm=val('ability19')
  selected=lab27.scenes.flatMap(scene=>{
   const rows=scope27().filter(x=>x.scene===scene&&(lab27.arm==='all'||x.arm===lab27.arm))
   for(let i=rows.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[rows[i],rows[j]]=[rows[j],rows[i]]}
   return rows.slice(0,lab27.scale)
  })
  $('sample7').innerHTML=hint('本次抽取 '+selected.length+' 张 · 每场景共 12 张，符合条件的网页不足时全取。')+'<div class="grid7">'+selected.map(q=>'<figure class="selected14"><img loading="lazy" alt="'+esc(q.question)+'" src="'+img(q.id)+'"><figcaption>'+label(q.scene)+'<small>'+esc(q.question)+'</small></figcaption></figure>').join('')+'</div>'
  $('quote6').innerHTML='<div class="summary"><b>'+selected.length+' 张截图 · '+selected.length+' 个元素</b><br>现场 OCR · API 费用 ¥0</div>'
 }
 selector('chips7',pool27,lab27.scenes,a=>{lab27.scenes=a;draw()})
 draw();on('scale',draw,'onchange');on('ability19',draw,'onchange');on('shuffle20',draw);on('back5',()=>route(''))
 on('launch6',()=>{
  if(lab27.job){route('compare');return}
  const job={ids:selected,methods:[...lab27.methods],rows:[],stop:false}
  lab27.selected=0;lab27.job=job;lab27.error='';route('compare');run27(job)
 })
}
async function prepare27(uri){
 // Strip long grid lines using image pixels only. No target coordinates or template positions.
 const source=new Image();source.src=uri;await source.decode()
 const c=document.createElement('canvas'),w=c.width=source.naturalWidth,h=c.height=source.naturalHeight
 const ctx=c.getContext('2d')
 ctx.drawImage(source,0,0)
 const im=ctx.getImageData(0,0,w,h),pixels=im.data
 const ink=i=>pixels[i*4+1]<165
 const clear=i=>{pixels[i*4]=pixels[i*4+1]=pixels[i*4+2]=255}
 function strip(start,step,length,limit){
  let begin=0
  for(let i=0;i<=length;i++){
   if(i<length&&ink(start+step*i))continue
   if(i-begin>=limit)for(let j=begin;j<i;j++)clear(start+step*j)
   begin=i+1
  }
 }
 for(let y=0;y<h;y++)strip(y*w,1,w,40)
 for(let x=0;x<w;x++)strip(x,w,h,28)
 ctx.putImageData(im,0,0)
 const big=document.createElement('canvas');big.width=w*2;big.height=h*2
 big.getContext('2d').drawImage(c,0,0,w*2,h*2)
 return big
}
async function run27(job){
 let worker
 const files=new URL('browser-ocr/',location.href)
 const url=f=>new URL(f,files).href
 try{
  if(!window.Tesseract)await new Promise((ok,fail)=>{const s=document.createElement('script');s.src=url('tesseract.min.js');s.onload=ok;s.onerror=fail;document.head.append(s)})
  const timeout=(promise,n)=>new Promise((ok,fail)=>{const timer=setTimeout(()=>fail(Error('timeout')),n);promise.then(ok,fail).finally(()=>clearTimeout(timer))})
  worker=await timeout(Tesseract.createWorker('eng',1,{workerPath:url('worker.min.js'),corePath:url('tesseract-core-lstm.wasm.js'),langPath:files.href.slice(0,-1),gzip:false,workerBlobURL:false,cacheMethod:'none',errorHandler:()=>{}}),45000)
  await worker.setParameters({tessedit_pageseg_mode:'11'})
  for(const q of job.ids){
   if(job.stop)break
   const t=performance.now()
   const {data}=await timeout(worker.recognize(await prepare27(img(q.id))),30000)
   const words=data.words.map(({text,bbox:b})=>({word:text.toLowerCase().replace(/[^a-z0-9]/g,''),x:(b.x0+b.x1)/4,y:(b.y0+b.y1)/4}))
   job.rows.push(score27(q,words,Math.round(performance.now()-t),job.methods))
   lab27.refresh?.()
  }
 }catch(e){lab27.error='识别组件加载或运行失败。请检查网络或换用新版 Chrome 重试。已完成部分单独保留。'}
 finally{
  worker?.terminate()
  if(job.rows.length){
   const date=new Date().toLocaleString('zh-CN')
   lab27.history.unshift({title:'受控业务网页 · '+date+' · '+job.rows.length+'/'+job.ids.length+' 题',rows:job.rows,models:job.methods.map(k=>({id:k,name:methods27[k],rev:k==='base'?'历史归档':'Tesseract.js 5.1.1',date,cache:0,regions:0})),type:'浏览器 OCR 实测'+(job.methods.includes('base')?' + GoClick 历史对照':''),task:'控件定位',finger:'受控网页 · '+job.rows.map(q=>q.id).join(', '),subsetNote:job.rows.length<job.ids.length?'测试未完成，仅展示部分结果':''})
   lab27.history.length=Math.min(10,lab27.history.length)
  }
  lab27.job=null;lab27.refresh?.()
 }
}
function board27(){
 function repaint(){
  if(!el.isConnected)return
  const j=lab27.job
  el.innerHTML='<div class="head24"><h1>工作台</h1>'+line(link('','新建评测')+link('compare/examples','历史报告'))+'</div>'+
  pane('<h2>评测队列</h2>'+(j?'<p>'+(j.stop?'正在停止':j.rows.length?'正在识别':'正在加载识别组件')+' · '+j.rows.length+' / '+j.ids.length+' 张</p><progress style="width:100%" max="'+j.ids.length+'" value="'+j.rows.length+'"></progress>'+hint(j.methods.map(k=>methods27[k]).join(' · '))+btn('stop27','停止评测'):hint(lab27.error||'当前没有运行中的任务。'))+hint('浏览器测试记录保留在本标签页，刷新后清空。可下载报告留存。'))+'<div id="online27"></div>'
  on('stop27',()=>{j.stop=true;repaint()})
  if(!j&&lab27.history.length)experiment($('online27'),lab27.history,{index:lab27.selected||0,a:0,b:1},{download,image:img})
  else if(!j)$('online27').innerHTML=line(action('start27','开始在线测试 →')+btn('sample27','查看 40 题公开复验'))
  on('start27',()=>route(''));on('sample27',()=>route('compare/examples'))
 }
 lab27.refresh=repaint;repaint()
}
if(page==='configure')return configure27()
if(page==='compare'&&!location.hash.includes('/examples'))return board27()
if(!page)return onlineHome()
if(page==='records'){
 records()
 el.insertAdjacentHTML('afterbegin',pane('<h2>本次浏览器实测</h2>'+hint('保留最近 10 次结果，刷新后清空。下方为项目归档记录。')+line(lab27.history.map((d,i)=>btn('open27'+i,esc(d.title))).join('')||link('','开始在线测试'))))
 lab27.history.forEach((d,i)=>on('open27'+i,()=>{lab27.selected=i;route('compare')}))
 return
}

