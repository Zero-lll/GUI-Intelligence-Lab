const {createHash}=require('node:crypto')
const {resolve,parse,buildPrompt}=require('./pages.js')
const tasks=require('./tasks.json')
const models=['deepseek-v4.1-flash-1017','qwen3.5-flash','minimax-m4','kimi-k2.5','glm-5.3-flash']
const origin='https://zero-lll.github.io'
const headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'POST, OPTIONS, GET','Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}
const reply=(obj,statusCode=200)=>{if(obj.data){delete obj.data.shape;delete obj.data.reason}return ({isBase64Encoded:false,statusCode,headers,body:JSON.stringify(obj)})}
async function meter(op,job='',result=null){
 const r=await fetch(job.startsWith('v1-')?process.env.GUI_PG:process.env.GUI_PG.replace('gui_lab_v1','gui_lab_v3'),{method:'POST',redirect:'error',headers:{Authorization:'Bearer '+process.env.GUI_PUB,'Content-Type':'application/json'},body:JSON.stringify({proof:process.env.GUI_METER,op,job,result}),signal:AbortSignal.timeout(6000)})
 if(!r.ok)throw Error('meter-'+r.status)
 return r.json()
}
async function infer(i,task,url){
 const model=models[i],t=Date.now()
 const ordered=i===1&&task.ids.length>1
 const extra=i===2?{}:i===1?{enable_thinking:false,...(ordered?{response_format:{type:'json_object'}}:{})}:{thinking:{type:'disabled'}}
 const prompt=ordered?[
  'Locate the center of each requested control on this screenshot.',
  'Output only a JSON object with one property "points". Its value is an array of exactly '+task.ids.length+' coordinate pairs in input order.',
  'Each pair is [x,y] using integers from 0 to 999 relative to the full image, origin top left. Use null for a missing item. No labels or explanations.',
  'Requests in order: '+JSON.stringify(task.ids.map(id=>task.page.targets[id]))
 ].join(' '):buildPrompt(task)
 const content=[{type:'image_url',image_url:{url}},{type:'text',text:prompt}]
 const r=await fetch('https://api.openai-proxy.org/v1/chat/completions',{method:'POST',redirect:'error',headers:{Authorization:'Bearer '+process.env.CLOSEAI_API_KEY,'Content-Type':'application/json'},body:JSON.stringify({model,messages:[{role:'user',content}],max_tokens:i===2?2048:512,...extra}),signal:AbortSignal.timeout(68000)})
 if(!r.ok)throw Error('upstream-'+r.status)
 const data=await r.json(),choice=data.choices?.[0]
 if(choice?.message?.refusal||choice?.finish_reason==='content_filter')throw Error('refusal')
 if(!choice||choice.finish_reason!=='stop')throw Error('incomplete')
 const raw=choice.message?.content
 const text=Array.isArray(raw)&&raw.every(x=>x?.type==='text'&&typeof x.text==='string')?raw.map(x=>x.text).join(''):raw
 if(typeof text!=='string')throw Error('incomplete')
 return {...parse(text,task.ids,task.page.targets,{ordered}),format:ordered?'ordered-v1':'keyed',ms:Date.now()-t,at:new Date().toISOString(),tokens:Number(data.usage?.total_tokens)||null}
}
exports.main=async event=>{
 let stage='meter'
 try{
  if(!event||!Object.keys(event).length)return reply({ok:true})
  if(event.check===true)return reply({...await meter('status'),enabled:!!process.env.CLOSEAI_API_KEY})
  const input=event
  const i=models.indexOf(input.model)
  if(i<0)return reply({error:'invalid'},400)
  if(input.id && Object.keys(input).length===2){
   const j=tasks.findIndex(t=>t.id===input.id)
   if(j<0)return reply({error:'invalid'},400)
   return reply({...await meter('read','v1-'+i+'-'+j),cached:true})
  }
  const task=resolve(input.ids)
  if(!task||Object.keys(input).some(k=>!['model','ids','webp'].includes(k)))return reply({error:'invalid'},400)
  const job='v3-'+i+'-'+task.ids.join('+')
  const past=await meter('read',job)
  if(past.state)return reply({...past,cached:true})
  if(!process.env.CLOSEAI_API_KEY)return reply({error:'disabled'},503)
  if(typeof input.webp!=='string'||input.webp.length>1010000)return reply({error:'image'},400)
  const bytes=Buffer.from(input.webp,'base64')
  if(createHash('sha256').update(bytes).digest('hex')!==task.page.digest)return reply({error:'digest'},400)
  const url='data:image/webp;base64,'+bytes.toString('base64')
  const claim=await meter('claim',job)
  if(claim.state!=='new')return reply({...claim,cached:true})
  let result
  try{result=await infer(i,task,url)}
  catch(e){
   const code=e.name==='TimeoutError'?'timeout':e.name==='TypeError'?'network':
     ['refusal','empty_response','duplicate_id','parse_failure','incomplete'].includes(e.message)?e.message:
     /^upstream-/.test(e.message)?'upstream':'parse_failure'
   return reply({...await meter('failed',job,{code,at:new Date().toISOString()}),cached:false})
  }
  return reply({...await meter('done',job,result),cached:false})
 }catch(e){return reply({error:stage,code:/^meter-\d+$/.test(e.message)?e.message:undefined},503)}
}
