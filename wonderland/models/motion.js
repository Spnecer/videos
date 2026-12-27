import {createViewer} from './viewer.js?edition=7at'

const $=id=>document.getElementById(id)
const a=$('a'),b=$('b'),actor=$('actor'),layer=$('layer'),clip=$('clip'),frame=$('frame')
const angle=$('angle'),focus=$('focus'),view=$('view'),seam=$('seam'),speed=$('speed'),toggle=$('toggle')
const motions={portrait:'Invitation',rest:'Rest turn',guard:'Guard',count:'Count the seconds',watch:'Check the time',turn:'Turn',reach:'Reach',balance:'Balance',bow:'Bow',greeting:'Greeting',curiosity:'Curious glance'}
// The same piece identifiers are present in every fitting from 07Z.
const catalogue=new Map()
const selectedPiece=()=>catalogue.get(focus.value)
const tracking={
  // Three joints include the winding bow. For a bare hand, centre on the
  // knuckles so opening and curling keep both the wrist and tips in view.
  grip:[['LittleTip.L','RingTip.L','Middle.L'],.121,.126],
  left:[['Middle.L','Index.L','Ring.L','MiddleMid.L'],.12,.126],
  counting:[['Middle.R','Index.R','Ring.R','MiddleMid.R'],.12,.126],
  elbow:[['Forearm.R'],.26,.258],
  knee:[['Shin.L'],.232,.244],
  toes:[['Foot.L','Toes.L'],.206,.216]
}
const trackingShot=()=>focus.value==='grip'&&actor.value==='alice'?tracking.left:
  Object.hasOwn(tracking,focus.value)?tracking[focus.value]:null
