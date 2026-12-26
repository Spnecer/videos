// Conservative local contact probes for the hand-fitted 07 watch.
// The same profiles as source07/timepiece.py, here in glTF axes and mm.
import {Vector3,Quaternion} from '../vendor/rig-three.js'
import {chainPath} from './chain.js?edition=7y'
const V=(x=0,y=0,z=0)=>new Vector3(x,y,z),Q=()=>new Quaternion()
const pin=[ [1.395,.453],[1.56,.453],[3.39,.529],[5,.651],[8,1.211],[9.3,1.341],[10,1.541],[11.901,1.541] ]
const pole=V(-.33,-.856,.396).normalize()
const base=V(0,0,-20.125)
const end=V(0,-pole.z,pole.y).normalize().multiplyScalar(11.2)
const stem=end.clone().sub(base),height=stem.length()
stem.normalize()
const mm=(v,lo,hi)=>Math.max(lo,Math.min(hi,v))
function frustum(radius,z,length,a,b){
  const k=b-a
  if(z>=0&&z<=length&&radius*length<=a*length+k*z)return 0
  const side=mm((z*length+(radius-a)*k)/(length*length+k*k),0,1)
  return Math.min(Math.hypot(z-side*length,radius-a-side*k),
                  Math.hypot(z,Math.max(0,radius-a)),
                  Math.hypot(z-length,Math.max(0,radius-b)))
}
function loop(steps,at){
  const points=Array.from({length:steps},(_,i)=>at(Math.PI*2*i/steps))
  return points.map(([p,r],i)=>{
    const [prev,w]=points[(i+steps-1)%steps]
    return {p,r:Math.max(r,w),half:p.distanceToSquared(prev)*.25}
  })
}
const yaw=-.39
const swivel=loop(64,t=>{
  const v=Math.cos(t),w=4.36*Math.sin(t)*(1.+.06*v)
  return [V(-3.56*(1-v),w*Math.cos(yaw),w*Math.sin(yaw)),1.111-.726*mm((v-.45)/.455,0,1)**.81]
})
const wires=[-.05,.96*Math.PI/2].map(angle=>loop(40,t=>{
  const r=4.445*Math.sin(t)
  return [V(7.0875*Math.cos(t),r*Math.cos(angle),r*Math.sin(angle)),1.2705]
}))
const stop=loop(38,t=>[V(6.8425*Math.cos(t),4.2175*Math.sin(t),0),1.3195])
const bead=[{p:V(-3.15,0,0),r:4.305,half:0}]

// At either end of each centre-line chord, measure the wire centre's
// distance to the obstacle. Half the chord length squared covers the
// interior of the span, including the point halfway between vertices.
function wireProbe(profile,at,mode){
  const swivelOnly=mode==='swivel',shell=mode==='case'
  let eye=Infinity,post=Infinity,firstEye,firstPost
  for(let i=0;i<=profile.length;i++){
    const {p,r,half}=profile[i%profile.length]
    let de=firstEye,dp=firstPost
    if(i<profile.length){
      const q=at(p)
      if(swivelOnly){
        const z=q.y,rho=Math.hypot(q.x,q.z)
        dp=Infinity;de=Infinity
        for(let j=1;j<pin.length;j++){
          const [a,u]=pin[j-1],[b,v]=pin[j]
          if(z<a-3||z>b+3)continue
          dp=Math.min(dp,frustum(rho,z-a,b-a,u,v))
        }
      }else if(shell){
        // Pin axis and housing of the pocket watch. Bound the turned
        // housing with the sphere and tangent planes of its lathe profile.
        dp=frustum(Math.hypot(q.x,q.z),q.y-1.395,10.506,.453,2.1)
        const r=Math.hypot(q.x,q.y-64.75),z=q.z
        de=Math.max(0,Math.hypot(r,z)-55.68,z-18.91,-z-15.59,
          .688*r-.725*z-41.82,.960*r+.277*z-53.73,
          .951*r-.309*z-54.1,.444*r-.896*z-30.72,
          .829*r+.559*z-49.57,.588*r+.808*z-42.03)
      }else{
        const z=q.dot(pole),r=Math.sqrt(Math.max(0,q.lengthSq()-z*z))-11.2
        de=Math.sqrt(z*z+r*r)
        q.sub(base)
        const h=q.dot(stem)
        dp=frustum(Math.sqrt(Math.max(0,q.lengthSq()-h*h)),h,height,4.6375,1.505)
      }
    }
    if(!i){firstEye=de;firstPost=dp}
    else{
      // Include the eyelet polygon's deviation from its analytic circle.
      const distance=r+.008+(shell?0:1.47+.0242)
      if(Math.min(eye,de)**2<=half+distance*distance)return shell?'case':'guide'
      if(Math.min(post,dp)**2<=half+(r+.008)**2)return (swivelOnly||shell)?'pin':'mount'
    }
    eye=de;post=dp
  }
  return ''
}

