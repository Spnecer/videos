// Contact checks for the Rabbit's standing collar. All skinning uses the
// existing GLB weights, in Y-up millimetres. Neither playback nor the stored
// actions pass through this limiter. It only filters new interactive edits.
import {lowerArmFit} from './sleeve07ao.js?fit=1'
const lowerJoint=/^(Forearm|Radius|Hand)\.[LR]$/
const moving=/^(Head|Neck|Jaw|Clavicle\.[RL]|UpperArm\.[RL]|Chest|Spine|Pelvis)$/
const LIMIT=0.25,SEAM=9.5,FRONT=.96
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b))

function sections(cells,part,inOrder=false){
  const found=new Map()
  for(const block of cells){
    if(block.part!==part)continue
    if(!found.has(block.pos))found.set(block.pos,[])
    const list=found.get(block.pos)
    for(const i of block.faces)list.push(i)
  }
  return [...found].map(([pos,indices])=>{
    const mesh=cells.find(c=>c.pos===pos)
    return {mesh,pos,tri:Uint32Array.from(indices),out:mesh.out}
  }).sort((a,b)=>inOrder?0:a.tri.length-b.tri.length)
}

// In head coordinates this convex quadratic lies below the solid skull.
// Correct for curvature across each triangle using the largest weighted
// squared edge times 1/3, a bound on the pairwise barycentric products.
function skull(garment){
  const {pos,tri,out}=garment
  const x=new Float64Array(pos.length/3),z=x.slice(),val=x.slice()
  const edge=(a,b)=>.00335*(x[a]-x[b])**2+.00410*(z[a]-z[b])**2
  return m=>{
    for(let i=0,a=0;i<val.length;i++,a+=3){
      const u=out[a],v=out[a+1],w=out[a+2]
      const X=x[i]=m[0]*u+m[1]*v+m[2]*w+m[3]
      const Y=m[4]*u+m[5]*v+m[6]*w+m[7]
      const Z=z[i]=m[8]*u+m[9]*v+m[10]*w+m[11]
      val[i]=.00335*X*X+.00410*Math.min(0,Z+4)**2+.00085*Math.max(0,Z-20)**2-Y-18.60
    }
    let best=Infinity
    for(let i=0;i<tri.length;i+=3){
      const a=tri[i],b=tri[i+1],c=tri[i+2]
      const gap=Math.min(val[a],val[b],val[c])-Math.max(edge(a,b),edge(b,c),edge(c,a))/3
      if(gap<best)best=gap
    }
    return best
  }
}

