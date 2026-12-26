import * as T from '../vendor/rig-three.js'
import {finishSurface} from '../fabrics.js'
import {finish07} from '../finish07.js'
import {fitMaterial} from '../press07.js'
import {windowLight} from '../reflector07.js'
import {compareLayers} from './split07.js'
import {mountClock} from './gear07.js'
import {linkChecks} from './contact07.js?lining=1'
import {garmentChecks} from './worn07.js'
import {jawChecks,jawAdvance} from './jaw07ao.js'
import {collarChecks} from './stock07ao.js?fit=1'
import {textile07} from '../textile07.js'
import {readModel,sourceURL} from '../load07.js?edition=7as'
import {reach} from './targets.js'
import {chainPath} from './chain.js?edition=7y'
const $=q=>document.querySelector(q), $$=q=>[...document.querySelectorAll(q)]
const args=new URLSearchParams(location.hash.slice(1))
const actor=['machine','alice','rabbit'].includes(args.get('actor')) ? args.get('actor') : 'machine'
const mechanism=actor==='machine', rabbit=actor==='rabbit'
const file=mechanism?'Mechanism':rabbit?'Rabbit':'Alice'
const editions=$$('[data-version]').map(el=>el.dataset.version)
const edition=mechanism?(args.get('edition')==='v7'?'v7':'v1'):editions.includes(args.get('edition'))?args.get('edition'):editions.at(-1)
const articulated=edition==='v7'
// Pinned fitting studies carry their own smaller pair and rest controls.
const studyID=document.documentElement.dataset.study
const study=articulated&&!mechanism&&/^fitting7[a-z]{1,2}$/.test(studyID)
// A direct link to the original hand study continues to open study 03.
const fourth=articulated&&!rabbit&&(mechanism?args.get('study')==='04':!study||studyID>='fitting7ag')
const mechanical=fourth?'v7/structure04':articulated?'v7':'v1'
const source=mechanism?mechanical:study?studyID:edition
const expressive=['v5','v6','v7'].includes(edition), motionFolder=expressive&&!mechanism?'motion0'+edition.slice(1)+'/':'motion/'
const sampleMotion=(articulated&&!mechanism&&!study?motionFolder:'motion/')+'Side-steps.bvh'
const independent=new Map(),templates=new Map()
let kitFramed=false,customLayers=args.get('hold')==='1'
let originalClips={}
const base=source+'/'+file
const pick=(id,value)=>{const s=$(id);if([...s.options].some(o=>o.value===value))s.value=value}
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), U=.00175
const point=([x,f,z])=>V(x,z,f).multiplyScalar(U)
const unit=([x,f,z])=>V(-x,-z,-f).normalize()
const limit=(v,min,max)=>Math.min(max,Math.max(min,v))
const dir=V(0,1,0), zero=V()
const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.005,25)
const view=$('#view')
let model, data, renderer, orbit, focus, selection, list=[], anim=0, frameId=0, age=0, prev=0
let playing=false, autoRotate=false, pose={}, overlay, grounding, boxWidth, boxHeight,freeView=false
let side=['L','R','both'].includes(args.get('side'))?args.get('side'):articulated&&args.get('motion')==='count'?'R':'L'
let dial=null
let chosenSide=()=>side==='R'?'R':'L'
const byKey=new Map(),parts=[], paths=[], axes=new Map(),layers=new Map(), handles=[]
const clean=key=>key.replace(/\.L$/,' · L').replace(/\.R$/,' · R').replace(/([a-z])([A-Z])/g,'$1 $2')
const hiddenPieces=new Set()
let isolated=false,inside=false,loadedInside=false,detailView=false
let curtain,manualCamera=false,orbiting=false
const status=(msg='')=>{$('#status').textContent=msg;$('#status').hidden=!msg}
const download=$('#download')
download.href=sourceURL(base+'.glb')
for(const b of $$('[data-actor]')){
  if(actor===b.dataset.actor)b.setAttribute('aria-current','page')
  b.onclick=()=>{
    if(!model||b.dataset.actor===actor)return
    save()
    const to=new URLSearchParams(location.hash.slice(1))
    to.set('actor',b.dataset.actor)
    if(b.dataset.actor==='machine'&&to.get('motion')==='watch')to.set('motion','turn')
    if(b.dataset.actor==='machine'&&fourth)to.set('study','04')
    else to.delete('study')
    if(b.dataset.actor==='rabbit'&&to.get('motion')==='rise'){
      to.set('motion','portrait');to.delete('pose');to.delete('time')
    }
    for(const k of ['show','part','hidden','solo','inside','fit','set','kit','hold','take','trace','feed','split','orbit'])to.delete(k)
    if(mechanism&&!articulated)to.delete('edition')
    location.href=location.pathname+'?figure='+b.dataset.actor+'#'+to
  }
}
function materialMap(){
  const W=192,H=96, d=new Uint8Array(W*H*4)
  for(let i=0;i<W;i++)for(let j=0;j<H;j++){
    const u=i/W,v=j/H
    let level=.065+v*.085
    if(v>.84 || v>.31&&v<.78&&(u>.09&&u<.21||u>.51&&u<.64||u>.82&&u<.85)) level=.97
    d.set([255*level,245*level,226*level,255],(j*W+i)*4)
  }
  const map=new T.DataTexture(d,W,H)
  map.mapping=T.EquirectangularReflectionMapping;map.needsUpdate=true
  return map
}
function setup(){
  renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'low-power'})
  renderer.toneMapping=T.NeutralToneMapping
  renderer.toneMappingExposure=.97
  renderer.setClearColor(0,0)
  view.append(renderer.domElement)
  renderer.domElement.setAttribute('aria-label','Orbit the model or pick a visible part')
  renderer.domElement.addEventListener('webglcontextlost',()=>status('3D view paused. Reload to restore it.'))
  scene.environment=materialMap()
  scene.environmentIntensity=.78
  scene.add(new T.HemisphereLight(0xfffbef,0xe2bda6,.99))
  for(const [x,y,z,int,color] of [[4,7,5,2.1,0xffebd8],[-4,3,2,.61,0xf1f6ff],[3,5,-4,2.14,0xffedd7]]){
    const l=new T.DirectionalLight(color,int)
    l.position.set(x,y,z);scene.add(l)
  }
  const canvas=document.createElement('canvas');canvas.width=canvas.height=128
  const ctx=canvas.getContext('2d'),g=ctx.createRadialGradient(64,64,0,64,64,64)
  for(const [x,y] of [[0,.76],[.33,.41],[.7,.1],[1,0]])g.addColorStop(x,'rgba(61,35,19,'+y+')')
  ctx.fillStyle=g;ctx.fillRect(0,0,128,128)
  grounding=new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(canvas),transparent:true,opacity:.6,depthWrite:false,toneMapped:false}))
  grounding.rotation.x=-Math.PI/2;grounding.scale.set(.83,.52,1)
  grounding.position.y=mechanism?.017:rabbit?.001:.0094
  scene.add(grounding)
  orbit=new T.OrbitControls(camera,renderer.domElement)
  orbit.minZoom=.42;orbit.maxZoom=26;orbit.rotateSpeed=.75
  orbit.addEventListener('change',()=>{
    if(orbiting)manualCamera=true
    schedule()
  })
  orbit.addEventListener('start',()=>{orbiting=true})
  orbit.addEventListener('end',()=>{
    orbiting=false
    if(manualCamera)save()
  })
  new ResizeObserver(resize).observe(view)
  let down
  view.onpointerdown=e=>{down=[e.clientX,e.clientY]}
  view.onpointerup=e=>{
    if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
    const box=view.getBoundingClientRect()
    const rc=new T.Raycaster()
    rc.setFromCamera(new T.Vector2((e.clientX-box.x)/box.width*2-1,1-(e.clientY-box.y)/box.height*2),camera)
    // The full outfit is a visual reference. Picking on the inspected side
    // continues to use the exact visible bones or pieces in the editor.
    if(curtain?.isOutfit(e.clientX))return
    const pick=rc.intersectObjects(parts.filter(p=>p.visible&&!p._guide),true)[0]
    let ob=pick?.object
    while(ob&&!ob.userData.piece)ob=ob.parent
    choose(ob?.userData.piece||'')
  }
}
function resize(){
  if(!renderer||!focus)return
  const w=Math.max(view.clientWidth,1),h=Math.max(view.clientHeight,1)
  const aspect=w/h
  const pr=Math.min(1.7,Math.max(window.devicePixelRatio,1.22),Math.sqrt(1760000/w/h))
  if(renderer.getPixelRatio()!==pr)renderer.setPixelRatio(pr)
  renderer.setSize(w,h,false)
  const top=($('.top-tools').offsetTop+$('.top-tools').offsetHeight+5)/h
  const bottom=1-($('.command').offsetTop-6)/h
  const span=Math.max(boxWidth/(aspect*.89),boxHeight/Math.max(.5,1-top-bottom))
  camera.left=-span*aspect/2;camera.right=-camera.left
  camera.top=span*(1+top-bottom)/2;camera.bottom=camera.top-span
  camera.updateProjectionMatrix();schedule()
}
function locationOf(name){return byKey.get(name)?.getWorldPosition(V())||V()}
let reachMode='off',drag=null
const buttons=$$('[data-target]')
const targetKey=l=>reachMode==='feet'?'Foot.'+l:l==='L'&&data.suspension&&layers.get('Props')?'Watch':'Hand.'+l
function setReach(kind,fit=true){
  reachMode=kind
  for(const b of $$('[data-reach]'))b.setAttribute('aria-pressed',String(kind===b.dataset.reach))
  $('#targets').hidden=$('#reach-help').hidden=kind==='off'
  if(kind!=='off'&&fit){
    if(playing)play(false)
    if(!['arm','forearm','hand','full','legs','chain','watch'].includes($('#focus').value)||kind==='feet'&&$('#focus').value!=='legs'){
      pick('#focus','full')
    }
    if($('#camera').value==='orbit')pick('#camera','quarter')
    aim()
  }
  schedule()
}
function placeTargets(){
  if(reachMode==='off')return
  // Project against the current frame, including a just-reframed shot.
  camera.updateMatrixWorld(true)
  const w=view.clientWidth,h=view.clientHeight
  const top=$('.top-tools').offsetTop+$('.top-tools').offsetHeight+7
  const bottom=$('.command').offsetTop-7
  for(const b of buttons){
    const l=b.dataset.target,k=targetKey(l)
    const v=locationOf(k).project(camera)
    const x=(1+v.x)*w/2,y=(1-v.y)*h/2
    const name=reachMode==='feet'?'foot':k==='Watch'?'paw and watch':'hand'
    const label='Move '+(l==='L'?'left ':'right ')+name
    if(b.getAttribute('aria-label')!==label){b.setAttribute('aria-label',label);b.title=label}
    b.hidden=b!==drag?.button&&(x<5||x>w-5||y<top||y>bottom||isolated)
    b.style.transform='translate3d('+x+'px,'+y+'px,0) translate(-50%,-50%)'
  }
}
let hardware=null,stopped='',clearance=null,jawStop='',neckFit=null,neckStop=''
const sewn=new Map()
const reasons={
  length:'Chain fully extended. Bring the paw closer.',
  fold:'The watch needs more space from the pocket.',
  guide:'The link has reached the edge of the eyelet.',
  mount:'The link has reached the eyelet support.',
  guideCloth:'The pocket eyelet has reached the clothes. Ease the turn of the spine.',
  case:'The chain has reached the watch case. Turn the case or lift the paw.',
  clothChain:'The loose chain is brushing the Rabbit. Move the paw outward.',
  face:'The watch is too close to the face. Lower the paw.',
  sleeve:'The watch is caught at the sleeve. Turn the wrist.',
  cloth:'The watch has reached the coat. Move the paw outward.',
  body:'The watch has reached the body. Move the paw outward.',
  vest:'The watch is against the waistcoat. Lift the paw away.',
  pin:'The swivel has reached its limit. Turn the watch back.'
}
const linked=()=>hardware&&(layers.get('Props')||curtain?.active&&['watch','portrait','count'].includes($('#clip').value))
// Isolation and the chain cutaway are viewing tools. The layer switches
// determine which clothes have been taken off. A split keeps the full outfit.
function worn(piece){
  return curtain?.active||!!layers.get(sewn.get(piece))&&!hiddenPieces.has(piece)
}
function fitEdit(patch){
  let next=jawAdvance(clearance&&worn('Chin')?clearance:null,pose,patch,linked()?hardware:null)
  if(neckFit)next=neckFit.advance(pose,patch,next)
  neckStop=next.reason==='collar'?next.metric:''
  pose=next.pose
  jawStop=next.reason==='jaw'?next.piece:''
  stopped=jawStop||neckStop?'':next.reason
  apply()
}
// Re-dressing a deeply bent neck may leave no continuous way out. Test
// a small, single-frame repair against all worn layers, preserving the
// rest of the user's pose. Never animate through a known intersection.
function collarRepair(){
  const bank=data.motionsData[$('#clip').value]
  const t=bank?age*(bank.length-1):0,i=Math.floor(t)
  const a=bank?.[i]||{},b=bank?.[i+1]||a
  const head=['Head','Neck','Jaw']
  const all=[...head,'Clavicle.L','Clavicle.R']
  const arms=[...all,'UpperArm.L','UpperArm.R']
  // Refit just the offending arm if possible. Spare the pose on the
  // other side, particularly the left hand carrying the pocket watch.
  const sides=['R','L'].map(side=>['Forearm','UpperArm','Clavicle','Radius','Hand'].map(k=>k+'.'+side))
  const repairs=[head,all,arms]
  const failed=neckFit?.check(pose)
  const local=[]
  if(failed==='forearm'||failed==='arm'||failed==='coat'){
    for(const n of [1,2,3,5])for(const arm of sides)local.push(arm.slice(0,n))
    repairs.unshift(...local)
  }
  repairs.push([...arms,...sides.flat()])
  for(const keys of repairs)for(const neutral of [false,true]){
    const target={...pose}
    for(const k of keys){
      if(neutral&&a[k])target[k]=a[k].map(()=>0)
      else if(!a[k])delete target[k]
      else target[k]=a[k].map((x,j)=>x+((b[k]?.[j]??x)-x)*(t-i))
    }
    if(neckFit?.check(target)||worn('Chin')&&clearance.check(target))continue
    if(linked()&&hardware.poseCheck(target).reason)continue
    const side=local.includes(keys)?keys[0].endsWith('.R')?'right':'left':''
    return {target,side,shoulders:keys===all,arms:keys===arms||keys===repairs.at(-1)}
  }
}
function checkChin(){
  if(!clearance)return
  const panel=$('#chin-fit'),msg=$('#chin-note'),ease=$('#ease-chin'),restore=$('#restore-neck')
  const chin=worn('Chin'),band=neckFit&&worn('Collar')
  const face=band&&worn('Face'),body=band&&worn('Body')
  const coat=band&&neckFit.dressed()
  if(playing||!chin&&!face&&!body&&!coat){
    panel.hidden=true
    jawStop=neckStop=''
    return
  }
  if(jawStop&&(!chin||!worn(jawStop)))jawStop=''
  if(neckStop==='face'?!face:neckStop==='coat'?!coat:!body)neckStop=''
  const hit=chin?clearance.check(pose):null
  const name=hit?.piece||jawStop
  const conflict=(face||body||coat)&&neckFit.check(pose)
  const issue=conflict||neckStop
  panel.hidden=!name&&!issue
  restore.hidden=ease.hidden=true
  if(panel.hidden)return
  if(conflict||hit&&band){
    const fix=collarRepair()
    restore.hidden=!fix
    if(fix)restore.textContent=fix.side?'Restore '+fix.side+' arm':fix.arms?'Restore neck and arms':fix.shoulders?'Restore neck and shoulders':'Restore neck fit'
  }
  ease.hidden=!hit||!(pose.Jaw?.[0]>0)
  let note
  if(issue&&!hit){
    const tip=issue==='coat'?'Lower the upper arm or ease its roll.':issue==='forearm'?'Ease the elbow back or lower the arm.':issue==='arm'?'Ease the arm back from the collar.':issue==='face'?'Lift the head or ease the tilt.':issue==='seam'?'Lower the shoulder or ease the neck tilt.':(pose.Jaw?.[0]>4?'Ease the jaw or straighten the neck.':'Straighten the neck a little.')
    note=(conflict?'The collar is pressing into the '+(issue==='coat'?'coat sleeve':issue==='forearm'?'forearm':issue==='face'?'face':issue==='seam'||issue==='arm'?'shoulder':'neck')+'. ':'The collar needs room here. ')+tip
  }else{
    const label=name.toLowerCase().replace(/\.([lr])$/,(_,s)=>s==='l'?' on the left':' on the right')
    note=hit?'The chin touches the '+label+'. Lift the head or ease the jaw.':
      'The chin stops just above the '+label+'. Lift the head for more room.'
  }
  if(msg.textContent!==note)msg.textContent=note
}
$('#restore-neck').onclick=()=>{
  if(!neckFit)return
  play(false)
  const fix=collarRepair()
  if(!fix)return
  pose=fix.target
  stopped=jawStop=neckStop=''
  apply();save()
}
$('#ease-chin').onclick=()=>{
  play(false)
  fitEdit({Jaw:[0]})
  save()
}
function checkFittings(){
  const panel=$('#fitting')
  if(!hardware)return
  checkChin()
  const on=linked()
  panel.hidden=!on
  if(!on){$('#tension').hidden=true;return}
  const {reason,span}=hardware.poseCheck(pose)
  const str=span.toFixed(1)+' mm between fittings'
  if($('#span').textContent!==str)$('#span').textContent=str
  const note=$('#guard-note'),warning=$('#tension')
  const text=reasons[reason||stopped]||''
  note.hidden=!text
  if(note.textContent!==text)note.textContent=text
  $('#refit').hidden=!reason
  panel.dataset.limit=reason||stopped||''
  warning.hidden=!(reason||stopped&&drag)
  const alert=reason?'Watch out of range. Choose Refit watch or adjust the arm.':text
  if(!warning.hidden&&warning.textContent!==alert)warning.textContent=alert
}
$('#refit').onclick=()=>{
  if(!hardware)return
  play(false)
  pose=hardware.reconnect(pose)
  stopped=''
  apply();save()
}
function beginDrag(button){
  play(false);autoRotate=false;freeView=true
  const l=button.dataset.target,suffix='.'+l,feet=reachMode==='feet'
  side=l
  const tip=targetKey(l)
  const keys=feet?['Thigh'+suffix,'Shin'+suffix,'Foot'+suffix]:
    ['UpperArm'+suffix,'Forearm'+suffix,'Radius'+suffix,'Hand'+suffix]
  if(tip==='Watch')keys.push('Watch')
  const chain=keys.slice(0,-1).map((key,i)=>({
    key,channels:axes.get(key),offset:point(data.joints[keys[i+1]][1]).sub(point(data.joints[key][1]))
  }))
  const pos=locationOf(tip)
  const parent=byKey.get(keys[0]).parent
  const bound=tip==='Watch'?(()=>{
    const {start,end,pitch,intervals}=data.suspension
    const from=byKey.get(start[0]).localToWorld(point(start[1]).sub(point(data.joints[start[0]][1])))
    const to=byKey.get(tip).localToWorld(point(end[1]).sub(point(data.joints[tip][1])))
    return {centre:from.sub(to).add(pos),span:pitch*intervals*U*.9995}
  })():null
  const step=(camera.top-camera.bottom)/camera.zoom/view.clientHeight
  drag={chain,button,keys,tip,feet,bound,pos,start:locationOf(keys[0]),
    orientation:parent.getWorldQuaternion(new T.Quaternion()),
    right:V(1,0,0).applyQuaternion(camera.quaternion).multiplyScalar(step),
    up:V(0,1,0).applyQuaternion(camera.quaternion).multiplyScalar(step),
    last:{...pose}}
  button.classList.add('moving')
  pick('#joint',feet?'Thigh':'Arm study')
  controls();apply()
}
function dragBy(dx,dy){
  if(!drag)return
  const {chain,button,feet,tip,pos,start,bound,right,up,orientation}=drag
  const goal=pos.clone().addScaledVector(right,dx).addScaledVector(up,-dy)
  const clipped=bound&&goal.distanceTo(bound.centre)>bound.span
  if(clipped)goal.sub(bound.centre).setLength(bound.span).add(bound.centre)
  const ankle=feet?[...chain,{key:tip,channels:axes.get(tip),offset:V()}]:chain
  const step=reach(ankle,start,orientation,goal,pose,feet)
  if(!bound||step.point.distanceTo(bound.centre)<=bound.span+.00001){
    fitEdit(step.angles)
  }else if(hardware)stopped='length'
  const short=locationOf(tip).distanceTo(goal)
  button.classList.toggle('limited',!!stopped||!!clipped||short>.008)
  $('#reach-help').textContent=stopped?reasons[stopped]:clipped?'The watch has reached the end of its chain.':
    short>.008?'Joint limit reached. Try moving closer, or orbit to change the angle.':
    'Release to keep this pose. Add it to a sequence in Motion studio.'
}
function endDrag(cancel=false){
  if(!drag)return
  if(cancel){pose=drag.last;stopped=''}
  drag.button.classList.remove('moving','limited')
  drag=null
  apply();save()
}
function initTargets(){
  for(const b of $$('[data-reach]'))b.onclick=()=>{setReach(b.dataset.reach);save()}
  for(const button of buttons){
    button.onpointerdown=e=>{
      if(drag||e.button!==0)return
      e.preventDefault();button.setPointerCapture(e.pointerId)
      beginDrag(button)
      Object.assign(drag,{x:e.clientX,y:e.clientY,id:e.pointerId})
    }
    button.onpointermove=e=>{if(drag?.id===e.pointerId)dragBy(e.clientX-drag.x,e.clientY-drag.y)}
    button.onpointerup=e=>{if(drag?.id===e.pointerId)endDrag()}
    button.onpointercancel=e=>{if(drag?.id===e.pointerId)endDrag(true)}
    button.onlostpointercapture=e=>{if(drag?.id===e.pointerId)endDrag()}
    button.onkeydown=e=>{
      if(e.key==='Escape'){endDrag(true);return}
      const step=({ArrowUp:[0,-1],ArrowDown:[0,1],ArrowLeft:[-1,0],ArrowRight:[1,0]})[e.key]
      if(!step||drag)return
      e.preventDefault()
      beginDrag(button)
      dragBy(...step.map(v=>v*(e.shiftKey?12:3)))
      endDrag()
    }
  }
  if(['hands','feet'].includes(args.get('drag')))setReach(args.get('drag'),false)
}
function focusPoint(){
  const l='.'+chosenSide(),key=$('#focus').value
  if(key==='full'){
    const [x,f]=localClip()&&pose.shift?pose.shift:[0,0]
    return V(x*U,(rabbit?(expressive?358:335):swing()?478:410)*U,f*U)
  }
  if(key==='watch')return locationOf('Minute')
  if(key==='chain')return locationOf('Minute').lerp(locationOf('Pelvis'),.42)
  if(key==='head')return locationOf('Head').add(V(0,(rabbit?101:59)*U,0))
  if(key==='torso')return locationOf('Spine').add(V(0,.028,0))
  if(key==='legs')return locationOf('Pelvis').multiplyScalar(.5)
  if(key==='foot'){
    const ankle=locationOf('Foot'+l),toes=locationOf('Toes'+l)
    return ankle.lerp(toes,rabbit?.74:.63).add(V(0,(rabbit?3:mechanism?7:14)*U,0))
  }
  const a=locationOf('Forearm'+l),w=locationOf('Hand'+l)
  let tip=byKey.get('MiddleTip'+l)||byKey.get('Middle'+l)
  let end=tip?tip.localToWorld(V(...tip.userData.tip)):w
  if(key==='forearm')return a.lerp(end,.48)
  if(key==='hand')return w.lerp(end,articulated?.42:.5)
  return locationOf('UpperArm'+l).lerp(end,.5)
}
const detailLabel=new Option('Selected part','detail')
detailLabel.disabled=true
let lastFocus='full'
function normalFocus(){
  return $('#focus').value==='detail'?lastFocus:$('#focus').value
}
function aim(reset=true){
  if(!model)return
  if($('#focus').value==='detail')pick('#focus',lastFocus)
  detailLabel.remove()
  const key=$('#focus').value
  detailView=false;kitFramed=false;trackSet=null
  focus=focusPoint()
  const size=({full:rabbit?[419,expressive?763:707]:[454,857],arm:rabbit?[211,214]:[278,303],
    watch:[115,151],chain:reveal?[282,349]:[256,286],
    forearm:rabbit?[119,125]:[155,174],hand:rabbit?[64,64]:articulated?[82,86]:[76,76],head:rabbit?[284,296]:[216,195],
    foot:rabbit?[153,129]:mechanism?[110,96]:[139,128],torso:rabbit?[212,254]:[213,262],legs:rabbit?[219,expressive?358:304]:[219,543]})[key]
  if(key==='full'&&(localClip()||['steps','suspension','drill'].includes($('#clip').value))){
    size[0]=rabbit?503:700;size[1]=rabbit?(expressive?801:736):swing()?998:899
  }
  boxWidth=size[0]*U;boxHeight=size[1]*U
  if(reset){
    manualCamera=false
    const kind=$('#camera').value
    let direction=({front:[0,.035,1],quarter:[.51,.079,1],left:[1,.013,0],
       right:[-1,.013,0],back:[0,.035,-1],top:[0,1,.003],orbit:[.001,.05,1]})[kind]
    if(['hand','forearm','arm'].includes(key)&&kind==='front')direction=[.001,0,1]
    camera.up.set(0,1,0)
    if(key==='full'&&kind==='top')boxHeight=boxWidth=U*(rabbit?414:465)
    camera.position.copy(focus).add(V(...direction).normalize().multiplyScalar(5))
    camera.zoom=1
    orbit.target.copy(focus)
    orbit.update();freeView=false
    autoRotate=kind==='orbit'
  }
  grounding.visible=['full','legs'].includes(key)
  resize();schedule()
}
function line(){
  const g=new T.Group()
  const mat=new T.MeshBasicMaterial({color:0xb0283d,depthTest:false,depthWrite:false,toneMapped:false})
  const bar=new T.Mesh(new T.CylinderGeometry(.00098,.00098,1,10),mat)
  const ball=new T.SphereGeometry(.0036,12,9)
  const a=new T.Mesh(ball,mat),b=new T.Mesh(ball,mat)
  for(const m of [bar,a,b])m.renderOrder=10
  g.add(bar,a,b)
  scene.add(g)
  return function(from,to,enabled){
    g.visible=enabled
    if(!enabled)return
    const d=to.clone().sub(from)
    bar.scale.y=d.length()
    bar.position.copy(from).lerp(to,.5)
    bar.quaternion.setFromUnitVectors(dir,d.normalize())
    a.position.copy(from);b.position.copy(to)
  }
}
function drawAxes(visible=true){
  const enabled=visible&&layers.get('axis')
  if(!overlay)overlay=[line(),line()]
  const baseline=$('#joint').value
  for(const [i,l] of ['L','R'].entries()){
    const enabledOn=enabled&&(side===l||side==='both')
    const key=baseline==='Arm study'?'Radius':baseline
    const name=byKey.has(key)?key:key+'.'+l
    const bone=byKey.get(name)
    if(!bone||!enabledOn||(key===name&&i)){overlay[i](null,null,false);continue}
    const start=locationOf(name),rot=bone.getWorldQuaternion(new T.Quaternion())
    const end=bone.localToWorld(V(...bone.userData.tip))
    if(key==='Radius')overlay[i](start,end,true)
    else {
      const current=handles.find(q=>q.node===key&&q.input===document.activeElement)
      const a=axes.get(name)?.[current?.num||0]?.axis.clone().applyQuaternion(rot)
      const scale=U*(['Eye','Hand'].includes(key)?16:33)
      overlay[i](a?start.clone().addScaledVector(a,-scale):start,a?start.clone().addScaledVector(a,scale):end,true)
    }
  }
}

