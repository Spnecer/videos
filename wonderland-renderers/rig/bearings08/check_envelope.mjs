/** Check the position of rigid engineering surfaces inside the animated puppet.
 * node check_envelope.mjs ACTOR.glb CAD_FOLDER REPORT.json [stride=1] [native|mirrored] [regex] [group.json] [rise.json|-] [fitted.json]
 *
 * Append a route file after the fitted take to sample strand radii
 * instead of bones. The final optional argument selects 1 (coarse) or
 * 2 (all 19 stations with 12 rim points). The circular sample ring uses
 * a pose-aligned orthogonal reference, independent of vertex roll.
 * Checks the union of the outer skin shells. Hands, feet and face deliberately
 * overlap the body. Winding is measured separately for each closed piece,
 * before measuring any exterior vertex against the nearest skin triangle.
 * Unit is mm. Tests sampled mesh vertices at pose keys, not swept volumes.
 * The native option uses the raw FreeCAD mesh on the right, instead of the
 * mirrored left tessellation used by the Blender and glTF visual models.
 */
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const [actor,cad,destination,sampling='1',format='mirrored',selector='']=process.argv.slice(2)
const stride=Number(sampling)
assert(Number.isInteger(stride)&&stride>0)
assert(['mirrored','native'].includes(format))
const glb=readFileSync(actor),cadFile=readFileSync(cad+'/bones.json')
const hashes=[glb,cadFile].map(v=>createHash('sha256').update(v).digest('hex'))
const shapes=JSON.parse(cadFile)
const byName=new Map(shapes.map(x=>[x.name,x]))
const routeFile=process.argv[11]
const accept=name=>!selector||new RegExp(selector,'i').test(name)
const parts=routeFile?[]:shapes.filter(p=>accept(p.name))
assert(routeFile||parts.length>0)
if(format==='mirrored')for(const p of parts){
  if(p.name.endsWith('.R')){
    const l=byName.get(p.name.slice(0,-2)+'.L')
    p.points=l.points.map(([x,f,z])=>[-x,f,z])
  }
}

const stop=20+glb.readUInt32LE(12), g=JSON.parse(glb.subarray(20,stop))
const I=[1,0,0,0,0,1,0,0,0,0,1,0]
function ac(i) {
  const a=g.accessors[i],b=g.bufferViews[a.bufferView],n={VEC3:3,VEC4:4,SCALAR:1,MAT4:16}[a.type]
  assert(!b.byteStride&&!a.sparse)
  const cls={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
  return new cls(glb.buffer,glb.byteOffset+stop+8+(b.byteOffset||0)+(a.byteOffset||0),n*a.count)
}
function compose(a,b) {
  let m=[]
  for(let i=0;i<12;i+=4)for(let j=0;j<4;j++)m[i+j]=a[i]*b[j]+a[i+1]*b[4+j]+a[i+2]*b[8+j]+(j===3?a[i+3]:0)
  return m
}
function matrix(t=[0,0,0],q=[0,0,0,1]) {
  const k=Math.hypot(...q),x=q[0]/k,y=q[1]/k,z=q[2]/k,w=q[3]/k
  return [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),t[0],
           2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),t[1],
           2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),t[2]]
}
const indices=g.skins[0].joints,ibm=ac(g.skins[0].inverseBindMatrices)
const inverse=indices.map((_,i)=>[0,4,8,12,1,5,9,13,2,6,10,14].map(j=>ibm[i*16+j]))

const clips=g.animations.map(clip=>{
  const tracks=clip.channels.map(c=>{
    const s=clip.samplers[c.sampler],times=ac(s.input)
    assert(s.interpolation==='LINEAR'&&times.every((t,i)=>Math.abs(t-i*times[1])<1e-6))
    assert(['translation','rotation'].includes(c.target.path))
    return {...c.target,values:ac(s.output),size:c.target.path==='rotation'?4:3,count:times.length}
  })
  const count=tracks[0].count
  assert(tracks.every(t=>t.count===count))
  return {name:clip.name,count,tracks}
})
function frame(i,tracks=[]){
  const local=g.nodes.map(({translation,rotation})=>({translation,rotation}))
  for(const {node,path,values,size} of tracks)local[node][path]=values.subarray(i*size,(i+1)*size)
  const world=[]
  function visit(index,parent){
    const n=g.nodes[index],{translation,rotation}=local[index]
    assert(!n.matrix&&!n.scale)
    world[index]=compose(parent,matrix(translation,rotation))
    for(const k of n.children||[])visit(k,world[index])
  }
  for(const node of g.scenes[0].nodes)visit(node,I)
  return {world,skin:indices.map((k,i)=>compose(world[k],inverse[i]))}
}

