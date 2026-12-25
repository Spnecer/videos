// Both fittings use the original rig hierarchy and the chain solver from the
// gallery. Only the inspection frame moves. Wire profiles come from the GLBs.
import * as T from '../vendor/rig-three.js?v=6'
import {watchChain} from '../live-chain.js'

const V=()=>new T.Vector3(), Z=new T.Vector3(0,0,1)
export function studioMap(){
  const w=256,h=128,pixels=new Uint8Array(w*h*4)
  // Soft box with broad white panels and narrow flags to outline gold wire.
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const u=x/w,v=y/h
    let l=v>.48?.055:.023
    if(v>.86||(v>.42&&v<.78&&((u>.06&&u<.21)||(u>.51&&u<.71)||(u>.8&&u<.878))))l=1
    else if(v>.74&&v<.81)l=.49
    else if(v<.2)l=.18
    else if(v<.43&&v>.394||u>.35&&u<.401&&v>.42&&v<.71)l=.004
    pixels.set([255*l,248*l,239*l,255],4*(y*w+x))
  }
  const map=new T.DataTexture(pixels,w,h)
  map.mapping=T.EquirectangularReflectionMapping
  map.needsUpdate=true
  return map
}

// Vertices are ordered in radial sections round the centreline. The section
// centres give a convex, planar polygon. Count signed crossings of its disk.
export function profile(o,step){
  let wire=o.isMesh?o:null
  o.traverse(child=>{if(child.isMesh&&child.material.name.includes('Polished gold'))wire=child})
  if(!wire)throw new Error('No ring section on '+o.name)
  const pos=wire.geometry.attributes.position
  if(pos.count%step)throw new Error('Incomplete wire section on '+o.name)
  const base=[],loop=[],center=V(),normal=V(),temp=V()
  for(let i=0;i<pos.count;i+=step){
    const c=V()
    for(let j=0;j<step;j++)c.add(temp.fromBufferAttribute(pos,i+j))
    base.push(c.divideScalar(step))
    loop.push(V())
  }
  return {o,loop,center,normal,read(){
    center.set(0,0,0)
    for(let i=0;i<loop.length;i++)center.add(loop[i].copy(base[i]).applyMatrix4(wire.matrixWorld))
    center.divideScalar(loop.length)
    normal.subVectors(loop[0],center).cross(temp.subVectors(loop[1],center)).normalize()
    return this
  }}
}
const delta=V(),across=V(),toward=V(),cut=V()
export function linked(a,b){
  const n=a.normal,poly=a.loop
  let sum=0,p=b.loop.at(-1),d=n.dot(delta.subVectors(p,a.center))
  for(const q of b.loop){
    const s=n.dot(delta.subVectors(q,a.center))
    if((d<0)!==(s<0)){
      cut.lerpVectors(p,q,d/(d-s))
      let inside=true,from=poly.at(-1)
      for(const to of poly){
        const edge=across.subVectors(to,from)
        if(edge.cross(toward.subVectors(cut,from)).dot(n)<-1e-13){inside=false;break}
        from=to
      }
      if(inside)sum+=Math.sign(s-d)
    }
    p=q
    d=s
  }
  return Math.abs(sum)===1
}

