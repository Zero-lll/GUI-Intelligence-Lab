const pages=require('./pages.json')
const byId=new Map(pages.flatMap(page=>Object.keys(page.targets).map(id=>[id,page])))
function resolve(ids){
 if(!Array.isArray(ids)||!ids.length||ids.length>5||new Set(ids).size!==ids.length)return
 const page=byId.get(ids[0])
 if(!page||ids.some(id=>byId.get(id)!==page))return
 return {page,ids:[...ids].sort()}
}
function buildPrompt({page,ids}){
 const items=Object.fromEntries(ids.map((id,i)=>['T'+(i+1),page.targets[id]]))
 const example=Object.fromEntries(ids.map((id,i)=>['T'+(i+1),'[x,y]']))
 return 'You are locating GUI controls on a screenshot. For each task, estimate the center of the correct control. Coordinates are integers from 0 to 999 relative to the entire screenshot, origin top left. Return one JSON object only. Use these exact keys and replace x,y with numbers. Format: '+JSON.stringify(example).replaceAll('"[x,y]"','[x,y]')+' Tasks: '+JSON.stringify(items)
}
function parse(content,ids,questions={},adapter={}){
 if(!ids.length||new Set(ids).size!==ids.length)throw Error('duplicate_id')
 if(typeof content!=='string'||!content.trim())throw Error('empty_response')
 if(/^(I (cannot|can't)|sorry|拒绝|无法回答)/i.test(content.trim()))throw Error('refusal')
 const status={}
 const vector=value=>{
  if(typeof value==='string'&&/^\s*\[.*\]\s*$/.test(value)){
   try{value=JSON.parse(value)}catch{}
  }
  if(!Array.isArray(value)||!value.every(n=>typeof n==='string'))return value
  return value.map(n=>typeof n==='string'&&/^\d+(?:\.\d+)?$/.test(n)?Number(n):n)
 }
 const {unit='auto',width,height}=adapter
 if(!['auto','pixel','fraction','grid'].includes(unit))throw Error('unit')
 if(unit==='pixel'&&![width,height].every(n=>Number.isInteger(n)&&n>0))throw Error('size')
 if([...content.matchAll(/"(T[0-9]+)"\s*:/g)].some((m,i,a)=>a.findIndex(x=>x[1]===m[1])!==i))throw Error('duplicate_id')

 let data
 const clean=content.trim().replace(/^<think>[\s\S]*?<\/think>\s*/i,'').replace(/^```(?:json)?\s*/i,'').replace(/\s*```$/,'')
 try{data=JSON.parse(clean)}catch{
  // Accept a single complete JSON value surrounded by prose. Never recover
  // an inner object from a truncated array or silently discard another answer.
  const start=clean.search(/[\[{]/),end=Math.max(clean.lastIndexOf('}'),clean.lastIndexOf(']'))
  if(start>=0&&end>start)try{data=JSON.parse(clean.slice(start,end+1))}catch{}
 }
 if(typeof data==='string')try{data=JSON.parse(data)}catch{}
 if(adapter.ordered){
  if((clean.match(/"points"\s*:/g)||[]).length>1)throw Error('duplicate_id')
  const list=Array.isArray(data)?data:data?.points
  if(Array.isArray(list)&&list.some(v=>v&&!Array.isArray(v))&&
     !list.every(v=>v&&typeof v==='object'&&!Array.isArray(v)))throw Error('parse_failure')
  if(Array.isArray(list)&&list.every(v=>v===null||Array.isArray(v))){
   if(list.length!==ids.length)throw Error('parse_failure')
   data=Object.fromEntries(list.map((v,i)=>['T'+(i+1),v]))
  }
 }
 const wrapped=data?.points??data?.results??data?.predictions??data?.answer
 if(wrapped&&typeof wrapped==='object')data=wrapped
 const tag=x=>typeof x==='string'?x.trim().replace(/^t([1-5])$/i,'T$1'):x
 if(data&&!Array.isArray(data)&&typeof data==='object'){
  const normalized=Object.create(null)
  for(const [k,v] of Object.entries(data)){
   if(Object.hasOwn(normalized,tag(k)))throw Error('duplicate_id')
   normalized[tag(k)]=v
  }
  data=normalized
 }
 const points={},fractions=[],boxes=[]
 const norm=v=>String(v||'').normalize('NFKC').trim().toLowerCase().replace(/\s+/g,' ').replace(/[.!?]+$/,'')
 const uniqueLabel=id=>questions[id]&&ids.filter(k=>norm(questions[k])===norm(questions[id])).length===1

 let recognized=0
 for(const [i,id] of ids.entries()){
  const key='T'+(i+1)
  let xy
  if(Array.isArray(data)){
   const matches=data.filter(x=>{
    const label=tag(x?.task_id??x?.id??x?.task??x?.label)
    return [key,id].includes(label)||(uniqueLabel(id)&&norm(label)===norm(questions[id]))
   })
   if(matches.length>1)throw Error('duplicate_id')
   const entry=matches.length===1?matches[0]:undefined
   xy=entry??(data.length===ids.length&&data.every(x=>Array.isArray(x))?data[i]:undefined)
  }else xy=data?.[key]??data?.[id]??data?.[key.toLowerCase()]
  if(!Array.isArray(data)&&xy===undefined&&uniqueLabel(id))xy=data?.[questions[id]]
  const present=xy!==undefined||Object.hasOwn(data||{},key)||Object.hasOwn(data||{},id)
  if(present)recognized++
  xy=vector(xy)
  status[id]=!present?'missing_target':xy?.refusal?'refusal':'invalid_coordinate'
  const box=vector(xy?.bbox_2d??xy?.bbox??(Array.isArray(xy)&&xy.length===4?xy:null))
  const bounds=(fraction)=>unit==='pixel'?[width,height]:fraction?[1,1]:[1000,1000]
  if(box){
   points[id]=null
   if(!Array.isArray(box)||box.length!==4||!box.every(Number.isFinite)||box[2]<=box[0]||box[3]<=box[1])continue
   const fraction=unit==='fraction'||(unit==='auto'&&box.every(x=>x<=1))
   const size=bounds(fraction)
   if(box.some((x,j)=>x<0||x>size[j%2])){status[id]='out_of_image';continue}
   status[id]='valid'
   if(fraction)fractions.push(id)
   boxes.push(id)
   points[id]=[(box[0]+box[2])/2,(box[1]+box[3])/2].map((x,j)=>x*1000/size[j])
   continue
  }
  xy=xy?.point_2d??xy?.point??xy?.coordinates??xy
  if(xy&&Object.hasOwn(xy,'x')&&Object.hasOwn(xy,'y'))xy=[xy.x,xy.y]
  xy=vector(xy)
  points[id]=null
  if(!Array.isArray(xy)||xy.length!==2)continue
  if(!xy.every(Number.isFinite))continue
  const fractional=unit==='fraction'||(unit==='auto'&&xy.some(x=>!Number.isInteger(x))&&xy.every(x=>x>=0&&x<=1))
  const size=bounds(fractional)
  if(xy.some((x,j)=>x<0||x>=size[j])){status[id]='out_of_image';continue}
  if(unit!=='pixel'&&!fractional&&!xy.every(Number.isInteger))continue
  if(fractional)fractions.push(id)
  points[id]=xy.map((v,j)=>v*1000/size[j])
  status[id]='valid'
 }
 if(!recognized)throw Error('parse_failure')
 return {points,fractions,boxes,status}
}
module.exports={resolve,parse,buildPrompt}