const target=new Set(['Body','Face','Ear.R','Ear.L','Hand.R','Hand.L','Foot.R','Foot.L','Eye.R','Eye.L','Mouth'])
const layers=[]
const bones=indices.map(k=>g.nodes[k].name)
// Optional poses for the two travelling exercises and the planted toe rise.
// The GLB skin is left unchanged. Construct only channel rotations from the
// authored joint angles, using the same design-to-glTF change of basis.
function appendClips(library,risePath){
  const rig=JSON.parse(readFileSync(actor.replace(/\.glb$/,'.json')))
  const extra=JSON.parse(readFileSync(library))
  if(risePath&&risePath!=='-')extra.rise=JSON.parse(readFileSync(risePath))
  if(process.argv[10]){
    const fit=JSON.parse(readFileSync(process.argv[10]))
    extra.fitted=fit.suspension||fit
    assert(Array.isArray(extra.fitted.poses))
  }
  function mul([x,y,z,w],[a,b,c,d]){
    return [w*a+x*d+y*c-z*b,w*b+y*d+z*a-x*c,w*c+z*d+x*b-y*a,w*d-x*a-y*b-z*c]
  }
  function rotation(name,pose){
    let scale=1
    if(name.startsWith('HalfRoll.')){name='Radius'+name.slice(-2);scale=.5}
    let q=[0,0,0,1]
    for(const [j,[,axis,lo,hi]] of (rig.controls[name]||[]).entries()){
      const a=scale*Math.min(hi,Math.max(lo,pose[name]?.[j]??0))*Math.PI/360
      const m=-Math.sin(a)/Math.hypot(...axis)
      q=mul(q,[m*axis[0],m*axis[2],m*axis[1],Math.cos(a)])
    }
    return q
  }
  // Check the signs and order at several keys of every original clip.
  for(const clip of clips){
    const src=rig.motionsData[clip.name]
    if(!src)continue
    for(const {node,path,values} of clip.tracks)if(path==='rotation'){
      for(let i=0;i<clip.count;i+=19){
        const q=rotation(g.nodes[node].name,src[i])
        const dot=q.reduce((s,v,j)=>s+v*values[4*i+j],0)
        assert(Math.abs(Math.abs(dot)-1)<1.e-6,clip.name+' joint '+g.nodes[node].name)
      }
    }
  }
  for(const name of ['steps','drill','rise','suspension','fitted']){
    const entry=extra[name]
    if(!entry||clips.some(c=>c.name===name))continue
    const count=entry.poses.length
    const tracks=indices.map(node=>({node,path:'rotation',size:4,count,
      values:Float64Array.from(entry.poses.flatMap(p=>rotation(g.nodes[node].name,p)))}))
    tracks.push({node:indices[bones.indexOf('Root')],path:'translation',size:3,count,
      values:Float64Array.from(entry.poses.flatMap(({shift:[x,f,z]})=>[x*.00175,z*.00175,f*.00175]))})
    clips.push({name,count,tracks})
  }
}
if(process.argv[8])appendClips(process.argv[8],process.argv[9])
const P=new Float64Array(2000000)
let allocated=0
function deform(m){
 for(const {node,src,jid,w,offset} of layers){
  for(let i=0,t=0;i<src.length;i+=3,t+=4){
    const a=src[i],b=src[i+1],c=src[i+2]
    let x=0,y=0,z=0
    for(let j=t;j<t+(w?4:1);j++){
     const v=w?w[j]:1
     if(!v)continue
     const M=w?m.skin[jid[j]]:m.world[node]
     x+=v*(M[0]*a+M[1]*b+M[2]*c+M[3])
     y+=v*(M[4]*a+M[5]*b+M[6]*c+M[7])
     z+=v*(M[8]*a+M[9]*b+M[10]*c+M[11])
    }
    P[offset+i]=x*1000;P[offset+i+1]=y*1000;P[offset+i+2]=z*1000
  }
 }
}
for(let node=0;node<g.nodes.length;node++){
  const n=g.nodes[node],key=n.extras?.piece
  if(!target.has(key))continue
  for(const [part,p] of g.meshes[n.mesh].primitives.entries()){
    const a=p.attributes,src=ac(a.POSITION),tri=ac(p.indices)
    const jid=n.skin===0?ac(a.JOINTS_0):null,w=jid?ac(a.WEIGHTS_0):null
    const offset=allocated;allocated+=src.length;assert(allocated<P.length); layers.push({node,src,offset,jid,w,key,part,tri})
  }
}