// Bin the front and sides of the cloth in the moving neck frame. For
// each local surface triangle only test cloth points in matching cells.
// All units mm, glTF Y-up, +Z toward lens. Model-specific bind-space cuts.
// Positive is clear. Signed clearance along the tested direction, not Euclidean.
function views(body,collar,light,size=4){
 function make(i,j,k,s,ext,filter,cut,name){
  const [ul,uh,vl,vh]=ext,cols=Math.ceil((uh-ul)/size),rows=Math.ceil((vh-vl)/size)
  const head=new Int32Array(cols*rows),T=body.tri,p=body.src,q=collar.src
  const tri=[],idx=[]
  for(let f=0;f<T.length;f+=3){
   const a=3*T[f],b=3*T[f+1],c=3*T[f+2]
   if(filter(p[a],p[a+1],p[a+2])||filter(p[b],p[b+1],p[b+2])||filter(p[c],p[c+1],p[c+2]))tri.push(a,b,c)
  }
  for(let a=0;a<q.length;a+=3)if(cut(q[a],q[a+1],q[a+2]))idx.push(a)

  const tris=collar.tri,sourceN=q.length,fill=[],ids=new Set(idx.map(k=>k/3))
  const edges=new Set()
  const push=(a,b,c)=>{
   const at=k=>c<0?(q[3*a+k]+q[3*b+k])/2:(q[3*a+k]+q[3*b+k]+q[3*c+k])/3
   if(!cut(at(0),at(1),at(2)))return
   idx.push(sourceN+fill.length);fill.push(3*a,3*b,3*c)
  }

  // Reduced faces can span a fold. Sample their centres and edges after skinning.
  function pair(a,b){
   const id=Math.min(a,b)*65536+Math.max(a,b)
   if(edges.has(id))return
   edges.add(id)
   push(a,b,-1)
   if((q[3*a]-q[3*b])**2+(q[3*a+1]-q[3*b+1])**2+(q[3*a+2]-q[3*b+2])**2>53){
    push(a,a,b);push(a,b,b)
   }
  }
  if(light)for(let f=0;f<tris.length;f+=3){
   const a=tris[f],b=tris[f+1],c=tris[f+2]
   if(!ids.has(a)&&!ids.has(b)&&!ids.has(c))continue
   push(a,b,c);pair(a,b);pair(b,c);pair(c,a)
  }
  const expanded=new Float64Array(sourceN+fill.length)
  const link=new Int32Array(idx.length),owner=Uint32Array.from(new Set(idx)),T0=Uint32Array.from(tri)
  function run(P,Q,best){
   if(fill.length){
    expanded.set(Q)
    for(let i=0;i<fill.length;i+=3){
     const a=fill[i],b=fill[i+1],c=fill[i+2]
     for(let j=0;j<3;j++)expanded[sourceN+i+j]=(c<0?(Q[a+j]+Q[b+j])*.5:(Q[a+j]+Q[b+j]+Q[c+j])/3)
    }
    Q=expanded
   }
   head.fill(-1)
   for(let h=0;h<owner.length;h++){
    const a=owner[h],x=Q[a+i],y=Q[a+j]
    if(x<ul||x>=uh||y<vl||y>=vh)continue
    const bucket=Math.floor((y-vl)/size)*cols+Math.floor((x-ul)/size)
    link[h]=head[bucket];head[bucket]=h
   }
   let id=-1
   for(let f=0;f<T0.length;f+=3){
    const a=T0[f],b=T0[f+1],c=T0[f+2],x=P[a+i],y=P[a+j],z=P[a+k]
    const X=P[b+i],Y=P[b+j],Z=P[b+k],u=P[c+i],v=P[c+j],w=P[c+k]
    const d=(X-x)*(v-y)-(Y-y)*(u-x)
    if(d*s<1e-10)continue
    const l=Math.max(0,Math.floor((Math.min(x,X,u)-ul)/size)),r=Math.min(cols-1,Math.floor((Math.max(x,X,u)-ul)/size))
    const t=Math.max(0,Math.floor((Math.min(y,Y,v)-vl)/size)),b0=Math.min(rows-1,Math.floor((Math.max(y,Y,v)-vl)/size))
    const a0=(v-y)/d,a1=-(u-x)/d,b1=-(Y-y)/d,b2=(X-x)/d
    const depth=Math.max(s*z,s*Z,s*w)
    for(let n=t;n<=b0;n++)for(let m=l;m<=r;m++){
     for(let h=head[n*cols+m];h>=0;h=link[h]){
      const p=owner[h],pz=Q[p+k]*s
      if(pz>=depth+best)continue
      const dx=Q[p+i]-x,dy=Q[p+j]-y
      const s0=a0*dx+a1*dy
      if(s0< -1e-9||s0>1+1e-9)continue
      const s1=b1*dx+b2*dy
      if(s1< -1e-9||s1+s0>1+1e-9)continue
      const gap=pz-s*(z+s0*(Z-z)+s1*(w-z))
      if(gap<best){best=gap;id=p/3}
     }
    }
   }
   return {name,best,id}
  }
  return {run,name,tri,idx:[...idx.filter(v=>v<sourceN),...fill.filter(v=>v>=0)]}
 }
 const parts=[make(0,1,2,1,[-96,96,731,867],(x,y,z)=>y>746&&y<846&&z>20&&Math.abs(x)<69,
    (x,y,z)=>z>28&&Math.abs(x)<1.17*z&&y>764&&z<76,'front')]
 for(const s of [-1,1])parts.push(make(1,2,0,s,[744,872,-88,88],(x,y,z)=>y>751&&y<840&&s*x>32&&z>-11&&z<53&&s*x<98,
    (x,y,z)=>y>=769&&y<=818&&s*x>33&&z>-14&&z<1.14*s*x,'side'+s))
 return parts
}


