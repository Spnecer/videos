/* Compare baked GLB link transforms with the solver used by the Three.js pose editor.
   Run from the repository root with Node 22 or later. No third-party libraries needed. */
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const {pathToFileURL}=require('node:url')
const dir=path.join(__dirname,'..','Tailored-06')
const input=process.argv[2]||'docs/wonderland/models/rig/chain.js'
const output=process.argv[3]||path.join(__dirname,'..','Checks','links06.json')
const data=JSON.parse(fs.readFileSync(path.join(dir,'Rabbit.json'),'utf8'))
const buf=fs.readFileSync(path.join(dir,'Rabbit.glb'))
const g=JSON.parse(buf.toString('utf8',20,20+buf.readUInt32LE(12)))
const binary=28+buf.readUInt32LE(12),unit=data.unitMM*.001
const desc=data.suspension,fall=norm(vec(desc.fall))
const sub=(a,b)=>a.map((v,i)=>v-b[i]),add=(a,b)=>a.map((v,i)=>v+b[i]),mul=(a,k)=>a.map(v=>v*k)
function vec([x,f,z]){return [x*unit,z*unit,f*unit]}
function norm(a){return a.map(v=>v/Math.hypot(...a))}
function cross([x,y,z],[a,b,c]){return [y*c-z*b,z*a-x*c,x*b-y*a]}
function dot(a,b){return a.reduce((s,n,i)=>s+n*b[i],0)}
function rotate(q,a){const v=cross(q,a);return add(a,mul(add(mul(v,q[3]),cross(q,v)),2))}
const parent=new Map()
g.nodes.forEach((o,i)=>o.children?.forEach(n=>parent.set(n,i)))
const joints=new Map(g.nodes.flatMap((o,i)=>o.extras?.joint?[[o.extras.joint,i]]:[]))
const links=g.nodes.flatMap((o,i)=>o.extras?.link?[[o.extras.link,i]]:[])
assert.equal(links.length,40)
function array(i){
  const a=g.accessors[i],b=g.bufferViews[a.bufferView]
  assert.equal(a.componentType,5126)
  const k={VEC3:3,VEC4:4,SCALAR:1}[a.type],off=binary+(b.byteOffset||0)+(a.byteOffset||0)
  return Array.from({length:a.count},(_,f)=>Array.from({length:k},(_,x)=>buf.readFloatLE(off+f*(b.byteStride||k*4)+x*4)))
}
async function run(){
 const {chainPath}=await import(pathToFileURL(path.resolve(input)))
 const report={pitchMM:desc.pitch*data.unitMM,links:links.length-1,clips:{}}
 for(const a of g.animations){
  const tracks=g.nodes.map(()=>({}))
  const N=g.accessors[a.samplers[0].input].count
  for(const c of a.channels){
    const t=tracks[c.target.node][c.target.path]=array(a.samplers[c.sampler].output)
    assert.equal(t.length,N)
  }
  let frame=0
  const get=(i,k)=>tracks[i][k]?.[frame]||g.nodes[i][k]||(k==='rotation'?[0,0,0,1]:[0,0,0])
  function eye([name,at]){
    let v=vec(sub(at,data.joints[name][1])),i=joints.get(name)
    while(i!==joints.get('Root')){
      v=add(get(i,'translation'),rotate(get(i,'rotation'),v))
      i=parent.get(i)
    }
    return v
  }
  let worst=0,spacing=0,axis=0
  for(frame=0;frame<N;frame++){
    const start=eye(desc.start),end=eye(desc.end),span=sub(end,start),x=norm(span)
    const z=norm(cross(fall,x)),y=cross(z,x)
    const solution=chainPath(desc,Math.hypot(...span),dot(x,fall),unit)
    const centres=[]
    for(const [index,i] of links){
      const [u,v,angle]=solution.link(index)
      assert.equal(parent.get(i),joints.get('Root'))
      const target=add(start,add(mul(x,u),mul(y,v)))
      const actual=centres[index%40]=get(i,'translation')
      worst=Math.max(worst,1000*Math.hypot(...sub(target,actual)))
      const tangent=add(mul(x,Math.cos(angle)),mul(y,Math.sin(angle)))
      axis=Math.max(axis,Math.hypot(...sub(rotate(get(i,'rotation'),[1,0,0]),tangent)))
    }
    centres.push(end)
    for(let i=1;i<=40;i++)spacing=Math.max(spacing,Math.abs(1000*Math.hypot(...sub(centres[i],centres[i-1]))-report.pitchMM))
  }
  report.clips[a.name]={samples:N,peakCenterErrorMM:worst,peakPitchErrorMM:spacing,tangentVectorError:axis}
  console.log(a.name,N,worst.toExponential(3),spacing.toExponential(3),axis.toExponential(3))
 }
 fs.writeFileSync(output,JSON.stringify(report,null,2))
 for(const m of Object.values(report.clips))assert(m.peakCenterErrorMM<.002&&m.peakPitchErrorMM<.002&&m.tangentVectorError<.0001)
}
run().catch(e=>{console.error(e);process.exitCode=1})
