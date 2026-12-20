const {createHash}=require('node:crypto')
const tasks=require('./tasks.json')
const models=['deepseek-v4.1-flash-1017','qwen3.5-flash','minimax-m4','kimi-k2.5','glm-5.3-flash']
const origin='https://zero-lll.github.io'
const headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'Content-Type','Access-Control-Allow-Methods':'POST, OPTIONS, GET','Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store'}
const reply=(obj,statusCode=200)=>({isBase64Encoded:false,statusCode,headers,body:JSON.stringify(obj)})
async function meter(op,job='',result=null){
 const r=await fetch(process.env.GUI_PG,{method:'POST',redirect:'error',headers:{Authorization:'Bearer '+process.env.GUI_PUB,'Content-Type':'application/json'},body:JSON.stringify({proof:process.env.GUI_METER,op,job,result}),signal:AbortSignal.timeout(6000)})
 if(!r.ok)throw Error('meter-'+r.status)
 return r.json()
}
async function image(task){
 const r=await fetch(process.env.GUI_PG.replace('gui_lab_v1','gui_lab_asset'),{method:'POST',redirect:'error',headers:{Authorization:'Bearer '+process.env.GUI_PUB,'Content-Type':'application/json'},body:JSON.stringify({proof:process.env.GUI_METER,ref:task.digest}),signal:AbortSignal.timeout(8000)})
 if(!r.ok)throw Error('image')
 const bytes=Buffer.from((await r.json()).image,'base64')
 if(createHash('sha256').update(bytes).digest('hex')!==task.digest)throw Error('digest')
 return 'data:image/webp;base64,'+bytes.toString('base64')
}
async function infer(i,task,url){
 const model=models[i],t=Date.now()
 const extra=i===2?{}:i===1?{enable_thinking:false}:{thinking:{type:'disabled'}}
 const content=[{type:'image_url',image_url:{url}},{type:'text',text:'Locate this target on the screenshot: '+task.question+'. Return only a JSON object {"point":[x,y]} with the center position in integer coordinates 0 to 999 relative to the entire image, top left origin. Return {"point":null} if absent.'}]
 const r=await fetch('https://api.openai-proxy.org/v1/chat/completions',{method:'POST',redirect:'error',headers:{Authorization:'Bearer '+process.env.CLOSEAI_API_KEY,'Content-Type':'application/json'},body:JSON.stringify({model,messages:[{role:'user',content}],max_tokens:i===2?2048:512,...extra}),signal:AbortSignal.timeout(68000)})
 if(!r.ok)throw Error('upstream')
 const data=await r.json(),choice=data.choices?.[0]
 if(!choice||choice.finish_reason!=='stop'||typeof choice.message?.content!=='string')throw Error('incomplete')
 let point=null,unit='1000'
 try{
  const xy=JSON.parse(choice.message.content.match(/\{[^{}]*\}/)[0]).point
  if(Array.isArray(xy)&&xy.length===2){
   if(xy.every(x=>Number.isInteger(x)&&x>=0&&x<1000))point=xy
   else if(xy.every(x=>Number.isFinite(x)&&x>=0&&x<=1)){point=xy.map(x=>x*1000);unit='fraction'}
  }
 }catch{}
 return {point,unit,ms:Date.now()-t,at:new Date().toISOString(),tokens:Number(data.usage?.total_tokens)||null}
}
exports.main=async event=>{
 let stage='meter'
 try{
  if(!event||!Object.keys(event).length)return reply({ok:true})
  if(event.check===true)return reply({...await meter('status'),enabled:!!process.env.CLOSEAI_API_KEY})
  const input=event
  const i=models.indexOf(input?.model),j=tasks.findIndex(t=>t.id===input?.id)
  if(i<0||j<0||Object.keys(input).length!==2)return reply({error:'invalid'},400)
  const job='v1-'+i+'-'+j
  const past=await meter('read',job)
  if(past.state)return reply({...past,cached:true})
  if(!process.env.CLOSEAI_API_KEY)return reply({error:'disabled'},503)
  stage='image'
  const url=await image(tasks[j])
  stage='meter'
  const claim=await meter('claim',job)
  if(claim.state!=='new')return reply({...claim,cached:true})
  let result
  try{result=await infer(i,tasks[j],url)}
  catch{return reply(await meter('failed',job))}
  return reply({...await meter('done',job,result),cached:false})
 }catch(e){return reply({error:stage,code:/^meter-\d+$/.test(e.message)?e.message:undefined},503)}
}