export function linkChecks(data,axes,clothing=null){
  const spec=data.suspension,unit=data.unitMM
  if(spec?.intervals!==40||!spec.takeup?.lining||!spec.takeup.swivel||unit!==1.75)return null
  const point=([x,f,z])=>V(x,z,f).multiplyScalar(unit)
  const [hip,a]=spec.start,[clock,b]=spec.end
  const rest=k=>point(data.joints[k][1])
  const fall=point(spec.fall).normalize()
  const origin=point(a).sub(rest(hip)),seat=point(b).sub(rest(clock))
  const route=[]
  for(let k=clock;k&&k!=='Root';k=data.joints[k][0]){
    const parent=data.joints[k][0]
    route.unshift({k,channels:axes.get(k),offset:rest(k).sub(rest(parent))})
  }
  const touched=new Set(route.map(row=>row.k))
  if(clothing)for(const k of clothing.keys)if(k!=='Root')touched.add(k)
  const d=V(),x=V(),y=V(),z=V(),p=V(),q=V(),u=V(),v=V(),w=V()
  const parent=Q(),hipInv=Q(),watchInv=Q(),axis=Q()
  const max=spec.pitch*unit*spec.intervals*.9995
  const poseCheck=pose=>{
    d.set(0,0,0)
    parent.identity()
    for(const {k,channels,offset} of route){
      // A hanging watch is oriented relative to the stage, independently
      // of the arm. Its moving origin is still anchored on the hand.
      if(k!==hip)d.add(p.copy(offset).applyQuaternion(parent))
      if(k===clock)parent.identity()
      if(channels)for(let i=0;i<channels.length;i++){
        const c=channels[i],angle=mm(+pose[k]?.[i]||0,c.min,c.max)
        if(angle)parent.multiply(axis.setFromAxisAngle(c.axis,angle*Math.PI/180))
      }
      if(k===hip){
        d.copy(origin).applyQuaternion(parent).negate()
        hipInv.copy(parent).invert()
      }
    }
    watchInv.copy(parent).invert()
    d.add(p.copy(seat).applyQuaternion(parent))
    const span=d.length()
    if(span>max)return {span,reason:'length'}
    if(span<99)return {span,reason:'fold'}
    x.copy(d).normalize()
    z.crossVectors(fall,x)
    if(z.lengthSq()<1e-14)z.set(1,0,0).cross(x)
    z.normalize();y.crossVectors(z,x)
    const path=chainPath(spec,span,x.dot(fall),unit)
    function basis(i){
      const [a,b,t,c=0,s=0]=path.link(i)
      p.copy(x).multiplyScalar(a).addScaledVector(y,b).addScaledVector(z,c)
      if(i!==41&&p.lengthSq()>38*38&&p.distanceToSquared(d)>133*133)return false
      u.copy(x).multiplyScalar(Math.cos(t)).addScaledVector(y,Math.sin(t))
      v.copy(y).multiplyScalar(Math.cos(t)).addScaledVector(x,-Math.sin(t))
      w.copy(z).multiplyScalar(Math.cos(s)).addScaledVector(u,-Math.sin(s))
      u.multiplyScalar(Math.cos(s)).addScaledVector(z,Math.sin(s))
      return true
    }
    function mounted(r){return q.copy(p).addScaledVector(u,r.x).addScaledVector(v,r.y).addScaledVector(w,r.z).applyQuaternion(hipInv)}
    function turned(r){return q.copy(u).multiplyScalar(r.x).addScaledVector(v,r.y).addScaledVector(w,r.z).applyQuaternion(watchInv)}
    function housing(r){return q.copy(p).sub(d).addScaledVector(u,r.x).addScaledVector(v,r.y).addScaledVector(w,r.z).applyQuaternion(watchInv)}
    const centre=V(0,64.75,0).applyQuaternion(parent).add(d)
    basis(41)
    let reason=wireProbe(swivel,turned,'swivel')
    for(let i=0;!reason&&i<40;i++){
      if(!basis(i||40))continue
      const profile=i?wires[i%2]:stop
      if(p.lengthSq()<=38*38){
        reason=wireProbe(profile,mounted,'guide')
        if(!i&&!reason)reason=wireProbe(bead,mounted,'guide')
      }
      if(!reason&&p.distanceToSquared(centre)<74*74){
        reason=wireProbe(profile,housing,'case')
        if(!i&&!reason)reason=wireProbe(bead,housing,'case')
      }
    }
    if(!reason&&clothing){
      const hit=clothing.check(pose,path,d,x,y,z,watchInv)
      if(hit)return {...hit,span}
    }
    return {span,reason}
  }
  // Probe the actual composed angles, including the straightening of
  // the hanging case. Back off along the proposed edit with no change to
  // unrelated bones. This guard never modifies authored motion clips.
  function advance(pose,patch){
    const changed=Object.keys(patch).filter(k=>touched.has(k))
    const result={...pose,...patch}
    if(!changed.length)return {pose:result,reason:''}
    let length=0
    const shifts=changed.map(k=>{
      const from=pose[k]||[],delta=patch[k].map((x,i)=>x-(from[i]||0))
      for(const d of delta)length+=Math.abs(d)
      return {k,from,delta}
    })
    function at(t){
      const adjusted={...result}
      for(const {k,from,delta} of shifts)adjusted[k]=delta.map((d,i)=>(from[i]||0)+d*t)
      return adjusted
    }
    const before=poseCheck(pose)
    if(before.reason)return {pose:result,reason:poseCheck(result).reason}
    const count=Math.max(1,Math.min(144,Math.ceil(length/1.5)))
    for(let i=1;i<=count;i++){
      const target=i===count?result:at(i/count),test=poseCheck(target)
      if(!test.reason)continue
      let lo=(i-1)/count,hi=i/count
      for(let j=0;j<12;j++){
        const mid=(lo+hi)/2
        if(poseCheck(at(mid)).reason)hi=mid
        else lo=mid
      }
      return {pose:at(Math.max(0,lo-.000025/count)),reason:test.reason}
    }
    return {pose:result,reason:''}
  }
  function reconnect(pose){
    if(!poseCheck(pose).reason)return pose
    // Try the case angle first, then the carrying arm. Only recruit the
    // trunk when the restored arm cannot reach the guide from this pose.
    for(const level of [0,1,2]){
      const seed={...pose},patch={}
      for(const k of touched){
        if(level===0&&k!==clock||level===1&&k!==clock&&!k.endsWith('.L'))continue
        if(!seed[k])continue
        patch[k]=seed[k]
        delete seed[k]
      }
      if(poseCheck(seed).reason)continue
      return advance(seed,patch).pose
    }
    return pose
  }
  return {poseCheck,touched,advance,reconnect}
}
