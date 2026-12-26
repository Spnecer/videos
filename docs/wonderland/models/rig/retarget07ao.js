/* BVH motion is interpreted as text on the user's device. This file is also
   imported by the numerical round-trip test. No input is uploaded or eval'd. */
import {Vector3,Quaternion,Group} from '../vendor/rig-three.js'
const V=(...v)=>new Vector3(...v), Q=()=>new Quaternion(), rad=Math.PI/180
const basis=[V(1,0,0),V(0,1,0),V(0,0,1)]
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b))
const xyz=([x,f,h])=>V(x,h,f)
const signAxis=(a,b,c)=>b.clone().cross(c).dot(a)
const aliases=new Map()
function register(key,...labels){for(const n of [key,...labels])aliases.set(n.toLowerCase().replace(/[\W_]/g,''),key)}
register('Pelvis','hips','hip','root','lowerbackbase')
register('Spine','lowerback','abdomen','spine00','spine01','abdomenlower')
register('Chest','chestupper','upperchest','spine1','spine2','spine3','spine02','spine03','thorax','upperback','chest1','chest2')
register('Neck','neck1','lowerneck','upperneck','neck01')
register('Head','head1')
for(const [s,side] of [['L','left'],['R','right']]){
  for(const [k,...labels] of [
    ['Clavicle','collar','clavicle','shoulder','collarbone'],
    ['Scapula','scapula','shoulderblade'],
    ['UpperArm','arm','upperarm','humerus','uparm'],
    ['Forearm','forearm','lowarm','lowerarm','elbow','ulna'],
    ['Radius','radius','forearmtwist','forearmtwist1','forearmtwist01','lowerarmtwist01'],
    ['Hand','hand','wrist'],['Thigh','upleg','thigh','hip','upperleg','femur'],
    ['Shin','shin','leg','calf','knee','lowerleg','tibia'],
    ['Foot','foot','ankle'],['Toes','toe','toes','toebase','toejoint','ball']
  ])register(k+'.'+s,...labels.flatMap(x=>[side+x,s+x,x+s,x+side]))
  for(const f of ['Thumb','Index','Middle','Ring','Little']){
    for(const [index,suffix] of ['','Mid','Tip'].entries()){
      const names=f==='Little'?['Little','Pinky']:[f]
      const labels=names.flatMap(x=>[x+String(index+1),'hand'+x+String(index+1),x+'0'+(index+1)])
      register(f+suffix+'.'+s,...labels.flatMap(x=>[side+x,s+x,x+s]))
    }
  }
}
function canonical(s){
  const k=s.split(':').pop().toLowerCase().replace(/[\W_]/g,'').replace(/^(mixamorig\d*|bip0*1|bip0*2|armature)/,'')
  return aliases.get(k)
}
function parse(text){
  if(text.length>24*1024*1024)throw Error('Use a BVH under 24 MB.')
  const tok=/[^\s{}]+|[{}]/g, nodes=[], channels=[]
  const next=()=>tok.exec(text)?.[0]
  function need(name){
    if(next()?.toUpperCase().replace(/:$/,'')!==name)throw Error('Expected '+name+' in the BVH file.')
  }
  function num(max=1e7){
    const x=Number(next())
    if(!Number.isFinite(x)||Math.abs(x)>max)throw Error('Invalid or missing motion value.')
    return x
  }
  function count(max){
    const x=num(max)
    if(!Number.isInteger(x)||x<0)throw Error('Expected a positive whole number.')
    return x
  }
  function read(parent){
    const name=next()
    if(nodes.length>=384||!name||name.length>256)throw Error('Unknown hierarchy or too many joints.')
    need('{');need('OFFSET')
    const offset=V(num(),num(),num())
    const rest=offset.clone().add(parent?.rest||V())
    const node={name,parent,rest,rot:Q(),key:canonical(name)}
    nodes.push(node)
    need('CHANNELS')
    const n=count(6)
    for(let i=0;i<n;++i){
      const ch=next()?.toLowerCase()
      if(!/^[xyz](rotation|position)$/.test(ch))throw Error('Use XYZ rotation and position channels.')
      const index='xyz'.indexOf(ch[0])
      channels.push({node,axis:basis[index],index,rotate:ch.endsWith('rotation')})
    }
    while(true){
      const part=next()?.toUpperCase()
      if(part==='}')break
      if(part==='JOINT')read(node)
      else if(part==='END'){
        need('SITE');need('{');need('OFFSET')
        node.end=V(num(),num(),num());need('}')
      }else throw Error('Could not read the joint tree.')
    }
  }
  need('HIERARCHY');need('ROOT');read(null)
  need('MOTION');need('FRAMES')
  const frames=count(18000)
  need('FRAME');need('TIME')
  const interval=num(2)
  if(frames<2||interval<.001||frames*channels.length>3200000||frames*interval>360)throw Error('Use a short clip with at least two frames and up to six minutes.')
  const turn=Q()
  function frame(){
    const pos=V()
    for(const node of nodes)node.rot.identity()
    for(const {node,axis,index,rotate} of channels){
      const v=num()
      if(rotate)node.rot.multiply(turn.setFromAxisAngle(axis,v*rad))
      else if(!node.parent)pos.setComponent(index,v)
    }
    for(const n of nodes)if(n.parent)n.rot.premultiply(n.parent.rot)
    return pos
  }
  return {nodes,interval,frames,frame,finish(){if(next()!=null)throw Error('Extra movement data after the last frame.')}}
}
function worldBasis(mapped){
  const delta=(i,j)=>mapped.get(i)?.rest.clone().sub(mapped.get(j)?.rest||V())
  // Snap the torso to its dominant vertical axis so an A-pose with a slight
  // spine lean is not mistaken for a rotation of the coordinate system.
  const up=delta('Neck','Pelvis')||delta('Head','Pelvis')||delta('Chest','Pelvis')||V(0,1,0)
  const primary=up.toArray().map(Math.abs), biggest=primary.indexOf(Math.max(...primary))
  const y=basis[biggest].clone().multiplyScalar(Math.sign(up.getComponent(biggest))||1)
  let x=V(1,0,0)
  for(const name of ['Thigh','UpperArm','Clavicle','Hand']){
    if(mapped.has(name+'.L')&&mapped.has(name+'.R')){x=delta(name+'.L',name+'.R');break}
  }
  const z=x.clone().cross(y).normalize()
  if(z.lengthSq()<.9)return Q()
  x=y.clone().cross(z).normalize()
  return Q().setFromRotationMatrix(new Group().matrix.makeBasis(x,y,z)).invert()
}
function solve(ch){
  const x=ch[0].axis,y=ch[1]?.axis||(Math.abs(x.y)<.8?basis[1]:basis[0])
  const z=x.clone().cross(y).normalize(), b=z.clone().cross(x)
  const v=V(),w=V(),u=V()
  const sign=ch.length>2&&signAxis(ch[2].axis,x,b)<0?-1:1
  return q=>{
    if(ch.length===1){
      let angle=2*Math.atan2(x.x*q.x+x.y*q.y+x.z*q.z,q.w)
      if(angle>Math.PI)angle-=2*Math.PI
      if(angle< -Math.PI)angle+=2*Math.PI
      return [angle/rad]
    }
    v.copy(z).applyQuaternion(q);w.copy(b).applyQuaternion(q);u.copy(x).applyQuaternion(q)
    const s=clamp(x.dot(v),-1,1)
    const a=Math.abs(s)>.9999999?Math.atan2(z.dot(w),b.dot(w)):Math.atan2(-b.dot(v),z.dot(v))
    const result=[a/rad,Math.asin(s)/rad]
    if(ch.length===3)result.push(Math.abs(s)>.9999999?0:sign*Math.atan2(-x.dot(w),x.dot(u))/rad)
    return result
  }
}

