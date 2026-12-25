// A station gives [along, up, tangent angle, across, inclination] in the arc frame.
// The last two coordinates are optional for historical planar fittings.
// The fixed pitch is a chord, so no inverse arc-length approximation is needed.
export function chainPath(spec, span, cosine, unit=1){
  const n=spec.intervals,h=unit*spec.pitch
  const feed=spec.takeup
  const stored=feed?Math.max(0,Math.min(feed.maximum,n-feed.slack-span/h)):0
  const slide=feed?.limit==='slide'
  const free=n-stored,d=Math.min(slide?1:.99999,span/(h*free))
  if(slide&&span>=n*h-1e-13){
    // If a manually set wrist exceeds the chain length the loose end
    // leaves its guide. Drag handles in the editor stop just before this.
    return {link:i=>[i===n+1?span:span-(n-i%n)*h,0,0],stored:0,free:n,overrun:Math.max(0,span-n*h)}
  }
  let alpha=Math.sqrt(1-d)*(Math.PI+(Math.sqrt(6)-Math.PI)*d)
  for(let i=0;i<4;i++){
    const u=alpha/free
    alpha-=(Math.sin(alpha)-free*d*Math.sin(u))/(Math.cos(alpha)-d*Math.cos(u))
  }
  const r=slide?h*.5/Math.sin(alpha/free):span>1e-8?.5*span/Math.sin(alpha):h*.5/Math.sin(alpha/free)
  const angle=i=>alpha*(2*(i-stored)/free-1)
  const j=Math.floor(stored),f=stored-j
  const down=-Math.acos(Math.max(-1,Math.min(1,cosine)))
  if(feed?.turnLimit){
    const limit=feed.turnLimit*Math.PI/180
    const base=-alpha+alpha/free
    const q=2*alpha/free
    const guide=k=>base+Math.max(-k*limit,Math.min(k*limit,down-base))
    const chord=i=>i>j?base+q*(i-stored):(1-f)*guide(j-i)+f*guide(j+1-i)
    // The following pitch bends towards the chest only once it has
    // cleared the eyelet. A return inside the vest needs a second axis.
    let incline=()=>0
    const pocket=feed.lining
    if(pocket){
      const clamp=x=>Math.min(1,Math.max(0,x))
      const smooth=x=>{const t=clamp(x);return t*t*(3-2*t)}
      const u=Math.min(1.25,Math.max(-1.25,2*(down+1)))
      const v=Math.min(1.25,Math.max(-1.25,4*(-base-1.75)))
      const g=Math.abs(down-base)/limit
      const onset=Math.max(pocket.start+.19*v,
        g+.44+pocket.offset*smooth((g-3.1)/.75)*smooth((v+.48)/.7))
      const sweep=pocket.tilt-3.48*u-.92*v
      const slope=-.9-4.4*u+5.52*v
      const taper=(5.1+pocket.tip*smooth((v-.58)/.21)
        -4.5*smooth((g-3.1)/.58)*smooth((v-.03)/.41))*smooth((v+.32)/.96)
      const bank=k=>{
        const a=Math.min(Math.max(0,k-onset)*pocket.rate,sweep)
          +clamp((k-6)/10)*slope-smooth((k-7.5)/6)*taper
        return -Math.max(0,a)*Math.PI/180
      }
      incline=i=>i>j?0:(1-f)*bank(j-i)+f*bank(j+1-i)
    }
    // Recover the hidden run backwards, one rigid pitch at a time.
    const poses=[]
    let x=span,z=0,y=0
    for(let i=n-1;i>=0;i--){
      const v=chord(i),b=incline(i)
      if(i>j){
        const a=angle(i)
        x=span*.5+r*Math.sin(a)
        z=-r*(Math.cos(a)-Math.cos(alpha))
      }else{
        x-=h*Math.cos(v)*Math.cos(b)
        z-=h*Math.sin(v)*Math.cos(b)
        y-=h*Math.sin(b)
      }
      poses[i]=[x,z,(v+chord(i-1))*.5]
      if(pocket)poses[i].push(y,(b+incline(i-1))*.5)
    }
    const swivel=[span,0,chord(n-1)]
    return {link:i=>i===n+1?swivel:poses[i%n],stored,free}
  }
  const theta=angle(j+1),entry=(theta-alpha/free)*(1-f)+down*f
  const x0=span*.5+r*Math.sin(theta)-h*Math.cos(entry)
  const z0=-r*(Math.cos(theta)-Math.cos(alpha))-h*Math.sin(entry)
  function link(index){
    const i=feed?index%n:index
    if(i<=j){
      const offset=h*(i-j)
      return [x0+offset*Math.cos(down),z0+offset*Math.sin(down),i===j?angle(i)*(1-f)+down*f:down]
    }
    const a=angle(i)
    return [span*.5+r*Math.sin(a),-r*(Math.cos(a)-Math.cos(alpha)),a]
  }
  return {link, stored, free}
}
