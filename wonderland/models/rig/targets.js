// Joint-limited inverse kinematics. The target moves in the selected view
// plane. Only rotation channels are returned. Bind transforms, link lengths,
// skin weights and the source clip all stay intact.
import {Vector3,Quaternion} from '../vendor/rig-three.js'
const vector=()=>new Vector3()
const rotation=()=>new Quaternion()
const rad=Math.PI/180
const clamp=(a,b,c)=>Math.min(c,Math.max(b,a))
function solveSymmetric(matrix,v){
  const [a,b,c,d,e,f]=matrix
  const p=d*f-e*e,q=c*e-b*f,r=b*e-c*d,s=a*f-c*c,t=b*c-a*e,u=a*d-b*b
  const det=a*p+b*q+c*r
  if(!(det>1e-22))return vector()
  return vector().set(p*v.x+q*v.y+r*v.z,q*v.x+s*v.y+t*v.z,r*v.x+t*v.y+u*v.z).multiplyScalar(1/det)
}
export function reach(chain,base,orientation,target,pose,ankle=false){
  const controls=[],joints=chain.map((part,index)=>{
    const start=(pose[part.key]||[]).slice()
    const channels=part.channels.map((axis,i)=>{
      const item={...axis,angle:clamp(start[i]||0,axis.min,axis.max),n:vector(),d:vector(),weight:index===1?1.31:i===2?.37:1}
      if(index<2)controls.push(item)
      return item
    })
    return {...part,channels,origin:vector()}
  })
  const at=vector(),q=rotation(),r=rotation(),goal=vector()
  function forward(){
    at.copy(base)
    q.copy(orientation)
    for(const joint of joints){
      joint.origin.copy(at)
      for(const ctrl of joint.channels){
        ctrl.n.copy(ctrl.axis).applyQuaternion(q)
        q.multiply(r.setFromAxisAngle(ctrl.axis,ctrl.angle*rad))
      }
      at.add(goal.copy(joint.offset).applyQuaternion(q))
    }
    return target.distanceTo(at)
  }
  let best=forward(),answer=controls.map(c=>c.angle)
  // Seed the hinge when the extended arm or knee has a singular Jacobian.
  const hinge=joints[1].channels[0]
  if(hinge.angle<4&&base.distanceTo(target)+.001<at.distanceTo(base))hinge.angle=9
  let damping=.013
  for(let n=0;n<16;n++){
    const error=forward()
    if(error<best){
      best=error
      answer=controls.map(c=>c.angle)
    }
    if(best<.00022)break
    const l=damping*damping,H=[l,0,0,l,0,l]
    for(const part of joints.slice(0,2))for(const ctrl of part.channels){
      const {x,y,z}=ctrl.d.crossVectors(ctrl.n,goal.copy(at).sub(part.origin))
      const w=ctrl.weight
      H[0]+=w*x*x;H[1]+=w*x*y;H[2]+=w*x*z;H[3]+=w*y*y;H[4]+=w*y*z;H[5]+=w*z*z
    }
    const linear=solveSymmetric(H,goal.copy(target).sub(at))
    const dq=controls.map(c=>c.weight*c.d.dot(linear)/rad)
    let factor=Math.min(1,13/Math.max(.001,...dq.map(Math.abs)))
    const before=controls.map(c=>c.angle)
    let ok=false
    for(let b=0;b<4;b++){
      controls.forEach((c,i)=>c.angle=clamp(before[i]+factor*dq[i],c.min,c.max))
      if(forward()<error-1e-7){ok=true;break}
      factor*=.4
    }
    if(ok)damping=Math.max(.006,damping*.78)
    else{
      controls.forEach((c,i)=>c.angle=before[i])
      damping*=3.1
      if(damping>.42)break
    }
  }
  if(forward()<best){best=target.distanceTo(at);answer=controls.map(c=>c.angle)}
  controls.forEach((c,i)=>c.angle=answer[i])
  forward()
  const result={}
  for(const entry of joints.slice(0,2))result[entry.key]=entry.channels.map(c=>c.angle)
  if(ankle&&chain[2]){
    // Compensate for knee flexion and hip opening to keep the shoe level.
    const [opening,pitch]=result[chain[0].key]
    const key=chain[2].key
    result[key]=[result[chain[1].key][0]-pitch,opening,pose[key]?.[2]||0].map((v,i)=>{
      const {min,max}=chain[2].channels[i]
      return clamp(v,min,max)
    })
  }
  return {angles:result,error:best,point:at}
}