export function fitting(asset,revision,env,tag){
  const scene=new T.Scene(),group=new T.Group(),figure=asset.scene,parts=[],rings=[]
  const mixer=new T.AnimationMixer(figure),follow=watchChain(T,figure)
  if(!follow)throw new Error('Anchors unavailable')
  const muted=new T.MeshStandardMaterial({color:0xcba46f,metalness:.815,roughness:.32})
  const gold=new T.MeshStandardMaterial({color:0xe9ac59,metalness:.98,roughness:.166})
  const bright=new T.MeshStandardMaterial({color:0xffce86,metalness:.979,roughness:.162})
  const sceneMaterials=new Set()
  figure.traverse(o=>{
    if(!o.userData.piece)return
    const name=o.userData.piece
    const k=name==='Jump ring'?40:o.userData.link?o.userData.link%40:-1
    const solids=[]
    o.traverse(m=>{
      if(!m.isMesh)return
      solids.push([m,m.material])
      if(sceneMaterials.has(m.material))return
      sceneMaterials.add(m.material)
      if(m.material.name.includes('Polished gold')){
        m.material.color.setHex(0xe4ab54)
        m.material.metalness=.918
        m.material.roughness=.234
      }
    })
    parts.push({o,k,name,solids})
    if(k>=0)rings[k]=profile(o,k===40?(revision==='v'?12:8):10)
  })
  if(rings.filter(Boolean).length!==41)throw new Error('Expected 41 rings')
  const lamps=[
    new T.HemisphereLight(0xfff6e5,0xd4a885,.69),
    new T.DirectionalLight(0xfff6e4,3.25),
    new T.DirectionalLight(0xffecd4,2.64),
    new T.DirectionalLight(0xfffefa,.67)
  ]
  lamps[1].position.set(-3.2,5.75,3.12)
  lamps[2].position.set(1.43,2.76,-4.36)
  lamps[3].position.set(2.3,-1.7,3.4)
  scene.add(group,...lamps)
  scene.environment=env
  scene.environmentIntensity=1.15
  group.add(figure)
  const basis=figure.matrix.clone(),arc=V(),t=V(),up=V(),mid=V(),bounds=new T.Box3()
  let prevMode=null,clipName='',action
  function display(pair,solo){
    for(const {o,k,name,solids} of parts){
      const near=k===pair||k===pair+1
      o.visible=pair===-1||k!==-1&&(near||!solo&&k>=pair-2&&k<=pair+3)
        ||!solo&&pair===39&&name==='Pocket watch'
      for(const [mesh,mat] of solids){
        const wire=k>0&&k<40||mat.name.includes('Polished gold')
        mesh.material=pair<0||k<0||!wire?mat:near?(pair===k?gold:bright):muted
      }
    }
  }
  function prepare(motion,seconds,pair,solo){
    if(clipName!==motion){
      mixer.stopAllAction()
      const clip=asset.animations.find(c=>c.name===motion)
      action=mixer.clipAction(clip).reset()
      action.clampWhenFinished=true
      action.repetitions=1
      action.play()
      clipName=motion
    }
    group.position.set(0,0,0)
    group.quaternion.identity()
    // Finishing a clamped clip pauses it. Allow scrubbing back from its last frame.
    if(action.paused||!action.enabled)action.reset().play()
    mixer.setTime(seconds)
    follow()
    group.updateMatrixWorld(true)
    if(prevMode!==pair+'/'+solo){
      display(pair,solo)
      prevMode=pair+'/'+solo
    }
    let status,kind
    if(pair<0){
      bounds.makeEmpty()
      for(const part of parts)bounds.expandByObject(part.o)
      for(const ring of rings)ring.read()
      let ok=0
      for(let i=0;i<40;i++)if(linked(rings[i],rings[i+1]))ok++
      status=ok+' / 40 threaded'
      kind=ok===40?'good':'open'
    }else{
      const a=rings[pair].read(),b=rings[pair+1].read()
      const threaded=linked(a,b)
      status=threaded?'Threaded':'Unthreaded'
      kind=threaded?'good':'open'
      mid.lerpVectors(a.center,b.center,.5)
      t.subVectors(b.center,a.center).normalize()
      arc.copy(Z).transformDirection(rings[1].o.matrixWorld)
      up.crossVectors(arc,t).normalize()
      arc.crossVectors(t,up).normalize()
      group.quaternion.setFromRotationMatrix(basis.makeBasis(t,up,arc)).invert()
      group.position.copy(mid).negate().applyQuaternion(group.quaternion)
    }
    if(tag.textContent!==status){
      tag.textContent=status
      tag.dataset.state=kind
    }
  }
  return {scene,prepare,bounds,center(c){group.position.copy(c).negate()}}
}