function triangle(t){
  const {a,b,c}=t
  t.x=Math.min(a[0],b[0],c[0]);t.X=Math.max(a[0],b[0],c[0])
  t.y=Math.min(a[1],b[1],c[1]);t.Y=Math.max(a[1],b[1],c[1])
  t.z=Math.min(a[2],b[2],c[2]);t.Z=Math.max(a[2],b[2],c[2])
}
function bound(a,b) {
  const x=Math.max(0,a.x-b.X,b.x-a.X),y=Math.max(0,a.y-b.Y,b.y-a.Y),z=Math.max(0,a.z-b.Z,b.z-a.Z)
  return x*x+y*y+z*z
}
const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]]
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
function segPoint(v,d,t){const x=v[0]-t*d[0],y=v[1]-t*d[1],z=v[2]-t*d[2];return x*x+y*y+z*z}
function pt(p,a,b,c) {
  const ab=sub(b,a),ac=sub(c,a),ap=sub(p,a)
  const d1=dot(ab,ap),d2=dot(ac,ap)
  if(d1<=0&&d2<=0)return dot(ap,ap)
  const bp=sub(p,b),d3=dot(ab,bp),d4=dot(ac,bp)
  if(d3>=0&&d4<=d3)return dot(bp,bp)
  if(d1>=0&&d3<=0&&d1*d4<=d3*d2&&d1>d3)return segPoint(ap,ab,d1/(d1-d3))
  const cp=sub(p,c),d5=dot(ab,cp),d6=dot(ac,cp)
  if(d6>=0&&d5<=d6)return dot(cp,cp)
  if(d2>=0&&d6<=0&&d5*d2<=d1*d6&&d2>d6)return segPoint(ap,ac,d2/(d2-d6))
  if(d4>=d3&&d5>=d6&&d3*d6<=d5*d4&&d4-d3+d5>d6)return segPoint(bp,sub(c,b),(d4-d3)/(d4-d3+d5-d6))
  const n=cross(ab,ac),q=dot(n,n)
  return q>1e-22?dot(n,ap)**2/q:Math.min(dot(ap,ap),dot(bp,bp),dot(cp,cp))
}
const store=new Map()
for(const l of layers){
 if(/^(Mouth|Eye)/.test(l.key))continue
 if(!store.has(l.key))store.set(l.key,[])
 const list=store.get(l.key)
 for(let i=0;i<l.tri.length;i+=3)list.push({a:l.offset+3*l.tri[i],b:l.offset+3*l.tri[i+1],c:l.offset+3*l.tri[i+2],key:l.key,part:l.part,idx:i/3,seen:0,tri:null})
}
const rootKeys=new Set(store.keys())
let id=0
deform(frame(-1))
const leaves=[],parents=[],indexlist=[]
function build(ts){
 const L={x:1e6,y:1e6,z:1e6,X:-1e6,Y:-1e6,Z:-1e6,count:ts.length,left:null,right:null,start:0,end:0,ts:null}
 if(ts.length<=12){
   L.ts=ts
   const ids=new Set()
   for(const t of ts){ids.add(t.a);ids.add(t.b);ids.add(t.c)}
   L.start=indexlist.length
   for(const i of ids)indexlist.push(i)
   L.end=indexlist.length
   leaves.push(L)
 }else{
   const lo=[1e6,1e6,1e6],hi=[-1e6,-1e6,-1e6]
   for(const t of ts)for(let k=0;k<3;k++){
     const v=P[t.a+k]+P[t.b+k]+P[t.c+k]
     if(lo[k]>v)lo[k]=v
     if(hi[k]<v)hi[k]=v
   }
   const d=lo.map((v,k)=>hi[k]-v),k=d.indexOf(Math.max(...d))
   const t0=[],t1=[],mid=(lo[k]+hi[k])*.5
   for(const t of ts)(P[t.a+k]+P[t.b+k]+P[t.c+k]<mid?t0:t1).push(t)
   const bad=!t0.length||!t1.length
   L.left=build(bad?ts.slice(0,ts.length>>1):t0)
   L.right=build(bad?ts.slice(ts.length>>1):t1)
   parents.push(L)
 }
 return L
}
const trees=Object.fromEntries([...rootKeys].map(k=>[k,build(store.get(k))]))
const idx=new Uint32Array(indexlist)
function refit(){
 id++
 for(const t of leaves){
  let x=1e6,y=1e6,z=1e6,X=-1e6,Y=-1e6,Z=-1e6
  for(let i=t.start;i<t.end;i++){
   const j=idx[i],a=P[j],b=P[j+1],c=P[j+2]
   x=Math.min(x,a);y=Math.min(y,b);z=Math.min(z,c)
   X=Math.max(X,a);Y=Math.max(Y,b);Z=Math.max(Z,c)
  }
  t.x=x;t.y=y;t.z=z;t.X=X;t.Y=Y;t.Z=Z
 }
 for(const t of parents){
  const a=t.left,b=t.right
  t.x=Math.min(a.x,b.x);t.y=Math.min(a.y,b.y);t.z=Math.min(a.z,b.z)
  t.X=Math.max(a.X,b.X);t.Y=Math.max(a.Y,b.Y);t.Z=Math.max(a.Z,b.Z)
 }
}
function current(t){
 if(t.seen===id)return t.tri
 t.seen=id
 const r=t.tri??=( {a:[0,0,0],b:[0,0,0],c:[0,0,0],x:0,y:0,z:0,X:0,Y:0,Z:0} )
 for(let i=0;i<3;i++){r.a[i]=P[t.a+i];r.b[i]=P[t.b+i];r.c[i]=P[t.c+i]}
 triangle(r)
 return r
}
function nearest(p,t,best){
 if(bound(p,t)>=best.q)return
 if(!t.ts){
  const first=bound(p,t.left)<bound(p,t.right)
  nearest(p,first?t.left:t.right,best)
  nearest(p,first?t.right:t.left,best)
  return
 }
 for(const v of t.ts){
  const u=current(v)
  if(bound(p,u)>=best.q)continue
  const gap=pt(p.a,u.a,u.b,u.c)
  if(gap<best.q){best.q=gap;best.t=v}
 }
}

