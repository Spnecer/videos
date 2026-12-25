// Follow both moving anchor frames after AnimationMixer interpolation.
// Inputs are the joint hierarchy and the rest offsets embedded in the Rabbit GLB.
import {chainPath} from './rig/chain.js?edition=7y'

export function watchChain(T,figure,subset=false){
  const joints=new Map(),links=[]
  figure.traverse(o=>{
    if(o.userData.joint)joints.set(o.userData.joint,o)
    if(o.userData.link)links.push(o)
  })
  const spec=joints.get('Watch')?.userData.suspension,root=joints.get('Root')
  if(!spec||!root||!links.length||(!subset&&links.length!==spec.intervals+(spec.takeup?.swivel?1:0)))return null
  const vec=()=>new T.Vector3(),basis=figure.matrix.clone()
  const fall=vec().fromArray(spec.gravity).normalize()
  const origin=vec(),x=vec(),y=vec(),z=vec(),tangent=vec(),normal=vec(),lateral=vec()
  function anchor(target,ref){
    // Solve inside Root. The stage can be translated, scaled or rotated independently.
    target.fromArray(ref[1])
    for(let o=joints.get(ref[0]);o&&o!==root;o=o.parent)
      target.multiply(o.scale).applyQuaternion(o.quaternion).add(o.position)
    return target
  }
  return ()=>{
    anchor(origin,spec.a)
    anchor(x,spec.b).sub(origin)
    const span=x.length()
    if(span<1e-8)x.set(1,0,0)
    else x.multiplyScalar(1/span)
    z.crossVectors(fall,x)
    if(z.lengthSq()<1e-14)z.set(1,0,0).cross(x)
    z.normalize()
    y.crossVectors(z,x)
    const path=chainPath(spec,span,x.dot(fall),spec.unit)
    for(const o of links){
      const [u,v,a,w=0,b=0]=path.link(o.userData.link),s=Math.sin(a),c=Math.cos(a)
      o.position.copy(origin).addScaledVector(x,u).addScaledVector(y,v).addScaledVector(z,w)
      tangent.copy(x).multiplyScalar(c).addScaledVector(y,s)
      normal.copy(y).multiplyScalar(c).addScaledVector(x,-s)
      lateral.copy(z).multiplyScalar(Math.cos(b)).addScaledVector(tangent,-Math.sin(b))
      tangent.multiplyScalar(Math.cos(b)).addScaledVector(z,Math.sin(b))
      o.quaternion.setFromRotationMatrix(basis.makeBasis(tangent,normal,lateral))
    }
    return span-spec.unit*spec.pitch*spec.intervals
  }
}
