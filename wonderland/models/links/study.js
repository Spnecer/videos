import * as T from '../vendor/rig-three.js?v=6'
import {fitting,studioMap} from './mechanism.js?r=2'

const $=q=>document.querySelector(q),bench=$('#bench'),cv=$('#pair')
const frame=$('#frame'),inspect=$('#pairno'),motion=$('#motion'),play=$('#play'),solo=$('#solo'),slow=$('#slow')
const names={guard:'Guard & reach',portrait:'The invitation',watch:'Check the time',count:'Count to five',bow:'Court bow',balance:'Ballet balance',curiosity:'A second glance',turn:'Palm turn',reach:'Bend & grasp',greeting:'Wave'}
const presets={
  bend:['guard',85,16,'return'],end:['portrait',97,39,'socket'],
  start:['watch',23,0,'stop'],all:['portrait',97,-1,'swivel']
}
const clamp=(v,a,b)=>Math.max(a,Math.min(v,b))
const num=(n,a,b,def)=>n!==null&&n!==''&&isFinite(Number(n))?clamp(Number(n),a,b):def
const viewModes=[...document.querySelectorAll('[data-mode]')]
for(const [v,s] of Object.entries(names))motion.add(new Option(s,v))
const pad=n=>String(n).padStart(2,'0')
const pairName=i=>i<0?'All links':i===0?'Stop & 01':i===39?'39 & ring':pad(i)+' & '+pad(i+1)
for(let i=-1;i<40;i++)inspect.add(new Option(pairName(i),i))

