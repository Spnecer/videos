// Moving surface checks for the hand-carried watch. Work in the watch's
// local frame, in millimetres. Read the actual skinned meshes once on load.
import {Quaternion,Vector3} from '../vendor/rig-three.js'
const V=()=>new Vector3(),Q=()=>new Quaternion()
const square=x=>x*x
const dist=(x,y,z)=>Math.sqrt(x*x+y*y+z*z)
const pilot=64.75, bow=pilot+50.74*1.75
function obstruction(name){
  if(name==='Body'||name.startsWith('Foot.'))return 'body'
  if(/^(Nose|Face|Chin|Incisor|Lens|Spectacle frame|Ear\.)/.test(name))return 'face'
  if(/^(Shirt cuff|Cuff|Sleeve|Paw)/.test(name))return 'sleeve'
  if(/^(Lapel|Neck ribbon|Cravat|Collar|Coat lining|Coat button|Tailcoat)/.test(name))return 'cloth'
  if(name.startsWith('Waistcoat button'))return 'cloth'
  if(name==='Shirt'||name==='Waistcoat'||name==='Waistcoat stitching')return 'vest'
  return ''
}
// Each distance below is a lower bound outside a solid. Use these same
// fields with a positive margin on whole cells, then individual triangles.
function watchDistance(x,y,z,grip){
  let h=y-pilot
  const r=Math.sqrt(x*x+h*h)
  let hit=Math.max(Math.sqrt(r*r+z*z)-55.7,z-21.63,-z-15.63,
    .688*r-.725*z-41.84,.960*r+.277*z-53.76,
    .951*r-.309*z-54.13,.444*r-.896*z-30.75,
    .829*r+.559*z-49.61,.588*r+.808*z-42.07)
  // Include the second hand stud, winding stem and articulated seat.
  hit=Math.min(hit,dist(x,h,z-17.8)-3.33)
  const cyl=Math.sqrt(x*x+z*z)
  hit=Math.min(hit,Math.max(cyl-2.147,-y,y-11.95),
    Math.max(cyl-10.12,115.44-y,y-136.7))
  if(grip)return hit
  h=y-bow
  return Math.min(hit,Math.sqrt(square(Math.sqrt(x*x+h*h)-18.83)+z*z)-3.76)
}
// A cell contains complete triangles. For linear blend skinning, transforming
// its centre by a weight averaged between each joint's extrema leaves a
// bounded residual. The motion of each non-reference joint relative to the
// reference contributes at most half its weight range times that motion.
// Keep the eyelet seated through the pocket binding and the brocade.
// Probe the stitches and free trim around the opening independently.
function trimSplit(part,material,p,index,weights,joints,bones,cells){
  if(part!=='Waistcoat')return makeCells(part,p,index,weights,joints,bones,cells)
  const loose='Waistcoat stitching'
  if(/Fawn thread|Soutache/.test(material))return makeCells(loose,p,index,weights,joints,bones,cells)
  if(!/Damask trim/.test(material))return makeCells(part,p,index,weights,joints,bones,cells)
  // The binding is the small, off-centre closed trim at the pocket.
  // Classify connected components to support both dense and light meshes.
  const owner=Int32Array.from({length:p.length/3},(_,i)=>i)
  const find=a=>{while(a!==owner[a])a=owner[a]=owner[owner[a]];return a}
  for(let i=0;i<index.length;i+=3){
    const j=find(index[i])
    owner[find(index[i+1])]=j;owner[find(index[i+2])]=j
  }
  const sets=new Map()
  for(let i=0;i<index.length;i+=3){
    const j=find(index[i])
    if(!sets.has(j))sets.set(j,new Set())
    const s=sets.get(j)
    s.add(index[i]);s.add(index[i+1]);s.add(index[i+2])
  }
  const seat=new Set()
  for(const [j,g] of sets){
    let x=0,y=0,z=0
    for(const i of g){x+=p[3*i];y+=p[i*3+1];z+=p[i*3+2]}
    // The unposed pocket is centred at (32,592,129) mm in this pattern.
    if(dist(x/g.size-32,y/g.size-592,z/g.size-129)<22)seat.add(j)
  }
  const a=[],b=[]
  for(let i=0;i<index.length;i+=3){
    const q=seat.has(find(index[i]))?a:b
    q.push(index[i],index[i+1],index[i+2])
  }
  makeCells(part,p,a,weights,joints,bones,cells)
  makeCells(loose,p,b,weights,joints,bones,cells)
}
function makeCells(part,pos,index,weights,ids,bones,all){
  const n=pos.length/3,group=new Map(),mode=obstruction(part),focal=part==='Paw.L'
  const step=mode==='sleeve'?24:mode==='face'?58:37
  const s=1/(3*step)
  for(let i=0;i<index.length;i+=3){
    const a=3*index[i],b=3*index[i+1],c=3*index[i+2]
    const key=Math.floor((pos[a]+pos[b]+pos[c])*s)+
      512*Math.floor((pos[a+1]+pos[b+1]+pos[c+1])*s)+
      262144*Math.floor((pos[a+2]+pos[b+2]+pos[c+2])*s)
    let g=group.get(key)
    if(!g)group.set(key,g=[])
    g.push(index[i],index[i+1],index[i+2])
  }
  const done=new Int32Array(n),out=new Float64Array(pos.length)
  for(const list of group.values()){
    const vert=[...new Set(list)]
    let x=1e6,y=1e6,z=1e6,X=-1e6,Y=-1e6,Z=-1e6
    const mix=new Map()
    for(const i of vert){
      const a=pos[i*3],b=pos[i*3+1],c=pos[i*3+2]
      x=Math.min(x,a);y=Math.min(y,b);z=Math.min(z,c)
      X=Math.max(X,a);Y=Math.max(Y,b);Z=Math.max(Z,c)
      for(let j=i*4;j<i*4+4;j++){
        const w=weights[j]
        if(!w)continue
        const k=ids[j]
        let t=mix.get(k)
        if(!t)mix.set(k,t={lo:1,hi:0,count:0,mat:bones[k].mat})
        t.lo=Math.min(t.lo,w);t.hi=Math.max(t.hi,w);t.count++
      }
    }
    x=(X+x)*.5;y=(Y+y)*.5;z=(Z+z)*.5
    let r2=0
    for(const i of vert)r2=Math.max(r2,square(pos[i*3]-x)+square(pos[i*3+1]-y)+square(pos[i*3+2]-z))
    const bind=[]
    for(const t of mix.values()){
      if(t.count<vert.length)t.lo=0
      bind.push({mat:t.mat,mid:(t.hi+t.lo)*.5,delta:(t.hi-t.lo)*.5})
    }
    bind.sort((a,b)=>b.mid-a.mid)
    all.push({x,y,z,r:Math.sqrt(r2)+.003,bind,part,mode,focal,faces:Uint32Array.from(list),out,done,pos,weights,ids,bones})
  }
}
// The broad phase groups neighbouring material cells by garment and limb.
// Each parent encloses the undeformed children and all their weight ranges.
function coarse(cells){
  const blocks=new Map()
  for(const c of cells){
    const span=c.mode==='sleeve'?84:125
    const code=Math.floor(c.x/span)+256*Math.floor(c.y/span)+65536*Math.floor(c.z/span)
    const key=c.part+' '+code
    let block=blocks.get(key)
    if(!block)blocks.set(key,block=[])
    block.push(c)
  }
  const top=[]
  for(const children of blocks.values()){
    if(children.length<3){top.push(...children);continue}
    const {part,mode,focal}=children[0]
    let x=0,y=0,z=0,r=0
    const mix=new Map()
    for(const c of children){
      x+=c.x;y+=c.y;z+=c.z
      for(const b of c.bind){
        let t=mix.get(b.mat)
        if(!t)mix.set(b.mat,t={count:0,lo:1,hi:0})
        t.count++
        t.lo=Math.min(t.lo,b.mid-b.delta)
        t.hi=Math.max(t.hi,b.mid+b.delta)
      }
    }
    const n=1/children.length
    x*=n;y*=n;z*=n
    for(const c of children)r=Math.max(r,c.r+dist(c.x-x,c.y-y,c.z-z))
    const bind=[]
    for(const [mat,t] of mix){
      if(t.count<children.length)t.lo=0
      bind.push({mat,mid:(t.hi+t.lo)*.5,delta:(t.hi-t.lo)*.5})
    }
    bind.sort((a,b)=>b.mid-a.mid)
    top.push({x,y,z,r,part,mode,focal,bind,children})
  }
  return top
}
function skin(o,i,tick){
  if(o.done[i]===tick)return
  o.done[i]=tick
  const t=3*i,x=o.pos[t],y=o.pos[t+1],z=o.pos[t+2]
  let a=0,b=0,c=0
  for(let j=i*4;j<i*4+4;j++){
    const w=o.weights[j]
    if(!w)continue
    const m=o.bones[o.ids[j]].mat
    a+=w*(x*m[0]+y*m[1]+z*m[2]+m[3])
    b+=w*(x*m[4]+y*m[5]+z*m[6]+m[7])
    c+=w*(x*m[8]+y*m[9]+z*m[10]+m[11])
  }
  o.out[t]=a;o.out[t+1]=b;o.out[t+2]=c
}

