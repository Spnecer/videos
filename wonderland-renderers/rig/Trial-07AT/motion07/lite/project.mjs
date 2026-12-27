// Small, unlit software coverage test using Three's original skinning code.
// Compare the projected foreground and separate face and hand masks.
// This does not evaluate shading, transparency or a device's WebGL speed.
import {readFileSync,writeFileSync} from 'node:fs'
import {join} from 'node:path'
import {existsSync} from 'node:fs'
const root=new URL('../../../../',import.meta.url)
const pub=existsSync(new URL('wonderland-gallery/public/vendor/rig-three.js',root))?'wonderland-gallery/public/':'../docs/wonderland/models/'
const T=await import(new URL(pub+'vendor/rig-three.js',root))
import {alice,rabbit,out} from './reduce.mjs'
const W=1280,H=1152,pxPerM=625
const samples=[['portrait',97,0],['count',65,35],['balance',73,0],['watch',73,90]]
const loader=new T.GLTFLoader()
async function actor(file){
  const b=readFileSync(file)
  const {scene,animations}=await loader.parseAsync(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),'')
  const mixer=new T.AnimationMixer(scene)
  return {scene,animations,mixer}
}
function triangle(mask,tag,x0,y0,x1,y1,x2,y2){
  const a=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),b=Math.min(W-1,Math.floor(Math.max(x0,x1,x2)))
  const c=Math.max(0,Math.ceil(Math.min(y0,y1,y2))),d=Math.min(H-1,Math.floor(Math.max(y0,y1,y2)))
  if(a>b||c>d)return
  const ax=y1-y0,ay=x0-x1,bx=y2-y1,by=x1-x2,cx=y0-y2,cy=x2-x0
  const det=ax*(x2-x0)+ay*(y2-y0)
  if(Math.abs(det)<1e-10)return
  const sign=det<0?-1:1
  for(let y=c;y<=d;y++){
    const u=ay*(y-y0),v=by*(y-y1),w=cy*(y-y2)
    for(let x=a;x<=b;x++)if((ax*(x-x0)+u)*sign>=0 &&
      (bx*(x-x1)+v)*sign>=0 && (cx*(x-x2)+w)*sign>=0)mask[y*W+x]|=tag
  }
}
function project({scene,mixer,animations},clip,frame,yaw,isRabbit){
  mixer.stopAllAction()
  mixer.clipAction(animations.find(a=>a.name===clip)).play()
  mixer.setTime((frame-1)/24)
  scene.updateMatrixWorld(true)
  const mask=new Uint8Array(W*H),v=new T.Vector3(),a=Math.cos(yaw*Math.PI/180),b=Math.sin(yaw*Math.PI/180)
  scene.traverse(o=>{
    if(!o.isMesh)return
    let node=o
    while(!node.userData.piece&&node.parent)node=node.parent
    const {layer,category}=node.userData
    if(isRabbit&&layer==='Props'&&!['watch','portrait','count'].includes(clip))return
    const tag=1|(['Head','Eyes','Ears'].includes(category)?2:['Hands','Nails'].includes(category)?4:0)|
      ({Hair:8,Blouse:16,Skirt:32,Boots:64}[layer]||128)
    const n=o.geometry.attributes.position.count,idx=o.geometry.index.array
    const x=new Float64Array(n),y=new Float64Array(n)
    for(let i=0;i<n;++i){
      o.getVertexPosition(i,v).applyMatrix4(o.matrixWorld)
      x[i]=W*.5+(a*v.x+b*v.z)*pxPerM
      y[i]=H-90-v.y*pxPerM
    }
    for(let i=0;i<idx.length;i+=3){
      const p=idx[i],q=idx[i+1],r=idx[i+2]
      triangle(mask,tag,x[p],y[p],x[q],y[q],x[r],y[r])
    }
  })
  return mask
}
function nearest(mask,i,tag){
  for(let radius=1;radius<=12;radius++){
    for(let y=-radius;y<=radius;y++)for(let x=-radius;x<=radius;x++){
      if(mask[i+y*W+x]&tag)return radius
    }
  }
  return 13
}
function score(reference,variant,tag) {
  let union=0,both=0,worst=0,overOne=0
  const deviations={}
  for(let i=0;i<reference.length;i++){
    const a=reference[i]&tag,b=variant[i]&tag
    if(!a&&!b)continue
    ++union
    if(a&&b){++both;continue}
    const distance=nearest(a?variant:reference,i,tag)
    worst=Math.max(worst,distance)
    if(distance>1) {
      ++overOne
      const layer=(a?reference:variant)[i]
      const key=layer&8?'hair':layer&16?'blouse':layer&32?'skirt':layer&64?'boots':'other'
      deviations[key]=(deviations[key]||0)+1
    }
  }
  return {intersectionOverUnion:+(both/union).toFixed(6),differentPixels:union-both,
    union,overOnePx:overOne,maxChebyshevPx:worst,deviations}
}
async function compare(name,file) {
  const src=await actor(file),dst=await actor(join(out,name+'.glb'))
  const results=[]
  for(const [clip,frame,yaw] of samples) {
    const source=project(src,clip,frame,yaw,name==='Rabbit')
    const low=project(dst,clip,frame,yaw,name==='Rabbit')
    const info={clip,frame,yaw,actor:score(source,low,1),face:score(source,low,2),hands:score(source,low,4)}
    console.log(name,clip,frame,info.actor.intersectionOverUnion,info.actor.maxChebyshevPx,info.face.intersectionOverUnion,info.hands.intersectionOverUnion,info.actor.deviations)
    results.push(info)
  }
  return results
}
const report={W,H,pxPerM,coverage:'Orthographic geometric masks at pixel centres. No materials, transparency, or antialiasing.',
  Alice:await compare('Alice',alice),Rabbit:await compare('Rabbit',rabbit)}
writeFileSync(join(out,'projection.json'),JSON.stringify(report,null,2))
