import * as T from '../vendor/rig-three.js?v=6'
import {profile,studioMap} from './mechanism.js?r=2'
import {watchChain} from '../live-chain.js?edition=7y'
import {textile07} from '../textile07.js'

const $=q=>document.querySelector(q),bench=$('#bench'),cv=$('#pair')
const frame=$('#frame'),angle=$('#angle'),motion=$('#motion'),play=$('#play'),slow=$('#slow')
const names={guard:'Guard & reach',portrait:'The invitation',watch:'Check the time',count:'Count to five',bow:'Court bow',balance:'Ballet balance',curiosity:'A second glance',turn:'Palm turn',reach:'Bend & grasp',greeting:'Wave'}
const views={oblique:[.105,.124,1],front:[0,0,1],side:[1,.025,.048],top:[0,1,.05]}
const layers=[...document.querySelectorAll('[data-layer]')]
const pad=n=>String(n).padStart(2,'0')
function inner(asset,data,env,tag){
  const scene=new T.Scene(),group=new T.Group(),figure=asset.scene,parts=[]
  const mixer=new T.AnimationMixer(figure),follow=watchChain(T,figure)
  if(!follow)throw new Error('Anchors unavailable')
  let ring,pelvis
  const objects=[]
  const warning=new T.MeshStandardMaterial({color:0xb42315,emissive:0x5b0d02,roughness:.36,metalness:.37})
  // Draw a pale trace of any hidden section on the surface for the cutaway.
  const inside=new T.MeshBasicMaterial({color:0xbe3219,transparent:true,opacity:.34,depthTest:false,depthWrite:false})
  figure.traverse(o=>{
    if(o.userData.joint==='Pelvis')pelvis=o
    const name=o.userData.piece
    if(!name)return
    if(name==='Waistcoat clasp')ring=profile(o,10)
    const id=o.userData.link===40?0:o.userData.link??-1
    const solids=[]
    o.traverse(child=>{
      if(!child.isMesh)return
      const mat=child.material
      if(mat.name.includes('Polished gold')){
        mat.color.setHex(0xe4ab54)
        mat.metalness=.918
        mat.roughness=.234
      }
      if(o.userData.layer==='Props'){
        if(!child.geometry.boundingSphere)child.geometry.computeBoundingSphere()
        objects.push(child)
      }
      if(mat.name.includes('Linen'))mat.userData.weave=3
      if(mat.name.includes('Honey brocade'))mat.userData.weave=4
      if(name==='Shirt'||name==='Waistcoat')textile07(T,child)
      if(name==='Shirt')mat.color.setHex(0xc2b39f)
      if(name==='Waistcoat')mat.color.setHex(0xb68b53)
      child.frustumCulled=false
      if(id<0||id>39)return
      const ghost=new T.Mesh(child.geometry,inside)
      ghost.renderOrder=1
      ghost.visible=false
      solids.push({child,mat,ghost})
    })
    parts.push({o,id,name,solids})
  })
  for(const p of parts)for(const {child,ghost} of p.solids)child.add(ghost)
  if(!pelvis||!ring||parts.length!==58)throw Error('Missing pocket layers')
  const lamps=[
    new T.HemisphereLight(0xfff6e5,0xd4a885,.69),
    new T.DirectionalLight(0xfff6e4,3.25),
    new T.DirectionalLight(0xffecd4,2.64),
    new T.DirectionalLight(0xfffefa,.67)
  ]
  lamps[1].position.set(-3.2,5.75,3.12)
  lamps[2].position.set(1.43,2.76,-4.36)
  lamps[3].position.set(2.3,-1.7,3.4)
  scene.add(group,...lamps)
  scene.environment=env
  scene.environmentIntensity=1.15
  group.add(figure)
  let clipName='',action
  const offset=new T.Vector3(.030,.045,-.019)
  function prepare(motion,index,layer){
    const seconds=index/24
    if(clipName!==motion){
      mixer.stopAllAction()
      const clip=asset.animations.find(c=>c.name===motion)
      action=mixer.clipAction(clip).reset()
      action.clampWhenFinished=true
      action.repetitions=1
      action.play()
      clipName=motion
    }
    group.position.set(0,0,0)
    group.quaternion.identity()
    // Finishing a clamped clip pauses it. Allow scrubbing back from its last frame.
    if(action.paused||!action.enabled)action.reset().play()
    mixer.setTime(seconds)
    follow()
    group.updateMatrixWorld(true)
    const [mm,hits]=data[motion][index]
    const open=layer!=='closed'
    for(const {o,id,name,solids} of parts){
      o.visible=name==='Shirt'?layer!=='chain':name.startsWith('Waistcoat')&&name!=='Waistcoat clasp'?!open:true
      const red=hits.includes(id)
      for(const {child,mat,ghost} of solids){
        child.material=open&&red?warning:mat
        ghost.visible=layer==='shirt'&&red
      }
    }
    // Cancel only motion of the mounting frame. Local transforms, the fabric
    // and all the moving anchors are still evaluated from the recorded clip.
    pelvis.getWorldQuaternion(group.quaternion).invert()
    group.position.copy(ring.read().center).negate().applyQuaternion(group.quaternion).sub(offset)
    group.updateMatrixWorld(true)
    const status=hits.length===0?'Shirt clear':hits.length===1?'1 crossing':hits.length+' crossings'
    if(tag.textContent!==status){
      tag.textContent=status
      tag.dataset.state=hits.length?'open':'good'
    }
    tag.title=hits.map(n=>n?'Link '+pad(n):'Stop').join(', ')
    return mm
  }
  return {scene,data,prepare,objects}
}