// Solve the same constant-chord arc as the FreeCAD/Blender source, in root space.
function suspend(){
  const {start,end,fall,pitch,intervals:n}=data.suspension
  const root=byKey.get('Root'),watch=byKey.get('Watch')
  const local=watch.parent.getWorldQuaternion(new T.Quaternion()).invert().multiply(root.getWorldQuaternion(new T.Quaternion()))
  watch.quaternion.premultiply(local)
  watch.updateMatrixWorld(true)
  function eyelet([key,p]){
    return root.worldToLocal(byKey.get(key).localToWorld(point(p).sub(point(data.joints[key][1]))))
  }
  const a=eyelet(start),dir=eyelet(end).sub(a)
  const dist=dir.length()
  if(dist<1e-8)dir.set(1,0,0)
  else dir.normalize()
  const across=point(fall).cross(dir)
  if(across.lengthSq()<1e-14)across.crossVectors(V(1,0,0),dir)
  across.normalize()
  const up=across.clone().cross(dir)
  const path=chainPath(data.suspension,dist,dir.dot(point(fall).normalize()),U)
  if(data.suspension.takeup){
    const mm=pitch*U*1000
    const put=(key,s)=>{if($(key).textContent!==s)$(key).textContent=s}
    put('#reserve',(path.stored*mm).toFixed(1)+' mm')
    put('#free-chain',(path.free*mm).toFixed(1)+' mm out')
    put('#spacing',(n-1)+' links · '+mm.toFixed(2)+' mm pitch')
    $('#extension').style.width=(100*path.stored/n).toFixed(3)+'%'
  }
  for(const ob of links){
    const [x,z,phi,y=0,b=0]=path.link(ob.userData.link)
    const s=Math.sin(phi),c=Math.cos(phi)
    ob.position.copy(a).addScaledVector(dir,x).addScaledVector(up,z).addScaledVector(across,y)
    const tangent=dir.clone().multiplyScalar(c).addScaledVector(up,s)
    const normal=up.clone().multiplyScalar(c).addScaledVector(dir,-s)
    const lateral=across.clone().multiplyScalar(Math.cos(b)).addScaledVector(tangent,-Math.sin(b))
    tangent.multiplyScalar(Math.cos(b)).addScaledVector(across,Math.sin(b))
    ob.quaternion.setFromRotationMatrix(temp.makeBasis(tangent,normal,lateral))
  }
  if(hardware)checkFittings()
  else $('#tension').hidden=dist<=U*pitch*n+.00001||!layers.get('Props')
}
const links=[],temp=new T.Group().matrix
let reveal=args.get('feed')==='1'
function feedPanel(){
  const visible=!!data.suspension?.takeup&&layers.get('Props')
  $('#feed').hidden=!visible
  if(!visible)reveal=false
  $('#reveal').textContent=reveal?'Show outfit':'See chain only'
  $('#reveal').setAttribute('aria-pressed',String(reveal))
}
$('#reveal').onclick=()=>{
  reveal=!reveal;isolated=false
  if(reveal){
    pick('#focus','chain')
    if(selection&&!parts.some(o=>o.userData.piece===selection&&o.userData.layer==='Props')){selection=null;$('#chosen').hidden=true}
  }else if($('#focus').value==='chain')pick('#focus','full')
  show();aim();save()
}
let measured=[],markers=[],lastReading='',trace=false
const related=new Set()
function selectPath(){
  // Three.js visits objects by joint, which can differ from tendon order.
  // Match consecutive attachment points in the unposed model.
  const pieces=paths.filter(({o})=>o.userData.piece===selection)
  const to=new Set(pieces.map(p=>p.o.userData.insertion.join(',')))
  const byOrigin=new Map(pieces.map(p=>[p.o.userData.origin.join(','),p]))
  measured=[]
  let next=pieces.find(p=>!to.has(p.o.userData.origin.join(',')))
  while(next&&measured.length<pieces.length){
    measured.push(next)
    next=byOrigin.get(next.o.userData.insertion.join(','))
  }
  if(measured.length!==pieces.length)measured=pieces
  related.clear()
  $('#trace').hidden=$('#gauge').hidden=!measured.length||!articulated
  $('#path-reading').hidden=!measured.length
  if(!measured.length)trace=false
  for(const marker of markers)marker.visible=false
  if(!measured.length)return
  const rest=measured.reduce((sum,p)=>sum+p.rest,0)
  $('#path-rest').textContent='Neutral length '+(1000*rest).toFixed(1)+' mm · puppet scale'
  const anchors=[measured[0].o.userData.start,...measured.map(({o})=>o.userData.end)]
  const host=$('#path-anchors')
  host.replaceChildren()
  // Resolve the ends of the same actuator and tendon across the wrist.
  const twin=selection.replace(/(flexor|extensor)( tendon)?(\.[LR])$/,(_,action,tendon,side)=>action+(tendon?'':' tendon')+side)
  const frames=new Set(anchors)
  if(twin!==selection)for(const {o} of paths)if(o.userData.piece===twin){
    related.add(twin)
    frames.add(o.userData.start);frames.add(o.userData.end)
  }
  for(const o of parts)if(o.userData.layer==='Skeleton'&&frames.has(o.userData.attachment))related.add(o.userData.piece)
  related.add(selection)
  for(const [i,key] of anchors.filter((k,i)=>!i||k!==anchors[i-1]).entries()){
    if(i)host.append(' → ')
    if(!articulated||!axes.has(key)){host.append(clean(key));continue}
    const button=document.createElement('button')
    button.type='button';button.textContent=clean(key)
    button.title='Edit '+clean(key)
    button.onclick=()=>{
      play(false)
      if(/\.[LR]$/.test(key))side=key.slice(-1)
      pick('#joint',key.replace(/\.[LR]$/,''))
      setLayer('axis',true)
      controls();apply();aim();save()
      $('#joint').scrollIntoView({block:'nearest',behavior:'smooth'})
    }
    host.append(button)
  }
  for(let i=markers.length;i<anchors.length;i++){
    const dot=new T.Mesh(new T.SphereGeometry(1,16,10),new T.MeshBasicMaterial({color:0x772d20,toneMapped:false,depthTest:false,depthWrite:false}))
    dot.renderOrder=12;dot.visible=false;markers.push(dot);scene.add(dot)
  }
  lastReading=''
}
function readPath(){
  if(!measured.length)return
  let length=0,restLength=0
  for(const [i,p] of measured.entries()){
    const {o,rest}=p
    length+=o.scale.y*rest;restLength+=rest
    const radius=limit((camera.top-camera.bottom)*.0048/Math.max(.5,camera.zoom),.0008,.008)
    const m=markers[i];m.visible=o.visible
    if(o.visible){o.getWorldPosition(m.position);m.scale.setScalar(radius)}
    if(i===measured.length-1){
      const last=markers[i+1];last.visible=o.visible
      if(o.visible){last.position.copy(p.end.localToWorld(p.target.clone()));last.scale.setScalar(radius)}
    }
  }
  const value=(length*1000).toFixed(1),difference=100*(length/restLength-1)
  const pct=(difference>=.05?'+':'')+(Math.abs(difference)<.05?0:difference).toFixed(1)+'%'
  if(lastReading!==value+pct){
    $('#path-value').textContent=value+' mm'
    $('#gauge').textContent=value+' mm'
    $('#gauge').title=clean(selection)+' · '+pct+' from neutral. Click to clear.'
    const belly=measured.find(p=>p.o.userData.volumePath)
    const width=belly?(belly.o.scale.x-1)*100:0
    const text=belly?' · width '+(width>=.05?'+':'')+(Math.abs(width)<.05?0:width).toFixed(1)+'%':''
    $('#path-change').textContent=pct+' from neutral'+text
    lastReading=value+pct
  }
}
const rollGuides=[]
function apply(){
  if(!model)return
  dial?.update(pose)
  const q=new T.Quaternion()
  for(const [name,channels] of axes){
    const ob=byKey.get(name);if(!ob)continue
    ob.quaternion.identity()
    const values=pose[name]||[]
    channels.forEach(({axis,min,max},i)=>ob.quaternion.multiply(q.setFromAxisAngle(axis,limit(+values[i]||0,min,max)*Math.PI/180)))
  }
  // Passive skin guides derive from the same bounded turn on the radius.
  for(const guide of rollGuides){
    const [parent,weight]=guide.userData.followRotation
    guide.quaternion.identity().slerp(byKey.get(parent).quaternion,weight)
  }
  const offset=point(pose.shift||[0,0,0])
  byKey.get('Root').position.copy(offset)
  grounding.position.x=offset.x;grounding.position.z=offset.z
  grounding.material.opacity=swing()?.29:.60
  model.updateMatrixWorld(true)
  if(data.suspension)suspend()
  const spans=new Map(),bellies=[]
  for(const {o,end,target,inv,rest,bulge} of paths){
    const b=end.localToWorld(target.clone())
    const delta=b.sub(o.getWorldPosition(V()))
    const len=delta.length(),ratio=Math.max(.08,len/rest)
    const w=bulge?ratio**(-.425):1
    o.quaternion.setFromUnitVectors(dir,delta.normalize().applyQuaternion(o.parent.getWorldQuaternion(inv).invert()))
    o.scale.set(w,ratio,w)
    if(fourth){
      const key=o.userData.piece
      spans.set(key,(spans.get(key)||0)+len)
      if(o.userData.volumePath)bellies.push(o)
    }
  }
  for(const o of bellies){
    const k=limit((o.userData.restPath/Math.max(.000001,spans.get(o.userData.piece)))**.425,.8,1.3)
    o.scale.x=o.scale.z=k
  }
  if(detailView&&trackSet)trackSet()
  else if(focus&&!freeView){
    const next=focusPoint()
    const d=next.clone().sub(focus)
    orbit.target.add(d);camera.position.add(d);focus=next
  }
  drawAxes()
  updateControls()
  schedule()
}
function schedule(){
  if(!frameId&&!document.hidden)frameId=requestAnimationFrame(draw)
}
function draw(now){
  frameId=0
  if(!model)return
  const dt=prev?Math.min(.125,(now-prev)/1000):0
  if((playing||autoRotate)&&prev&&now-prev<30){schedule();return}
  prev=now
  if(playing){
    const length=data.motions[$('#clip').value][1]
    age+=dt/length
    const end=age>=1&&(swing()||localClip())
    if(end)age=1
    else age%=1
    sample()
    if(end){play(false);save()}
  }
  if(autoRotate){
    const rel=camera.position.clone().sub(orbit.target).applyAxisAngle(dir,dt*Math.PI/8)
    camera.position.copy(orbit.target).add(rel);orbit.update()
    schedule()
  }
  readPath()
  placeTargets()
  if(curtain?.active)curtain.draw(renderer,scene,camera)
  else renderer.render(scene,camera)
}
const secondaryKey=/^(Skirt|Ear|Tail|Coattail|Watch|Hair|Curl|Panel|Revers)/
const plainBanks=new WeakMap()
let responseBase
function secondaryJoint(key,clip){
  if(!secondaryKey.test(key))return false
  if(!articulated||mechanism)return true
  // The paw and pendant share a fitted seat in every take. Leave wrist
  // compensation in place even while extra spring motion is turned off.
  if(key==='Watch')return false
  if(clip==='response')return true
  if(rabbit){
    if(clip==='portrait'&&/^(Panel|Coattail|Ear\.)/.test(key))return false
    if((clip==='guard'||clip==='drill')&&key.startsWith('Revers.'))return false
  }else{
    if(key.startsWith('Skirt.'))return false
    if(key.startsWith('Curl.'))return false
    if((clip==='bow'||clip==='curiosity')&&key==='Hair')return false
  }
  return true
}
function visibleTake(clip){
  const frames=data.motionsData[clip]
  if(!articulated||mechanism||layers.get('secondary'))return frames
  // An extra spring layer already has an exact underlying clip, including
  // its tapered fit corrections. Return that complete clip unmodified.
  if(clip==='response'&&responseBase)return responseBase
  if(!plainBanks.has(frames)){
    const take=frames.map(frame=>Object.fromEntries(
      Object.entries(frame).filter(([key])=>!secondaryJoint(key,clip))))
    plainBanks.set(frames,take)
  }
  return plainBanks.get(frames)
}
function sample(responseOnly=false){
  jawStop=neckStop=''
  stopped=''
  const clip=$('#clip').value,bank=visibleTake(clip)
  if(responseOnly){
    // Leave the paused pose, dragged limbs and manual joint edits alone.
    for(const key of Object.keys(pose))if(secondaryJoint(key,clip))delete pose[key]
  }else pose={}
  const t=age*(bank.length-1)
  const a=Math.floor(t),b=Math.min(bank.length-1,a+1)
  for(const [k,v] of Object.entries(bank[a])){
    if(responseOnly&&!secondaryJoint(k,clip))continue
    if((!articulated||mechanism)&&!layers.get('secondary')&&secondaryKey.test(k))continue
    const to=bank[b][k]||v
    pose[k]=v.map((x,j)=>{
      const delta=to[j]-x
      if(k==='Root'&&j===2&&Math.abs(delta)>180){
        const blend=x+(delta-360*Math.sign(delta))*(t-a)
        return (blend+540)%360-180
      }
      return x+delta*(t-a)
    })
  }
  apply()
}
function play(go){
  if(go&&age>=1){age=0;sample()}
  playing=go;prev=0
  $('#toggle use').setAttribute('href',go?'#pause':'#play')
  $('#toggle').setAttribute('aria-label',go?'Pause clip':'Play clip')
  if(go)schedule()
}
function reset(){
  jawStop=neckStop=''
  stopped=''
  dial?.release()
  play(false);age=0;pose={};apply();save()
}
function bars(el){
  const pct=(+el.value-Number(el.min))*100/(Number(el.max)-Number(el.min))
  el.style.setProperty('--pct',pct+'%')
}
function updateControls(){
  $('#time').value=age*1000
  bars($('#time'))
  $('#sec').value=(age*data.motions[$('#clip').value][1]).toFixed(1)+' s'
  for(const row of handles){
    const val=pose[row.key]?.[row.num]||0
    const mm=row.key==='shift'
    const shown=mm?val*U*1000:val
    row.output.value=(clearance&&row.key==='Jaw'?+shown.toFixed(2):Math.round(shown))+(mm?' mm':'°')
    row.input.value=shown
    bars(row.input)
  }
}
function controls(){
  const joint=$('#joint').value
  const common=axes.has(joint)
  for(const b of $$('[data-side]')){
    b.disabled=common
    b.setAttribute('aria-pressed',String(!common&&b.dataset.side===side))
  }
  const dom=$('#ranges');dom.replaceChildren();handles.length=0
  const suffix=common?'':'.'+chosenSide()
  function slider(node,num,title){
    const key=node+suffix
    const mm=node==='shift'
    const c=mm?{min:-700,max:700,title}:axes.get(key)[num]
    const label=document.createElement('label')
    label.className='tune'
    label.innerHTML='<span class="row"><span></span><output></output></span><input type="range" step="1">'
    label.querySelector('span span').textContent=title||c.title
    const input=label.querySelector('input'),output=label.querySelector('output')
    input.min=c.min;input.max=c.max;input.setAttribute('aria-label',title||c.title)
    if(key==='Jaw'&&clearance)input.step='.1'
    input.oninput=()=>{
      play(false)
      const patch={}
      for(const k of !common&&side==='both'?[node+'.L',node+'.R']:[key]){
        const v=Array.from({length:mm?3:axes.get(k).length},(_,i)=>pose[k]?.[i]??0)
        v[num]=+input.value/(mm?U*1000:1)
        patch[k]=v
      }
      if(['Hour','Minute','Sweep'].includes(key))dial?.release()
      fitEdit(patch)
    }
    input.onchange=save
    input.onfocus=()=>{drawAxes();schedule()}
    handles.push({node,key,num,input,output})
    dom.append(label)
  }
  if(joint==='Arm study'){
    slider('Forearm',0,'Elbow bend');slider('Radius',0,'Palm turn');slider('Hand',0,'Wrist curl')
  }else axes.get(joint+suffix).forEach((_,i)=>slider(joint,i))
  if(joint==='Root')for(const [i,title] of ['Sideways','Forward','Height'].entries())slider('shift',i,title)
  $('#legend').hidden=!(mechanism||inside)||!['Radius','Arm study'].includes(joint)
  $('#legend span:last-child').hidden=!layers.get('axis')
  if(data.motions[$('#clip').value])updateControls()
}
// Sample a fixed set of actual vertices instead of following a single joint.
// This also tracks skinned sleeves and chains with two moving endpoints.
let trackSet=null
function setTracker(subjects){
  const sample=[],probe=V(),bounds=new T.Box3()
  const meshes=[]
  for(const ob of subjects)ob.traverse(o=>{if(o.isMesh)meshes.push(o)})
  const perMesh=Math.max(9,Math.ceil(2700/Math.max(1,meshes.length)))
  for(const o of meshes){
    const n=o.geometry.attributes.position.count
    sample.push([o,n,Math.max(1,Math.ceil(n/perMesh))])
  }
  function centre(){
    for(const ob of subjects)ob.updateWorldMatrix(true,true)
    bounds.makeEmpty()
    for(const [o,n,step] of sample)for(let i=0;i<n;i+=step)
      bounds.expandByPoint(o.getVertexPosition(i,probe).applyMatrix4(o.matrixWorld))
    return bounds.getCenter(V())
  }
  let previous=centre()
  return ()=>{
    const here=centre(),delta=here.clone().sub(previous)
    camera.position.add(delta)
    orbit.target.add(delta)
    previous=here
    const span=bounds.getSize(probe).length()
    if(span>boxHeight){boxWidth=boxHeight=span*1.065;resize()}
  }
}
function zoomToPart(group=false){
  if(!selection&&!group)return
  model.updateMatrixWorld(true)
  const bounds=new T.Box3()
  const subjects=parts.filter(ob=>group?ob.visible&&!internal(ob):ob.userData.piece===selection)
  for(const ob of subjects)bounds.expandByObject(ob,true)
  if(bounds.isEmpty())return
  const centre=bounds.getCenter(V()),offset=centre.clone().sub(orbit.target)
  boxWidth=boxHeight=Math.max(.012,bounds.getSize(V()).length()*1.08)
  orbit.target.copy(centre);camera.position.add(offset);camera.zoom=1
  orbit.update();freeView=true;detailView=true;kitFramed=group
  trackSet=setTracker(subjects)
  lastFocus=normalFocus()
  detailLabel.textContent=group?'Visible set':'Selected part'
  $('#focus').append(detailLabel)
  detailLabel.selected=true
  grounding.visible=false
  resize()
}
function choose(name){
  selection=selection===name?'':name
  selectPath()
  if(!selection){
    isolated=false
    if(detailView)aim()
  }else if(isolated||detailView)zoomToPart()
  hiddenPieces.delete(selection)
  for(const ob of parts){
    const on=selection===ob.userData.piece
    ob.traverse(m=>{
      if(!m.isMesh)return
      if(on&&!m._base){
        m._base=m.material
        m.material=m.material.clone()
        if(ob.userData.layer==='Tissue'){
          m.material.color.set(0x9c3618)
          m.material.emissive.set(0x6a2016);m.material.emissiveIntensity=.27
        }else{
          m.material.emissive.set(0xa34b15);m.material.emissiveIntensity=.73
        }
      }else if(!on&&m._base){
        m.material.dispose();m.material=m._base;delete m._base
      }
    })
  }
  const hit=parts.find(o=>o.userData.piece===selection)
  $('#chosen').hidden=!hit
  if(hit){
    const {piece,start,end,attachment}=hit.userData
      const desc=start?(articulated?hit.userData.kind:clean(start)+' → '+clean(end)):hit.userData.link?'Watch chain':typeof attachment==='string'?clean(attachment):'Weighted mesh'
      $('#chosen span').textContent=clean(piece)+' · '+desc
      $('#take').hidden=!independent.has(piece)
      if(independent.has(piece))$('#take').href=independent.get(piece)
    if(!hit.visible){
      if(hit.userData.layer!=='Props')reveal=false
      layers.set(hit.userData.layer,true)
      const check=$('#layers input[data-key="'+hit.userData.layer+'"]')
      if(check)check.checked=true
      show()
    }
  }
  show();save();schedule()
}
function filter(){
  const q=$('#filter').value.toLowerCase().trim(),box=$('#list')
  const rows=list.filter(a=>(clean(a.piece)+' '+a.category+' '+(a.kind||a.layer)).toLowerCase().includes(q))
  box.replaceChildren()
  $('#count').textContent=q?rows.length+' matches':mechanism||inside?'206 bones · '+(rows.length-206)+' paths':rows.length+' pieces'
  for(const item of rows){
    const b=document.createElement('button')
    b.type='button';b.dataset.name=item.piece
    b.setAttribute('aria-pressed',String(item.piece===selection))
    b.textContent=clean(item.piece)
    b.classList.toggle('muted',hiddenPieces.has(item.piece))
    const desc=document.createElement('small');desc.textContent=item.kind||item.category
    b.append(desc);b.onclick=()=>choose(item.piece);box.append(b)
  }
  if(!rows.length)box.textContent='No matching parts.'
}
const internal=o=>['Tissue','Skeleton'].includes(o.userData.layer)
async function loadStructure(){
  if(loadedInside)return
  const gltf=await new T.GLTFLoader().loadAsync(mechanical+'/Mechanism.glb')
  const elements=[]
  gltf.scene.traverse(o=>{if(o.userData.piece)elements.push(o)})
  // Same rest coordinates and joint identifiers. Use the character's own
  // bones for both the rigid solids and muscle anchors.
  for(const o of elements){
    const d=o.userData,key=o.parent.userData.joint
    if(!byKey.has(key))throw Error('Missing socket '+key)
    byKey.get(key).add(o)
    parts.push(o)
    if(d.start)paths.push({o,end:byKey.get(d.end),target:V(...d.insertion).sub(point(data.joints[d.end][1])),inv:new T.Quaternion(),rest:d.rest,bulge:d.bulge})
  }
  loadedInside=true
}
async function setInside(on,initial=false){
  const btn=$('#anatomy')
  if(on&&!loadedInside){
    btn.disabled=true;status('Fitting the skeleton…')
    try{await loadStructure()}catch(e){status('Skeleton unavailable. You can still use the character.');btn.disabled=false;return}
    status();btn.disabled=false
  }
  inside=on;isolated=false
  if(!on&&curtain?.active)curtain.set(false)
  if(detailView)aim()
  if(selection)choose('')
  btn.textContent=on?'See outfit':'See inside'
  btn.setAttribute('aria-pressed',String(on))
  for(const check of $$('#layers input')){
    const key=check.dataset.key
    check.parentElement.hidden=key!=='axis'&&(on!==['Skeleton','Tissue','Guide'].includes(key))
  }
  $('#filter').value=''
  $('#filter').placeholder=on?'Find a bone, muscle or tendon':'Find a part'
  $('#reference').hidden=!on
  list=[...new Map(parts.filter(o=>internal(o)===on).map(o=>[o.userData.piece,o.userData])).values()]
  if(on&&!layers.get('Skeleton')&&!layers.get('Tissue'))setLayer('Skeleton',true)
  if(!on&&!parts.some(o=>!internal(o)&&layers.get(o.userData.layer)))setLayer('Body',true)
  filter();apply();controls();show()
  if(!initial)save()
}
function setLayer(k,on){
  layers.set(k,on)
  const cb=$('#layers input[data-key="'+k+'"]')
  if(cb)cb.checked=on
}
function show(){
  feedPanel()
  if(hardware)checkFittings()
  for(const o of parts){
    const d=o.userData
    const guide=inside&&['Body','Face','Foot.L','Foot.R','Hand.L','Hand.R'].includes(d.piece)
    if(guide||o._guide){
      const on=!!(guide&&layers.get('Guide')&&!isolated&&!trace)
      if(on!==!!o._guide){
        o.traverse(m=>{
          if(!m.isMesh)return
          if(on){m._solid=m.material;m.material=m.material.clone();m.material.transparent=true;m.material.opacity=.13;m.material.depthWrite=false}
          else if(m._solid){m.material.dispose();m.material=m._solid;delete m._solid}
        })
        o._guide=on
      }
    }
    const available=internal(o)===(mechanism||inside)
    o.visible=trace?related.has(d.piece)&&available:isolated?d.piece===selection:!!o._guide||available&&!hiddenPieces.has(d.piece)&&!!layers.get(d.layer)&&(!reveal||d.layer==='Props')
  }
  describeKit()
  $('#restore').hidden=!hiddenPieces.size
  $('#trace').setAttribute('aria-pressed',String(trace))
  $('#trace').textContent=trace?'Show all':'With bones'
  $('#only').setAttribute('aria-pressed',String(isolated))
  $('#only').textContent=isolated?'Show rest':'Isolate'
  $('#remove').disabled=isolated||!parts.some(o=>o.visible&&o.userData.piece!==selection)
  for(const b of $$('#list button')){
    b.setAttribute('aria-pressed',String(b.dataset.name===selection))
    b.classList.toggle('muted',hiddenPieces.has(b.dataset.name))
  }
  drawAxes()
  schedule()
}
const studio=mechanism||edition==='v4'||expressive
const localClip=()=>['private','custom','response'].includes($('#clip').value)
const swing=()=>$('#clip').value==='suspension'
const studioLabels={steps:'Side steps',drill:'Boxing footwork',rise:'Rise on toes',suspension:'Suspension test'}
const notes={
  rise:'Both heels lift around the toe hinges. Choose Foot and a side view to inspect the planted ends.',
  count:'Watch the right hand count. Select Hand and Right for a close view, or pause and adjust each knuckle.',
  curiosity:'The eyes lead the turn. Select Upper lid, Lower lid or Eye to change one side independently.',
  steps:'Each planted ankle stays in place while the hips shift sideways.',
  drill:'The stepping foot, guard, punches and cloth controls use one timeline.',
  suspension:'Gravity moves 16 linked segments around a driven pelvis. This plays a recorded Blender simulation.',
  private:'This clip stays in your tab. A copied link shares only the current pose.',
  response:'A damped spring moves each accessory with the body. Toggle Secondary motion to see the underlying pose.',
  custom:'Use Save motion to keep this sequence. A pose link captures one frame.'
}
function describeClip(){
  const lapel=rabbit&&byKey.has('Revers.L')
  const k=$('#clip').value
  const actions={
    guard:'Each lapel folds as the arm comes forward. Pause and choose Coat lapel to adjust one side.',
    drill:'The lapels fold to clear the sleeves with each punch. Turning off Secondary motion keeps those folds in place.',
    steps:'Side steps shift the hips above each planted foot. The coat follows the shoulders.'
  }
  $('#motion-note').textContent=(lapel&&actions[k])||notes[k]||''
}
async function extraClips(){
  if(study&&rabbit&&data.exercises){
    for(const [k,{seconds,poses}] of Object.entries(data.exercises)){
      data.motions[k]=[studioLabels[k],seconds]
      data.motionsData[k]=poses
    }
  }
  if(study&&fourth){
    try{
      const res=await fetch(mechanical+(studyID>='fitting7ah'?'/dressed.json':'/practice.json'))
      if(!res.ok)throw Error('Missing exercises')
      for(const [k,{seconds,poses}] of Object.entries(await res.json())){
        data.motions[k]=[studioLabels[k],seconds]
        data.motionsData[k]=poses
      }
    }catch{
      $('#motion-result').textContent='The extra exercises are unavailable. The built-in motions still play.'
    }
  }
  if(!studio||study)return
  try{
    const response=await fetch(motionFolder+(rabbit?'Rabbit':'Alice')+'.json')
    if(!response.ok)throw Error('Missing motion library')
    const library=await response.json()
    for(const [k,{seconds,poses}] of Object.entries(library)){
      // The new mechanical assembly already carries its own verified steps.
      if(fourth&&mechanism&&data.motionsData[k])continue
      if(k==='suspension')for(const p of poses)p.shift[2]+=66
      data.motions[k]=[studioLabels[k],seconds]
      data.motionsData[k]=poses
    }
  }catch{
    $('#motion-result').textContent='The extra clips are unavailable. Open a file or create a sequence below.'
  }
}
function visibleNames(){
  return [...new Set(parts.filter(o=>o.visible&&!o._guide&&!internal(o)).map(o=>o.userData.piece))]
}
function describeKit(){
  const panel=$('#kit')
  panel.hidden=!articulated||mechanism||inside
  if(panel.hidden)return
  const names=visibleNames()
  const advice=$('#kit-training')
  if(advice){
    const exercise=['steps','drill'].includes($('#clip').value)
    const has=(layer)=>parts.some(o=>o.visible&&o.userData.layer===layer&&!o._guide)
    advice.hidden=!(exercise&&$('#kit-motion').value==='clip'&&has('Props')&&
      (has('Coat')||has('Shirt')||has('Waistcoat')))
  }
  $('#kit-count').textContent=names.length+' '+(names.length===1?'piece':'pieces')
  $('#kit-go').disabled=!names.length||panel.dataset.busy==='1'
  $('#kit-frame').disabled=!names.length
  if(panel.dataset.busy!=='1')$('#kit-result').textContent=''
}
function useSet(names,frame=true){
  if(!names?.length||inside)return
  if(selection)choose('')
  isolated=false;reveal=false;trace=false
  const allowed=new Set(names)
  const actorParts=parts.filter(o=>!internal(o)).map(o=>o.userData)
  const visibleLayers=new Set(actorParts.filter(d=>allowed.has(d.piece)).map(d=>d.layer))
  if(!visibleLayers.size)return
  customLayers=true
  for(const key of new Set(actorParts.map(o=>o.layer)))setLayer(key,visibleLayers.has(key))
  hiddenPieces.clear()
  for(const d of actorParts)if(layers.get(d.layer)&&!allowed.has(d.piece))hiddenPieces.add(d.piece)
  show()
  if(frame)zoomToPart(true)
  else aim()
  if(view.dataset.loaded)save()
}
function initKit(){
  if(!articulated||mechanism)return
  const panel=$('#kit'),btn=$('#kit-go'),result=$('#kit-result')
  panel.open=args.get('kit')==='1'
  if(panel.open)$('#editions').after(panel)
  panel.ontoggle=()=>{if(view.dataset.loaded)save()}
  const choices=$('#kit-choice')
  const groups=new Map()
  for(const [key,p] of templates){
    const group=p.names.length>1?'Combinations':p.layer
    if(!groups.has(group)){
      const opt=document.createElement('optgroup')
      opt.label=group
      choices.append(opt)
      groups.set(group,opt)
    }
    groups.get(group).append(new Option(clean(p.label)+(p.names.length>1?' · '+p.names.length:''),key))
  }
  pick('#kit-choice',args.get('set'))
  $('#kit-replace').onclick=()=>useSet(templates.get(choices.value)?.names)
  $('#kit-add').onclick=()=>useSet([...visibleNames(),...templates.get(choices.value).names])
  $('#kit-frame').onclick=()=>{zoomToPart(true);save()}
  $('#kit-all').onclick=()=>useSet(parts.filter(o=>!internal(o)).map(o=>o.userData.piece),false)
  const format=$('#kit-motion')
  if(rabbit&&byKey.has('Revers.L')){
    // A clip spans every key, even when the pose under the cursor is clear.
    // Leave the choice to the artist and never discard selected pieces silently.
    const note=document.createElement('p'),remove=document.createElement('button')
    note.id='kit-training'
    note.setAttribute('role','status')
    note.hidden=true
    remove.type='button'
    remove.textContent='Set watch aside'
    remove.onclick=()=>{
      play(false)
      customLayers=true
      setLayer('Props',false)
      reveal=false
      show()
      save()
    }
    note.append('The watch can cross the vest during this exercise. Refitting one pose leaves the rest of the clip unchanged. ',remove)
    format.closest('.row').before(note)
  }
  pick('#kit-motion',args.get('take'))
  format.onchange=()=>{describeKit();save()}
  describeKit()
  btn.onclick=async()=>{
    const names=visibleNames(),mode=format.value,k=$('#clip').value
    if(!names.length||panel.dataset.busy==='1')return
    const edited=mode==='pose'
    if(edited){play(false);save()}
    const drive=dial?.gear()
    const builtIn=Object.hasOwn(originalClips,k)&&layers.get('secondary')&&!drive
    const clips=mode==='all'?null:mode==='clip'&&builtIn?[k]:[]
    let take=null
    if(edited||mode==='clip'&&!builtIn){
      take={name:edited?'pose':k,poses:edited?[pose]:visibleTake(k),seconds:edited?0:data.motions[k][1],
        controls:data.controls,unit:data.unitMM*.001,follow:edited||articulated||layers.get('secondary'),drive:edited?null:drive}
    }
    const filename='wonderland-'+actor+'-'+names.length+'-'+(mode==='clip'?k:mode)+'.glb'
    btn.disabled=true;format.disabled=true;panel.dataset.busy='1'
    result.textContent='Building '+names.length+(names.length===1?' piece':' pieces')+' on one rig…'
    let worker
    try{
      const data=await new Promise((resolve,reject)=>{
        worker=new Worker(new URL('./kit-worker07.js?edition=7as',import.meta.url),{type:'module'})
        worker.onerror=()=>reject(Error('Could not start the export. Reload this view and try again.'))
        worker.onmessage=({data})=>data.error?reject(Error(data.error)):resolve(data.glb)
        worker.postMessage({actor:file,names,clips,take,source})
      })
      const url=URL.createObjectURL(new Blob([data],{type:'model/gltf-binary'}))
      const link=document.createElement('a')
      link.href=url;link.download=filename
      link.click()
      setTimeout(()=>URL.revokeObjectURL(url),45000)
      result.textContent='Prepared '+filename+' · '+(data.byteLength/1e6).toFixed(2)+' MB'
    }catch(error){result.textContent=error.message}
    finally{worker?.terminate();btn.disabled=false;format.disabled=false;panel.dataset.busy='0'}
  }
}
function initStudio(){
  if(!studio)return
  const panel=$('#motion-lab'),q=$('#clip'),keys=[],result=$('#motion-result')
  panel.hidden=false
  panel.querySelector('a[download]').href=sampleMotion
  panel.open=args.get('studio')==='1'
  describeClip()
  const report=(msg,err=false)=>{result.textContent=msg;result.dataset.error=String(err)}
  function add(id,label,clip){
    if(!data.motions[id])q.add(new Option(label,id))
    data.motions[id]=[label,clip.seconds]
    data.motionsData[id]=clip.poses
    q.value=id;q.onchange()
    const limits=clip.constrained||[]
    const matches=clip.matched+' controls · '+clip.poses.length+' frames · '+clip.seconds.toFixed(2)+' s.'
    report(matches+(limits.length?' Joint limits applied to '+limits.slice(0,5).map(clean).join(', ')+(limits.length>5?' and '+(limits.length-5)+' more':'')+'.':''))
  }
  function refreshKeys(){
    $('#keys').replaceChildren()
    keys.forEach((v,i)=>{
      const b=document.createElement('button')
      b.textContent=i+1;b.title='Recall pose '+(i+1)
      b.onclick=()=>{play(false);jawStop=neckStop=stopped='';pose=structuredClone(v);apply();save()}
      $('#keys').append(b)
    })
    $('#capture').disabled=keys.length>=60
    $('#undo-key').disabled=keys.length<1
    $('#sequence').disabled=keys.length<2
  }
  $('#capture').onclick=()=>{
    play(false)
    keys.push({shift:[0,0,0],Root:[0,0,0],...structuredClone(pose)})
    refreshKeys()
    report(keys.length===1?'Pose 1 saved. Adjust the joints and add another pose.':keys.length+' poses saved in this tab. Choose Play sequence to join them.')
  }
  $('#undo-key').onclick=()=>{
    keys.pop();refreshKeys()
    report(keys.length?keys.length+' poses saved.':'No saved poses.')
  }
  $('#sequence').onclick=async()=>{
    try{
      const {compose}=await import('./retarget07ao.js?edition=7as')
      add('custom','My sequence',compose(keys,+$('#interval').value,axes))
    }catch(error){report(error.message,true)}
  }
  async function loadFile(file){
    play(false);report('Reading the motion…')
    $('#demo-motion').disabled=$('#open-motion').disabled=true
    try{
      if(file&&file.size>24*1024*1024)throw Error('Choose a file under 24 MB.')
      const {decodeBVH,normalizeJSON}=await import('./retarget07ao.js?edition=7as')
      const body=await (file?file.text():fetch(sampleMotion).then(r=>r.text()))
      const isBVH=!file||/\.bvh$/i.test(file.name)
      const clip=isBVH?decodeBVH(body,data,axes):normalizeJSON(JSON.parse(body),axes)
      add('private',isBVH?'Imported BVH':'Imported JSON',clip)
      q.selectedOptions[0].textContent=isBVH?'Imported BVH':'Imported JSON'
    }catch(e){report(e instanceof SyntaxError?'Could not read the file. Try a saved Wonderland motion or BVH.':e.message,true)}
    finally{$('#demo-motion').disabled=$('#open-motion').disabled=false}
  }
  $('#wardrobe-motion').hidden=mechanism
  let sourceClip
  $('#swing-cloth').onclick=async()=>{
    try{
      const {followThrough}=await import('./retarget07ao.js?edition=7as')
      const key=q.value==='response'?sourceClip:q.value
      const [,seconds]=data.motions[key]
      const take=followThrough(data.motionsData[key],seconds,axes,+$('#energy').value)
      sourceClip=key
      responseBase=data.motionsData[key]
      setLayer('secondary',true)
      const watch=data.suspension&&layers.get('Props')
      add('response','Follow-through',take)
      if(watch){setLayer('Props',true);show()}
    }catch(e){report(e.message,true)}
  }
  $('#demo-motion').onclick=()=>loadFile()
  $('#open-motion').onclick=()=>$('#motion-file').click()
  $('#motion-file').onchange=e=>{
    const f=e.target.files[0];e.target.value=''
    if(f)loadFile(f)
  }
  $('#save-clip').onclick=()=>{
    const k=q.value,[name,seconds]=data.motions[k]
    const json=JSON.stringify({name,actor,seconds,poses:visibleTake(k)})
    const link=document.createElement('a')
    link.href=URL.createObjectURL(new Blob([json],{type:'application/json'}))
    link.download='wonderland-'+actor+'-'+k+'.json'
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),30000)
    report('Saving “'+name+'”. Open the JSON on another figure to try its matching joints.')
  }
}
function initComparison(){
  if(!articulated||mechanism)return
  const button=$('#split-view')
  button.hidden=false
  // Keep the watch on the reference side during the three carried takes,
  // even when a selection on the right hides all the prop layers.
  const outside=o=>!internal(o)&&(!rabbit||o.userData.layer!=='Props'||layers.get('Props')||['watch','portrait','count'].includes($('#clip').value))
  curtain=compareLayers({view,parts,outside,save,schedule,markers,axes:drawAxes})
  async function toggle(value){
    if(curtain.active){
      curtain.set(false)
    }else{
      const changed=inside||parts.some(o=>outside(o)&&!o.visible)
      if(!changed){
        if(rabbit){
          setLayer('Coat',false)
          show()
        }else{
          button.disabled=true
          await setInside(true,true)
          button.disabled=false
          if(!inside)return
        }
      }
      curtain.set(true,value)
    }
    if(hardware)checkFittings()
    save()
  }
  button.onclick=()=>toggle()
  const explicit=args.get('split')
  if(explicit&&Number.isFinite(Number(explicit)))return toggle(Number(explicit))
}
function initUI(){
  const q=$('#clip')
  for(const [k,[name]] of Object.entries(data.motions)){
    if(mechanism&&k==='watch')continue
    q.add(new Option(name,k))
  }
  pick('#clip',args.get('motion')||(edition!=='v1'?'portrait':'turn'))
  const joint=$('#joint')
  joint.add(new Option('Arm study','Arm study'))
  const groups=new Set([...axes.keys()].map(k=>k.replace(/\.[LR]$/,'')))
  for(const k of groups){
    if(mechanism&&['Skirt','Eye'].includes(k))continue
    if(!mechanism&&((k==='Jaw'&&!articulated&&(!expressive||rabbit))||(edition==='v1'&&['Coattail','Skirt'].includes(k))))continue
    joint.add(new Option(({UpperLid:'Upper lid',LowerLid:'Lower lid',UpperArm:'Upper arm',Revers:'Coat lapel'})[k]||clean(k),k))
  }
  pick('#joint',args.get('joint')||(q.value==='rise'||$('#focus').value==='foot'?'Toes':articulated&&q.value==='count'?'Index':'Arm study'))
  const layersUI=$('#layers')
  const isArm=['forearm','arm','hand'].includes($('#focus').value)&&!(articulated&&args.get('part'))
  const opts=mechanism?[['Skeleton','Bones',true],['Tissue','Soft tissue',!isArm]]:
      [...new Set(parts.map(o=>o.userData.layer))].map(k=>[k,k,!rabbit||k!=='Props'||['portrait','watch'].includes(q.value)||articulated&&q.value==='count'])
  if(!mechanism&&(rabbit||edition!=='v1'))opts.push(['secondary','Secondary motion',true])
  if(actor==='alice'){
    opts.push(['Skeleton','Bones',true],['Tissue','Soft tissue',!isArm],['Guide','Body outline',false])
    $('#anatomy').hidden=false
    $('#anatomy').onclick=()=>setInside(!inside)
  }
  if(!mechanism){
    $('#filter').placeholder='Find a part'
    $('#reference').hidden=true
    $('#note').textContent=(study?source.replace('fitting7','07').toUpperCase()+' fitting. Choose Save visible pieces to take a part or a set into another project. ':edition==='v1'?'Neutral fitting. ':edition==='v2'?'First fitting. The balance clip shows the original skirt and wrist issues. ':'Revised fitting. ')+'Body and clothing share joint weights. The browser uses lighter materials than the Blender file.'+(data.suspension?data.suspension.takeup?' The chain slides through a guide in the lining. Choose See chain only to follow the return run.':' The chain follows two moving anchors along a fixed-pitch arc within its reach.':'')+(actor==='alice'?' See inside attaches the mechanical skeleton and illustrative tissue paths to Alice’s joints.':'')
  }
  opts.push(['axis','Show axis',isArm&&mechanism])
  const active=args.get('show')&&args.get('show')!=='null'?args.get('show').split(','):null
  for(const [k,name,start] of opts){
    const el=document.createElement('label')
    const cb=document.createElement('input');cb.type='checkbox';cb.dataset.key=k
    if(k==='secondary'&&articulated)el.title='Toggle extra sway. Clothing and the watch keep the movements needed for a secure fit.'
    cb.checked=active?active.includes(k):start
    layers.set(k,cb.checked)
    if(actor==='alice'&&['Skeleton','Tissue','Guide'].includes(k))el.hidden=true
    el.append(cb,name);layersUI.append(el)
    cb.onchange=()=>{
      layers.set(k,cb.checked)
      if(!parts.some(o=>internal(o)===(mechanism||inside)&&!hiddenPieces.has(o.userData.piece)&&layers.get(o.userData.layer))){
        cb.checked=true;layers.set(k,true);return
      }
      if(k==='secondary')sample(true)
      else if(k!=='axis'){
        if(!inside&&!mechanism)customLayers=true
        if(kitFramed){show();zoomToPart(true)}
      }
      if(k==='Tissue'||k==='Skeleton')trace=false
      controls();show();save()
    }
  }
  controls()
  $('#toggle').onclick=()=>{play(!playing);save()}
  $('#time').oninput=e=>{play(false);age=Number(e.target.value)/1000;sample()}
  $('#time').onchange=save
  $('#neutral').onclick=$('#reset').onclick=reset
  $('#filter').oninput=filter
  $('#clear').onclick=()=>choose('')
  $('#zoom').onclick=()=>{detailView?aim():zoomToPart();show();save()}
  $('#gauge').onclick=()=>choose('')
  $('#trace').onclick=()=>{
    trace=!trace;isolated=false
    if(detailView)aim()
    show();save()
  }
  $('#only').onclick=()=>{
    trace=false
    isolated=!isolated
    if(isolated)zoomToPart()
    else aim()
    show();save()
  }
  $('#remove').onclick=()=>{hiddenPieces.add(selection);choose('')}
  $('#restore').onclick=()=>{hiddenPieces.clear();show();save()}
  $('#editions').hidden=false
  $('#cad').hidden=!articulated||rabbit
  if(fourth){
    $('#cad').href=$('#cad').href.replace('study-03/Mechanism-03','study-04/Mechanism-04')
    if(mechanism)$('#note').textContent='The 206 rigid pieces move about shared pivots. Select Rise on toes to inspect the five seats across each foot. Tendon lengths and muscle widths illustrate motion without simulating forces.'
  }
  if(mechanism){
    $('#editions').classList.add('study')
    $('#editions .sides').setAttribute('aria-label','Mechanical study')
    const button=document.createElement('button')
    button.dataset.structure='04'
    button.textContent='04 Feet'
    $('#editions .sides').append(button)
  }
  for(const el of $$('[data-version],[data-structure]')){
    const nextFourth=el.dataset.structure==='04'
    const next=nextFourth?'v7':el.dataset.version
    if(mechanism){
      const name=nextFourth?'04 Feet':{v1:'02 Forearm',v7:'03 Hands'}[next]
      if(!name){el.hidden=true;continue}
      el.textContent=name
    }
    const active=next===edition&&(!mechanism||nextFourth===fourth)
    el.setAttribute('aria-pressed',String(active))
    el.onclick=()=>{
      if(active)return
      save()
      const args=new URLSearchParams(location.hash.slice(1))
      args.set('edition',next)
      if(nextFourth)args.set('study','04')
      else args.delete('study')
      if((!nextFourth&&args.get('motion')==='rise')||(next!=='v7'&&args.get('motion')==='count')){
        args.set('motion','turn')
        for(const k of ['pose','time','joint'])args.delete(k)
      }
      for(const k of ['show','part','hidden','solo','inside','fit','set','kit','hold','take','trace','feed','split','orbit'])args.delete(k)
      location.href=location.pathname+'?figure='+actor+'&cut='+(nextFourth?'cad04':next)+'#'+args
    }
  }
  for(const b of $$('[data-side]'))b.onclick=()=>{
    side=b.dataset.side;controls();if(!detailView)aim();apply();save()
  }
  $('#joint').onchange=()=>{controls();apply();save()}
  $('#fit').onclick=()=>{pick('#camera','front');aim();save()}
  $('#camera').onchange=()=>{
    const framed=kitFramed,detail=detailView
    aim()
    if(detail)zoomToPart(framed)
    save()
  }
  $('#focus').onchange=()=>{
    const focus=$('#focus').value
    if(reveal&&!['chain','watch'].includes(focus)){reveal=false;show()}
    const family={
      foot:['Toes','Foot'],legs:['Thigh','Shin','Foot','Toes'],
      arm:['Arm study','UpperArm','Forearm','Hand','Radius','Clavicle','Scapula'],
      forearm:['Arm study','Forearm','Hand','Radius'],hand:['Hand','Thumb','Index','Middle','Ring','Little'],
      head:['Head','Neck','Jaw','Eye','Brow','UpperLid','LowerLid'],torso:['Chest','Pelvis','Spine']
    }[focus]
    if(family&&!family.includes($('#joint').value)){
      pick('#joint',family[0]);controls();apply()
    }
    aim();save()
  }
  q.onchange=()=>{
    const keep=customLayers||kitFramed||detailView||isolated||selection||hiddenPieces.size||reveal
    if(data.suspension&&!keep){
      const on=['watch','portrait'].includes(q.value)||articulated&&q.value==='count'
      layers.set('Props',on)
      $('#layers input[data-key="Props"]').checked=on
      if(!on&&['chain','watch'].includes($('#focus').value)){pick('#focus','full');aim()}
      show()
    }
    if(articulated&&q.value==='count'&&!keep){
      side='R'
      if($('#joint').value==='Arm study')pick('#joint','Index')
      controls();aim()
    }
    age=0;sample()
    if($('#focus').value==='full'&&!detailView)aim()
    describeClip();describeKit();play(true);save()
  }
  $('#copy').onclick=async()=>{
    if(localClip())play(false)
    save(true)
    try{await navigator.clipboard.writeText(location.href);status('Pose link copied')}
    catch{status('Copy the link in your address bar')}
    setTimeout(()=>status(),2400)
  }
}
function save(share=false){
  if(!model||!view.dataset.loaded||!$('#joint').value)return
  const params=new URLSearchParams({actor,edition,focus:normalFocus(),camera:$('#camera').value,side,
    joint:$('#joint').value,motion:localClip()?'turn':$('#clip').value,show:[...layers].filter(([k,on])=>on).map(([k])=>k).join(',')})
  if(fourth&&mechanism)params.set('study','04')
  dial?.store(params,localClip())
  if(playing&&!localClip())params.set('play','1')
  if(reachMode!=='off')params.set('drag',reachMode)
  if($('#motion-lab').open)params.set('studio','1')
  if(!$('#kit').hidden&&$('#kit').open){
    params.set('kit','1')
  }
  if(!$('#kit').hidden&&$('#kit-motion').value!=='pose')params.set('take',$('#kit-motion').value)
  if(kitFramed)params.set('fit','1')
  else if(detailView&&selection&&!isolated)params.set('fit','piece')
  if(customLayers)params.set('hold','1')
  if(age>0&&!localClip())params.set('time',age.toFixed(5))
  if(!playing&&Object.keys(pose).length&&(!localClip()||share===true))params.set('pose',JSON.stringify(pose,(_,v)=>typeof v==='number'?hardware?+v.toFixed(7):Math.round(v*100)/100:v))
  if(selection)params.set('part',selection)
  if(isolated&&selection)params.set('solo','1')
  if(trace&&selection)params.set('trace','1')
  if(kitFramed&&!isolated&&!selection){
    const group=new Set(visibleNames())
    const preset=[...templates.values()].find(p=>p.names.length===group.size&&p.names.every(n=>group.has(n)))
    if(preset)params.set('set',preset.key)
  }
  if(hiddenPieces.size&&!params.has('set'))params.set('hidden',[...hiddenPieces].join(','))
  if(inside)params.set('inside','1')
  if(curtain?.active)params.set('split',curtain.position)
  if(manualCamera)params.set('orbit',[...camera.position.toArray(),...orbit.target.toArray(),camera.zoom].map(x=>Number(x.toFixed(5))).join(','))
  if(reveal)params.set('feed','1')
  history.replaceState(null,'','#'+params)
}
async function init(){
  setup()
  const [asset,config]=await Promise.all([readModel(new T.GLTFLoader(),base+'.glb'),fetch(sourceURL(base+'.json')).then(r=>r.json())])
  model=asset.scene;data=config
  originalClips={...data.motions}
  await extraClips()
  if(!mechanism&&(edition==='v4'||expressive)){
    const index=await fetch(source+'/parts/index.json').then(r=>r.json())
    for(const entry of index)if(entry.actor===actor){
      templates.set(entry.key,entry)
      if(!study&&entry.names.length===1)independent.set(entry.names[0],sourceURL(edition+'/parts/'+entry.key+'.glb'))
    }
  }
  scene.add(model)
  model.traverse(o=>{
    const d=o.userData
    if(d.joint)byKey.set(d.joint,o)
    if(d.followRotation)rollGuides.push(o)
    if(d.piece)parts.push(o)
    if(d.link)links.push(o)
    finishSurface(o)
    if(articulated&&!mechanism){
      textile07(T,o)
      if(o.isMesh)windowLight(o.material)
      finish07(o)
      if(o.isMesh&&o.material?.isMeshStandardMaterial&&!o.material.transparent)fitMaterial(o.material)
    }
  })
  for(const o of parts)if(o.userData.start){
    const {end,insertion,rest,bulge}=o.userData
    paths.push({o,end:byKey.get(end),target:V(...insertion).sub(point(data.joints[end][1])),inv:new T.Quaternion(),rest,bulge})
  }
  for(const [name,channels] of Object.entries(data.controls)){
    axes.set(name,channels.map(([title,a,min,max])=>({title,axis:unit(a),min,max})))
  }
  if(articulated&&rabbit){
    const cloth=garmentChecks(data,axes,parts)
    hardware=linkChecks(data,axes,cloth)
    for(const o of parts)sewn.set(o.userData.piece,o.userData.layer)
    clearance=jawChecks(cloth.geometry,worn)
    if(!study||studyID>='fitting7ak')neckFit=collarChecks(cloth.geometry,worn,clearance,data.clearance)
  }
  list=[...new Map(parts.map(p=>[p.userData.piece,p.userData])).values()]
  if(data.suspension){
    $('#focus').add(new Option('Pocket watch','watch'))
    $('#focus').add(new Option('Watch & chain','chain'))
  }
  if(byKey.has('Toes.L'))$('#focus').add(new Option('Foot','foot'))
  pick('#focus',args.get('focus'));pick('#camera',args.get('camera'))
  initUI();initStudio();initTargets();initKit()
  if(articulated&&rabbit&&data.suspension){
    dial=mountClock({args,apply,save,rest:data.dialRest,
      getPose:()=>pose,getTime:()=>age*data.motions[$('#clip').value][1],
      pause:()=>play(false),
      focus(){
        if(!layers.get('Props'))setLayer('Props',true)
        if(isolated)isolated=false
        reveal=false
        for(const part of parts)if(part.userData.layer==='Props'&&!part.userData.link)hiddenPieces.delete(part.userData.piece)
        pick('#focus','watch');pick('#camera','front')
        show();aim()
      },
      restore(){
        const bank=data.motionsData[$('#clip').value],t=age*(bank.length-1)
        const i=Math.floor(t),j=Math.min(i+1,bank.length-1)
        for(const k of ['Hour','Minute','Sweep']){
          const a=bank[i][k]?.[0]??0,b=bank[j][k]?.[0]??a
          pose[k]=[a+(b-a)*(t-i)]
        }
      }
    })
  }
  if(actor==='alice'&&args.get('inside')==='1')await setInside(true,true)
  age=limit(Number(args.get('time'))||0,0,1)
  if(age||swing())sample()
  if(args.get('pose')){
    try{
      const raw=JSON.parse(args.get('pose'))
      for(const [key,value] of Object.entries(raw)){
        if((axes.has(key)||key==='shift')&&Array.isArray(value)&&value.length<=3&&value.every(Number.isFinite))pose[key]=value
      }
    }catch{}
  }
  apply();aim();filter();show()
  for(const k of (args.get('hidden')||'').split(','))if(list.some(v=>v.piece===k))hiddenPieces.add(k)
  if(list.some(v=>v.piece===args.get('part'))){
    isolated=args.get('solo')==='1'
    trace=articulated&&!isolated&&args.get('trace')==='1'
    choose(args.get('part'))
  }
  show()
  if(selection&&args.get('fit')==='piece')zoomToPart()
  if(!$('#kit').hidden&&!isolated){
    const template=templates.get(args.get('set'))
    if(template)useSet(template.names)
    else if(args.get('fit')==='1')zoomToPart(true)
  }
  await initComparison()
  const frame=args.get('orbit')?.split(',').map(Number)
  if(frame?.length===7&&frame.every(x=>Number.isFinite(x)&&Math.abs(x)<40)){
    const pos=V().fromArray(frame),target=V().fromArray(frame,3)
    const gap=pos.distanceTo(target)
    if(gap>.01&&gap<24&&frame[6]>0){
      orbit.target.copy(target)
      camera.position.copy(pos)
      camera.zoom=limit(frame[6],orbit.minZoom,orbit.maxZoom)
      camera.updateProjectionMatrix()
      orbit.update()
      manualCamera=true
    }
  }
  play(args.get('play')==='1')
  status()
  view.dataset.loaded=file
  document.addEventListener('visibilitychange',()=>{prev=0;schedule()})
}
init().catch(error=>{console.error(error);status('3D could not load. Check WebGL or download the GLB below.')})