export function decodeBVH(text,data,axes){
  const source=parse(text),mapped=new Map()
  const {joints}=data
  // Multiple spine or neck segments collapse to the most distal matching
  // frame. Its accumulated orientation includes the intervening joints.
  for(const n of source.nodes)if(n.key&&axes.has(n.key))mapped.set(n.key,n)
  if(!mapped.has('Pelvis'))mapped.set('Pelvis',source.nodes[0])
  if(mapped.size<4)throw Error('Use a humanoid BVH with named hips, limbs and spine.')
  for(const side of ['.L','.R']){
    const thumb=source.nodes.find(n=>n.key==='ThumbMid'+side)
    if(thumb&&axes.has('ThumbBase'+side)&&mapped.has('Thumb'+side)){
      // The first link of a three-segment BVH thumb is the metacarpal.
      mapped.set('ThumbBase'+side,mapped.get('Thumb'+side))
      mapped.set('Thumb'+side,thumb)
    }else if(thumb&&!mapped.has('ThumbTip'+side)&&axes.has('ThumbTip'+side))mapped.set('ThumbTip'+side,thumb)
  }
  const up=worldBasis(mapped), inv=up.clone().invert()
  const dst=k=>xyz(joints[k][1]),src=k=>mapped.get(k).rest.clone().applyQuaternion(up)
  const ratios=[]
  for(const side of ['.L','.R']){
    const foot='Foot'+side,knee='Shin'+side,hip='Thigh'+side
    if([foot,knee,hip].every(k=>mapped.has(k))){
      const length=src(foot).distanceTo(src(knee))+src(knee).distanceTo(src(hip))
      if(length>.00001)ratios.push((dst(foot).distanceTo(dst(knee))+dst(knee).distanceTo(dst(hip)))/length)
    }
  }
  if(!ratios.length&&mapped.has('Head')){
    const d=src('Head').distanceTo(src('Pelvis'))
    if(d>.00001)ratios.push(dst('Head').distanceTo(dst('Pelvis'))/d)
  }
  const scale=ratios.length?ratios.reduce((a,b)=>a+b)/ratios.length:1
  const parts=new Map(), root={rot:Q(),align:Q()}
  function build(key){
    if(parts.has(key))return parts.get(key)
    const par=joints[key][0],parent=par&&axes.has(par)?build(par):root
    const ch=axes.get(key),name=key.split('.')[0],side=key.slice(-2)
    const tip=({UpperArm:'Forearm',Forearm:'Hand',Thigh:'Shin',Shin:'Foot'})[name]+side
    let align=Q(),node=mapped.get(key)
    if(node&&mapped.has(tip)){
      const from=dst(tip).sub(dst(key)).normalize(),to=src(tip).sub(src(key)).normalize()
      if(from.lengthSq()>.9&&to.lengthSq()>.9&&from.distanceTo(to)>1e-6)align.setFromUnitVectors(from,to)
    }else if(parent!==root&&!/^(Foot|Toes|Clavicle|Scapula)\./.test(key))align.copy(parent.align)
    if(name==='Radius'&&!node)node=mapped.get('Hand'+side)||mapped.get('Forearm'+side)
    const part={key,parent,ch,align,node,angles:solve(ch),rot:Q()}
    parts.set(key,part)
    return part
  }
  for(const k of axes.keys())if(joints[k])build(k)
  const poses=[],target=Q(),one=Q(),constrained=new Set()
  let origin
  for(let f=0;f<source.frames;f++){
    const p=source.frame().applyQuaternion(up)
    origin??=p.clone()
    p.sub(origin).multiplyScalar(scale)
    if(p.length()>100000)throw Error('Motion scale is too large. Check the source bone lengths.')
    const pose={shift:[p.x,p.z,p.y]}
    for(const {key,parent,ch,align,node,angles,rot} of parts.values()){
      rot.copy(parent.rot)
      if(!node)continue
      target.copy(up).multiply(node.rot).multiply(inv).multiply(align)
      const local=one.copy(rot).invert().multiply(target)
      if(key==='Pelvis'){
        // Carry large heading changes in the stage root, avoiding a 30° hip stop.
        const yaw=angles(local)[2]
        if(Math.abs(yaw)>ch[2].max||yaw<ch[2].min){
          pose.Root=[0,0,yaw]
          parent.rot.setFromAxisAngle(axes.get('Root')[2].axis,yaw*rad)
          rot.copy(parent.rot)
          local.copy(rot).invert().multiply(target)
        }else pose.Root=[0,0,0]
      }
      const values=angles(local)
      pose[key]=ch.map(({axis,min,max},i)=>{
        const x=clamp(values[i],min,max)
        if(Math.abs(values[i]-x)>.05)constrained.add(key)
        rot.multiply(one.setFromAxisAngle(axis,x*rad))
        return Math.round(x*1e5)/1e5
      })
    }
    poses.push(pose)
  }
  source.finish()
  return {poses,seconds:(source.frames-1)*source.interval,matched:mapped.size,constrained:[...constrained]}
}
export function normalizeJSON(clip,axes){
  if(!clip||!Array.isArray(clip.poses)||clip.poses.length<2||clip.poses.length>18000||
      !Number.isFinite(clip.seconds)||clip.seconds<.04||clip.seconds>360)throw Error('Choose a motion JSON file with duration and poses.')
  const names=new Set(), constrained=new Set()
  for(const pose of clip.poses){
    if(!pose||typeof pose!=='object'||Array.isArray(pose))throw Error('Expected joint angles for each pose.')
    for(const name of Object.keys(pose))if(axes.has(name)||name==='shift')names.add(name)
  }
  if(![...names].some(key=>key!=='shift'))throw Error('No matching joint controls.')
  const poses=clip.poses.map(pose=>{
    const clean={}
    for(const key of names){
      const ch=key==='shift'?[0,0,0]:axes.get(key),values=pose[key]??[]
      if(!Array.isArray(values)||values.length>3||!values.every(Number.isFinite))throw Error('Invalid values in '+key)
      clean[key]=ch.map((c,i)=>{
        const n=values[i]??0,x=clamp(n,c.min??-100000,c.max??100000)
        if(n!==x)constrained.add(key)
        return x
      })
    }
    return clean
  })
  return {poses,seconds:clip.seconds,matched:names.size-Number(names.has('shift')),constrained:[...constrained]}
}
export function compose(keys,seconds,axes){
  if(keys.length<2)throw Error('Add at least two poses.')
  const dense=normalizeJSON({poses:keys,seconds:seconds*(keys.length-1)},axes)
  const ticks=Math.max(2,Math.round(seconds*24)),poses=[]
  for(let i=1;i<keys.length;i++){
    const from=dense.poses[i-1],to=dense.poses[i]
    for(let n=0;n<ticks;n++){
      const u=n/ticks,t=u*u*(3-2*u),frame={}
      for(const [k,v] of Object.entries(from))frame[k]=v.map((a,j)=>{
        const delta=to[k][j]-a
        const short=k==='Root'&&j===2&&Math.abs(delta)>180
        const value=a+(short?delta-360*Math.sign(delta):delta)*t
        return Math.round((short?(value+540)%360-180:value)*1e5)/1e5
      })
      poses.push(frame)
    }
  }
  poses.push(dense.poses.at(-1))
  return {...dense,poses}
}

