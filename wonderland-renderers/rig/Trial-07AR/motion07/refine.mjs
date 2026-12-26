// Node 22+. Densify only the Root-relative winding-chain tracks.
// node refine.mjs [input folder] [new output folder] [gallery chain.js]
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'

const script=fileURLToPath(import.meta.url), here=path.dirname(script)
const root=path.resolve(here,'..')
const args=process.argv.slice(2).filter(s=>s!=='--dry-run')
const src=path.resolve(args[0]||path.join(root,'Tailored-07'))
const dest=path.resolve(args[1]||path.join(root,'Refined-07'))
const solver=path.resolve(args[2]||path.join(root,'../../docs/wonderland/models/rig/chain.js'))
const {chainPath}=await import(pathToFileURL(solver))
const sourceFile=path.join(src,'Rabbit.glb'), outputFile=path.join(dest,'Rabbit.glb')
assert.notEqual(outputFile.toLowerCase(),sourceFile.toLowerCase())
const raw=fs.readFileSync(sourceFile), sidecar=fs.readFileSync(path.join(src,'Rabbit.json'))
const data=JSON.parse(sidecar), spec=data.suspension, unit=data.unitMM*.001
const n=spec.intervals,h=unit*spec.pitch
assert.equal(n,40)
const slots=n+(spec.takeup?.swivel?1:0)
const SHA=b=>createHash('sha256').update(b).digest('hex')
const targets={pitchMM:.009,centerMM:.052,bearingMM:.0025}
const report={sha256:{input:SHA(raw),json:SHA(sidecar),chain:SHA(fs.readFileSync(solver)),script:SHA(fs.readFileSync(script))},
  inputBytes:raw.length,pitchMM:h*1000,targets,clips:{},maxima:{}}
const dims={VEC3:3,VEC4:4,SCALAR:1}

function decode(b){
  assert.equal(b.toString('ascii',0,4),'glTF')
  assert.equal(b.readUInt32LE(4),2)
  assert.equal(b.readUInt32LE(8),b.length)
  const end=20+b.readUInt32LE(12)
  const g=JSON.parse(b.toString('utf8',20,end))
  assert.equal(g.buffers.length,1)
  assert.equal(b.toString('ascii',end+4,end+7),'BIN')
  const bin=b.subarray(end+8)
  function view(i){
    const v=g.bufferViews[i],o=v.byteOffset||0
    assert.equal(v.buffer,0)
    return bin.subarray(o,o+v.byteLength)
  }
  function read(i){
    const a=g.accessors[i],v=g.bufferViews[a.bufferView],d=dims[a.type]
    assert.equal(a.componentType,5126)
    assert(d&&!v.byteStride&&!a.sparse&&!a.byteOffset)
    const q=view(a.bufferView)
    assert.equal(q.length,a.count*d*4)
    return new Float32Array(q.buffer,q.byteOffset,d*a.count)
  }
  return {g,view,read}
}

const original=decode(raw), g=structuredClone(original.g)
const replacements=new Map(),linkId=new Map(),parent=[],joints={}
for(const [id,o] of g.nodes.entries()){
  if(o.extras?.link)linkId.set(id,o.extras.link===n+1?n:o.extras.link%n)
  if(o.extras?.joint)joints[o.extras.joint]=id
  for(const child of o.children||[])parent[child]=id
}
assert.equal(new Set(linkId.values()).size,slots)
assert.equal(linkId.size,slots)
for(const id of linkId.keys())assert.equal(parent[id],joints.Root)
const nodes=[]
for(const [id,k] of linkId)nodes[k]=g.nodes[id]
const accessorsByView=new Map()
for(const a of g.accessors)accessorsByView.set(a.bufferView,(accessorsByView.get(a.bufferView)||0)+1)
const outputUses=new Map()
for(const a of g.animations)for(const s of a.samplers)outputUses.set(s.output,(outputUses.get(s.output)||0)+1)