const practice={steps:'Side steps',drill:'Boxing footwork',rise:'Rise on toes'}
function motionMenu(wanted=clip.value||'guard',missing=false){
  const choices={...motions}
  const both=[a,b].every(el=>{
    const v=archive.rigs[el.value]
    return v.edition==='v7'||!!v.practice
  })
  if(both&&!missing)Object.assign(choices,practice)
  if(actor.value!=='alice')delete choices.rise
  const piece=selectedPiece()
  layer.disabled=!!piece
  if(piece){
    const paired={turntable:'Turntable'}
    const prop=piece.actor==='rabbit'&&(piece.layer==='Props'||/-(chain-set|timepiece|links-set)$/.test(piece.key))
    const actions=prop?['portrait','watch','count']:['portrait','greeting','bow','count','reach','curiosity','watch','guard','balance','turn']
    // Earlier fittings omit a channel when the piece holds still.
    for(const action of actions)if([a,b].every(el=>{
      const id=archive.rigs[el.value].edition.slice(8)
      const held=piece.held?.[action]||[]
      return !held.includes(id)
    }))paired[action]=motions[action]
    fill(clip,paired)
    choose(clip,wanted,'turntable')
  }else{
    fill(clip,choices)
    choose(clip,wanted,'guard')
  }
  shortLabels()
  return wanted!==clip.value
}
const clamp=(v,l,h)=>Math.max(l,Math.min(h,v))
const stages=[],initial=new URLSearchParams(location.hash.slice(1))
const choose=(el,v,def)=>{el.value=v;if(el.selectedIndex<0)el.value=def}
const fill=(el,obj)=>el.replaceChildren(...Object.entries(obj).map(([v,s])=>new Option(s,v)))
const fromLink=(key,fallback)=>initial.get(key)||fallback
let archive,layout='pair',cut=.5,stamp=0,playing=false,ready=false,locking=false
let orbit='',last=0,carry=0,raf=0,timer=0
function notice(text){
  clearTimeout(timer)
  $('tip').textContent=text
  $('tip').hidden=false
  timer=setTimeout(()=>$('tip').hidden=true,2400)
}
function store(){
  if(!ready)return
  const p={from:a.value,v:b.value,actor:actor.value,motion:clip.value,frame:frame.value,
    layout,angle:angle.value,focus:focus.value}
  if(selectedPiece()){p.piece=focus.value;delete p.focus}
  else if(layer.value!=='full')p.layer=layer.value
  if(speed.value!=='1')p.speed=speed.value
  if(layout==='split')p.at=+cut.toFixed(4)
  if(orbit)p.orbit=orbit
  history.replaceState(null,'','#'+new URLSearchParams(p))
  $('home').href='./#'+new URLSearchParams({v:b.value,view:'3d',actor:p.actor,motion:p.motion,frame:p.frame,facing:p.angle,...(p.piece?{piece:p.piece}:{}),...(orbit&&!trackingShot()?{orbit}:{})})
  $('renders').href='review.html#'+new URLSearchParams({from:a.value,v:b.value,mode:'split',focus:p.actor})
}
function outfit(which){
  // Each object belongs to a layer. A sleeve can be hidden without changing
  // any joint transforms or the wardrobe of its neighbour.
  return {has(piece,group){
    if(which||layer.value==='full')return true
    switch(layer.value){
      case 'coat':return group!=='Coat'
      case 'vest':return !['Coat','Waistcoat','Props'].includes(group)
      case 'hair':return group!=='Hair'&&piece!=='Hair clip'
      case 'boots':return group!=='Boots'
      case 'skirt':return group!=='Skirt'
      case 'clip':return piece!=='Hair clip'
      case 'specs':return !/spectacl|lens/i.test(piece)
    }
    return true
  }}
}
function shortLabels(){
  const short=innerWidth<548
  for(const el of [a,b])for(const o of el.options){
    o.dataset.long||=o.text
    o.text=short?o.dataset.long.split(' · ')[0]:o.dataset.long
    o.title=o.dataset.long
  }
  for(const el of [actor,layer,focus,clip])for(const o of el.options){
    o.dataset.long||=o.text
    const compact={grip:actor.value==='alice'?'L hand':'L paw',counting:actor.value==='alice'?'R hand':'R paw',elbow:'R elbow',knee:'L knee',toes:'L boot',rabbit:'Rabbit',full:el===layer?'Outfit':'Full',coat:'A − Coat',skirt:'A − Skirt',boots:'A − Boots',hair:'A − Hair',clip:'A − Clip',specs:'A − Specs',vest:'A · Shirt',count:'Count',watch:'Watch',curiosity:'Glance',drill:'Boxing',steps:'Steps',rise:'Toe rise'}
    o.text=short&&compact[o.value]||o.dataset.long
    o.title=o.dataset.long
  }
}
function configure(){
  const both=actor.value==='cast'
  const alice=actor.value==='alice'
  const before=layer.value,part=focus.value
  fill(layer,{full:'Full outfit',...(!alice?{coat:'A · No coat',vest:'A · Shirt',specs:'A · No glasses'}:{}),...(actor.value!=='rabbit'?{hair:'A · No hair',boots:'A · No boots',skirt:'A · No skirt',clip:'A · No clip'}:{})})
  choose(layer,before,'full')
  fill(focus,{full:'Full view',...(!both?{head:'Face',torso:'Torso',feet:'Feet'}:{}),...(alice?{hem:'Hem'}:{})})
  if(!both){
    const follow=document.createElement('optgroup')
    follow.label='Follow a joint'
    const shots={grip:alice?'Left hand':'Left paw · watch',counting:alice?'Right hand':'Right paw',
      elbow:'Right elbow',knee:'Left knee',...(alice?{toes:'Left boot'}:{})}
    for(const [key,text] of Object.entries(shots))follow.append(new Option(text,key))
    focus.append(follow)
    const list=[...catalogue.values()].filter(p=>p.actor===actor.value)
    for(const grouped of [true,false]){
      const group=document.createElement('optgroup')
      group.label=grouped?'Sets':'Individual pieces'
      for(const row of list)if((row.names.length>1)===grouped)group.append(new Option(row.label,row.key))
      if(group.children.length)focus.append(group)
    }
  }
  choose(focus,part,'full')
  focus.disabled=both
  shortLabels()
}
function showFrame(f,fit=false){
  for(const s of stages)s.seek(clip.value,f,fit)
  if(selectedPiece()){
    // The larger of the two needs more room. Both use that same scale.
    const s=Math.min(...stages.map(stage=>stage.partScale()))
    for(const stage of stages)stage.matchScale(s)
  }
  const [pose,total]=stages[1].progress()
  frame.max=total
  frame.value=pose
  $('value').textContent=pose+' / '+total
}
function step(t){
  if(!playing)return
  if(last)carry+=Math.min(.25,(t-last)*.001)*24*Number(speed.value)
  last=t
  const ticks=Math.floor(carry)
  if(ticks>0){
    carry-=ticks
    showFrame(1+(Number(frame.value)-1+ticks)%Number(frame.max))
  }
  raf=requestAnimationFrame(step)
}
function play(go){
  playing=go&&ready
  cancelAnimationFrame(raf)
  last=carry=0
  toggle.firstChild.firstChild.setAttribute('href',playing?'#pause':'#play')
  toggle.setAttribute('aria-label',playing?'Pause motion':'Play motion')
  if(playing)raf=requestAnimationFrame(step)
  else store()
}
function drag(key,source){
  if(locking||!ready)return
  locking=true
  orbit=key
  stages[1-source].restoreOrbit(key)
  locking=false
}
function camera(){
  if(!ready)return
  locking=true
  for(const s of stages)s.facing(angle.value)
  let key=orbit
  const shot=trackingShot()
  const r=actor.value==='rabbit',el=$('left')
  const aspect=el.clientWidth/Math.max(el.clientHeight,1)
  if(shot){
    const both=stages.map(s=>s.follow(shot[0]))
    if(!both.every(Boolean)){
      for(const s of stages)s.follow(null)
      focus.value='full'
      orbit=key=''
      notice('That joint is unavailable in this pair.')
    }else if(!key){
      const span=Math.max((r?.901:1.036)/.835,(r?.6:.79)/(aspect*.85))
      const z=clamp(Math.min(span/shot[1],span*aspect/shot[2]),1,15.95)
      key=[0,.39,5,0,0,0,z].join(',')
    }
  }else if(!key&&focus.value!=='full'&&!selectedPiece()){
    const [y,height,width]=({head:r?[.563,.35,.393]:[.895,.322,.357],
      torso:r?[.39,.295,.355]:[.686,.344,.396],feet:[.088,.212,.31],hem:[.253,.357,.51]})[focus.value]
    const span=Math.max((r?.901:1.036)/.835,(r?.6:.79)/(aspect*.85))
    const z=clamp(Math.min(span/height,span*aspect/width),1,7)
    key=[0,y+.39,5,0,y,0,z].join(',')
  }
  if(key)stages.forEach(s=>s.restoreOrbit(key))
  locking=false
  store()
}
function divide(v){
  cut=clamp(v,0,1)
  view.style.setProperty('--split',cut*100+'%')
  seam.firstElementChild.setAttribute('aria-valuenow',Math.round(cut*100))
}
function format(which){
  layout=which==='split'?'split':'pair'
  for(const btn of document.querySelectorAll('[data-layout]'))btn.setAttribute('aria-pressed',String(layout===btn.dataset.layout))
  seam.hidden=layout!=='split'
  view.classList.toggle('split',layout==='split')
  if(ready)camera()
}
function spec(el,i){
  const {edition}=archive.rigs[el.value],folder=edition==='v7'?'lite7':edition
  return ['alice','rabbit'].filter(k=>actor.value==='cast'||actor.value===k).map(k=>{
    const name=k==='alice'?'Alice':'Rabbit'
    const main={actor:name==='Alice'?name:'White Rabbit',url:'rig/'+folder+'/'+name+'.glb',motion:clip.value,edition}
    const piece=selectedPiece()
    if(piece)return {...main,item:piece.key,isolated:true,previewNames:piece.names}
    return {...main,practice:archive.rigs[el.value].practice?.[k],wardrobe:outfit(i)}
  })
}
function problem(e){
  play(false)
  ready=false
  view.setAttribute('aria-busy','false')
  toggle.disabled=frame.disabled=true
  const note=$('note')
  note.hidden=false
  note.replaceChildren('Couldn’t open both 3D views. ',Object.assign(document.createElement('a'),{href:'review.html',textContent:'Compare renders instead'}))
  console.warn(e)
}
async function load(f=Number(frame.value)){
  const ticket=++stamp
  const changed=motionMenu()
  view.dataset.piece=selectedPiece()?.key||''
  ready=false
  play(false)
  toggle.disabled=frame.disabled=true
  view.setAttribute('aria-busy','true')
  $('note').textContent='Loading both rigs…'
  $('note').hidden=false
  try{
    const ok=await Promise.all([a,b].map((el,i)=>stages[i].load(spec(el,i))))
    if(ticket!==stamp)return
    if(!ok.every(Boolean))throw Error('Could not present both versions')
    const missing=stages.some(s=>s.missingMotion())
    const fallback=missing&&motionMenu(clip.value,true)
    if(missing)notice('Only built-in movements are available right now.')
    else if(changed)notice(selectedPiece()?'Showing a turntable of both pieces.':'This movement is unavailable for that pair. Showing Guard.')
    ready=true
    showFrame(changed||fallback?1:f,true)
    camera()
    for(const s of stages)s.wardrobeChanged()
    toggle.disabled=frame.disabled=false
    $('note').hidden=true
    view.setAttribute('aria-busy','false')
    store()
  }catch(e){if(ticket===stamp)problem(e)}
}

