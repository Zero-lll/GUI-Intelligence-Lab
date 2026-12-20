// Read-only local benchmark. No calls to the model queue or to third parties.
let real, webRows=[],webPos=0
const webSites={gitlab:'GitLab',shop:'购物',forum:'论坛',tool:'工具'},webTypes={text:'文字控件',icon:'图标控件'}
const modes={vlm:'SmolVLM',ocr:'RapidOCR'}
const resultName=x=>!x?'未执行':x.hit?'命中':x.valid?'未命中':'无有效点'
const modelCell=x=>'<em class="'+(x?.hit?'ok':'bad')+'">'+resultName(x)+'</em>'
async function realPage(){
 body.innerHTML='<section>正在读取本机归档…</section>'
 let res=await fetch('/bank/real.json',{cache:'no-store'})
 if(!res.ok){body.innerHTML='<section>本机尚无归档，请按 docs/real.md 复现实验。</section>';return}
 real=await res.json()
 if(view!=5)return
 body.innerHTML='<section class="hero webhero"><label>SCREENSPOT-V2　 /　 WEB</label><h1>真实网页定位实验</h1><p>真实截图 · 本机 CPU 推理 · 独立样本，不与模拟成绩排名</p>'+btn('查看逐题原图 ↓',"document.querySelector(\'#items\').scrollIntoView()",'mint')+' <a class="glass download" href="/bank/real.json" download>导出实验 JSON</a></section><div class=bar>'+tag('真实实测')+'<b>32 张截图 · 32 条英文指令</b>'+select('ws',Object.values(webSites),'全部来源','webRender()')+select('wt',Object.values(webTypes),'全部控件','webRender()')+btn('导出明细 CSV','webCSV()')+'</div><div class=grid id=wcards></div><section id=websummary></section><section><h3>场景明细　'+tag('命中 / 题量')+'</h3><div class=scroll id=wtable></div></section><section id=items><div class=bar><h3>逐题查看</h3>'+select('wf',['任一命中','均未命中','缺少有效点'],'全部结果','webRender()')+'</div><div id=witems></div></section><details><summary>数据来源、协议与复现范围</summary><p>OS-Copilot / ScreenSpot-v2 · '+esc(real.revision)+'。沿用上游分类和目标框。每类来源抽取文字和图标各四张。坐标归一化至 0–1000，映射到原图，右下边界不含。未标注其他控件，无法推断错误对象或业务风险。单次本地实验，无付费 API 调用，未核算设备成本。OCR 原文留在本机。</p><pre>'+json({vlm:real.vlm,ocr:real.ocr,manifest:real.manifest_sha})+'</pre></details>'
 webRender()
}
function chosenWeb(){return real.rows.filter(r=>(!ws.value||webSites[r.data_source]==ws.value)&&(!wt.value||webTypes[r.data_type]==wt.value))}
function webRender(){
 const a=chosenWeb(),n=a.length
 wcards.innerHTML=Object.keys(modes).map(m=>{
 let ps=a.filter(r=>r[m]).map(r=>r[m]),v=ps.filter(x=>x.valid).length,h=ps.filter(x=>x.hit).length,tm=ps.map(x=>x.ms).sort((x,y)=>x-y),l=tm.length,med=l?((tm[l>>1]+tm[(l-1)>>1])/2000).toFixed(2):'—'
 return '<section><h3>'+modes[m]+' '+tag(m=='vlm'?'视觉语言模型':'OCR + 词匹配')+'</h3><p>'+esc(real[m].name)+'</p><b class=big>'+pct(h,n)+'</b>　'+h+' / '+n+' 命中<p>已执行 '+l+'/'+n+'　有效点 '+v+'/'+n+'　中位 '+med+' 秒</p><p>'+(m=='vlm'?'返回左上角 '+ps.filter(x=>x.pixel?.join()==='0,0').length+' 次':'无匹配时放弃预测 '+(l-v)+' 次')+'</p></section>'
 }).join('')
 let valid=a.filter(r=>r.vlm?.valid&&r.ocr?.valid)
 let pair=(x,y)=>valid.filter(r=>r.vlm.hit==x&&r.ocr.hit==y).length
 websummary.innerHTML='<h3>共同有效 '+valid.length+' / '+n+'</h3><p>均命中 '+pair(true,true)+'　仅视觉模型 '+pair(true,false)+'　仅 OCR '+pair(false,true)+'　均未命中 '+pair(false,false)+'</p><p>命中率包含未返回有效点的题。视觉模型按指令生成坐标，OCR 只匹配可见文字。两条路径预处理不同，耗时含并行争用，不用于速度排名。</p>'
 wtable.innerHTML='<table><tr><th>来源分组</th><th>样本</th><th>SmolVLM</th><th>RapidOCR</th></tr>'+Object.keys({...webSites,...webTypes}).map(k=>{
 let sub=a.filter(r=>[r.data_source,r.data_type].includes(k))
 return sub.length?'<tr><td>'+(webSites[k]||webTypes[k])+'</td><td>'+sub.length+'</td>'+['vlm','ocr'].map(m=>'<td>'+sub.filter(r=>r[m]?.hit).length+' / '+sub.length+'</td>').join('')+'</tr>':''
 }).join('')+'</table>'
 webRows=a.filter(r=>!wf.value||(wf.value=='任一命中'?r.vlm?.hit||r.ocr?.hit:wf.value=='均未命中'?r.vlm?.valid&&r.ocr?.valid&&!r.vlm.hit&&!r.ocr.hit:!r.vlm?.valid||!r.ocr?.valid))
 witems.innerHTML='<p>'+webRows.length+' 题　·　判定顺序为 SmolVLM / RapidOCR</p>'+webRows.map((r,i)=>'<button class=row onclick="webProof('+i+')"><b>'+r.id+'</b>'+tag(webTypes[r.data_type])+'<span>'+esc(r.instruction)+'</span>'+modelCell(r.vlm)+modelCell(r.ocr)+'</button>').join('')
}
function webProof(i){
 webPos=i;let r=webRows[i],[w,h]=r.size,[x,y,b,d]=r.target
 let markers=Object.keys(modes).map(m=>{
 let p=r[m]?.pixel
 if(!p)return ''
 return m=='vlm'?'<circle cx="'+p[0]+'" cy="'+p[1]+'" r="23" fill="#ff512c" stroke="white"/>':'<path transform="translate('+p.join(' ')+')" d="M0 -32 L32 0 0 32 -32 0 Z" fill="#4936ed" stroke="white"/>'
 }).join('')
 modal.innerHTML='<div class=bar>'+btn('关闭 ×','modal.close()')+tag('真实实测')+btn('上一题','webProof(Math.max(0,webPos-1))')+btn('下一题','webProof(Math.min(webRows.length-1,webPos+1))')+btn('放大 / 适应',"pic.classList.toggle('zoom')")+'</div><h2>'+r.id+'　'+esc(r.instruction)+'</h2><div class=proof><div><div class=scroll><div id=pic><img alt="原图仅保留在采集机器，可按文档重新下载" src="/bank/local/'+r.id+'.png" onerror="this.nextElementSibling.style.display=\'none\'"><svg viewBox="0 0 '+w+' '+h+'"><rect x="'+x+'" y="'+y+'" width="'+(b-x)+'" height="'+(d-y)+'" stroke="#05bd86" stroke-width="9"/>'+markers+'</svg></div></div><p>绿色框为上游目标　<span style="color:#da4117">● 视觉模型</span>　<span style="color:#4936ed">◆ OCR</span></p></div><article>'+tag(webSites[r.data_source])+tag(webTypes[r.data_type])+'<p>原图 '+w+' × '+h+'<br>目标框 '+r.target.join(', ')+'</p>'+Object.keys(modes).map(m=>'<b>'+modes[m]+' · '+resultName(r[m])+'</b><p>像素 '+(r[m]?.pixel?.join(', ')||'—')+'<br>'+(m=='vlm'?'原答 '+esc(r[m]?.raw):'匹配分 '+(r[m]?.similarity?.toFixed(3)??'—'))+'</p>').join('')+'<details><summary>记录与图像哈希</summary><pre>'+json(r)+'</pre></details></article></div>'
 if(!modal.open)modal.showModal()
}
function webCSV(){
 let fields=[['类型','题号','来源','控件','指令','方法','有效','命中','像素点','时延ms','图像哈希']]
 for(let r of webRows)for(let m in modes)fields.push([real.type,r.id,r.data_source,r.data_type,r.instruction,modes[m],r[m]?.valid,r[m]?.hit,r[m]?.pixel,r[m]?.ms,r.sha])
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+fields.map(row=>row.map(x=>'"'+String(x??'').replaceAll('"','""')+'"').join(',')).join('\r\n')]))
 a.download='ScreenSpot-v2_本机实测.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)
}
