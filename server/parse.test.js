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
