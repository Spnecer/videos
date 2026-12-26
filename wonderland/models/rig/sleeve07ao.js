// Rabbit skin or coat against the standing collar. Both sections belong to
// the same resolution. Instantiate once, then call after jaw.move(pose).
const lower=/^(Forearm|Radius|Hand)\.[LR]$/
const slack=.004 // mm for float weights and bind transforms
export function lowerArmFit(body,collar,skin,pad=.04,upper=false){
  function tree(section,arm){
    const {mesh,tri,pos}=section
    const used=new Uint8Array(pos.length/3)
    // Cloth includes the entire untrimmed sleeve and both rolled edges.
    // In a deep bend the lower sleeve can come up past the shoulder.
    if(arm&&upper==='coat')used.fill(1)
    else if(arm)for(let k=0;k<mesh.weights.length;k++){
      if(!mesh.weights[k])continue
      const key=mesh.bones[mesh.ids[k]].k
      if(!upper){
        if(lower.test(key))used[k>>2]=1
      }else if(key==='UpperArm.L'||key==='UpperArm.R'){
        // Arm-dominant part of the shoulderFit patch in bind-space mm.
        const j=(k>>2)*3,x=Math.abs(pos[j]),y=pos[j+1]
        if(mesh.weights[k]>.50&&x>94&&x<196&&y>627&&y<756&&Math.abs(pos[j+2])<44)used[k>>2]=1
      }
    }
    const ids=[]
    for(let i=0;i<tri.length;i+=3){
      const a=tri[i],b=tri[i+1],c=tri[i+2]
      if(!arm||used[a]||used[b]||used[c])ids.push(i)
    }
    if(!ids.length)return null

    // Spatial order is computed once from the rest mesh. Keep faces near
    // the same point in the same branch even after the visible LOD changes.
    const spread=u=>{
      u&=1023
      u=(u|u<<16)&0x30000ff
      u=(u|u<<8)&0x300f00f
      u=(u|u<<4)&0x30c30c3
      return (u|u<<2)&0x9249249
    }
    const code=new Uint32Array(tri.length)
    for(const i of ids){
      const a=3*tri[i],b=3*tri[i+1],c=3*tri[i+2]
      for(let j=0;j<3;j++)
        code[i]|=spread((pos[a+j]+pos[b+j]+pos[c+j])/3+(j===0?512:j===1?0:512))<<(2-j)
    }
    ids.sort((a,b)=>code[a]-code[b])
    function split(start,end){
      const node={h:end-start,time:0,fitted:0,weights:[],faces:null,left:null,right:null,
        x:0,y:0,z:0,X:0,Y:0,Z:0}
      const support=node.weights
      function put(m,x,y,z,X,Y,Z){
        for(let i=0;i<support.length;i++){
          const d=support[i]
          if(d.m!==m)continue
          d.x=Math.min(d.x,x);d.y=Math.min(d.y,y);d.z=Math.min(d.z,z)
          d.X=Math.max(d.X,X);d.Y=Math.max(d.Y,Y);d.Z=Math.max(d.Z,Z)
          return
        }
        support.push({m,x,y,z,X,Y,Z})
      }
      if(node.h<=10){
        node.faces=ids.slice(start,end)
        for(const i of node.faces)for(let j=i;j<i+3;j++){
          const a=tri[j],x=pos[a*3],y=pos[a*3+1],z=pos[a*3+2]
          for(let k=a*4;k<a*4+4;k++)if(mesh.weights[k])put(mesh.bones[mesh.ids[k]].mat,x,y,z,x,y,z)
        }
      }else{
        let mid=(start+end)>>1
        const bit=1<<(31-Math.clz32(code[ids[start]]^code[ids[end-1]]))
        if(bit>0){
          let l=start,r=end-1
          while(r>l+1){const i=(l+r)>>1;if(code[ids[i]]&bit)r=i;else l=i}
          mid=r
        }
        node.left=split(start,mid);node.right=split(mid,end)
        for(const child of [node.left,node.right])for(const w of child.weights)
          put(w.m,w.x,w.y,w.z,w.X,w.Y,w.Z)
      }
      return node
    }
    const root=split(0,ids.length)
    // Each transformed vertex is a convex combination of joint-transformed
    // rest positions. Store each joint's own support box as centre and radii.
    function prepare(n){
      for(const q of n.weights){
        q.X=(q.X-q.x)*.5;q.Y=(q.Y-q.y)*.5;q.Z=(q.Z-q.z)*.5
        q.x+=q.X;q.y+=q.Y;q.z+=q.Z
      }
      if(n.left){prepare(n.left);prepare(n.right)}
    }
    prepare(root)
    return root
  }

  const A=tree(body,true),B=tree(collar,false)
  if(!A||!B)return ()=>Infinity
  let time=0,best=pad
  function move(node){
    if(node.time===time)return
    node.time=time
    let x=Infinity,y=Infinity,z=Infinity,X=-Infinity,Y=-Infinity,Z=-Infinity
    for(const t of node.weights){
      const {m,X:a,Y:b,Z:c}=t
      const u=m[0]*t.x+m[1]*t.y+m[2]*t.z+m[3],v=m[4]*t.x+m[5]*t.y+m[6]*t.z+m[7],w=m[8]*t.x+m[9]*t.y+m[10]*t.z+m[11]
      const i=Math.abs(m[0])*a+Math.abs(m[1])*b+Math.abs(m[2])*c
      const j=Math.abs(m[4])*a+Math.abs(m[5])*b+Math.abs(m[6])*c
      const k=Math.abs(m[8])*a+Math.abs(m[9])*b+Math.abs(m[10])*c
      x=Math.min(x,u-i);y=Math.min(y,v-j);z=Math.min(z,w-k)
      X=Math.max(X,u+i);Y=Math.max(Y,v+j);Z=Math.max(Z,w+k)
    }
    node.x=x;node.y=y;node.z=z;node.X=X;node.Y=Y;node.Z=Z
  }
  const p=new Float64Array(18),e=new Float64Array(18)
  function load(section,i,tick,n){
    const q=section.out
    for(let j=0;j<3;j++){
      const a=section.tri[i+j],k=n+3*j
      skin(section.mesh,a,tick)
      p[k]=q[a*3];p[k+1]=q[a*3+1];p[k+2]=q[a*3+2]
    }
  }
  function axis(x,y,z){
    const d=x*x+y*y+z*z
    if(d<1e-22)return 0
    const a=p[0]*x+p[1]*y+p[2]*z,b=p[3]*x+p[4]*y+p[5]*z,c=p[6]*x+p[7]*y+p[8]*z
    const u=p[9]*x+p[10]*y+p[11]*z,v=p[12]*x+p[13]*y+p[14]*z,w=p[15]*x+p[16]*y+p[17]*z
    return Math.max(Math.min(a,b,c)-Math.max(u,v,w),Math.min(u,v,w)-Math.max(a,b,c))/Math.sqrt(d)
  }
  // Separating axes include in-plane normals for coplanar contact.
  // Nonnegative result is a conservative gap, capped at pad.
  function pair(){
    for(let n=0;n<3;n++)if(Math.max(p[n],p[n+3],p[n+6])+best<=Math.min(p[n+9],p[n+12],p[n+15])||
      Math.max(p[n+9],p[n+12],p[n+15])+best<=Math.min(p[n],p[n+3],p[n+6]))return
    let d=0
    for(let b=0;b<=9;b+=9){
      for(let j=b;j<b+3;j++){e[j]=p[j+3]-p[j];e[j+3]=p[j+6]-p[j+3];e[j+6]=p[j]-p[j+6]}
      const x=e[b+1]*e[b+5]-e[b+2]*e[b+4],y=e[b+2]*e[b+3]-e[b]*e[b+5],z=e[b]*e[b+4]-e[b+1]*e[b+3]
      d=Math.max(d,axis(x,y,z))
      if(d>=best)return
      for(let j=b;j<b+9;j+=3)d=Math.max(d,axis(y*e[j+2]-z*e[j+1],z*e[j]-x*e[j+2],x*e[j+1]-y*e[j]))
      if(d>=best)return
    }
    for(let i=0;i<9;i+=3)for(let j=9;j<18;j+=3){
      d=Math.max(d,axis(e[i+1]*e[j+2]-e[i+2]*e[j+1],e[i+2]*e[j]-e[i]*e[j+2],e[i]*e[j+1]-e[i+1]*e[j]))
      if(d>=best)return
    }
    best=d
  }
  function test(a,b,tick){
    if(!best)return
    move(a);move(b)
    const s=best+slack
    if(a.X+s<b.x||a.Y+s<b.y||a.Z+s<b.z||b.X+s<a.x||b.Y+s<a.y||b.Z+s<a.z)return
    // On a bent shoulder a leaf's unweighted joint supports fan out.
    // Refit a surviving mixed leaf to the actually skinned positions once.
    if(upper&&a.faces&&a.weights.length>1&&a.fitted!==time){
      const o=body.out
      a.fitted=time
      a.x=a.y=a.z=Infinity;a.X=a.Y=a.Z=-Infinity
      for(const i of a.faces)for(let k=i;k<i+3;k++){
        const j=body.tri[k],l=j*3
        skin(body.mesh,j,tick)
        a.x=Math.min(a.x,o[l]);a.y=Math.min(a.y,o[l+1]);a.z=Math.min(a.z,o[l+2])
        a.X=Math.max(a.X,o[l]);a.Y=Math.max(a.Y,o[l+1]);a.Z=Math.max(a.Z,o[l+2])
      }
      if(a.X+s<b.x||a.Y+s<b.y||a.Z+s<b.z||b.X+s<a.x||b.Y+s<a.y||b.Z+s<a.z)return
    }
    if(a.faces&&b.faces){
      for(const i of a.faces){
        load(body,i,tick,0)
        for(const j of b.faces){
          load(collar,j,tick,9)
          pair()
          if(!best)return
        }
      }
    }else if(b.faces||(!a.faces&&a.h>=b.h)){
      test(a.left,b,tick);test(a.right,b,tick)
    }else{
      test(a,b.left,tick);test(a,b.right,tick)
    }
  }
  return tick=>{
    time++;best=pad
    test(A,B,tick)
    return best-pad
  }
}