// The watch and jaw code already own the skin matrices. Their local origin
// cancels by composing the inverse rigid transform of the head or neck.
function relative(joint,out,local=false){
  const r=joint.mat
  for(let i=0;i<3;i++){
    const j=4*i
    out[j]=r[i];out[j+1]=r[4+i];out[j+2]=r[8+i]
    out[j+3]=-r[i]*r[3]-r[4+i]*r[7]-r[8+i]*r[11]
  }
  if(local){
    out[3]-=joint.rest.x;out[7]-=joint.rest.y;out[11]-=joint.rest.z
  }
  return out
}
function nearNeck(surface,ids){
  const indices=Uint32Array.from(new Set(ids)),out=new Float64Array(surface.pos.length)
  return (skin,tick,m)=>{
    const data=surface.out
    for(const i of indices){
      skin(surface.mesh,i/3,tick)
      const x=data[i],y=data[i+1],z=data[i+2]
      out[i]=x*m[0]+y*m[1]+z*m[2]+m[3]
      out[i+1]=x*m[4]+y*m[5]+z*m[6]+m[7]
      out[i+2]=x*m[8]+y*m[9]+z*m[10]+m[11]
    }
    return out
  }
}
function folds(body,collar,light){
  const tests=views({src:body.pos,tri:body.tri},{src:collar.pos,tri:collar.tri},light)
  const B=nearNeck(body,tests.flatMap(t=>t.tri))
  const C=nearNeck(collar,tests.flatMap(t=>t.idx))
  return (skin,tick,m)=>{
    const p=B(skin,tick,m),q=C(skin,tick,m)
    let gap=20
    for(const test of tests)gap=test.run(p,q,gap).best
    return gap-(light ? .64 : FRONT)
  }
}
// Signed height of the bottom collar row above the folded shoulder.
// Use the Chest frame (x across, y up, z forward). Clip the projected
// collar triangle against the projected arm triangle. Height is affine
// on each triangle, so an extremal gap is attained on a clipped vertex.
function shoulderFit(body,collar){
  function subset(mesh,test,side=0){
    const t=[],p=mesh.pos
    const inside=a=>(!side||p[a]*side>0)&&test(Math.abs(p[a]),p[a+1],p[a+2])
    for(let i=0;i<mesh.tri.length;i+=3){
      const a=mesh.tri[i]*3,b=mesh.tri[i+1]*3,c=mesh.tri[i+2]*3
      if(inside(a)||inside(b)||inside(c))t.push(a,b,c)
    }
    return {tri:Uint32Array.from(t),move:nearNeck(mesh,t)}
  }
  const arms=[1,-1].map(s=>subset(body,(x,y,z)=>x>94&&x<196&&y>627&&y<756&&Math.abs(z)<44,s))
  const rim=subset(collar,(x,y,z)=>x>18&&y<771&&z<84)
  const R=rim.tri,boxes=new Float64Array(2*R.length)
  let src=new Float64Array(30),dst=new Float64Array(30)
  function clip(n,x,z,X,Z){
    const a=Z-z,b=x-X
    let j=n-3,h=(src[j]-x)*a+(src[j+2]-z)*b,k=0
    for(let i=0;i<n;i+=3){
      const g=(src[i]-x)*a+(src[i+2]-z)*b
      if((h<0)!==(g<0)){
        const t=h/(h-g)
        for(let l=0;l<3;l++)dst[k++]=src[j+l]+t*(src[i+l]-src[j+l])
      }
      if(g>=0){dst[k++]=src[i];dst[k++]=src[i+1];dst[k++]=src[i+2]}
      h=g;j=i
    }
    const tmp=src;src=dst;dst=tmp
    return k
  }
  return (skin,tick,m,left=true,right=true)=>{
    const Q=rim.move(skin,tick,m)
    let best=2,minY=Infinity,minX=Infinity,minZ=Infinity,maxX=-Infinity,maxZ=-Infinity
    for(let i=0;i<R.length;i+=3){
      const a=R[i],b=R[i+1],c=R[i+2]
      for(let j=0;j<3;j++){
        const x=Q[a+j],y=Q[b+j],z=Q[c+j]
        boxes[2*i+j]=Math.min(x,y,z)
        boxes[2*i+j+3]=Math.max(x,y,z)
      }
      minY=Math.min(minY,boxes[2*i+1])
      minX=Math.min(minX,boxes[2*i]);maxX=Math.max(maxX,boxes[2*i+3])
      minZ=Math.min(minZ,boxes[2*i+2]);maxZ=Math.max(maxZ,boxes[2*i+5])
    }
    for(let s=0;s<2;s++){
      if(!(s===0?left:right))continue
      const A=arms[s].tri,P=arms[s].move(skin,tick,m)
      for(let i=0;i<A.length;i+=3){
        const a=A[i],b=A[i+1],c=A[i+2]
        const y=P[a+1],Y=P[b+1],v=P[c+1],top=Math.max(y,Y,v)
        if(top+best<=minY)continue
        const x=P[a],z=P[a+2],X=P[b],Z=P[b+2],u=P[c],w=P[c+2]
        const d=(Z-z)*(u-x)-(X-x)*(w-z)
        if(d<1e-8)continue
        const l=Math.min(x,X,u),r=Math.max(x,X,u),f=Math.min(z,Z,w),h=Math.max(z,Z,w)
        if(l>maxX||r<minX||f>maxZ||h<minZ)continue
        const dx=((Z-z)*(v-y)-(w-z)*(Y-y))/d,dz=((u-x)*(Y-y)-(X-x)*(v-y))/d
        for(let j=0;j<R.length;j+=3){
          const index=2*j
          if(boxes[index]>r||boxes[index+3]<l||boxes[index+2]>h||boxes[index+5]<f||boxes[index+1]>=top+best)continue
          for(let k=0;k<3;k++){
            const p=R[j+k]
            src[3*k]=Q[p];src[3*k+1]=Q[p+1];src[3*k+2]=Q[p+2]
          }
          let n=clip(9,x,z,X,Z)
          if(n)n=clip(n,X,Z,u,w)
          if(n)n=clip(n,u,w,x,z)
          for(let k=0;k<n;k+=3)best=Math.min(best,src[k+1]-y-dx*(src[k]-x)-dz*(src[k+2]-z))
        }
      }
    }
    return best
  }
}