function slide(e){
  const r=view.getBoundingClientRect()
  divide((e.clientX-r.left)/r.width)
}
seam.onpointerdown=e=>{
  seam.setPointerCapture(e.pointerId)
  slide(e)
}
seam.onpointermove=e=>{if(seam.hasPointerCapture(e.pointerId))slide(e)}
seam.onlostpointercapture=store
seam.onkeydown=e=>{
  const move={ArrowRight:.02,ArrowLeft:-.02,ArrowUp:.02,ArrowDown:-.02,Home:-1,End:1}[e.key]
  if(move){e.preventDefault();e.stopPropagation();divide(cut+move);store()}
}
for(const btn of document.querySelectorAll('[data-layout]'))btn.onclick=()=>format(btn.dataset.layout)
$('copy').onclick=async()=>{
  store()
  try{await navigator.clipboard.writeText(location.href);notice('Comparison link copied')}
  catch{prompt('Copy comparison link',location.href)}
}
$('resetView').onclick=()=>{
  if(!selectedPiece())focus.value='full'
  angle.value='front'
  orbit=''
  camera()
}
a.onchange=b.onchange=()=>load()
$('flip').onclick=()=>{
  const id=a.value
  a.value=b.value
  b.value=id
  load()
}
actor.onchange=()=>{
  focus.value='full'
  layer.value='full'
  orbit=''
  configure()
  load()
}
layer.onchange=()=>{
  if(ready){stages[0].wardrobeChanged();store()}
}
angle.onchange=()=>{orbit='';camera()}
focus.onchange=()=>{
  orbit=''
  if(selectedPiece()||view.dataset.piece){
    layer.value='full'
    load()
  }else camera()
}
speed.onchange=store
clip.onchange=()=>{
  if(!ready){load(1);return}
  showFrame(1,true)
  store()
}
toggle.onclick=()=>play(!playing)
frame.oninput=()=>{
  if(!ready)return
  if(playing)play(false)
  showFrame(Number(frame.value))
  store()
}
document.addEventListener('keydown',e=>{
  if(!ready||e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||e.target.closest('select,input,button,a'))return
  if(e.code==='Space'){e.preventDefault();play(!playing)}
  else if(['ArrowRight','ArrowLeft'].includes(e.key)){
    e.preventDefault()
    play(false)
    showFrame(Number(frame.value)+(e.key==='ArrowRight'?1:-1))
    store()
  }
})
document.addEventListener('visibilitychange',()=>{if(document.hidden)play(false)})
window.addEventListener('pagehide',e=>{if(!e.persisted)stages.forEach(s=>s.dispose())})
window.addEventListener('resize',shortLabels)
new ResizeObserver(()=>{if(ready&&!orbit&&focus.value!=='full')camera()}).observe($('left'))