function update(id,values){
  const a=g.accessors[id],d=dims[a.type],index=a.bufferView
  assert.equal(accessorsByView.get(index),1)
  assert(!replacements.has(index))
  a.count=values.length/d
  a.min=Array(d).fill(Infinity)
  a.max=Array(d).fill(-Infinity)
  for(let i=0;i<values.length;i++){
    const k=i%d,v=values[i]
    assert(Number.isFinite(v))
    if(v<a.min[k])a.min[k]=v
    if(v>a.max[k])a.max[k]=v
  }
  replacements.set(index,Buffer.from(values.buffer,values.byteOffset,values.byteLength))
}
function newTimeline(times){
  const index=g.bufferViews.push({buffer:0})-1
  accessorsByView.set(index,1)
  const id=g.accessors.push({bufferView:index,type:'SCALAR',componentType:5126})-1
  update(id,Float32Array.from(times))
  return id
}
function encode(){
  const blocks=[]
  let bytes=0
  for(const [i,v] of g.bufferViews.entries()){
    const b=replacements.get(i)??original.view(i)
    v.byteOffset=bytes
    v.byteLength=b.length
    const pad=(-b.length)&3
    blocks.push(b,Buffer.alloc(pad))
    bytes+=v.byteLength+pad
  }
  g.buffers[0].byteLength=bytes
  // Keep the original bounds' negative zeros, including on unchanged tracks.
  const j=Buffer.from(JSON.stringify(g,(_,v)=>Object.is(v,-0)?JSON.rawJSON('-0'):v))
  const meta=Buffer.concat([j,Buffer.alloc((-j.length)&3,32)])
  const header=Buffer.alloc(20), chunk=Buffer.alloc(8)
  header.write('glTF')
  header.writeUInt32LE(2,4)
  header.writeUInt32LE(28+meta.length+bytes,8)
  header.writeUInt32LE(meta.length,12)
  header.write('JSON',16)
  chunk.writeUInt32LE(bytes,0)
  chunk.write('BIN',4)
  return Buffer.concat([header,meta,chunk,...blocks])
}

