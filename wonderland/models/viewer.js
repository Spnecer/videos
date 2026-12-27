// Three.js r188, GLTFLoader and OrbitControls are bundled in vendor/rig-three.js.
// No external texture, font, CDN or frame loop is needed for a still model.
import * as T from './vendor/rig-three.js?v=6'
import {finishSurface} from './fabrics.js'
import {finish07} from './finish07.js'
import {printRoom} from './press07.js'
import {windowLight} from './reflector07.js'
import {reflectedLight} from './bounce07.js?set=7ai'
import {textile07} from './textile07.js?weave=4'
import {studioColour} from './colour07.js?weave=5'
import {trackFootShadows} from './footShadows.js'
import {readModel} from './load07.js?edition=7at'
import {watchChain} from './live-chain.js'
import {showPiece} from './piece07.js?pair=1'
const tweedEdition=id=>['v7','fitting7as','fitting7at'].includes(id)
const measuredEdition=id=>['v7','fitting7ar','fitting7as','fitting7at'].includes(id)
const articulated = spec => ['fitting7k','fitting7u','fitting7x','fitting7y','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(spec.edition) && !spec.isolated

const vec = (x=0, y=0, z=0) => new T.Vector3(x, y, z)
const key = name => String(name || '').split('|').pop().trim().toLowerCase()
  .replace(/[-_ ]+/g,' ').replace(/^(alice|white rabbit) /,'')
const tau = Math.PI * 2
const modes = new Set(['turntable','count','curious','greeting','watch','curiosity','clip','portrait','turn','reach','bow','guard','balance','steps','drill','rise','rest'])
const pairedWidth=mode=>({rest:1.45,balance:1.328,guard:1.19,portrait:.954,steps:1.43,drill:1.24})[mode]||1.074

// A tiny equirectangular studio. Pale panels and dark flags give reflective
// gold distinct edges even on devices without the budget for a full HDR dome.
function studioMap() {
  const width = 128, height = 64
  const pixels = new Uint8Array(width * height * 4)
  for (let y=0; y<height; y++) for (let x=0; x<width; x++) {
    const u=x/width, v=y/height
    let c = v>.48 ? .12 : .067
    if (v>.78 || (v>.38 && v<.7 && ((u>.1&&u<.21)||(u>.62&&u<.71)||(u>.81&&u<.85)))) c=1
    pixels.set([255*c,244*c,225*c,255], (y*width+x)*4)
  }
  const map = new T.DataTexture(pixels, width, height)
  map.mapping = T.EquirectangularReflectionMapping
  map.needsUpdate = true
  return map
}

function softShadow() {
  const bmp = document.createElement('canvas')
  bmp.width = bmp.height = 128
  const ctx = bmp.getContext('2d')
  const grad = ctx.createRadialGradient(64,64,0,64,64,64)
  for (const [pos,opacity] of [[0,.94],[.22,.72],[.48,.31],[.73,.08],[1,0]]) {
    grad.addColorStop(pos, 'rgba(255,255,255,'+opacity+')')
  }
  ctx.fillStyle = grad
  ctx.fillRect(0,0,128,128)
  return new T.CanvasTexture(bmp)
}

function disposeAsset(asset) {
  const buffers = new Set()
  asset.scene.traverse(node => {
    if (!node.isMesh) return
    buffers.add(node.geometry)
    for (const m of [node.material].flat()) {
      buffers.add(m)
      for (const v of Object.values(m)) if (v?.isTexture) buffers.add(v)
    }
  })
  buffers.forEach(resource => resource.dispose())
}

// Play authored joint animation for each character on its own skeleton.
// A plain Object3D clone leaves a skinned mesh linked to the source skeleton.
function assembleTailored(asset,spec,pair){
  const node=asset.scene.clone(true),map=new Map()
  function index(src,copy){
    map.set(src,copy)
    src.children.forEach((v,i)=>index(v,copy.children[i]))
  }
  index(asset.scene,node)
  const props=[],skins=new Map()
  // Keep wardrobe visibility independent from the clip's prop schedule.
  const wardrobe=spec.wardrobe
  let carrying=true
  function dress(){
    if(!wardrobe)return
    for(const o of map.values()){
      const {piece,layer}=o.userData
      if(piece)o.visible=wardrobe.has(piece,layer)&&(!rabbit||layer!=='Props'||carrying)
    }
  }
  function disposeSkins(){for(const skin of skins.values())skin.dispose()}
  const rabbit=spec.actor==='White Rabbit'
  for(const [src,o] of map){
    if(src.isSkinnedMesh){
      // GLTFLoader can bind many materials and separate parts to the same rig.
      // Share a palette within this figure, never across animation mixers.
      if(!skins.has(src.skeleton)){
        const skeleton=src.skeleton.clone()
        skeleton.bones=src.skeleton.bones.map(b=>map.get(b))
        skins.set(src.skeleton,skeleton)
      }
      o.bind(skins.get(src.skeleton),src.bindMatrix)
    }
    if(rabbit&&o.userData.layer==='Props')props.push(o)
    finishSurface(o)
    if(o.isMesh)windowLight(o.material)
    if(['v7','fitting7u','fitting7x','fitting7y','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at'].includes(spec.edition))textile07(T,o,['v7','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at'].includes(spec.edition),measuredEdition(spec.edition),tweedEdition(spec.edition))
    if(articulated(spec)||spec.edition==='v7')finish07(o)
  }
  const stand=new T.Group(),pivot=new T.Group()
  stand.add(pivot);pivot.add(node)
  if(spec.isolated&&/^(v7|fitting7(?:z|[a-z]{2}))$/.test(spec.edition)){
    if(spec.previewNames){
      // A pair shares each original lightweight rig between character and
      // part views. Keep transforms for hidden pieces such as the clasp.
      const wanted=new Set(spec.previewNames),found=new Set()
      for(const o of map.values()){
        if(!o.userData.piece)continue
        const title=o.userData.piece
        o.visible=wanted.has(title)
        if(o.visible)found.add(title)
      }
      if(found.size!==wanted.size)throw Error('Missing pieces in this fitting.')
    }
    const suspend=rabbit?watchChain(T,node):null
    return showPiece(T,asset,spec,node,stand,pivot,disposeSkins,suspend)
  }
  if(spec.isolated){
    const oblique=/hair-clip/.test(spec.item)?.85:/spectacles|timepiece|chain/.test(spec.item)?.23:-.28
    node.rotation.y=oblique
    node.updateMatrixWorld(true)
    const box=new T.Box3().expandByObject(node,true)
    const size=box.getSize(vec()),c=box.getCenter(vec())
    const scale=1/Math.max(...size.toArray(),.00001)
    node.position.set(-c.x,-box.min.y,-c.z)
    pivot.scale.setScalar(scale)
    size.multiplyScalar(scale)
    const width=Math.max(size.x,size.z)
    size.x=width
    return {stand,pivot,size,contacts:[],begin(){pivot.rotation.y=0},
      animate:(mode,t)=>{pivot.rotation.y=t*.66},
      dispose:disposeSkins}
  }
  const scale=1/(.00175*836)
  pivot.scale.setScalar(scale)
  node.position.y=-(rabbit?.78:spec.edition==='v1'?5.38:0)*.00175
  const size=vec(pair?(rabbit?.397:.445):(rabbit?.6:.79),rabbit?(['v5','v6','fitting7','fitting7d','fitting7k','fitting7u','fitting7x','fitting7y','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(spec.edition)?.865:.804):1,.45)
  const contacts=[{x:-.044,z:.012,w:.067},{x:.044,z:0,w:.067}]
  const mixer=new T.AnimationMixer(node),actions=new Map(asset.animations.map(clip=>[clip.name,mixer.clipAction(clip)]))
  const staged=pair&&['v6','fitting7','fitting7d','fitting7k','fitting7u','fitting7x','fitting7y','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(spec.edition)
  const shot=staged?{height:1095,revised:['fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(spec.edition)}:null
  const suspend=rabbit&&['v7','fitting7u','fitting7x','fitting7y','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at'].includes(spec.edition)?watchChain(T,node):null
  let active,phase=0,frame=1,rest=false
  function pose(t){
    if(rest){
      // Rotate each assembly at the floor, without playing a character action.
      // All child joints retain the authored, symmetric local bind transforms.
      const turn=t===8?1:(t%8)/8
      frame=1+Math.round(turn*192)
      pivot.rotation.y=turn===1?0:turn*tau
      if(pair){
        stand.position.x=(rabbit?.5:-.5)*.558
        if(shot)shot.height=1136
      }
      return
    }
    if(!active)return
    const duration=active.getClip().duration
    const name=active.getClip().name
    const position=(t/duration+phase)%1
    mixer.setTime(position*duration)
    if(suspend&&['watch','portrait','count'].includes(name))suspend()
    frame=1+Math.round(position*duration*24)
    if(staged){
      // These are the same marks, keyed on frames 48, 76, 118 and 146 in Blender.
      const f=1+position*duration*24
      const u=name==='portrait'?Math.max(0,Math.min(1,(f-48)/28,(146-f)/28)):0
      const mix=u*u*(3-2*u),wide=name==='balance'||name==='steps'
      const gap=wide?513:423-(shot.revised?101.5:103)*mix
      stand.position.x=(rabbit?.5:-.5)*gap/836
      shot.height=wide?1300:1095-(shot.revised?117.1106:122)*mix
      return
    }
    if(pair){
      let gap=.535
      if(name==='portrait'){
        const s=Math.min(1,Math.min(position,1-position)/.36)
        gap-=.14*(s*s*(3-2*s))
      }else if(['balance','guard','drill'].includes(name))gap=.655
      else if(name==='steps')gap=.684
      stand.position.x=(rabbit?.5:-.5)*gap+.011
    }
  }
  function begin(next){
    const clip=next||spec.motion||'portrait'
    mixer.stopAllAction()
    rest=clip==='rest'
    pivot.rotation.y=0
    active=rest?null:actions.get(clip)||actions.values().next().value
    carrying=['portrait','watch','count'].includes(clip)
    for(const o of props)o.visible=carrying
    dress()
    phase=!next&&spec.time?spec.time:0
    if(active)active.reset().play()
    pose(0)
  }
  // A tracking shot follows the joint controls after skinning and secondary
  // motion are posed. The two actors keep their own independently moving bones.
  const markers=new Map()
  for(const o of map.values())if(o.userData.joint)markers.set(o.userData.joint,o)
  function landmark(names){
    const chain=names.map(name=>markers.get(name)).filter(Boolean)
    if(!chain.length)return null
    const mark=vec(),tmp=vec()
    return out=>{
      mark.set(0,0,0)
      for(const joint of chain)mark.add(joint.getWorldPosition(tmp))
      out.copy(mark).multiplyScalar(1/chain.length)
    }
  }
  function progress(){return [frame,rest?193:Math.round((active?.getClip().duration||0)*24)+1]}
  return {stand,pivot,size,contacts,begin,dress,animate:(mode,t)=>pose(t),tailored:true,shot,defaultMotion:spec.motion,progress,landmark,
    dispose(){
      mixer.stopAllAction();mixer.uncacheRoot(node)
      disposeSkins()
    }}
}

// GLTFLoader groups multi-material parts. Only the nearest named GLB node
// owns a primitive. Hiding an ancestor via layers leaves its children usable.
function assemble(asset, spec, pair) {
  if(spec.edition)return assembleTailored(asset,spec,pair)
  const node = asset.scene.clone(true)
  const allowed = spec.parts?.length ? new Set(spec.parts.map(key)) : null
  const full = !allowed && (spec.actor==='Alice' || spec.actor==='White Rabbit')
  const rabbit = spec.actor==='White Rabbit'
  const named = new Map(), surfaces = []
  function collect(o, inherited) {
    const label = key(o.userData.role || o.userData.name)
    const role = label || inherited
    if (label) named.set(label,o)
    if (o.isMesh) {
      if (!allowed || allowed.has(role)) surfaces.push({o,role})
      else o.layers.set(1)
    }
    o.children.forEach(child => collect(child,role))
  }
  collect(node,'')
  if (!surfaces.length) throw Error('The requested model has no matching geometry.')
  const original = !!asset.animations.length
  const chain = named.has('timepiece') && named.has('fob')
  // Keep the original parenting and transforms intact for authored clips.
  const pivot = new T.Group(), stand = new T.Group(), body = new T.Group()
  body.add(node)
  pivot.add(body)
  stand.add(pivot)
  if (full && original) body.rotation.y = rabbit ? -.17 : .14
  if (chain) body.rotation.x = Math.PI/2
  if (!full && !chain) body.rotation.y = -.13

  function measure() {
    body.updateMatrixWorld(true)
    const box = new T.Box3()
    const feet = new Map()
    for (const {o,role} of surfaces) {
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox()
      const bounds = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld)
      box.union(bounds)
      if (full && /\b(boot|foot|sole)\b/.test(role)) {
        const side = /\b(left|l)\b/.test(role) ? 'left' : 'right'
        if (!feet.has(side)) feet.set(side,new T.Box3())
        feet.get(side).union(bounds)
      }
    }
    return {box,feet,ext:box.getSize(vec())}
  }
  let {box,feet,ext}=measure()
  if (!full && !chain && ext.z>ext.y*1.9) {
    body.rotation.x = ext.y < .22*ext.z ? 1.15 : .65
    ;({box,feet,ext}=measure())
  }
  if (box.isEmpty() || !Number.isFinite(ext.length()) || ext.length()===0) throw Error('Invalid model bounds.')
  const center=box.getCenter(vec())
  const scale=full ? (pair && rabbit ? .788 : 1)/ext.y : 1/Math.max(ext.x,ext.y,ext.z)
  body.position.set(-center.x,-box.min.y,-center.z)
  pivot.scale.setScalar(scale)
  const size=ext.multiplyScalar(scale)
  const contacts=[...feet.values()].map(b => {
    const mid=b.getCenter(vec()).sub(center).multiplyScalar(scale)
    return {x:mid.x,z:mid.z,w:b.getSize(vec()).x*scale}
  })
  const mixer = new T.AnimationMixer(node)
  const actions = (allowed ? [] : asset.animations).map(clip => mixer.clipAction(clip))
  // Keep only authored transforms for transitions, never duplicate geometry.
  const pose = [pivot,...new Set(named.values())].map(o => ({
    o, base:o.quaternion.clone(), loc:o.position.clone(),
    from:o.quaternion.clone(), start:o.position.clone()
  }))
  const turn = (name,x,y,z) => {
    const o=named.get(name)
    if (o) o.rotation.set(x,y,z,'YXZ')
  }
  let usesClip=false, blending=false
  function begin(mode) {
    for (const p of pose) {
      p.from.copy(p.o.quaternion)
      p.start.copy(p.o.position)
    }
    mixer.stopAllAction()
    for (const p of pose) {
      p.o.quaternion.copy(p.base)
      p.o.position.copy(p.loc)
    }
    usesClip = actions.length>0 && (mode==='greeting'||mode==='clip'||(chain&&mode!=='turntable'))
    if (usesClip) actions.forEach(a=>a.reset().play())
  }
  function animate(mode,t) {
    if (!mode) return
    // Sample an independent target for every blend frame. Unkeyed joints
    // must return to their resting pose when switching to a turntable.
    if (t<.43 || blending) {
      for (const p of pose) {
        p.o.quaternion.copy(p.base)
        p.o.position.copy(p.loc)
      }
      blending=t<.43
    }
    if (usesClip) {
      mixer.setTime(t)
    } else if (mode==='turntable' || !full) {
      pivot.rotation.y=t*tau/15
    } else {
      const breath=Math.sin(t*tau/4.5)
      const twitch=Math.sin(t*12)*Math.pow(Math.max(0,Math.cos(1.7*t)),6)
      let x=0,y=0,z=0
      if (mode==='watch') {
        // The watch remains at the end of its chain as the gaze drops.
        const glance=(1-Math.cos(t*tau/5.6))*.5
        x=(rabbit?.25:.14)*glance
        y=(rabbit ? .12 : .20)*glance
        z=-glance*.067
        if (rabbit) turn('pocket watch',.042*breath,0,.043*Math.sin(t*3))
      } else if (mode==='curious') {
        x=-.059*breath
        y=.135*Math.sin(t*1.12)
        z=(rabbit ? -.121 : .084)*Math.sin(t*1.58)
      } else {
        x=.078*Math.sin(t*3.1)
        y=(rabbit ? -.177 : .11)*Math.sin(t*.98)
        z=.032*breath
      }
      turn('head',x,y,z)
      if (rabbit) {
        turn('ear r',-.048*breath,.091*twitch,.111*twitch+.052*breath)
        turn('ear l',.052*breath,-.062*twitch,-.105*twitch-.048*breath)
        turn('nose',.108*Math.sin(t*10),0,0)
      }
    }
    // Blend in from the previous pose, including when a clip has translations.
    if (t<.43) {
      const v=t/.43, mix=1-v*v*(3-2*v)
      for (const p of pose) {
        p.o.quaternion.slerp(p.from,mix)
        p.o.position.lerp(p.start,mix)
      }
    }
  }
  return {stand,pivot,size,contacts,begin,animate,dispose(){mixer.stopAllAction();mixer.uncacheRoot(node)}}
}

export async function createViewer(container,{onError=()=>{},onFrame=()=>{},onOrbit=()=>{},onView=null,pixelBudget=1760000}={}) {
  const scene=new T.Scene()
  const flat=new T.OrthographicCamera(-1,1,1,-1,.01,50)
  const lens=new T.PerspectiveCamera(18,1,.005,50)
  let camera=flat,priorHeight=0
  let renderer
  try {
    renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'})
  } catch (error) {
    onError(error)
    throw error
  }
  const canvas=renderer.domElement
  canvas.setAttribute('aria-label','3D model. Drag to orbit, scroll to zoom, or right-drag to pan.')
  Object.assign(canvas.style,{
    display:'block',width:'100%',height:'100%',cursor:'grab',
    background:'radial-gradient(ellipse at 60% 41%, #e8dbcc 0%, #ddcbb9 56%, #cab39f 100%)'
  })
  container.append(canvas)
  renderer.setClearColor(0,0)
  renderer.toneMapping=T.NeutralToneMapping
  renderer.toneMappingExposure=1.02
  const controls=new T.OrbitControls(camera,canvas)
  controls.minZoom=.42
  controls.maxZoom=9
  controls.minDistance=.36
  controls.maxDistance=10.4
  controls.rotateSpeed=.75
  controls.enableDamping=false
  const map=studioMap()
  scene.environment=map
  scene.environmentIntensity=.8
  scene.add(new T.HemisphereLight(0xfff9f2,0xe2c8ae,.81))
  for (const [x,y,z,power,color] of [[4,6,6,1.96,0xffeee0],[-4,3,2,.61,0xf1f6ff],[3,5,-4,2.14,0xffe6c6]]) {
    const light=new T.DirectionalLight(color,power)
    light.position.set(x,y,z)
    scene.add(light)
  }
  const footprint=softShadow(), plane=new T.PlaneGeometry(1,1)
  const shadowMat = [.36,.58].map(opacity => new T.MeshBasicMaterial({
    color:0x462e1b,transparent:true,opacity,map:footprint,depthWrite:false,toneMapped:false
  }))
  const lighting=printRoom(scene,renderer)
  let studio=false
  function shadow(parent,x,z,w,d,level) {
    const o = new T.Mesh(plane,shadowMat[level])
    o.rotation.x=-Math.PI*.5
    o.scale.set(w,d,1)
    o.position.set(x,-.001,z)
    if(studio&&level===0){
      o.scale.x=loaded.length===2?w*1.36:.73
      o.position.x-=.045
      o.scale.y*=1.18
    }
    parent.add(o)
  }
  const cache=new Map()
  const loader=new T.GLTFLoader()
  let loaded=[],running=false,dead=false,mode=null,age=0,last=0
  let generation=0,raf=0,aspect=1,width=1,height=1
  let focus=vec(),widthHint=1,heightHint=1
  // Store orbit keys relative to the chosen anatomical frame. Panning is
  // preserved when the subject moves and shared between both comparison views.
  const anchor=vec(),nextAnchor=vec()
  let track=null
  function follow(names){
    track=names?.length&&loaded.length===1 ? loaded[0].landmark?.(names) : null
    controls.maxZoom=track?16:9
    anchor.set(0,0,0)
    if(track)track(anchor)
    return !!track
  }
  function advanceCamera(){
    if(!track)return
    track(nextAnchor)
    nextAnchor.sub(anchor)
    camera.position.add(nextAnchor)
    controls.target.add(nextAnchor)
    anchor.add(nextAnchor)
  }

  function schedule() {
    if (!dead && !raf && !document.hidden) raf=requestAnimationFrame(draw)
  }
  function draw(now) {
    raf=0
    if (dead || !loaded.length) return
    if (running) {
      if (last && now-last<30) {schedule();return}
      age+=last?Math.min(.18,(now-last)/1000):0
      last=now
      for (const m of loaded) m.animate(mode,age)
      advanceCamera()
      if(studio)lighting.pose()
    }
    if(loaded[0]?.progress)onFrame(...loaded[0].progress())
    if(camera===lens&&priorHeight!==loaded[0]?.shot?.height)project()
    try { renderer.render(scene,camera) }
    catch(error) {stopMotion();onError(error);return}
    if (running) schedule()
  }
  function project(){
    priorHeight=loaded[0]?.shot?.height||973
    const bar=container.parentElement?.querySelector('#actions')
    const measured=!!loaded[0]?.matched
    bar?.classList.toggle('recent',measured)
    const close=measured&&width>=635&&height>=710
    // Allow room for the current controls under the projected soles.
    const inset=close?height*.021+12:height*(studio?.024:.031)+(studio?16:14)
    const margin=onView?0:bar?.classList.contains('tracked')?bar.offsetHeight+inset:73
    const top=!onView&&width<635?42:0,bottom=Math.max(0,margin-height*(close?.113:studio?.108:.102))
    const span=priorHeight*Math.max(height/Math.max(1,height-top-bottom),853/973/aspect)
    const distance=loaded[0]?.shot?.revised?3500:3200
    lens.fov=360*Math.atan(span/(2*distance))/Math.PI
    lens.setViewOffset(width,height,0,(bottom-top)*.5,width,height)
    lens.updateProjectionMatrix()
  }
  function resize() {
    if (dead) return
    width=Math.max(1,container.clientWidth)
    height=Math.max(1,container.clientHeight)
    aspect=width/height
    const ratio=Math.min(Math.max(1.15,window.devicePixelRatio || 1),1.7,Math.sqrt(pixelBudget/(width*height)))
    if (renderer.getPixelRatio()!==ratio) renderer.setPixelRatio(ratio)
    renderer.setSize(width,height,false)
    if(camera===lens){project();schedule();return}
    // Measure the studio overlays only when fitting, keeping controls away
    // from feet and ears on smaller screens. Standalone embeds need none.
    const bounds=container.getBoundingClientRect()
    const tools=container.parentElement?.querySelector(':scope > .top-tools')?.getBoundingClientRect()
    const bar=container.parentElement?.querySelector(':scope > .command')?.getBoundingClientRect()
    const top=tools?.height ? Math.min(.22,Math.max(.064,(tools.bottom-bounds.top+6)/height)) : .0825
    const bottom=bar?.height ? Math.min(.24,Math.max(.09,(bounds.bottom-bar.top+9)/height)) : .0825
    const span=Math.max(heightHint/(1-top-bottom),widthHint/(aspect*.85),.48)
    camera.left=-span*aspect*.5
    camera.right=-camera.left
    camera.top=span*(1+top-bottom)*.5
    camera.bottom=camera.top-span
    camera.updateProjectionMatrix()
    schedule()
  }
  function stopMotion() {
    running=false
    last=0
    return false
  }
  function setMotion(next='turntable') {
    if (!loaded.length || dead || !modes.has(next)) return false
    if (next!==mode) {
      loaded.forEach(model=>model.begin(next))
      mode=next
      age=0
      if(loaded.length===2&&loaded[0].tailored){
          widthHint=pairedWidth(next)
        resize()
      }
    }
    last=0
    running=true
    schedule()
    return true
  }
  function toggleMotion(next='turntable') {
    return running && mode===next ? stopMotion() : setMotion(next)
  }
  function reset() {
    if (dead) return
    stopMotion()
    mode=null
    age=0
    loaded.forEach(model=>model.begin(null))
    facing('front')
    if(loaded.length===2&&loaded[0].tailored)widthHint=loaded[0].defaultMotion==='portrait'?.918:pairedWidth(loaded[0].defaultMotion)
    resize()
  }
  function seek(next,value,fit=true) {
    if(!loaded[0]?.progress)return
    stopMotion()
    if(mode!==next){
      loaded.forEach(model=>model.begin(next))
      mode=next
      widthHint=loaded.length===2?pairedWidth(next):widthHint
    }
    const lastFrame=loaded[0].progress()[1]
    const f=Math.min(Math.max(1,Math.round(value)),lastFrame)
    age=(f-1)/24-(f===lastFrame&&next!=='rest' ? .00001 : 0)
    for(const m of loaded)m.animate(mode,age)
    advanceCamera()
    if(studio)lighting.pose()
    onFrame(f,lastFrame)
    if(fit)resize()
    else schedule()
  }
  function facing(side='front'){
    follow(null)
    // Keep the figures side by side even when checking their profiles.
    const yaw=({front:0,left:-.5,back:1,right:.5,quarter:.25}[side]||0)*Math.PI
    for(const m of loaded)m.stand.rotation.y=yaw
    if(studio)lighting.pose()
    camera.zoom=1
    if(camera===lens){
      const revised=loaded[0]?.shot?.revised
      focus.set((revised?-33.4:-33.5)/836,(revised?370.75:372.5)/836,0)
      const tilt=(revised?2.55:2.28)*Math.PI/180
      camera.position.copy(focus).add(vec(0,Math.sin(tilt),Math.cos(tilt)).multiplyScalar((revised?3500:3200)/836))
    }else camera.position.copy(focus).add(vec(0,.39,5))
    controls.target.copy(focus)
    controls.update()
    resize()
  }
  // Orbit and pan are independent of each model's turntable orientation.
  function orbitKey(){
    return [...camera.position.clone().sub(anchor).toArray(),...controls.target.clone().sub(anchor).toArray(),camera.zoom].map(x=>+x.toFixed(5)).join(',')
  }
  function restoreOrbit(key){
    const v=String(key).split(',').map(Number)
    if(v.length!==7||v.some(x=>!Number.isFinite(x)||Math.abs(x)>19)||v[6]<.41||v[6]>controls.maxZoom+.01)return
    const origin=vec(...v.slice(0,3)),t=vec(...v.slice(3,6))
    if(origin.distanceTo(t)<.34||origin.distanceTo(t)>10.41)return
    camera.position.copy(origin).add(anchor)
    controls.target.copy(t).add(anchor)
    camera.zoom=v[6]
    controls.update()
    camera.updateProjectionMatrix()
    schedule()
  }
  function clear() {
    follow(null)
    for (const model of loaded) {
      scene.remove(model.stand)
      model.dispose()
    }
    loaded=[]
  }
  function display(models) {
    clear()
    loaded=models
    studio=models.every(m=>m.portrait)
    lighting.relight(models,studio)
    if(studio)for(const model of models)if(model.bounce)reflectedLight(model)
    if(studio&&models.every(m=>m.matched))studioColour(models,scene)
    else container.parentElement?.querySelector('#actions')?.classList.remove('recent')
    camera=models[0]?.shot?lens:flat
    controls.object=camera
    const gap=.07
    widthHint=loaded.reduce((sum,m)=>sum+m.size.x,0)+gap*(models.length-1)
    heightHint=Math.max(...loaded.map(m=>m.size.y+.08*m.size.z))
    focus.set(0,Math.max(...loaded.map(m=>m.size.y))*.5,0)
    let left=-widthHint/2
    for (const {stand,pivot,size,contacts} of models) {
      stand.position.x=left+size.x/2
      left+=size.x+gap
      scene.add(stand)
      shadow(stand,0,0,Math.max(size.x*1.66,.35),Math.max(size.z*1.43,.34),0)
      for (const {x,z,w} of contacts) {
        const k=pivot.scale.x
        shadow(pivot,x/k,z/k,Math.max(w*2.7,.12)/k,.28/k,1)
      }
    }
    reset()
  }
  function acquire(url) {
    const old=cache.get(url)
    if (old) {cache.delete(url);cache.set(url,old);return old}
    const promise=readModel(loader,url).then(({scene,animations})=>({scene,animations})).catch(error=>{cache.delete(url);throw error})
    cache.set(url,promise)
    return promise
  }
  function release(promise) {promise.then(disposeAsset,()=>{})}
  let missingMotion=false
  async function load(specs) {
    if (dead) return false
    stopMotion()
    const serial=++generation
    try {
      if (!Array.isArray(specs)||!specs.length||specs.length>2) throw Error('Expected one or two model entries.')
      const assets=await Promise.all(specs.map(async s=>{
        if(s.isolated||!s.practice&&!['v4','v5','v6','v7'].includes(s.edition))return acquire(s.url)
        const actor=s.actor==='White Rabbit'?'Rabbit':'Alice'
        const url=s.practice||(s.edition==='v4'?'rig/motion/':'rig/motion0'+s.edition.slice(1)+'/')+actor+'-motion.glb'
        const [base,extra]=await Promise.all([acquire(s.url),acquire(url).catch(()=>null)])
        if(!extra)return {...base,incomplete:true}
        if(s.practice){
          const expected=actor==='Alice'?['steps','drill','rise']:['steps','drill']
          if(!expected.every(name=>extra.animations.some(c=>c.name===name)))return {...base,incomplete:true}
        }
        return {...base,animations:[...base.animations,...extra.animations]}
      }))
      if (dead||serial!==generation) return false
      missingMotion=assets.some(a=>a.incomplete)
      if(missingMotion)specs=specs.map(s=>['steps','drill','rise','suspension'].includes(s.motion)?{...s,motion:'portrait',time:0}:s)
      const prepared=assets.map((a,i)=>assemble(a,specs[i],specs.length===2))
      for(const [i,spec] of specs.entries()){
        prepared[i].matched=measuredEdition(spec.edition)
        prepared[i].donegal=tweedEdition(spec.edition)
        prepared[i].glazed=spec.edition==='v7'||spec.edition==='fitting7at'
        prepared[i].bounce=['fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(spec.edition)
        prepared[i].fine=['fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(spec.edition)
        prepared[i].portrait=articulated(spec)&&['fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(spec.edition)
      }
      if((specs.length===2&&specs.every(articulated))||prepared[0].portrait)
        prepared.forEach((m,i)=>trackFootShadows(T,m,specs[i].actor==='White Rabbit',plane,shadowMat[1]))
      display(prepared)
      while (cache.size>4) {
        const [url,promise]=cache.entries().next().value
        cache.delete(url)
        release(promise)
      }
      return true
    } catch (error) {
      if (!dead && serial===generation){clear();schedule();onError(error)}
      return false
    }
  }
  function contextLost() {stopMotion();onError(Error('WebGL context lost.'))}
  function visibility() {last=0;if(!document.hidden)schedule()}
  controls.addEventListener('change',schedule)
  if(onView)controls.addEventListener('change',()=>onView(orbitKey()))
  controls.addEventListener('start',()=>{canvas.style.cursor='grabbing'})
  controls.addEventListener('end',()=>{canvas.style.cursor='grab';onOrbit(orbitKey())})
  const observer=new ResizeObserver(resize)
  observer.observe(container)
  document.addEventListener('visibilitychange',visibility)
  canvas.addEventListener('webglcontextlost',contextLost)
  canvas.addEventListener('webglcontextrestored',schedule)
  function dispose() {
    if (dead) return
    dead=true
    generation++
    stopMotion()
    cancelAnimationFrame(raf)
    observer.disconnect()
    document.removeEventListener('visibilitychange',visibility)
    canvas.removeEventListener('webglcontextlost',contextLost)
    canvas.removeEventListener('webglcontextrestored',schedule)
    controls.dispose()
    clear()
    cache.forEach(release)
    cache.clear()
    map.dispose()
    footprint.dispose()
    plane.dispose()
    shadowMat.forEach(m=>m.dispose())
    lighting.dispose()
    renderer.dispose()
    canvas.remove()
  }
  function wardrobeChanged(){
    for(const model of loaded)model.dress?.()
    if(studio)lighting.pose()
    schedule()
  }
  return {load,wardrobeChanged,partScale:()=>loaded[0]?.partScale?.(),matchScale:value=>loaded[0]?.matchScale?.(value),missingMotion:()=>missingMotion,reset,toggleMotion,setMotion,stopMotion,dispose,seek,facing,follow,restoreOrbit,initial:()=>loaded[0]?.defaultMotion,progress:()=>loaded[0]?.progress?.()}
}
