import fs from 'node:fs'
import {resolve} from 'node:path'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const web=resolve(process.argv[2]||'wonderland-gallery/public')
const read=path=>fs.readFileSync(resolve(web,'rig',path),'utf8')
const json=path=>JSON.parse(read(path))
const {Vector3}=await import(pathToFileURL(resolve(web,'vendor/rig-three.js')))
const {decodeBVH,compose,normalizeJSON,followThrough}=await import(pathToFileURL(resolve(web,'rig/retarget.js')))
const bvh=read('motion/Side-steps.bvh')
const reference=json('motion/Alice.json').steps
// An independent encoding of the same take, with Z up, XZY channels,
// decimetres and namespace-prefixed joints.
function zUpTake(text){
  let frames=false
  return text.split('\n').map(line=>{
    if(frames&&line.trim())return line.trim().split(/\s+/).map((s,i)=>{
      const sign=i%3===2?-1:1
      return Number(s)*sign*(i<3?.1:1)
    }).join(' ')
    if(line.startsWith('Frame Time:'))frames=true
    return line.replace(/OFFSET (\S+) (\S+) (\S+)/,(_,x,y,z)=>'OFFSET '+[x*.1,-z*.1,y*.1].join(' '))
      .replace(/(JOINT|ROOT) /,'$1 mixamorig:')
      .replace(/([YZ])(rotation|position)/g,(_,k,unit)=>(k==='Y'?'Z':'Y')+unit)
  }).join('\n')
}
const checks={}
for(const actor of ['v4/Alice','v4/Rabbit','v1/Mechanism']){
  const data=json(actor+'.json')
  const axes=new Map(Object.entries(data.controls).map(([k,chs])=>[k,chs.map(([title,[x,f,z],min,max])=>({title,axis:new Vector3(-x,-z,-f).normalize(),min,max}))]))
  const decode=t=>decodeBVH(t,data,axes)
  const clip=decode(bvh)
  let worst=0,shift=0,compared=0,highest=''
  assert.equal(clip.poses.length,193)
  assert(Math.abs(clip.seconds-8)<1e-8)
  for(const [i,p] of clip.poses.entries()){
    for(const [name,vals] of Object.entries(p)){
      for(const [j,v] of vals.entries()){
        assert(Number.isFinite(v))
        if(name==='shift'){shift=Math.max(shift,Math.abs(v-reference.poses[i].shift[j])*1.75);continue}
        const ch=axes.get(name)[j]
        assert(v>=ch.min&&v<=ch.max)
        const err=Math.abs(v-(reference.poses[i][name]?.[j]||0))
        if(err>worst){worst=err;highest=[i,name,j]}
        compared++
      }
    }
  }
  const alternate=decode(zUpTake(bvh))
  let deviation=0
  clip.poses.forEach((p,i)=>{
    for(const [name,v] of Object.entries(p))for(const [j,x] of v.entries())
      deviation=Math.max(deviation,Math.abs(alternate.poses[i][name][j]-x))
  })
  assert(deviation<.00002,'Difference after Z up conversion '+deviation)
  const metrics={frames:clip.poses.length,matched:clip.matched,constrained:clip.constrained,zUpMaxNumericDifference:deviation}
  if(!actor.includes('Rabbit')){
    Object.assign(metrics,{compared,maxAngularErrorDeg:worst,maxTranslationErrorMM:shift})
    console.log(actor,JSON.stringify(metrics),highest)
    assert(worst<.0001&&shift<.0001)
  }else console.log(actor,JSON.stringify(metrics))
  checks[actor]=metrics
  if(!actor.includes('Mechanism')){
    const saved=JSON.stringify(clip)
    const result=followThrough(clip.poses,clip.seconds,axes)
    assert.equal(JSON.stringify(clip),saved)
    const extra=actor.includes('Rabbit')?['Coattail.L','Coattail.R','Ear.L','Ear.R','Tail']:['Hair','Skirt.L','Skirt.R']
    metrics.followThrough={}
    for(const k of extra){
      let peak=0
      for(const [i,p] of result.poses.entries()){
        assert.deepEqual(p['Thigh.L'],clip.poses[i]['Thigh.L'])
        for(const [j,v] of p[k].entries()){
          const {min,max}=axes.get(k)[j];assert(v>=min&&v<=max)
          peak=Math.max(peak,Math.abs(v))
        }
      }
      assert(peak>.03)
      metrics.followThrough[k]=peak
    }
    console.log('Response',actor,metrics.followThrough)
  }
  const test=compose([{},{'Forearm.L':[80]},{}],1,axes)
  assert.equal(test.poses.length,49)
  assert.equal(test.poses[12]['Forearm.L'][0],40)
  assert.equal(normalizeJSON(test,axes).poses[24]['Forearm.L'][0],80)
  for(const text of ['WRONG',bvh.slice(0,-100),bvh+' 1',bvh.replace('Frames: 193','Frames: 1e9'),bvh.replace('Xrotation','Float'),bvh.replace('Xrotation','')])assert.throws(()=>decode(text))
  assert.throws(()=>normalizeJSON({seconds:2,poses:[{}, {'Forearm.L':[NaN]}]},axes))
}
if(process.argv[3])fs.writeFileSync(process.argv[3],JSON.stringify(checks,null,2)+'\n')
