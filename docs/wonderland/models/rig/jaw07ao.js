// Geometry values in glTF Y-up millimetres. Bind this once to the existing
// worn07 garment cells. Only run it for edits, never to modify motion keys.
const rx=41.79,ry=24.465,rz=51.2225
const reach=1.0021 // max over AD undercoat vertices 1.002024023
const point=(x,y,z)=>x*x+y*y+z*z
function segment(x,y,z,u,v,w){
  const n=point(u,v,w)
  const t=n?Math.min(1,Math.max(0,-(u*x+v*y+w*z)/n)):0
  return point(x+t*u,y+t*v,z+t*w)
}
// Closest point to origin on a triangle, squared. The plane foot is
// interior iff its barycentric weights are all nonnegative.
function tri(p,a,b,c,limit){
  const x=p[a]/rx,y=p[a+1]/ry,z=p[a+2]/rz
  const i=p[b]/rx,j=p[b+1]/ry,k=p[b+2]/rz
  const d=p[c]/rx,e=p[c+1]/ry,f=p[c+2]/rz
  if((x>limit&&i>limit&&d>limit)||(x< -limit&&i< -limit&&d< -limit)||
     (y>limit&&j>limit&&e>limit)||(y< -limit&&j< -limit&&e< -limit)||
     (z>limit&&k>limit&&f>limit)||(z< -limit&&k< -limit&&f< -limit))return Infinity
  const nx=x+i+d,ny=y+j+e,nz=z+k+f
  const support=limit*Math.sqrt(point(nx,ny,nz))
  if(nx*x+ny*y+nz*z>support&&nx*i+ny*j+nz*k>support&&nx*d+ny*e+nz*f>support)return Infinity
  const u=i-x,v=j-y,w=k-z, r=d-x,s=e-y,t=f-z
  const h=point(u,v,w),l=point(r,s,t),m=u*r+v*s+w*t
  const A=-(u*x+v*y+w*z),B=-(r*x+s*y+t*z),det=h*l-m*m
  const H=l*A-m*B,K=h*B-m*A
  if(det>1e-20&&H>=0&&K>=0&&H+K<=det)return point(x+(u*H+r*K)/det,y+(v*H+s*K)/det,z+(w*H+t*K)/det)
  return Math.min(segment(x,y,z,u,v,w),segment(x,y,z,r,s,t),segment(i,j,k,d-i,e-j,f-k))
}
// A fixed rest-space sphere grows by the maximum possible change caused
// by blending its bones. The reference effect is exact for a rigid cell.
function near(o,best){
  const bind=o.bind,m=bind[0].mat,X=o.x,Y=o.y,Z=o.z
  const a=m[0]*X+m[1]*Y+m[2]*Z+m[3]
  const b=m[4]*X+m[5]*Y+m[6]*Z+m[7]
  const c=m[8]*X+m[9]*Y+m[10]*Z+m[11]
  let x=a,y=b,z=c,r=o.r
  for(let j=1;j<bind.length;j++){
    const e=bind[j],p=e.mat
    const u=p[0]*X+p[1]*Y+p[2]*Z+p[3]-a
    const v=p[4]*X+p[5]*Y+p[6]*Z+p[7]-b
    const w=p[8]*X+p[9]*Y+p[10]*Z+p[11]-c
    x+=e.mid*u;y+=e.mid*v;z+=e.mid*w
    r+=e.delta*Math.sqrt(point(u,v,w))
  }
  if(Math.abs(x)>rx*best+r || Math.abs(y)>ry*best+r || Math.abs(z)>rz*best+r)return false
  // The tangent to the homothetic ellipsoid gives a separating plane.
  const X1=x/rx,Y1=y/ry,Z1=z/rz,q2=point(X1,Y1,Z1)
  if(q2<best*best)return true
  const gap=q2-best*Math.sqrt(q2)
  return gap*gap<r*r*point(X1/rx,Y1/ry,Z1/rz)
}
export function jawChecks({list,byKey,cells,skin,matrix,V,Q},worn=()=>true,padding=.12){
  const jaw=byKey.get('Jaw')
  if(!jaw)return null
  const layers=new Map()
  for(const c of cells){
    const part=c.part==='Waistcoat stitching'?'Waistcoat':c.part
    if(!/^(Collar|Cravat|Neck ribbon|Lapel[.]|Tailcoat|Coat lining|Shirt$|Waistcoat|Coat button)/.test(part))continue
    if(!layers.has(part))layers.set(part,[])
    layers.get(part).push(c)
  }
  const axes=Q(),inv=Q(),p=V(),center=V().set(0,-34.2125,87.395)
  const cutoff=reach+padding/ry
  let tick=0
  function move(pose){
    tick--
    for(const j of list){
      if(!j.parent)continue
      j.q.copy(j.parent.q)
      j.v.copy(j.offset).applyQuaternion(j.q).add(j.parent.v)
      if(j.axes)for(let i=0;i<j.axes.length;i++){
        const a=j.axes[i],v=Math.min(a.max,Math.max(a.min,+pose[j.k]?.[i]||0))
        if(v)j.q.multiply(axes.setFromAxisAngle(a.axis,v*Math.PI/180))
      }
    }
    inv.copy(jaw.q).invert()
    for(const j of list)matrix(j.mat,axes.copy(inv).multiply(j.q),p.copy(j.v).sub(jaw.v).applyQuaternion(inv).sub(center),j.rest)
  }
  function evaluate(pose,measure=0){
    let best=measure||cutoff,hit=null
    move(pose)
    for(const [part,set] of layers){
      if(!worn(part))continue
      for(const o of set){
        if(!near(o,best))continue
        const f=o.faces,p=o.out
        for(let i=0;i<f.length;i+=3){
          const a=f[i],b=f[i+1],c=f[i+2]
          skin(o,a,tick);skin(o,b,tick);skin(o,c,tick)
          const r2=tri(p,3*a,3*b,3*c,best)
          if(r2>=best*best)continue
          best=Math.sqrt(r2)
          hit={piece:part,q:best,gap:(best-reach)*ry,reason:best<cutoff?'jaw':''}
          if(!measure)return hit
        }
      }
    }
    return hit
  }
  return {check:pose=>evaluate(pose),measure:(pose,limit=1.25)=>evaluate(pose,limit),move,layers,cutoff}
}

