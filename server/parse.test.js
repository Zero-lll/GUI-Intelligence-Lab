const assert=require('node:assert/strict')
const {parse,resolve,buildPrompt}=require('./gui-lab-live/pages')
const ids=['WC0-0369','WC1-0340','WC3-0026']
const task=resolve(ids)
assert.ok(task)
assert.equal(resolve([...ids,'W037']),undefined)
assert.equal(resolve([...ids,ids[1]]),undefined)
assert.ok(!buildPrompt(task).includes('WC0-'))
assert.deepEqual(parse('{"T2":[4,5],"T1":[11,3],"T3":null}',ids).points,{[ids[0]]:[11,3],[ids[1]]:[4,5],[ids[2]]:null})
assert.deepEqual(parse('[{"label":"T3","point_2d":[0.6,0.5]}]',ids).points[ids[2]],[600,500])
assert.throws(()=>parse('no data',ids))
assert.equal(parse('{"T2":[9999,5]}',ids).points[ids[1]],null)
console.log('PASS')

const names={a:'Open app list',b:'Change language'}
const batch=parse(JSON.stringify([{label:'Change language',bbox_2d:[10,20,90,100]},{label:'Open app list',bbox_2d:[2,3,5,6]}]),['a','b'],names)
assert.deepEqual(batch.points,{a:[3.5,4.5],b:[50,60]})
assert.throws(()=>parse('[{"label":"dup","bbox_2d":[0,0,20,20]}]',['a','b'],{a:'dup',b:'dup'}))

// Alternate response formats, simulated. Never infer order from unlabeled objects.
assert.deepEqual(parse('Result: [{"task_id":"t2","point":[3,4]},{"task_id":"T1","point":[5,6]}]',ids).points,
 {[ids[0]]:[5,6],[ids[1]]:[3,4],[ids[2]]:null})
assert.deepEqual(parse('<think>...</think>{"predictions":{"T1":"[91, 84]"}}',ids).points[ids[0]],[91,84])
assert.deepEqual(parse(JSON.stringify('{"answer":{"T1":[9,8]}}'),ids).points[ids[0]],[9,8])
assert.throws(()=>parse('{"t1":[1,2],"T1":[3,4]}',ids),/duplicate_id/)
assert.throws(()=>parse('[{"T1":[3,4]}',ids),/parse_failure/)
assert.throws(()=>parse('[{"point":[3,4]}]',ids),/parse_failure/)

const ordered=s=>parse(s,ids,{}, {ordered:true})
assert.deepEqual(ordered('{"points":[[22,33],null,[0,0]]}').points,{[ids[0]]:[22,33],[ids[1]]:null,[ids[2]]:[0,0]})
assert.throws(()=>ordered('{"points":[[1,2]]}'),/parse_failure/)
assert.throws(()=>ordered('{"points":[],"points":[]}'),/duplicate_id/)
assert.throws(()=>ordered('[{"id":"T2"},null,null]'),/parse_failure/)
assert.equal(ordered('[[1000,1],[2,3],[4,5]]').status[ids[0]],'out_of_image')

assert.deepEqual(parse('{"T1":{"bbox_2d":"[10,20,30,40]"}}',ids).points[ids[0]],[20,30])
assert.deepEqual(parse('{"T1":{"point_2d":["5","7"]}}',ids).points[ids[0]],[5,7])
assert.equal(parse('{"T1":["",true]}',ids).points[ids[0]],null)
