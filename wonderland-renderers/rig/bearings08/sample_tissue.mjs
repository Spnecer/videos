// Sample the radius of every visible guided strand, not only the centreline.
// Use the actual skin matrices and the bounded radial response from cage.py.
export function tissueSampler(file,read,bones,assessment){
 const records=JSON.parse(read(file)).filter(x=>assessment(x.name))
 const delta=(a,b)=>a.map((v,i)=>v-b[i])
 const len=v=>Math.hypot(...v),unit=v=>v.map(t=>t/len(v))
 const cross=([a,b,c],[x,y,z])=>[b*z-c*y,c*x-a*z,a*y-b*x]
 for(const p of records){
   p.rest=p.anchors.slice(1).map((q,i)=>len(delta(q[1],p.anchors[i][1]))*1.75)
   p.indices=p.anchors.map(x=>bones.indexOf(x[0]))
   if(p.indices.some(v=>v<0))throw Error('Missing joint in '+p.name)
 }
 if(!records.length)throw Error('No matching tissue')
 const total=v=>v.reduce((x,y)=>x+y,0)
 const scale=ratio=>Math.max(.8,Math.min(1.3,ratio**.425))
 return {
   names:records.map(x=>x.name),
   sample(m,visit,precision=1){
    const steps=precision===1?6:18,sides=precision===1?6:12
    for(const p of records){
      const pts=p.anchors.map(([,v],i)=>{
        const M=m.skin[p.indices[i]], [x,z,y]=v
        return [0,4,8].map(j=>(M[j]*x+M[j+1]*y+M[j+2]*z)*1.75+M[j+3]*1000)
      })
      const lens=pts.slice(1).map((q,i)=>len(delta(q,pts[i])))
      const grouped=scale(total(p.rest)/total(lens))
      for(let i=0;i<lens.length;i++){
        const a=pts[i],d=delta(pts[i+1],a),e=unit(d),x=unit(cross(e,Math.abs(e[1])<.98?[0,1,0]:[0,0,1])),z=cross(e,x)
        const belly=p.kind==='Muscle'&&p.belly===i
        // A non-circular belly has to roll with its parent. Directions
        // in the source use design axes and the skin matrix is glTF Y-up.
        const cut=belly&&p.section
        let minor,major
        if(cut){
          if(p.indices[i]!==p.indices[i+1])throw Error('Moving profile axis')
          const M=m.skin[p.indices[i]],[u,v,w]=cut.axis
          minor=unit([0,4,8].map(j=>M[j]*u+M[j+1]*w+M[j+2]*v))
          major=unit(cross(minor,e))
        }
        const base=1.75*p.r*(belly?(p.volumePath?grouped:scale(p.rest[i]/lens[i])):(p.kind==='Muscle'?(p.cordRadius??p.r*.255)/p.r:1.))
        for(let j=0;j<=steps;j++){
          const t=j/steps,q=a.map((v,n)=>v+d[n]*t)
          const b=base*(belly?.196+.804*Math.sin(Math.PI*t)**1.39:.98)
          visit(...q,p.name,i,j,-1,b)
          for(let k=0;k<sides;k++){
            const angle=2*Math.PI*k/sides,u=Math.cos(angle)*b,v=Math.sin(angle)*b
            if(cut){
              const off=cut.bias*Math.min(1,t*18/cut.fadeIn,(1-t)*18/cut.fadeOut)
              const l=off*b+cut.ratio*u,h=cut.breadth*v
              visit(...q.map((a,n)=>a+l*minor[n]+h*major[n]),p.name,i,j,k,b)
            }else visit(q[0]+u*x[0]+v*z[0],q[1]+u*x[1]+v*z[1],q[2]+u*x[2]+v*z[2],p.name,i,j,k,b)
          }
        }
      }
    }
   }
 }
}