// Include the concealed return and stop through the brocade opening.
function fields(){
  const stops=Array.from({length:42},()=>V()),sweep=new Int16Array(42)
  const major=Array.from({length:42},()=>V()),minor=Array.from({length:42},()=>V())
  let count,l,b,h,L,B,H
  // The guide is fixed to the pelvis. Buttons and lapels move with
  // the spine. Compare those shapes in the same frame as the case.
  const clasp=V(),normal=V(),heel=V(),pin=V(),mount=Q()
  const pole=V().set(-.33,-.856,.396).normalize()
  const anchor=V().set(0,0,-20.125)
  const stem=V().set(0,-pole.z,pole.y).normalize().multiplyScalar(11.2).sub(anchor)
  const height=stem.length(),slope=(1.505-4.6375)/height,cosine=1/Math.sqrt(1+slope*slope)
  stem.normalize()
  let fixed=false
  function nearGuide(x,y,z,r){
    // Circle radius 11.2, profile radius 1.47, polygon deviation < .0242.
    const u=x-clasp.x,v=y-clasp.y,w=z-clasp.z
    const a=normal.x*u+normal.y*v+normal.z*w
    const R=Math.sqrt(Math.max(0,u*u+v*v+w*w-a*a))-11.2
    if(a*a+R*R<square(1.59+r))return true
    const h=x-heel.x,i=y-heel.y,j=z-heel.z
    const t=h*pin.x+i*pin.y+j*pin.z
    if(t< -r-.095||t>height+r+.095)return false
    const radius=Math.sqrt(Math.max(0,h*h+i*i+j*j-t*t))
    return (radius-4.6375-slope*t)*cosine<r+.095
  }
  function move(path,span,x,y,z,inv,hip){
    mount.copy(inv).multiply(hip)
    clasp.copy(x).multiplyScalar(-span).applyQuaternion(inv)
    normal.copy(pole).applyQuaternion(mount)
    heel.copy(anchor).applyQuaternion(mount).add(clasp)
    pin.copy(stem).applyQuaternion(mount)
    l=b=h=1e6;L=B=H=-1e6
    count=0
    for(let i=39;i>=0;i--){
      const a=path.link(i),p=stops[count]
      const e=major[count],f=minor[count++],angle=i%2?.96*Math.PI/2:i?-.05:0
      const ca=Math.cos(a[2]),sa=Math.sin(a[2])
      const sb=Math.sin(a[4]||0),cb=Math.cos(a[4]||0)
      e.copy(x).multiplyScalar(ca).addScaledVector(y,sa)
      f.copy(y).multiplyScalar(ca).addScaledVector(x,-sa).multiplyScalar(Math.cos(angle))
        .addScaledVector(z,cb*Math.sin(angle)).addScaledVector(e,-sb*Math.sin(angle)).applyQuaternion(inv)
      e.multiplyScalar(cb).addScaledVector(z,sb).applyQuaternion(inv)
      p.copy(x).multiplyScalar(a[0]-span).addScaledVector(y,a[1]).addScaledVector(z,a[3]||0).applyQuaternion(inv)
      l=Math.min(l,p.x);L=Math.max(L,p.x)
      b=Math.min(b,p.y);B=Math.max(B,p.y)
      h=Math.min(h,p.z);H=Math.max(H,p.z)
    }
    const p=stops[count++],a=path.link(41)[2]
    p.copy(x).multiplyScalar(-3.56*Math.cos(a)).addScaledVector(y,-3.56*Math.sin(a)).applyQuaternion(inv)
    l=Math.min(l,p.x);L=Math.max(L,p.x)
    b=Math.min(b,p.y);B=Math.max(B,p.y)
    h=Math.min(h,p.z);H=Math.max(H,p.z)
  }
  let m=0,solid=false,grip=false,kind='',extra=0
  function close(cell,x,y,z,r){
    m=0
    // The conical base is intentionally seated through the waistcoat.
    fixed=cell.part!=='Waistcoat'&&square(x-clasp.x)+square(y-clasp.y)+square(z-clasp.z)<square(22+r)
    grip=cell.focal
    extra=(cell.part==='Tailcoat'||cell.part==='Coat lining') ? .21 : 0
    solid=watchDistance(x,y,z,grip)<r+.27+extra
    {
      const d=r+8.81
      if(x>=l-d&&x<=L+d&&y>=b-d&&y<=B+d&&z>=h-d&&z<=H+d){
        for(let i=0;i<count;i++){
          const p=stops[i]
          if(square(p.x-x)+square(p.y-y)+square(p.z-z)<d*d)sweep[m++]=i
        }
      }
    }
    return solid||m||fixed
  }
  function inside(x,y,z,r){
    if(fixed&&nearGuide(x,y,z,r)){kind='guide';return true}
    if(solid&&watchDistance(x,y,z,grip)<r+.20+extra){kind='metal';return true}
    for(let i=0;i<m;i++){
      const n=sweep[i],p=stops[n],d=r+(n===count-1?6.14:8.57)
      const a=x-p.x,b=y-p.y,c=z-p.z,length=a*a+b*b+c*c
      if(length>=d*d)continue
      // An oval link is much thinner edge-on than its broad-phase sphere.
      // Measure across and normal to the plane. Scaling the radial error
      // by the minor radius bounds the distance to the centreline.
      if(n!==count-1){
        const e=major[n],f=minor[n],u=e.x*a+e.y*b+e.z*c,v=f.x*a+f.y*b+f.z*c
        const stop=n===39
        // The end station also carries a stop bead behind the eye.
        if(stop&&length+3.15*(2*u+3.15)<square(r+4.398)){kind='chain';return true}
        // The tangent of the ellipse at the radially projected point
        // gives a lower bound outside. Inside, use its minor radius.
        const U=u/(stop?6.8425:7.0875),V=v/(stop?4.2175:4.445),k=Math.sqrt(U*U+V*V)
        let radial=(k-1)*(stop?4.2175:4.445)
        if(k>1){
          const normal=square(U/(stop?6.8425:7.0875))+square(V/(stop?4.2175:4.445))
          radial=(k-1)*k/Math.sqrt(normal)
        }
        if(radial*radial+Math.max(0,length-u*u-v*v)>square(r+(stop?1.434:1.393)))continue
      }
      kind='chain'
      return true
    }
    return false
  }
  // Reject triangles by a bounding ball. Only divide one when its surface
  // is near a fitting. The four subtriangles together cover the original.
  function hit(ax,ay,az,bx,by,bz,cx,cy,cz,n){
    const x=(ax+bx+cx)/3,y=(ay+by+cy)/3,z=(az+bz+cz)/3
    const r=Math.sqrt(Math.max(square(x-ax)+square(y-ay)+square(z-az),
      square(x-bx)+square(y-by)+square(z-bz),square(x-cx)+square(y-cy)+square(z-cz)))
    if(!inside(x,y,z,r))return false
    if(r<=(solid ? .265 : .129)||n>=8||inside(x,y,z,0))return true
    const dx=(ax+bx)*.5,dy=(ay+by)*.5,dz=(az+bz)*.5
    const ex=(ax+cx)*.5,ey=(ay+cy)*.5,ez=(az+cz)*.5
    const fx=(bx+cx)*.5,fy=(by+cy)*.5,fz=(bz+cz)*.5
    return hit(ax,ay,az,dx,dy,dz,ex,ey,ez,n+1)||hit(bx,by,bz,dx,dy,dz,fx,fy,fz,n+1)||
      hit(cx,cy,cz,ex,ey,ez,fx,fy,fz,n+1)||hit(dx,dy,dz,ex,ey,ez,fx,fy,fz,n+1)
  }
  function probe(o,tick){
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
      r+=e.delta*dist(u,v,w)
    }
    if(!close(o,x,y,z,r))return ''
    if(o.children){
      for(let j=0;j<o.children.length;j++){
        const why=probe(o.children[j],tick)
        if(why)return why
      }
      return ''
    }
    const f=o.faces,p=o.out
    for(let i=0;i<f.length;i+=3){
      const A=f[i],B=f[i+1],C=f[i+2]
      skin(o,A,tick);skin(o,B,tick);skin(o,C,tick)
      const u=3*A,v=3*B,w=3*C
      if(hit(p[u],p[u+1],p[u+2],p[v],p[v+1],p[v+2],p[w],p[w+1],p[w+2],0)){
        if(kind==='guide')return 'guideCloth'
        return kind==='chain'?'clothChain':o.mode
      }
    }
    return ''
  }
  return {move,probe}
}

