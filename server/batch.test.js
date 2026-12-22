// Synthetic gateway and meter. No internet, credentials or inference.
const assert=require('node:assert/strict')
const fs=require('node:fs'),vm=require('node:vm')
const {main}=require('./gui-lab-live')
const catalog=require('./gui-lab-live/pages.json')
const source=fs.readFileSync('web/bank/online.js','utf8').split('// Embedded only')[0]
const methods=['deepseek-v4.1-flash-1017','qwen3.5-flash']
const ids=catalog.slice(0,15).map((p,i)=>({sha:String(i),targets:[{id:Object.keys(p.targets)[0],box:[0,0,100,100]}],w:100,h:100}))
const cache={}
let reads=0
process.env.GUI_PG='https://local.invalid/gui_lab_v1'
global.fetch=async(url,init)=>{
 assert.equal(url,'https://local.invalid/gui_lab_v3')
 const {op,result}=JSON.parse(init.body)
 assert.equal(op,'batch');reads++
 return {ok:true,json:async()=>({items:Object.fromEntries(result.map(k=>[k,cache[k]]))})}
}
async function test(mode){
 const history=[],job={methods,ids,states:{},done:0,batchSize:64}
 const ctx={performance,setTimeout,lab27:{history},label:()=>'',score27:(p,q,results)=>({id:q.id,results})}
 vm.runInNewContext(source+';this.slot=slot32',ctx)
 let calls=0,images=0
 for(const p of ids)for(const m of methods){
  const k=ctx.slot(m,p)
  job.states[k]='done'
  cache[k]={points:{[p.targets[0].id]:[500,500]},shape:'private',ms:10}
 }
 if(mode==='mixed')delete job.states[ctx.slot(methods[1],ids[14])]
 ctx.image32=async()=>{images++;return 'fixture'}
 ctx.call31=async body=>{
  calls++
  if(body.batch){
   const reply=JSON.parse((await main(body)).body)
   assert(!JSON.stringify(reply).includes('private'))
   if(mode==='partial')delete reply.batch[body.batch[0]]
   return reply
  }
  const key='v3-'+methods.indexOf(body.model)+'-'+body.ids[0]
  assert.equal(!!body.webp,mode==='mixed')
  return {state:'done',cached:!!job.states[key],data:cache[key]}
 }
 await ctx.run31(job)
 assert.equal(calls,mode==='full'?1:2)
 assert.equal(images,mode==='mixed'?1:0)
 assert.equal(history[0].rows.length,15)
 assert.equal(job.done,30)
 assert(job.preview.includes('15/15'))
 assert(history[0].review.ledger.every(page=>page.requests.every(r=>Object.values(r.targets)[0]==='hit')))
 console.log('PASS',mode,calls,'calls')
}
async function run(){
 for(const mode of ['full','mixed','partial'])await test(mode)
 const key=Object.keys(cache)[0]
 for(const batch of [[],[key,key],['bad'],[key+':attempt1'],Array(65).fill(key)]){
  assert.equal((await main({batch})).statusCode,400)
 }
 assert.equal(reads,3)
}
run().catch(e=>{console.error(e);process.exitCode=1})