export function collarChecks({cells,byKey,skin},worn,jaw,overlay=[]){
  const neck=byKey.get('Neck'),head=byKey.get('Head')
  const bodies=sections(cells,'Body'),bands=sections(cells,'Collar')
  if(!jaw||!neck||!head||!bodies.length||!bands.length)return null
  const headTests=bands.map(skull),mm=new Float64Array(12)
  // The precision overlay and the visible garment are independent skins.
  const tests=bands.map((g,i)=>folds(bodies[Math.min(i,bodies.length-1)],g,i===0&&bands.length>1&&g.tri.length<bands.at(-1).tri.length))
  const chest=byKey.get('Chest')
  const sleeves=bands.map((g,i)=>shoulderFit(bodies[Math.min(i,bodies.length-1)],g))
  const forearms=bands.map((g,i)=>lowerArmFit(bodies[Math.min(i,bodies.length-1)],g,skin))
  const upper=bands.map((g,i)=>lowerArmFit(bodies[Math.min(i,bodies.length-1)],g,skin,.04,true))
  // Match each garment to its own collar, in the same insertion order
  // used by garmentChecks: visible primitives, then native surfaces.
  const collars=sections(cells,'Collar',true)
  const coat=['Sleeve.L','Sleeve.R'].map(part=>{
    const mesh=sections(cells,part,true)
    const n=mesh.length-overlay.filter(q=>q.part===part).length
    const probes=mesh.map((g,i)=>lowerArmFit(g,collars[i>=n?collars.length-1:0],skin,.04,'coat'))
    return {part,probes}
  })
  const dressed=()=>coat.some(side=>side.probes.length&&worn(side.part))
  let tick=-1000000000
  function measure(pose,distalOnly=false){
    const margins={face:Infinity,seam:Infinity,fold:Infinity,arm:Infinity,forearm:Infinity,coat:Infinity}
    if(!worn('Collar'))return margins
    const hasFace=worn('Face'),hasNeck=worn('Body')
    if(!hasFace&&!hasNeck&&!dressed())return margins
    jaw.move(pose)
    tick--
    if(hasNeck)for(const probe of forearms)margins.forearm=Math.min(margins.forearm,probe(tick))
    for(const side of coat)if(worn(side.part))for(const test of side.probes){
      margins.coat=Math.min(margins.coat,test(tick))
    }
    if(distalOnly)return margins
    if(hasFace){
      relative(head,mm,true)
      for(let j=0;j<bands.length;j++){
        const s=bands[j]
        for(let i=0;i<s.pos.length/3;i++)skin(s.mesh,i,tick)
        margins.face=Math.min(margins.face,headTests[j](mm)-LIMIT)
      }
    }
    if(hasNeck){
      // A raised shoulder takes up part of the collar's side clearance.
      // This term is an angular limit. Evaluate it separately from mm.
      const lean=(pose.Neck?.[1]||0)+.20*(pose.Head?.[1]||0)
      // In the side step the raised arm takes some of the weight off the
      // lower seam. Blend in that clearance only near its fitted reach.
      for(const side of ['L','R']){
        const arm=pose['UpperArm.'+side]||[]
        const lift=arm[0]||0,reach=arm[1]||0
        const w=clamp((lift-35)/10,0,1)*clamp((25-Math.abs(reach-8))/15,0,1)
        const elevate=Math.max(0,pose['Clavicle.'+side]?.[0]||0)
        const pressure=(side==='L'?lean:-lean)+.95*elevate
        margins.seam=Math.min(margins.seam,SEAM+1.5*w-elevate,SEAM+.95*w-pressure)
      }
      const left=(pose['UpperArm.L']?.[1]||0)>40,right=(pose['UpperArm.R']?.[1]||0)>40
      if(chest&&(left||right)){
        // Projected height overestimates clearance on a nearly vertical arm.
        for(const probe of upper)margins.arm=Math.min(margins.arm,probe(tick))
        relative(chest,mm)
        for(const test of sleeves)margins.arm=Math.min(margins.arm,test(skin,tick,mm,left,right)-.04)
      }
      relative(neck,mm)
      for(const check of tests)margins.fold=Math.min(margins.fold,check(skin,tick,mm))
    }
    return margins
  }
  function stopped(m,initial){
    for(const k of ['face','seam','fold','arm','forearm','coat']){
      if(m[k]<Math.min(0,initial?.[k]??0)-1e-7)return k
    }
    return ''
  }
  function advance(pose,patch,next){
    const keys=Object.keys(patch)
    const distalOnly=!keys.some(k=>moving.test(k))
    if(distalOnly&&(!worn('Body')&&!dressed()||!keys.some(k=>lowerJoint.test(k))))return next
    if(!worn('Collar')||!worn('Face')&&!worn('Body')&&!dressed())return next
    let arc=0
    const moves=keys.map(k=>{
      // A one-axis key in a clip leaves the remaining axes neutral. Preserve
      // their start values through the return path instead of dropping them.
      const from=pose[k]||[],to=next.pose[k]||[]
      const delta=Array.from({length:Math.max(from.length,to.length)},(_,i)=>(to[i]||0)-(from[i]||0))
      if(moving.test(k)||lowerJoint.test(k))for(const d of delta)arc+=Math.abs(d)
      return [k,from,delta]
    })
    if(arc<1e-8)return next
    const base=measure(pose,distalOnly)
    function at(t){
      if(t===1)return next.pose
      const result={...pose}
      for(const [k,from,delta] of moves)result[k]=delta.map((d,i)=>(from[i]||0)+t*d)
      return result
    }
    // Stop at the first contact along the already watch- and jaw-limited
    // path. Imported poses beyond a limit must still be able to back out.
    const count=Math.max(1,Math.min(144,Math.ceil(arc/1.5)))
    for(let i=1;i<=count;i++){
      let lo=(i-1)/count,hi=i/count,metric=stopped(measure(at(hi),distalOnly),base)
      if(!metric)continue
      for(let j=0;j<12;j++){
        const x=(lo+hi)*.5
        const hit=stopped(measure(at(x),distalOnly),base)
        if(hit){hi=x;metric=hit}else lo=x
      }
      return {pose:at(Math.max(0,lo-.000025/count)),reason:'collar',metric,piece:'Collar'}
    }
    return next
  }
  return {advance,measure,dressed,check:pose=>stopped(measure(pose))}
}