function matrix(m,q,v,a){
  const x=q.x,y=q.y,z=q.z,w=q.w
  m[0]=1-2*(y*y+z*z);m[1]=2*(x*y-z*w);m[2]=2*(x*z+y*w)
  m[4]=2*(x*y+z*w);m[5]=1-2*(x*x+z*z);m[6]=2*(y*z-x*w)
  m[8]=2*(x*z-y*w);m[9]=2*(y*z+x*w);m[10]=1-2*(x*x+y*y)
  m[3]=v.x-m[0]*a.x-m[1]*a.y-m[2]*a.z
  m[7]=v.y-m[4]*a.x-m[5]*a.y-m[6]*a.z
  m[11]=v.z-m[8]*a.x-m[9]*a.y-m[10]*a.z
}
export function garmentChecks(data,axes,parts){
  const list=[],byKey=new Map(),cells=[]
  const unit=data.unitMM
  function bone(k){
    if(byKey.has(k))return byKey.get(k)
    const [parent,[x,f,z]]=data.joints[k]
    const b={k,parent:parent?bone(parent):null,rest:V().set(x,z,f).multiplyScalar(unit),
      axes:axes.get(k),q:Q(),v:V(),mat:new Float64Array(12)}
    b.offset=b.rest.clone()
    if(b.parent)b.offset.sub(b.parent.rest)
    byKey.set(k,b)
    list.push(b)
    return b
  }
  const hip=bone('Pelvis')
  const a=data.suspension.start[1]
  const origin=V().set(a[0],a[2],a[1]).multiplyScalar(unit).sub(hip.rest)
  for(const node of parts){
    const part=node.userData.piece
    if(!obstruction(part))continue
    let rigid=node
    while(rigid&&!rigid.userData.joint)rigid=rigid.parent
    node.traverse(obj=>{
      if(!obj.geometry?.index||!obj.isMesh)return
      if(/guard hair|guard down|filaments|Fibre • Down|Ear tips|Ear lining/i.test(obj.material?.name||''))return
      const g=obj.geometry,att=g.attributes
      const n=att.position.count
      const p=new Float64Array(n*3)
      const joints=att.skinIndex?.array||new Uint8Array(4*n)
      const weights=att.skinWeight?.array||new Float32Array(4*n)
      let bones
      if(obj.isSkinnedMesh){
        bones=Array(obj.skeleton.bones.length)
        for(let i=0;i<joints.length;i++)if(weights[i]&&!bones[joints[i]]){
          bones[joints[i]]=bone(obj.skeleton.bones[joints[i]].userData.joint)
        }
        for(let i=0;i<n*3;i++)p[i]=att.position.array[i]*1000
      }else{
        if(!rigid)return
        const base=bone(rigid.userData.joint),v=base.rest
        bones=[base]
        for(let i=0;i<n;i++){
          p[3*i]=att.position.getX(i)*1000+v.x
          p[3*i+1]=att.position.getY(i)*1000+v.y
          p[3*i+2]=att.position.getZ(i)*1000+v.z
          weights[4*i]=1
        }
      }
      trimSplit(part,obj.material?.name||'',p,g.index.array,weights,joints,bones,cells)
    })
  }
  if(data.clearance){
    function unpack(str){
      if(Uint8Array.fromBase64)return Uint8Array.fromBase64(str).buffer
      const value=atob(str),p=new Uint8Array(value.length)
      for(let i=0;i<value.length;i++)p[i]=value.charCodeAt(i)
      return p.buffer
    }
    for(const s of data.clearance){
      const ids=new Uint8Array(unpack(s.joints)),weights=new Float32Array(unpack(s.weights))
      const pos=Float64Array.from(new Float32Array(unpack(s.position)),a=>a*1000)
      const bones=Array(s.keys.length)
      for(let i=0;i<ids.length;i++)if(weights[i]&&!bones[ids[i]])bones[ids[i]]=bone(s.keys[ids[i]])
      trimSplit(s.part,s.material||'',pos,new Uint16Array(unpack(s.indices)),weights,ids,bones,cells)
    }
  }
  const field=fields(),q=Q(),u=V(),seat=V(),roots=coarse(cells)
  let tick=0
  function check(pose,path,d,x,y,z,inv){
    tick++
    for(const j of list){
      if(!j.parent)continue
      j.q.copy(j.parent.q)
      j.v.copy(j.offset).applyQuaternion(j.q).add(j.parent.v)
      if(j.axes)for(let i=0;i<j.axes.length;i++){
        const a=j.axes[i],v=Math.min(a.max,Math.max(a.min,+pose[j.k]?.[i]||0))
        if(v)j.q.multiply(q.setFromAxisAngle(a.axis,v*Math.PI/180))
      }
    }
    seat.copy(origin).applyQuaternion(hip.q).add(hip.v).add(d)
    for(const j of list)matrix(j.mat,q.copy(inv).multiply(j.q),u.copy(j.v).sub(seat).applyQuaternion(inv),j.rest)
    field.move(path,d.length(),x,y,z,inv,hip.q)
    for(let i=0;i<roots.length;i++){
      const c=roots[i],why=field.probe(c,tick)
      if(why)return {reason:why,piece:c.part}
    }
    return null
  }
  return {check,keys:byKey.keys(),cells:cells.length,geometry:{list,byKey,cells,skin,matrix,V,Q}}
}
