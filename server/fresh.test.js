const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm')
const waits=[4259,4976,4009,5808,3266,3835,3903,3670,4275,3231,2783,1249,4640,3896,3309,4464,2786,2820,3650,4225,4180,3637,2756,1974,2543,3779,3358,3377,4724,3367]
async function replay(source,limit){
 const ids=Array.from({length:15},(_,i)=>({sha:String(i),targets:[{id:String(i),box:[0,0,100,100]}],w:100,h:100}))
 const methods=['deepseek-v4.1-flash-1017','qwen3.5-flash'],history=[],starts=[],keys=new Set()
 const ctx={performance,setTimeout,lab27:{history},label:()=>'',score27:(p,q,results)=>({id:q.id,results})}
 vm.runInNewContext(source.split('// Embedded only')[0],ctx)
 ctx.image32=async p=>p.sha
 let active=0,peak=0
 ctx.call31=async({model,ids:[id],webp})=>{
  assert.equal(webp,id)
  starts.push(performance.now())
  const k=2*Number(id)+methods.indexOf(model)
  keys.add(k)
  peak=Math.max(peak,++active)
  await new Promise(r=>setTimeout(r,waits[k]))
  active--
  return {state:'done',cached:false,data:{points:{[id]:[500,500]},ms:waits[k]}}
 }
 await ctx.run31({ids,methods,states:{},batchSize:64,done:0})
 assert.equal(keys.size,30);assert.equal(starts.length,30);assert.equal(peak,limit)
 assert.equal(history[0].rows.length,15)
 if(limit===10)assert(starts.every((t,i)=>i<5||t-starts[i-5]>=1000))
 console.log('PASS synthetic fresh replay',peak,history[0].review.taskMs)
}
const path='web/bank/online.js'
replay(fs.readFileSync(path,'utf8'),10)
if(process.argv[2])replay(require('node:child_process').execFileSync('git',['show',process.argv[2]+':'+path],{encoding:'utf8'}),4)