const clamp=(v,a,b)=>Math.max(a,Math.min(v,b))
const num=(n,a,b,def)=>n!==null&&n!==''&&isFinite(Number(n))?clamp(Number(n),a,b):def
for(const [v,s] of Object.entries(names))motion.add(new Option(s,v))
const cam=new T.OrthographicCamera(-1,1,1,-1,.0001,5)
const controls=new T.OrbitControls(cam,cv)
controls.minZoom=.42
controls.maxZoom=6
controls.enablePan=false
controls.rotateSpeed=.88
controls.zoomSpeed=.84
const both=[]
let renderer,layer='shirt',k=121,last=193,prev=0,running=false,ready=false,dirty=false,mark=0,raf=0,peak=0,shown=-1
function initUI(){
  if(!ready)return
  const curves=both.map(f=>f.data[motion.value])
  last=curves[0].length
  k=clamp(k,1,last)
  frame.max=String(last)
  peak=curves[1].reduce((prior,e,n,a)=>e[0]>a[prior][0]?n:prior,0)
  $('#strongest').disabled=curves[1][peak][0]===0
  for(const b of layers)b.setAttribute('aria-pressed',String(b.dataset.layer===layer))
  const count=curves.map(c=>c.reduce((n,[mm,hits])=>n+Number(hits.length!==0),0))
  $('#score').textContent='Moving links crossed the shirt in '+count[0]+' of '+last+' frames in 07X and '+count[1]+' in 07Y. Checked at 24 frames per second.'
  $('#note').textContent=layer==='closed'?'The guide feeds the chain into the waistcoat. Choose Shirt to look underneath.':layer==='chain'?'Red marks where the chain crosses the hidden shirt. Turn the model to see the bend behind the guide.':'Red marks the links that cross the shirt. In 07Y the chain curves along the lining and the shirt fits closer to the body.'
  play.querySelector('use').setAttribute('href',running?'#stop':'#go')
  play.setAttribute('aria-label',running?'Pause motion':'Play motion')
  play.title=play.getAttribute('aria-label')
}
function save(){
  if(!ready)return
  const camData=[...cam.position.toArray(),cam.zoom].map(x=>Number(x.toFixed(5))).join(',')
  const q=new URLSearchParams({motion:motion.value,frame:Math.round(k),layer,camera:camData,angle:angle.value})
  if(!slow.checked)q.set('speed',1)
  if(running)q.set('play',1)
  const url='#'+q
  if(url!==location.hash)history.replaceState(null,'',url)
}
function pose(){
  const fk=Math.round(k)
  if(shown===fk)return
  shown=fk
  let mm
  for(const f of both)mm=f.prepare(motion.value,fk-1,layer)
  $('#reserve').textContent=mm.toFixed(1)+' mm'
  $('.bar div').style.transform='scaleX('+mm/408.8+')'
  frame.value=String(fk)
  $('#counter').textContent=fk+' / '+last
  dirty=true
}
function draw(){
  if(!ready)return
  const w=cv.clientWidth*.5,h=cv.clientHeight,ratio=w/h
  // Fit the two watches together in the camera plane. Only the metal bounds
  // count. A change to cloth visibility can never kick the camera sideways.
  const unturn=cam.quaternion.clone().invert(),v=new T.Vector3()
  let x0=0,x1=0,y0=0,y1=0
  for(const f of both)for(const obj of f.objects){
    const sphere=obj.geometry.boundingSphere,r=sphere.radius*obj.matrixWorld.getMaxScaleOnAxis()
    v.copy(sphere.center).applyMatrix4(obj.matrixWorld).applyQuaternion(unturn)
    x0=Math.min(x0,v.x-r); x1=Math.max(x1,v.x+r)
    y0=Math.min(y0,v.y-r); y1=Math.max(y1,v.y+r)
  }
  const pad=clamp(2*(h>541?59:44)/h,.14,.275)
  const z=Math.max(.298,(y1-y0)/(1-pad),1.128*(x1-x0)/ratio)
  const x=(x0+x1)/2,y=(y0+y1)/2
  cam.left=x-ratio*z*.5
  cam.right=x+ratio*z*.5
  cam.top=y+z*.5
  cam.bottom=y-z*.5
  cam.updateProjectionMatrix()
  renderer.setScissorTest(true)
  for(let n=0;n<2;n++){
    renderer.setViewport(n*w,0,w,h)
    renderer.setScissor(n*w,0,w,h)
    renderer.render(both[n].scene,cam)
  }
  renderer.setScissorTest(false)
  dirty=false
}
function request(){
  if(ready&&!raf)raf=requestAnimationFrame(tick)
}
function tick(t){
  raf=0
  if(running){
    const elapsed=prev?Math.min(t-prev,160):0
    prev=t
    k+=elapsed*(slow.checked?.006:.024)
    if(k>last)k=1+(k-last)%(last-1)
    pose()
    request()
  }
  if(dirty)draw()
}
function restore(q){
  motion.value=Object.hasOwn(names,q.get('motion'))?q.get('motion'):'portrait'
  k=Math.round(num(q.get('frame'),1,193,121))
  layer=layers.some(b=>b.dataset.layer===q.get('layer'))?q.get('layer'):'shirt'
  running=q.get('play')==='1'
  slow.checked=q.get('speed')!=='1'
  const orbit=q.get('camera')?.split(',').map(Number)
  initUI()
  home(orbit,q.get('angle'))
  prev=0
  shown=-1;pose();draw();save();if(running)request()
}
function home(orbit,name='oblique'){
  controls.target.set(0,0,0)
  const fixed=Object.hasOwn(views,name)
  if(orbit?.length===4&&orbit.every(isFinite)&&Math.hypot(...orbit.slice(0,3))>.01){
    angle.value=fixed?name:'custom'
    cam.position.fromArray(orbit).normalize().multiplyScalar(1.35)
    cam.zoom=clamp(orbit[3],controls.minZoom,controls.maxZoom)
  }else{
    angle.value=fixed?name:'oblique'
    cam.position.fromArray(views[angle.value]).normalize().multiplyScalar(1.35)
    cam.zoom=1
  }
  controls.update()
  dirty=true
}
function refresh(camera=false){
  if(!ready)return
  if(camera)home()
  shown=-1
  initUI();pose();request();save()
}
for(const button of layers)button.onclick=()=>{
  layer=button.dataset.layer
  refresh()
}
$('#strongest').onclick=()=>{k=peak+1;running=false;refresh()}
frame.oninput=()=>{running=false;k=Number(frame.value);refresh()}
angle.onchange=()=>{home(null,angle.value);refresh()}
motion.onchange=()=>{k=1;running=true;prev=0;refresh()}
slow.onchange=()=>save()
play.onclick=()=>{running=!running;prev=0;refresh()}
$('#home').onclick=()=>refresh(true)
controls.addEventListener('end',()=>{angle.value='custom';save()})
controls.addEventListener('change',()=>{dirty=true;request()})
cv.addEventListener('keydown',e=>{
  if(e.code==='Space'){e.preventDefault();play.click();return}
  if(e.key==='Home'){e.preventDefault();refresh(true);return}
  if(!['ArrowLeft','ArrowUp','ArrowDown','ArrowRight','+','=','-','_'].includes(e.key))return
  e.preventDefault()
  const a=controls.getAzimuthalAngle()+(e.key==='ArrowRight'?.14:e.key==='ArrowLeft'?-.14:0)
  const b=clamp(controls.getPolarAngle()+(e.key==='ArrowDown'?.14:e.key==='ArrowUp'?-.14:0),.005,Math.PI-.005)
  if('+=-_'.includes(e.key))cam.zoom=clamp(cam.zoom*('=+'.includes(e.key)?1.16:1/1.16),controls.minZoom,controls.maxZoom)
  angle.value='custom';cam.position.setFromSphericalCoords(1.35,b,a);controls.update();dirty=true;request();save()
})
function fit(){
  if(!renderer)return
  renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1))
  renderer.setSize(cv.clientWidth,cv.clientHeight,false)
  dirty=true;request()
}
new ResizeObserver(fit).observe(bench)
addEventListener('hashchange',()=>{if(ready)restore(new URLSearchParams(location.hash.slice(1)))})
addEventListener('pagehide',save)
document.addEventListener('visibilitychange',()=>{prev=0;if(document.hidden)save()})
const notice=$('#notice')
$('#copy').onclick=async()=>{
  save()
  try{
    await navigator.clipboard.writeText(location.href)
    if(!ready)return
    clearTimeout(mark)
    notice.textContent='View link copied'
    notice.hidden=false
    mark=setTimeout(()=>notice.hidden=true,1600)
  }catch{
    const input=$('#share input')
    input.value=location.href
    $('#share').showModal()
    input.select()
  }
}
$('#files').onclick=()=>$('#downloads').showModal()
for(const dialog of document.querySelectorAll('dialog')){
  dialog.querySelector('button').onclick=()=>dialog.close()
  dialog.addEventListener('click',event=>{if(event.target===dialog){
    const r=dialog.getBoundingClientRect()
    if(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom)dialog.close()
  }})
}
function disable(v){
  for(const o of document.querySelectorAll('main button,main input,main select'))o.disabled=v
}
async function load(){
  disable(true)
  renderer=new T.WebGLRenderer({canvas:cv,antialias:true,alpha:true,powerPreference:'low-power'})
  renderer.toneMapping=T.NeutralToneMapping
  renderer.toneMappingExposure=1.09
  fit()
  const env=studioMap(),loader=new T.GLTFLoader()
  const packs=await Promise.all(['x','y'].map(async rev=>{
    const url='./pocket-07'+rev
    const [a,r]=await Promise.all([loader.loadAsync(url+'.glb'),fetch(url+'.json')])
    if(!r.ok)throw Error('Missing contact report')
    const data=await r.json()
    for(const key of Object.keys(names)){
      const clip=a.animations.find(c=>c.name===key)
      if(!clip||data[key]?.length!==Math.round(clip.duration*24)+1)throw Error('Mismatched action '+key)
    }
    return {a,data}
  }))
  const [x,y]=packs
  for(const key of Object.keys(names)){
    if(x.data[key].length!==y.data[key].length||x.data[key].some(([mm],n)=>Math.abs(y.data[key][n][0]-mm)>.01))throw Error('Mismatched frame '+key)
  }
  both.push(inner(x.a,x.data,env,$('#a strong')),inner(y.a,y.data,env,$('#b strong')))
  disable(false)
  ready=true
  restore(new URLSearchParams(location.hash.slice(1)))
  cv.dataset.loaded='xy'
  notice.hidden=true
}
load().catch(e=>{
  console.error(e)
  ready=false;running=false;disable(true)
  notice.textContent='Couldn’t open both 3D views.'
  const link=document.createElement('a')
  link.textContent='Compare the Blender renders'
  link.href='../#v=lining-y-07&view=compare&from=lining-x-07'
  notice.append(link)
  notice.hidden=false
})