async function init(){
  const req=await fetch('versions.json?e=7at')
  if(!req.ok)throw Error('Missing versions')
  archive=await req.json()
  try{
    const rows=archive.pieces||await fetch('rig/fitting7ar/parts/index.json').then(r=>r.json())
    for(const p of rows)catalogue.set(p.key,p)
  }catch{ /* A missing piece list still permits comparing outfits. */ }
  // Keep the ten common actions for every pair. Add exercises only where
  // both frozen versions carry a matching motion layer.
  const entries=archive.renders.filter(([id])=>archive.rigs[id]?.pair&&
    (/^fit-(?:z|[a-z]{2})-07$/.test(id)||id==='tailored-07')).reverse()
  if(entries.length<2)throw Error('Missing comparison models')
  const labels=Object.fromEntries(entries.map(([id,text])=>[id,'07'+(id.startsWith('fit-')?id.split('-')[1].toUpperCase():'')+' · '+text]))
  for(const el of [a,b])fill(el,labels)
  choose(b,initial.get('v'),entries[0][0])
  const prior=entries.findIndex(([id])=>id===b.value)+1
  choose(a,initial.get('from'),entries[prior]?.[0]||entries[0][0])
  const piece=catalogue.get(initial.get('piece'))
  choose(actor,piece?.actor||initial.get('actor'),'rabbit')
  choose(angle,initial.get('angle'),'quarter')
  choose(speed,initial.get('speed'),'1')
  configure()
  choose(focus,piece?.key||initial.get('focus'),'full')
  choose(layer,selectedPiece()?'full':initial.get('layer'),'full')
  motionMenu(initial.get('motion')||(selectedPiece()?'turntable':'guard'))
  format(initial.get('layout'))
  const v=Number(fromLink('at','.5'))
  divide(Number.isFinite(v)?v:.5)
  const key=fromLink('orbit','')
  if(/^[0-9.,-]{13,100}$/.test(key)&&key.split(',').length===7)orbit=key
  for(const [i,id] of ['left','right'].entries()){
    stages.push(await createViewer($(id),{
      pixelBudget:innerWidth<700?490000:780000,
      onView:key=>drag(key,i),onError:problem,
      onOrbit:key=>{if(!locking&&ready){orbit=key;store()}}
    }))
  }
  await load(Number(fromLink('frame',clip.value==='guard'?46:clip.value==='portrait'?97:1))||1)
  if(ready&&initial.get('play')==='1')play(true)
}
init().catch(problem)