/* Given an already solved body, integrate damped angular offsets for garments.
   Restoring torques are design parameters. This is additive motion, not contact
   simulation. Input frames stay untouched so either take can be selected. */
export function followThrough(frames,seconds,axes,amount=1){
  if(frames.length<2||!(seconds>0))throw Error('Choose a motion with at least two frames.')
  const dt=seconds/(frames.length-1)
  const steps=Math.max(1,Math.ceil(dt*120)),h=dt/steps
  const poses=[],state=new Map(),constrained=new Set()
  const at=(i,k,j=0)=>frames[clamp(i,0,frames.length-1)][k]?.[j]||0
  const diff=(a,b)=>((a-b+540)%360+360)%360-180
  function angular(i,k,j){return diff(at(i+1,k,j),at(i-1,k,j))/(2*dt)}
  function acceleration(i,j){
    if(i===0||i===frames.length-1)return 0
    return clamp((at(i+1,'shift',j)-2*at(i,'shift',j)+at(i-1,'shift',j))/(dt*dt),-3100,3100)
  }
  for(let i=0;i<frames.length;i++){
    const pose={...frames[i]}
    const ax=acceleration(i,0),af=acceleration(i,1)
    const head=j=>['Head','Neck','Chest','Spine','Pelvis','Root'].reduce((n,k)=>n+angular(i,k,j),0)
    const heading=angular(i,'Pelvis',2)+angular(i,'Root',2)
    function add(k,targets,hz,damping){
      if(!axes.has(k))return
      if(!state.has(k))state.set(k,targets.map(()=>({x:0,v:0})))
      pose[k]=targets.map((target,j)=>{
        const spring=state.get(k)[j],limit=axes.get(k)[j]
        const omega=2*Math.PI*hz
        for(let s=0;s<steps;s++){
          const a=omega*omega*(target*amount-spring.x)-2*damping*omega*spring.v
          spring.v+=a*h
          spring.x+=spring.v*h
        }
        const v=at(i,k,j)+spring.x,bounded=clamp(v,limit.min,limit.max)
        if(Math.abs(bounded-v)>.05)constrained.add(k)
        return Math.round(bounded*1e4)/1e4
      })
    }
    const hp=head(0),ht=head(1),hy=head(2)
    add('Hair',[clamp(.015*hp-.0018*af,-3.15,3.15),clamp(-.016*ht+.0022*ax,-2.61,2.61),clamp(-.017*hy,-3.25,3.25)],1.86,.51)
    for(const [side,s] of [['.L',1],['.R',-1]]){
      const hip=at(i,'Thigh'+side,1),knee=at(i,'Shin'+side)
      const stride=angular(i,'Thigh'+side,1),reach=Math.abs(angular(i,'Thigh'+side,0))
      const swing=hip-.45*knee
      add('Skirt'+side,[.145*swing-.024*stride-.004*af,.14*Math.max(0,at(i,'Thigh'+side))+.031*reach-.0038*s*ax+.021*s*heading],1.29,.53)
      add('Coattail'+side,[.26*knee-.12*hip+.05*stride+.006*af,.06*reach+.0041*s*ax+.026*s*heading],1.53,.61)
      add('Panel'+side,[.024*s*heading+.035*stride,.074*Math.max(0,hip)-.016*stride,.024*reach-.003*s*ax],1.61,.62)
      // The lapel rolls inward as the arm passes in front of the chest.
      // Shoulders remain independent. Clamp the loaded spring to its stop.
      if(axes.has('Revers'+side)){
        const u=clamp((at(i,'UpperArm'+side,1)-29)/43,0,1)
        const v=clamp((at(i,'UpperArm'+side,0)-1)/20,0,1)
        const fold=Math.max(20*u*u*(3-2*u),6*v*v*(3-2*v))
        add('Revers'+side,[Math.max(0,fold-at(i,'Revers'+side))],4.6,.89)
      }
      const curl=[.021*hp-.0023*af,s*(-.018*ht+.0023*ax),-.032*s*hy]
      add('Curl'+side,curl,1.81,.53)
      const lag=pose['Curl'+side]||[]
      add('CurlTip'+side,curl.map((v,j)=>.63*v+.81*((lag[j]||0)-at(i,'Curl'+side,j))),1.33,.46)
      const ear=[s*(-.044*ht-.005*ax),.056*hp+.005*af,-.041*s*hy]
      add('Ear'+side,ear,2.08,.41)
      // Drive the small joint from the moving ear base as well as the head.
      // Keep any hand-keyed tip motion under this separate dynamic layer.
      const base=pose['Ear'+side]||[]
      add('EarTip'+side,ear.map((v,j)=>{
        const earSpeed=angular(i,'Ear'+side,j)
        const baseLag=(base[j]||0)-at(i,'Ear'+side,j)
        return 18*Math.tanh((.67*baseLag+.24*v-.061*earSpeed)/18)
      }),2.852,.414)
    }
    add('Tail',[-.08*angular(i,'Spine',0)+.0045*af],2.53,.49)
    poses.push(pose)
  }
  if(!state.size)throw Error('Open a dressed character to add follow-through.')
  return {poses,seconds,matched:state.size,constrained:[...constrained]}
}