const values=Object.values(trees)
function wind(x,y,z,t){
 if(t.Z<z||x<t.x||x>t.X||y<t.y||y>t.Y)return 0
 if(!t.ts)return wind(x,y,z,t.left)+wind(x,y,z,t.right)
 let n=0
 for(const w of t.ts){
   const a=P[w.a],b=P[w.a+1],c=P[w.a+2],p=P[w.b],r=P[w.b+1],s=P[w.b+2],h=P[w.c],i=P[w.c+1],j=P[w.c+2]
   if(x<Math.min(a,p,h)||x>Math.max(a,p,h)||y<Math.min(b,r,i)||y>Math.max(b,r,i)||z>Math.max(c,s,j))continue
   const D=(p-a)*(i-b)-(r-b)*(h-a)
   if(Math.abs(D)<1e-14)continue
   const u=((x-a)*(i-b)-(y-b)*(h-a))/D,v=((p-a)*(y-b)-(r-b)*(x-a))/D
   if(u>=0&&v>=0&&u+v<=1&&z<c+u*(s-c)+v*(j-c))n+=D>0?1:-1
 }
 return n
}
const round=x=>+x.toFixed(5),measure=(x,y,z,tree)=>{
 const p={a:[x,y,z],x,y,z,X:x,Y:y,Z:z},out={q:1e12}
 if(tree)nearest(p,tree,out);else for(const v of values)nearest(p,v,out)
 return out
}
function outside(x,y,z){
 for(const t of values){
  if(x<t.x||x>t.X||y<t.y||y>t.Y||z>t.Z||z<t.z)continue
  if(wind(x+1.23e-8,y-6.64e-9,z,t))return false
 }
 return true
}

