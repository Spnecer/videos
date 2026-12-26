// Play just the selected meshes on the animation already in their GLB.
// A moving parent may be far outside the piece itself. Measure in the space
// of the display cradle, leaving the bone hierarchy and bind matrices alone.
export function showPiece(T,asset,spec,node,stand,pivot,disposeSkins,suspend){
  const cradle=new T.Group()
  pivot.add(cradle)
  cradle.add(node)
  const mixer=new T.AnimationMixer(node)
  const actions=new Map(asset.animations.map(a=>[a.name,mixer.clipAction(a)]))
  const sample=[],point=new T.Vector3(),v=new T.Vector3(),centre=new T.Vector3()
  const bounds=new T.Box3(),inverse=cradle.matrix.clone(),m=inverse.clone()
  node.rotation.y=/hair-clip/.test(spec.item)?.85:/spectacles|timepiece|chain/.test(spec.item)?.23:-.28
  node.updateMatrixWorld(true)
  const meshes=[]
  node.traverseVisible(o=>{if(o.isMesh)meshes.push(o)})
  if(!meshes.length)throw Error('Nothing to display.')
  // Exclude the hidden rest of the cast when framing a comparison.
  for(const ob of meshes)bounds.expandByObject(ob,true)
  const rest=bounds.clone(),restCentre=rest.getCenter(new T.Vector3()),drift=new T.Vector3()
  const size=new T.Vector3(1,1,.28)
  for(const ob of meshes){
    if(ob.isSkinnedMesh)ob.frustumCulled=false
    const n=ob.geometry.attributes.position.count
    sample.push([ob,n,Math.max(1,Math.floor(n/Math.max(16,3100/meshes.length)))])
  }
  function measure(){
    stand.updateMatrixWorld(true)
    inverse.copy(cradle.matrixWorld).invert()
    bounds.makeEmpty()
    for(const [ob,n,step] of sample){
      m.multiplyMatrices(inverse,ob.matrixWorld)
      for(let i=0;i<n;i+=step)bounds.expandByPoint(ob.getVertexPosition(i,point).applyMatrix4(m))
    }
    return bounds
  }
  const span=b=>Math.max(.00002,...b.getSize(v).toArray())
  const scales=new Map()
  let active,frame=1,duration=8,scale=1,preferred=1,tick=0
  function evaluate(t){
    mixer.setTime(t)
    if(suspend)suspend()
    return measure()
  }
  function pose(t){
    tick=t
    const pos=t%duration
    frame=1+Math.round(pos*24)
    if(active) {
      evaluate(pos).getCenter(centre)
      // Keep a hint of translation while following very small moving objects.
      drift.copy(restCentre).sub(centre).multiplyScalar(.64).clampLength(0,.068/scale)
      centre.add(drift)
    }else{
      rest.getCenter(centre)
      pivot.rotation.y=pos*2*Math.PI/duration
    }
    cradle.position.copy(centre).multiplyScalar(-1)
    cradle.position.y+=.5/scale
  }
  function begin(next){
    const k=next||spec.motion||'turntable'
    mixer.stopAllAction()
    active=actions.get(k)
    duration=active?.getClip().duration||8
    pivot.rotation.y=0
    if(active)active.reset().play()
    // A constant scale avoids pumping as a coat folds or a wrist rotates.
    if(!scales.has(k)){
      let d=span(rest)
      if(active)for(let q=0;q<19;q++)d=Math.max(d,span(evaluate(q*duration/19)))
      if(!active){
        const {x,z}=rest.getSize(v)
        d=Math.max(d,Math.hypot(x,z)*.98)
      }
      scales.set(k,(active ? .889 : 1.01)/d)
    }
    scale=preferred=scales.get(k)
    pivot.scale.setScalar(scale)
    pose(0)
  }
  return {stand,pivot,size,contacts:[],begin,animate:(mode,t)=>pose(t),defaultMotion:spec.motion,
    partScale:()=>preferred,
    matchScale(value){
      if(!Number.isFinite(value)||value<=0||Math.abs(scale-value)<1e-8)return
      scale=value
      pivot.scale.setScalar(scale)
      pose(tick)
    },
    progress:()=>[frame,1+Math.round(duration*24)],
    dispose(){
      mixer.stopAllAction()
      mixer.uncacheRoot(node)
      disposeSkins()
    }}
}