const add=(a,b)=>a.map((v,i)=>v+b[i]), sub=(a,b)=>a.map((v,i)=>v-b[i])
const coord=([x,f,z])=>[x*unit,z*unit,f*unit]
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0)
const cross=([x,y,z],[a,b,c])=>[y*c-z*b,z*a-x*c,x*b-y*a]
const len=a=>Math.hypot(...a)
const scale=(a,s)=>a.map(v=>v*s)
const norm=a=>scale(a,1/len(a))
const origin=[0,0,0], identity=[0,0,0,1]
const gravity=norm(coord(spec.fall))
function rotate(q,v){
  const w=cross(q,v)
  return add(v,scale(add(scale(w,q[3]),cross(q,w)),2))
}
function slerp(a,b,t){
  a=norm(a);b=norm(b)
  let d=dot(a,b)
  if(d<0){d=-d;b=scale(b,-1)}
  let u=1-t,v=t
  if(d<.999999999){
    const w=Math.acos(d)
    u=Math.sin(w*u)/Math.sin(w)
    v=Math.sin(w*v)/Math.sin(w)
  }
  return norm(a.map((x,k)=>x*u+b[k]*v))
}
function basisQuaternion([a,d,g],[b,e,h],[c,f,i]){
  const tr=a+e+i
  if(tr>0)return norm([h-f,c-g,d-b,1+tr])
  if(a>=e&&a>=i)return norm([1+a-e-i,b+d,c+g,h-f])
  if(e>=i)return norm([b+d,1+e-a-i,f+h,c-g])
  return norm([c+g,f+h,1+i-a-e,d-b])
}
function interval(time,t){
  let lo=0,hi=time.length-1
  while(hi-lo>1){
    const m=(lo+hi)>>1
    if(time[m]>t)hi=m
    else lo=m
  }
  return lo
}
function tracks(file,a){
  const paths=[],links=[]
  const baseline=file.read(a.samplers[0].input)
  for(const {target,sampler} of a.channels){
    const s=a.samplers[sampler]
    assert.equal(s.interpolation||'LINEAR','LINEAR')
    const values=file.read(s.output),time=file.read(s.input)
    const d=target.path==='rotation'?4:3
    assert.equal(values.length,d*time.length)
    const t={values,time,d,sampler,offset:target.path==='rotation'?3:0}
    ;(paths[target.node]??={})[target.path]=t
    if(linkId.has(target.node)){
      assert(['translation','rotation'].includes(target.path))
      links.push({...t,k:linkId.get(target.node)})
    }
  }
  function atKey(i){
    const out=new Float64Array(7*slots)
    for(let k=0;k<slots;k++){
      out.set(nodes[k].translation||origin,k*7)
      out.set(nodes[k].rotation||identity,k*7+3)
    }
    for(const {k,offset,values,d} of links)out.set(values.subarray(i*d,(i+1)*d),k*7+offset)
    return out
  }
  // Root animation is a rigid transform of the whole mechanism. Compute in
  // its local frame, using the GLB rotations including the Watch compensation.
  function endpoint(ref){
    const [label,p]=ref,anchor=coord(sub(p,data.joints[label][1]))
    const stack=[]
    for(let id=joints[label];id!==joints.Root;id=parent[id]){
      const node=g.nodes[id], track=paths[id]||{}
      assert(node&&!node.matrix&&!track.scale&&(!node.scale||node.scale.every(v=>v===1)))
      stack.push([node,track])
    }
    return t=>{
      let v=anchor
      for(const [node,track] of stack){
        let q=node.rotation||identity,p=node.translation||origin
        if(track.rotation)q=sample(track.rotation,t)
        if(track.translation)p=sample(track.translation,t)
        v=add(p,rotate(q,v))
      }
      return v
    }
  }
  const start=endpoint(spec.start),end=endpoint(spec.end)
  function solve(t,rotation=false){
    const from=start(t),to=end(t),span=sub(to,from),x=norm(span)
    const z=norm(cross(gravity,x)),y=cross(z,x)
    const path=chainPath(spec,len(span),dot(x,gravity),unit)
    const vals=new Float64Array(7*slots)
    for(let k=0;k<slots;k++){
      const [a,b,r,l=0,t=0]=path.link(k===n?n+1:k||n),o=7*k
      for(let j=0;j<3;j++)vals[o+j]=from[j]+a*x[j]+b*y[j]+l*z[j]
      if(rotation){
        const c=Math.cos(r),s=Math.sin(r)
        const tangent=add(scale(x,c),scale(y,s))
        const lead=add(scale(tangent,Math.cos(t)),scale(z,Math.sin(t)))
        const side=sub(scale(z,Math.cos(t)),scale(tangent,Math.sin(t)))
        vals.set(basisQuaternion(lead,sub(scale(y,c),scale(x,s)),side),o+3)
      }
    }
    return {t,vals,to,stored:path.stored}
  }
  const reserve=t=>n-spec.takeup.slack-len(sub(end(t),start(t)))/h
  return {baseline,links,atKey,solve,reserve}
}
function sample({time,values,d},t){
  const i=interval(time,t)
  const f=(t-time[i])/(time[i+1]-time[i])
  const a=Array.from(values.subarray(d*i,d*(i+1))),b=Array.from(values.subarray(d*(i+1),d*(i+2)))
  return d===4?slerp(a,b,f):a.map((x,j)=>x+(b[j]-x)*f)
}

