// Execute the production scheduler with synthetic responses, without any network.
const assert=require('node:assert/strict')
const fs=require('node:fs'),vm=require('node:vm')
const source=fs.readFileSync('web/bank/online.js','utf8').split('// Embedded only')[0]
async function test(stop){
 const ids=Array.from({length:15},(_,n)=>({sha:String(n),targets:[{id:String(n),box:[0,0,100,100]}],w:100,h:100}))
 const methods=['deepseek-v4.1-flash-1017','qwen3.5-flash']
 const job={ids,methods,states:{},done:0}
 let active=0,peak=0
 const calls=new Set(),history=[],images=new Set()
 const ctx={performance,setTimeout,lab27:{history},label:()=>'',score27:(p,q,results)=>({id:q.id,results})}
 vm.runInNewContext(source+';this.slot32=slot32',ctx)
 ctx.image32=async p=>{assert(!images.has(p.sha));images.add(p.sha);return p.sha}
 ctx.call31=async ({model,ids:[id],webp})=>{
  const key=model+id
  assert(!calls.has(key));calls.add(key)
  const cached=Number(id)<5
  assert.equal(webp,cached?undefined:id)
  peak=Math.max(peak,++active)
  await new Promise(ok=>setTimeout(ok,id==='0'&&model===methods[0]&&!stop?1650:15))
  if(stop)job.stop=true
  active--
  return {state:'done',cached,data:{points:{[id]:[Number(id)*10,methods.indexOf(model)*10]},ms:1}}
 }
 for(const p of ids.slice(0,5))for(const m of methods)job.states[ctx.slot32(m,p)]='done'
 await ctx.run31(job)
 assert.equal(active,0);assert.equal(peak,stop?1:2)
 assert.equal(calls.size,stop?1:30);assert.equal(job.done,stop?4:calls.size)
 const {rows,review}=history[0]
 assert.equal(rows.length,stop?0:15)
 rows.forEach((r,i)=>{assert.equal(r.id,String(i));methods.forEach((m,j)=>assert.equal(String(r.results[m].point),i+','+j))})
 console.log('PASS simulated scheduler',{stop,peak,calls:calls.size,ms:review.taskMs})
}
test(false).then(()=>test(true)).catch(e=>{console.error(e);process.exitCode=1})
