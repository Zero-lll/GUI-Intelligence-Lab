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
function parse(content,ids,questions={}){
 let data
 const clean=content.trim().replace(/^```(?:json)?\s*/i,'').replace(/\s*```$/,'')
 try{data=JSON.parse(clean)}catch{
  try{data=JSON.parse(clean.slice(clean.indexOf('{'),clean.lastIndexOf('}')+1))}catch{}
 }
 data=data?.points??data?.results??data
 const points={},fractions=[],boxes=[]
 const norm=v=>String(v||'').normalize('NFKC').trim().toLowerCase().replace(/\s+/g,' ').replace(/[.!?]+$/,'')
 const uniqueLabel=id=>questions[id]&&ids.filter(k=>norm(questions[k])===norm(questions[id])).length===1

 let recognized=0
 for(const [i,id] of ids.entries()){
  const key='T'+(i+1)
  let xy
  if(Array.isArray(data)){
   const matches=data.filter(x=>{
    const label=x?.label??x?.id??x?.task
    return [key,id].includes(label)||(uniqueLabel(id)&&norm(label)===norm(questions[id]))
   })
   const entry=matches.length===1?matches[0]:undefined
   xy=entry??(data.length===ids.length&&data.every(x=>Array.isArray(x))?data[i]:undefined)
  }else xy=data?.[key]??data?.[id]??data?.[key.toLowerCase()]
  if(!Array.isArray(data)&&xy===undefined&&uniqueLabel(id))xy=data?.[questions[id]]
  if(xy!==undefined||Object.hasOwn(data||{},key))recognized++
  const box=xy?.bbox_2d??xy?.bbox??(Array.isArray(xy)&&xy.length===4?xy:null)
  if(Array.isArray(box)&&box.length===4&&box.every(x=>Number.isFinite(x)&&x>=0&&x<=1000)&&box[2]>box[0]&&box[3]>box[1]){
   const fraction=box.every(x=>x<=1)
   if(fraction)fractions.push(id)
   boxes.push(id)
   points[id]=[(box[0]+box[2])/2,(box[1]+box[3])/2].map(x=>x*(fraction?1000:1))
   continue
  }
  xy=xy?.point_2d??xy?.point??xy?.coordinates??xy
  if(xy&&Object.hasOwn(xy,'x')&&Object.hasOwn(xy,'y'))xy=[xy.x,xy.y]
  points[id]=null
  if(!Array.isArray(xy)||xy.length!==2)continue
  if(xy.every(x=>Number.isInteger(x)&&x>=0&&x<1000))points[id]=xy
  else if(xy.every(x=>Number.isFinite(x)&&x>=0&&x<=1)){
   points[id]=xy.map(x=>x*1000);fractions.push(id)
  }
 }
 if(!recognized)throw Error('unrecognized output')
 return {points,fractions,boxes}
}
module.exports={resolve,parse,buildPrompt}