const report={hashes,format,stride,parts:parts.length,vertices:parts.reduce((s,p)=>s+p.points.length,0),
  clips:{},worst:{},testFrames:0,failedFrames:0}
for(const p of parts){
  p.index=bones.indexOf(p.joint)
  assert(p.index>=0,p.name+' does not have a matching joint')
}
import {tissueSampler} from './sample_tissue.mjs'
let sampler
if(routeFile){
  sampler=tissueSampler(routeFile,readFileSync,bones,accept)
  report.routes=sampler.names
  report.precision=Number(process.argv[12]||1)
  report.samples=0
  report.routeDigest=createHash('sha256').update(readFileSync(routeFile)).digest('hex')
}
function inspect(m){
 deform(m);refit()
 const batch={}
 if(sampler){
   sampler.sample(m,(x,y,z,name,line,station,rim,radius)=>{
     report.samples++
     if(!outside(x,y,z))return
     const a=measure(x,y,z),q=Math.sqrt(a.q)
     if(q<.0005)return
     if(!batch[name])batch[name]={n:0,axis:0,d:0}
     const b=batch[name]
     ++b.n
     if(rim<0)++b.axis
     if(q>b.d)Object.assign(b,{d:round(q),line,station,rim,radius:round(radius),w:[x,y,z].map(round),next:a.t.key})
   },report.precision)
   return batch
 }
 for(const p of parts){
  const A=m.skin[p.index]
  let n=0,d=0,w,outIdx=0
  for(let i=0;i<p.points.length;i++){
    const [u,v,h]=p.points[i]
    const x=(A[0]*u+A[1]*h+A[2]*v)*1.75+1000*A[3]
    const y=(A[4]*u+A[5]*h+A[6]*v)*1.75+1000*A[7]
    const z=(A[8]*u+A[9]*h+A[10]*v)*1.75+1000*A[11]
    if(!outside(x,y,z))continue
    const a=measure(x,y,z),q=Math.sqrt(a.q)
    if(q<.0005)continue
    n++
    if(q>d){w={w:[x,y,z].map(round),next:a.t.key,id:i,tri:[a.t.part,a.t.idx],raw:p.points[i]};d=q}
  }
  if(n)batch[p.name]={d:round(d),n,total:p.points.length,j:p.joint,...w}
 }
 return batch
}
const start=performance.now()
for(const clip of [{name:'neutral',count:1,tracks:[]},...clips]){
 const summary=report.clips[clip.name]={tested:0,failures:0,worst:{}}
 for(let i=0;i<clip.count;i+=stride){
   const f=clip.name==='neutral'?0:i+1
   const batch=inspect(frame(i,clip.tracks))
   summary.tested++;report.testFrames++
   if(Object.keys(batch).length){summary.failures++;report.failedFrames++}
   for(const [name,row] of Object.entries(batch)){
     for(const result of [summary.worst,report.worst]){
       if(!result[name]||result[name].d<row.d)result[name]={...row,clip:clip.name,frame:f}
     }
   }
 }
 console.log(clip.name,summary.failures,'of',summary.tested,'ms',Math.round(performance.now()-start),
   Object.entries(summary.worst).map(([k,v])=>k+':'+v.d+'@'+v.frame).join(' '))
 writeFileSync(destination,JSON.stringify(report,null,2))
}
console.log('Envelope',report.testFrames,report.failedFrames,report.parts,report.vertices)
if(report.failedFrames)process.exitCode=2