function error(A,B,S){
  const left=A.vals,right=B.vals,goal=S.vals
  const u=(S.t-A.t)/(B.t-A.t)
  let pitch=0,center=0,ip=0,ic=0
  let x=S.to[0],y=S.to[1],z=S.to[2]
  let bearingMM=0
  if(slots>n){
    const i=7*n
    const lerp=j=>left[i+j]+(right[i+j]-left[i+j])*u
    const p=lerp(0),q=lerp(1),r=lerp(2)
    bearingMM=1000*Math.hypot(p-x,q-y,r-z)
    x=p;y=q;z=r
  }
  for(let k=n-1;k>=0;k--){
    const o=7*k
    const a=left[o]+(right[o]-left[o])*u
    const b=left[o+1]+(right[o+1]-left[o+1])*u
    const c=left[o+2]+(right[o+2]-left[o+2])*u
    const e=Math.abs(Math.sqrt((x-a)**2+(y-b)**2+(z-c)**2)-h)
    const r=(a-goal[o])**2+(b-goal[o+1])**2+(c-goal[o+2])**2
    if(e>pitch){pitch=e;ip=k}
    if(r>center){center=r;ic=k}
    x=a;y=b;z=c
  }
  return {pitchMM:pitch*1000,centerMM:Math.sqrt(center)*1000,bearingMM,ip,ic}
}
function refine(a,source){
  const base=source.baseline
  for(const {time} of source.links)assert.deepEqual(time,base)
  const originalKey=i=>({t:base[i],vals:source.atKey(i)})
  const samples=[originalKey(0)]
  function insert(t){
    const node=source.solve(t,true)
    for(let i=0;i<node.vals.length;i++)node.vals[i]=Math.fround(node.vals[i])
    return node
  }
  function split(A,B,depth=0){
    assert(depth<20)
    for(const ratio of [.5,.25,.75]){
      const t=A.t+(B.t-A.t)*ratio
      const e=error(A,B,source.solve(t))
      if(e.pitchMM>targets.pitchMM||e.centerMM>targets.centerMM||e.bearingMM>targets.bearingMM){
        const mid=Math.fround((A.t+B.t)/2)
        assert(mid>A.t&&mid<B.t)
        const m=insert(mid)
        split(A,m,depth+1)
        split(m,B,depth+1)
        return
      }
    }
    samples.push(B)
  }
  // Split precisely where a link crosses the guide, before testing smooth
  // spans. The stored count is continuous but its integer part changes there.
  for(let i=1;i<base.length;i++){
    const t0=base[i-1],t1=base[i]
    const a=source.reserve(t0),b=source.reserve(t1),events=[]
    for(let k=0;k<=spec.takeup.maximum;k++)if((a-k)*(b-k)<0){
      let lo=t0,hi=t1
      for(let j=0;j<24;j++){
        const mid=(lo+hi)/2
        if((source.reserve(mid)-k)*(a-k)>0)lo=mid
        else hi=mid
      }
      events.push(Math.fround((lo+hi)/2))
    }
    for(const t of events.sort((a,b)=>a-b))if(t>samples.at(-1).t&&t<t1)split(samples.at(-1),insert(t))
    split(samples.at(-1),originalKey(i))
  }
  const timeId=newTimeline(samples.map(s=>s.t))
  const keys=new Set(base)
  for(const {sampler,k,d,offset} of source.links){
    const s=a.samplers[sampler]
    assert.equal(outputUses.get(s.output),1)
    const out=new Float32Array(d*samples.length)
    for(let i=0;i<samples.length;i++){
      const {t,vals}=samples[i],q=vals.subarray(7*k+offset,7*k+offset+d)
      out.set(q,d*i)
      if(i&&d===4&&dot(q,out.subarray(4*i-4,4*i))<0){
        assert(!keys.has(t),'Original quaternion hemisphere conflict')
        for(let j=0;j<4;j++)out[4*i+j]*=-1
      }
    }
    update(s.output,out)
    s.input=timeId
  }
  report.clips[a.name]={sourceKeys:base.length,linkKeys:samples.length,channels:source.links.length}
}

for(const [i,a] of g.animations.entries()){
  refine(a,tracks(original,original.g.animations[i]))
  console.log(a.name,report.clips[a.name].linkKeys)
}
const bytes=encode(), baked=decode(bytes)
report.outputBytes=bytes.length
report.growthBytes=bytes.length-raw.length
report.sha256.output=SHA(bytes)
console.log('Growth',report.growthBytes)