// Pass the existing watch hardware only when the watch is worn.
// The garment guard can also limit the jaw with all props hidden.
export function jawAdvance(jaw,pose,patch,watch=null){
  const result={...pose,...patch}
  const keys=Object.keys(patch)
  if(!jaw||!keys.some(k=>/^(Jaw|Head|Neck|Chest|Spine|Pelvis|Panel[.]L|Panel[.]R|Coattail[.]L|Coattail[.]R|Revers[.][LR])$/.test(k)))
    return watch?watch.advance(pose,patch):{pose:result,reason:''}
  let length=0
  const moves=keys.map(k=>{
    const from=pose[k]||[],delta=patch[k].map((x,i)=>x-(from[i]||0))
    for(const d of delta)length+=Math.abs(d)
    return {k,from,delta}
  })
  function at(t){
    if(t===1)return result
    const adjusted={...result}
    for(const {k,from,delta} of moves)adjusted[k]=delta.map((d,i)=>(from[i]||0)+d*t)
    return adjusted
  }
  // An old, imported or newly re-dressed pose can already be in contact.
  // Let it retreat while disallowing deeper penetration of the envelope.
  const baseline=jaw.check(pose)&&jaw.measure(pose)
  const watchWasValid=watch&&!watch.poseCheck(pose).reason
  function test(q){
    const j=baseline?jaw.measure(q,jaw.cutoff):jaw.check(q)
    if(j&&(!baseline||j.q<=baseline.q-1e-8))return j
    if(watchWasValid){
      const w=watch.poseCheck(q)
      if(w.reason)return w
    }
    return null
  }
  const count=Math.max(1,Math.min(144,Math.ceil(length/1.5)))
  for(let i=1;i<=count;i++){
    const candidate=at(i/count),block=test(candidate)
    if(!block)continue
    let lo=(i-1)/count,hi=i/count
    for(let j=0;j<12;j++){
      const mid=(lo+hi)*.5
      if(test(at(mid)))hi=mid
      else lo=mid
    }
    // The sample that crossed the boundary can be deep enough to touch
    // multiple layers. Report the first obstruction at the refined limit.
    const edge=at(hi)
    const limit=test(edge)||block
    const contact=limit.reason==='jaw'?(jaw.measure(edge,jaw.cutoff)||limit):limit
    return {pose:at(Math.max(0,lo-.000025/count)),reason:limit.reason,piece:contact.piece}
  }
  const final=(baseline&&jaw.check(result))||(watch&&!watchWasValid&&watch.poseCheck(result))
  return {pose:result,reason:final?.reason||'',piece:final?.piece}
}