const cam=new T.OrthographicCamera(-1,1,1,-1,.0001,5)
const controls=new T.OrbitControls(cam,cv)
controls.minZoom=.42
controls.maxZoom=16
controls.enablePan=false
controls.rotateSpeed=.88
controls.zoomSpeed=.84
const both=[],bounds=new T.Box3(),center=new T.Vector3(),size=new T.Vector3()
let renderer,mode='bend',i=16,k=85,last=121,prev=0,running=false,ready=false,dirty=false,mark=0,raf=0
let loadScene
const pitch=' The pitch is 10.22 mm.'
function initUI(){
  if(!ready)return
  last=1+Math.round(24*loadScene.get(motion.value))
  k=clamp(k,1,last)
  inspect.value=String(i)
  frame.max=String(last)
  $('#prev').disabled=i<0
  $('#next').disabled=i>=39
  solo.disabled=i<0
  const p=i===-1?'all':i===0?'start':i===39?'end':'bend'
  mode=p
  for(const b of viewModes)b.setAttribute('aria-pressed',String(b.dataset.mode===mode))
  const id=presets[mode][3]
  $('#photo').href='../#v='+id+'-v-07'+(id==='stop'?'':'&view=compare&from='+id+'-u-07')
  $('#note').textContent=({
    all:'The readout counts interlocked pairs, including the stop and end ring. The chain runs through the waistcoat guide as the hand moves.',
    start:'The stop keeps the chain from slipping through the guide. Its bead sits farther from the first link in 07V.',
    end:'The first end ring was fixed to the case. The new ring turns in a small ball joint so the last link can follow the watch.',
    bend:i===16?'At frame 85 of Guard, the earlier bend pulls links 16 and 17 apart. The new guide limits each turn to 14°.':'The readout checks whether one loop passes through the other. Use the close-up to check clearance between the surfaces.'+pitch
  })[p]
  play.querySelector('use').setAttribute('href',running?'#stop':'#go')
  play.setAttribute('aria-label',running?'Pause motion':'Play motion')
  play.title=play.getAttribute('aria-label')
  cv.setAttribute('aria-label','Paired watch study, '+pairName(i)+'. Drag, pinch or use arrow and plus and minus keys to turn and zoom.')
}
function save(){
  if(!ready)return
  const camData=[...cam.position.toArray(),cam.zoom].map(x=>Number(x.toFixed(5))).join(',')
  const q=new URLSearchParams({fit:mode,motion:motion.value,frame:Math.round(k),pair:i,camera:camData})
  if(solo.checked&&i>=0)q.set('solo',1)
  if(!slow.checked)q.set('speed',1)
  if(running)q.set('play',1)
  const url='#'+q
  if(url!==location.hash)history.replaceState(null,'',url)
}
function pose(){
  const time=(k-1)/24
  for(const f of both)f.prepare(motion.value,time,i,solo.checked)
  if(i<0){
    bounds.copy(both[0].bounds).union(both[1].bounds)
    bounds.getCenter(center)
    bounds.getSize(size)
    for(const f of both)f.center(center)
  }
  const fk=Math.round(k)
  frame.value=String(fk)
  $('#counter').textContent=fk+' / '+last
  dirty=true
}
function draw(){
  if(!ready)return
  const w=cv.clientWidth,h=cv.clientHeight*.5,ratio=w/h
  const all=i<0
  const z=all?Math.max(Math.max(size.y,size.x*.81,size.z*.81)*1.219,size.length()*1.073/ratio):Math.max(.024,.043/ratio)
  const shift=z*(all?.063:.043)
  cam.left=-ratio*z*.5
  cam.right=ratio*z*.5
  cam.top=z*.5+shift
  cam.bottom=-z*.5+shift
  cam.updateProjectionMatrix()
  renderer.setScissorTest(true)
  for(let n=0;n<2;n++){
    const y=n?0:h
    renderer.setViewport(0,y,w,h)
    renderer.setScissor(0,y,w,h)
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
  const [m,f,j]=presets[Object.hasOwn(presets,q.get('fit'))?q.get('fit'):'bend']
  motion.value=Object.hasOwn(names,q.get('motion'))?q.get('motion'):m
  i=Math.round(num(q.get('pair'),-1,39,j))
  k=Math.round(num(q.get('frame'),1,193,f))
  running=q.get('play')==='1'
  slow.checked=q.get('speed')!=='1'
  solo.checked=q.get('solo')==='1'
  const orbit=q.get('camera')?.split(',').map(Number)
  initUI()
  home(orbit)
  prev=0
  pose();draw();save();if(running)request()
}
function home(orbit){
  controls.target.set(0,0,0)
  if(orbit?.length===4&&orbit.every(isFinite)&&Math.hypot(...orbit.slice(0,3))>.01){
    cam.position.fromArray(orbit).normalize().multiplyScalar(1.35)
    cam.zoom=clamp(orbit[3],controls.minZoom,controls.maxZoom)
  }else{
    if(i===-1)cam.position.set(.03,.065,1)
    else if(i===39)cam.position.set(.3,.47,.86)
    else cam.position.set(i===16?-.259:.08,i===16?.65:-.52,.86)
    cam.position.normalize().multiplyScalar(1.35)
    cam.zoom=1
  }
  controls.update()
  dirty=true
}
function refresh(camera=false){
  if(!ready)return
  if(camera)home()
  initUI();pose();request();save()
}
function choose(next){
  const reset=next<0||i<0||next===39||i===39
  i=next
  refresh(reset)
}
for(const button of viewModes)button.onclick=()=>{
  const [m,f,j]=presets[button.dataset.mode]
  motion.value=m
  k=f;i=j
  running=false
  solo.checked=false
  refresh(true)
}
frame.oninput=()=>{running=false;k=Number(frame.value);refresh()}
inspect.onchange=()=>choose(Number(inspect.value))
$('#prev').onclick=()=>choose(Math.max(-1,i-1))
$('#next').onclick=()=>choose(Math.min(39,i+1))
motion.onchange=()=>{k=1;running=true;prev=0;refresh()}
solo.onchange=()=>refresh()
slow.onchange=()=>save()
play.onclick=()=>{running=!running;prev=0;refresh()}
$('#home').onclick=()=>refresh(true)
controls.addEventListener('change',()=>{dirty=true;request()})
controls.addEventListener('end',save)
cv.addEventListener('keydown',e=>{
  if(e.code==='Space'){e.preventDefault();play.click();return}
  if(e.key==='Home'){e.preventDefault();refresh(true);return}
  if(!['ArrowLeft','ArrowUp','ArrowDown','ArrowRight','+','=','-','_'].includes(e.key))return
  e.preventDefault()
  const a=controls.getAzimuthalAngle()+(e.key==='ArrowRight'?.14:e.key==='ArrowLeft'?-.14:0)
  const b=clamp(controls.getPolarAngle()+(e.key==='ArrowDown'?.14:e.key==='ArrowUp'?-.14:0),.005,Math.PI-.005)
  if('+=-_'.includes(e.key))cam.zoom=clamp(cam.zoom*('=+'.includes(e.key)?1.16:1/1.16),controls.minZoom,controls.maxZoom)
  cam.position.setFromSphericalCoords(1.35,b,a);controls.update();dirty=true;request();save()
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
  const [u,v]=await Promise.all(['u','v'].map(rev=>loader.loadAsync('./watch-07'+rev+'.glb')))
  for(const [a,revision,tag] of [[u,'u','#a strong'],[v,'v','#b strong']])both.push(fitting(a,revision,env,$(tag)))
  loadScene=new Map(u.animations.map(c=>[c.name,c.duration]))
  if(!v.animations.every(c=>loadScene.get(c.name)===c.duration)||loadScene.size!==Object.keys(names).length)throw new Error('Mismatched actions')
  disable(false)
  ready=true
  restore(new URLSearchParams(location.hash.slice(1)))
  cv.dataset.loaded='uv'
  notice.hidden=true
}
load().catch(e=>{
  console.error(e)
  ready=false;running=false;disable(true)
  notice.textContent='Couldn’t open both 3D views.'
  const link=document.createElement('a')
  link.textContent='Compare the Blender renders'
  link.href='../#v=return-v-07&view=compare&from=return-u-07'
  notice.append(link)
  notice.hidden=false
})
