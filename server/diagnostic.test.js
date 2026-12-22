// Synthetic response fixtures only. No outgoing network or vendor raw data.
const assert=require('node:assert/strict')
const {parse}=require('./gui-lab-live/pages')
const {main}=require('./gui-lab-live/index')
const page=require('./gui-lab-live/pages.json')[0]
const id=Object.keys(page.targets)[0]
const ids=['a','b']
const old=require('../docs/pro/v36/parser-fixtures.json')
const report=[]
for(const f of old){
 const out=parse(JSON.stringify(f.response),['a'],{},f.adapter)
 assert.deepEqual(out.points.a,f.expected)
 report.push({fixture:f.id,baseline:f.legacy,now:out.points.a,status:out.status.a})
}
assert.throws(()=>parse('',ids),/empty_response/)
assert.throws(()=>parse('sorry, cannot',ids),/refusal/)
assert.throws(()=>parse('{"T1":[1,2],"T1":[4,5]}',ids),/duplicate_id/)
assert.throws(()=>parse('{"T1":[1,2]}',['a','a']),/duplicate_id/)
assert.throws(()=>parse('[{"label":"T1"},{"label":"T1"}]',ids),/duplicate_id/)
assert.deepEqual(parse('{"T2":[9,8]}',ids).status,{a:'missing_target',b:'valid'})
assert.equal(parse('{"T1":["4",0]}',ids).status.a,'invalid_coordinate')
assert.equal(parse('{"T1":[-1,8]}',ids).status.a,'out_of_image')
assert.throws(()=>parse('{"T1":[0,8]}',ids,{}, {unit:'pixel'}),/size/)
assert.equal(parse('{"T1":[1,0]}',ids,{}, {unit:'fraction'}).status.a,'out_of_image')
console.log(JSON.stringify(report))
async function mock(){
 // Synthetic catalog row and in-memory transaction ledger, confined to this process.
 const bytes=Buffer.from('local synthetic image fixture')
 page.digest=require('node:crypto').createHash('sha256').update(bytes).digest('hex')
 const req={model:'qwen3.5-flash',ids:[id],webp:bytes.toString('base64')}
 process.env.GUI_PG='https://local.invalid/gui_lab_v1'
 process.env.CLOSEAI_API_KEY='local-fixture'
 for(const expected of ['timeout','network','refusal','parse_failure','empty_response','done','limit']){
  let stored={},calls=0
  global.fetch=async (url,init)=>{
   const payload=JSON.parse(init.body)
   const json=async()=>stored
   if(url.startsWith('https://local.invalid/')){
    if(payload.op==='claim')stored={state:expected==='limit'?'limit':'new'}
    if(['failed','done'].includes(payload.op))stored={state:payload.op,data:payload.result}
    return {ok:true,json}
   }
   calls++
   assert.equal(payload.model,req.model)
   if(expected==='network')throw new TypeError('do not echo')
   if(expected==='timeout')throw new DOMException('do not echo','TimeoutError')
   const message={content:expected==='done'?'{"T1":[12,34]}':expected==='empty_response'?'':'do not echo',refusal:expected==='refusal'}
   return {ok:true,json:async()=>({choices:[{finish_reason:'stop',message}]})}
  }
  const r=JSON.parse((await main(req)).body)
  assert(!JSON.stringify(r).includes('do not echo'))
  if(expected==='limit'){assert.equal(r.state,'limit');assert.equal(calls,0);continue}
  if(expected==='done')assert.deepEqual(r.data.points[id],[12,34])
  else assert.equal(r.data.code,expected)
  assert.equal(JSON.parse((await main(req)).body).cached,true)
  assert.equal(calls,1)
 }
 console.log('PASS 7 simulated service cases, no network')
}
mock().catch(e=>{console.error(e);process.exitCode=1})