// Verify the actual encoded binary again, with the old pose tracks as an
// independent reference. Include the old quarter points even when a new set
// of knots has displaced the midpoint of the old interval.
for(const k of Object.keys(original.g)){
  if(!['animations','accessors','buffers','bufferViews'].includes(k))
    assert.deepEqual(baked.g[k],original.g[k],k)
}
for(const [i,v] of original.g.bufferViews.entries()){
  if(!replacements.has(i))assert(original.view(i).equals(baked.view(i)))
}
for(const [i,a] of original.g.accessors.entries()){
  if(!replacements.has(a.bufferView))assert.deepEqual(a,baked.g.accessors[i])
}
function validation(index){
  const a=original.g.animations[index], revised=baked.g.animations[index]
  const old=tracks(original,a), now=tracks(baked,revised)
  const out=report.clips[a.name],time=now.links[0].time,base=old.baseline
  assert.equal(a.name,revised.name)
  assert.deepEqual(a.channels,revised.channels)
  assert.equal(a.samplers.length,revised.samplers.length)
  assert.equal(time[0],base[0])
  assert.equal(time.at(-1),base.at(-1))
  const timelineIds=new Set()
  for(const ch of a.channels){
    const orig=a.samplers[ch.sampler],repl=revised.samplers[ch.sampler]
    if(linkId.has(ch.target.node)){
      assert.deepEqual({...orig,input:repl.input},repl)
      timelineIds.add(repl.input)
    }else assert.deepEqual(orig,repl)
  }
  assert.equal(timelineIds.size,1)
  const knots=Array.from(time,(t,i)=>({t,vals:now.atKey(i)}))
  const lookup=new Map(knots.map(s=>[s.t,s]))
  for(let i=0;i<base.length;i++)assert.deepEqual(lookup.get(base[i])?.vals,old.atKey(i))
  const fps=(base.length-1)/base.at(-1)
  const maxima=out.maxima={}
  out.probes=0
  function record(key,value,t,k){
    assert(Number.isFinite(value))
    for(const table of [maxima,report.maxima]){
      if(!table[key]||value>table[key].value)
        table[key]={value,clip:a.name,timeSec:t,frame24:1+24*t,originalKey:1+fps*t,link:k}
    }
  }
  function check(A,B,t){
    const ideal=old.solve(t,true),f=(t-A.t)/(B.t-A.t)
    const e=error(A,B,ideal)
    record('pitchMM',e.pitchMM,t,e.ip)
    record('centerMM',e.centerMM,t,e.ic)
    if(slots>n)record('bearingMM',e.bearingMM,t,n)
    const pos=(n-1)*7
    let tail=0
    for(let i=0;i<3;i++)tail+=(A.vals[pos+i]*(1-f)+B.vals[pos+i]*f-ideal.to[i])**2
    record('terminalMM',Math.abs(Math.sqrt(tail)-h)*1000,t,n-1)
    for(let k=0;k<slots;k++){
      const i=k*7+3
      const q=slerp(A.vals.subarray(i,i+4),B.vals.subarray(i,i+4),f)
      const cos=Math.abs(dot(q,ideal.vals.subarray(i,i+4)))
      record('rotationDeg',360/Math.PI*Math.acos(Math.min(1,cos)),t,k)
    }
    out.probes++
  }
  for(let i=1;i<knots.length;i++){
    const A=knots[i-1],B=knots[i]
    assert(A.t<B.t)
    for(let j=0;j<8;j++)check(A,B,A.t+(B.t-A.t)*j/8)
    if(i===knots.length-1)check(A,B,B.t)
    // For every pair of keyed links, relative position is linear on the
    // entire segment. Its minimum norm could be between probe times.
    for(let k=0;k<slots-1;k++){
      let a=0,b=0,c=0
      for(let j=7*k;j<7*k+3;j++){
        const x=A.vals[j+7]-A.vals[j],y=B.vals[j+7]-B.vals[j]-x
        a+=x*x;b+=x*y;c+=y*y
      }
      const u=c?Math.min(1,Math.max(0,-b/c)):0
      const gap=Math.abs(Math.sqrt(Math.max(0,a+2*b*u+c*u*u))-h)*1000
      record('pitchMM',gap,A.t+(B.t-A.t)*u,k)
    }
  }
  for(let i=1;i<base.length;i++)for(let j=1;j<=3;j++){
    const t=base[i-1]+(base[i]-base[i-1])*j/4
    const k=interval(time,t)
    check(knots[k],knots[k+1],t)
  }
}
for(let i=0;i<g.animations.length;i++)validation(i)
for(const name of ['sourceKeys','linkKeys','channels','probes'])
  report[name]=Object.values(report.clips).reduce((total,clip)=>total+clip[name],0)
report.note='Link 0 is the stop. Pitch i spans i to i+1, with 40 the jump ring. Original keys preserved exactly. Intermediate samples at eighths of refined intervals plus quarters of source intervals. Also checks all analytic minima for intervals 0–'+(slots-2)+'.'
console.log(report.maxima)
assert(report.maxima.pitchMM.value<.015)
if(slots>n)assert(report.maxima.bearingMM.value<.0033)
assert(report.maxima.centerMM.value<.1)
if(!process.argv.includes('--dry-run')){
  fs.mkdirSync(dest,{recursive:true})
  if(fs.existsSync(outputFile))assert(fs.readFileSync(outputFile).equals(bytes),'Choose an empty output folder')
  else fs.writeFileSync(outputFile,bytes,{flag:'wx'})
  assert.equal(SHA(fs.readFileSync(outputFile)),report.sha256.output)
  fs.writeFileSync(path.join(dest,'report.json'),JSON.stringify(report,null,2)+'\n')
}
