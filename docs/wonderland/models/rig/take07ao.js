// Bake a pose or a user-authored timeline onto the shared glTF joint frames.
// Only the hierarchy is instantiated here. No new copies of meshes or skins.
import * as T from '../vendor/rig-three.js'
import {rotations,validDrive} from './gear07.js'
import {watchChain} from '../live-chain.js?edition=7y'
const V=(...a)=>new T.Vector3(...a),Q=()=>new T.Quaternion(),rad=Math.PI/180
const secondary=/^(Skirt|Ear|Tail|Coattail|Watch|Hair|Curl|Panel|Revers)/
const clamp=(v,l,h)=>Math.max(l,Math.min(v,h))

export function bakeTake({name,poses,seconds,controls,follow=true,unit=.00175,drive=null}){
  if(drive&&!validDrive(drive))throw Error('Choose a watch speed before saving.')
  if(!poses?.length||!(seconds>=0))throw Error('Choose a motion or pose.')
  return (g,append)=>{
    const joints={},tree=new T.Group(),q=Q(),rootQ=Q(),local=Q()
    const tracks=[],channels=[],samplers=[],bones=[],chain=[]
    const nodes=g.nodes.map((n,id)=>{
      const d=n.extras
      if(!(d?.joint||d?.link))return
      const o=new T.Group()
      o.userData=d
      if(n.translation)o.position.fromArray(n.translation)
      if(n.rotation)o.quaternion.fromArray(n.rotation)
      if(d.joint)joints[d.joint]=o
      if(d.link)chain.push({o,id})
      if(!d.joint)return o
      const key=d.joint
      const basis=(controls[key]||[]).map(([,v,l,h])=>[V(-v[0],-v[2],-v[1]).normalize(),l,h])
      if(basis.length||key==='Watch'||d.followRotation)bones.push({o,id,key,basis})
      return o
    })
    for(let i=0;i<nodes.length;i++){
      const n=nodes[i]
      if(n)for(const kid of g.nodes[i].children||[])if(nodes[kid])n.add(nodes[kid])
    }
    const root=joints.Root,watch=joints.Watch
    tree.add(root)
    const update=watchChain(T,tree,true)
    if(chain.length&&!update)throw Error('Missing chain attachment points.')
    const last=poses.length-1
    // Retain every source frame and interpolate sparse imports in joint space.
    // Extra link samples keep curved trajectories smooth on a linear GLB clock.
    const base=last?Math.max(1,Math.min(8,Math.ceil(seconds*(chain.length?132:24)/last),Math.floor(24000/last))):1
    // At 300×, a sweep travels 75° in 1/24 s. Never interpolate a
    // wrapped angle through a whole turn, even on sparse imported clips.
    const extra=drive&&last?Math.max(base,Math.ceil(24*seconds/last)):base
    const frames=last*extra+1
    if(frames>90000||frames*(bones.length*4+chain.length*7+3)>21000000)throw Error('Use a shorter motion or choose a single pose.')
    const attr=(id,path,v)=>{
      const dims=path==='rotation'?4:3
      tracks.push({id,path,v,dims,data:new Float32Array(frames*dims)})
    }
    attr(nodes.indexOf(root),'translation',root.position)
    for(const {o,id} of bones)attr(id,'rotation',o.quaternion)
    for(const {o,id} of chain){
      attr(id,'translation',o.position)
      attr(id,'rotation',o.quaternion)
    }
    const timers=new Float32Array(frames)
    for(let i=0;i<frames;i++){
      const a=Math.floor(i/extra),f=i/extra-a
      const before=poses[a],after=poses[Math.min(a+1,last)]
      const secondsIn=last?i*seconds/(frames-1):0
      timers[i]=secondsIn
      const clock=drive?rotations(drive,secondsIn):null
      for(const {o,key,basis} of bones){
        const src=clock?.[key]||before[key]||[],to=clock?.[key]||after[key]||src
        o.quaternion.identity()
        if(!follow&&secondary.test(key))continue
        for(let j=0;j<basis.length;j++){
          const [axis,low,high]=basis[j],x=src[j]||0
          let delta=(to[j]??x)-x
          if(key==='Root'&&j===2&&Math.abs(delta)>180)delta-=360*Math.sign(delta)
          let theta=x+f*delta
          if(key==='Root'&&j===2)theta=(theta+540)%360-180
          o.quaternion.multiply(q.setFromAxisAngle(axis,clamp(theta,low,high)*rad))
        }
      }
      // Auxiliary twists are never edited or interpolated as separate dials.
      for(const {o} of bones){
        if(!o.userData.followRotation)continue
        const [parent,weight]=o.userData.followRotation
        o.quaternion.identity().slerp(joints[parent].quaternion,weight)
      }
      const A=before.shift||[0,0,0],B=after.shift||A
      const at=j=>unit*((1-f)*(A[j]||0)+f*(B[j]??(A[j]||0)))
      root.position.set(at(0),at(2),at(1))
      if(watch){
        // The watch hangs in the Root frame. Remove the parent's rotation.
        watch.parent.getWorldQuaternion(local).invert().multiply(root.getWorldQuaternion(rootQ))
        watch.quaternion.premultiply(local)
        if(update&&update()>.00001)
          throw Error('Watch beyond reach at '+timers[i].toFixed(2)+' s. Bring the paw closer or hide the chain.')
      }
      for(const {data,dims,v} of tracks){
        const k=i*dims
        v.toArray(data,k)
        if(dims===4&&k>0){
          let dot=0
          for(let j=k;j<k+4;j++)dot+=data[j]*data[j-4]
          if(dot<0)for(let j=k;j<k+4;j++)data[j]=-data[j]
        }
      }
    }
    const input=append(timers,1)
    for(const {data,dims,id,path} of tracks){
      if(!data.every(Number.isFinite))throw Error('Invalid pose values.')
      const node=g.nodes[id],base=node[path]||(dims===4?[0,0,0,1]:[0,0,0])
      if(channels.length&&data.every((x,j)=>Math.abs(x-base[j%dims])<1e-8))continue
      // The posed model is visible immediately in software that doesn't play clips.
      if(frames===1)node[path]=Array.from(data)
      channels.push({sampler:samplers.length,target:{node:id,path}})
      samplers.push({input,output:append(data,dims),interpolation:'LINEAR'})
    }
    g.animations.push({name,channels,samplers})
  }
}
