// The supplied reference stays local, including when a public comparison link is copied.
// Keep full-size studies beside the same immutable model versions in Git.
// The production site only routes published rows. Local previews stay relative.
function plate(book,id,name='cast'){
  const folder=book?.remotePlates?.[id]
  if(location.origin==='https://spnecer.github.io'&&/^((Trial|Tailored)-07[A-Z]{0,2})$/.test(folder)&&/^[a-z0-9-]+$/.test(id)){
    return 'https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/'+folder+'/Gallery/'+id+'/'+name+'.webp'
  }
  return 'versions/'+id+'/'+name+'.webp'
}
const $=q=>document.querySelector(q)
const view=$('#view'),canvas=$('canvas'),ctx=canvas.getContext('2d',{alpha:false})
const fields=[$('#left'),$('#right')]
const controls=[...document.querySelectorAll('[data-mode]')]
const positions={
  cast:['Full cast',0,0,853,877],alice:['Alice',86,6,412,870],rabbit:['White Rabbit',435,189,369,687],
  portrait:['Alice’s face',204,12,199,196],clip:['Hair & clip',135,10,277,348],
  shirt:['Blouse',201,176,200,234],dress:['Skirt',72,293,437,460],boots:['Boots',166,709,278,167],
  gaze:['Spectacles',495,282,260,197],coat:['Tailcoat',486,423,265,366],
  watch:['Pocket watch',631,434,186,228],feet:['Rabbit’s feet',494,622,292,253]
}
const bounds=(v,a,b)=>Math.max(a,Math.min(v,b))
let box={x:426.5,y:438,w:853,h:877},factor=1,mode='pair',pos=.5,blend=.5
let library=[],local,files=new Map(),home,reference='',url='',ready,turn=0
let selected=[],drag,tipTimer
const detailLinks=new Map()
const label=id=>id==='ref'?'Reference':library.find(v=>v[0]===id)?.[1]||''
function say(msg){
  $('#tip').textContent=msg;$('#tip').hidden=false
  clearTimeout(tipTimer);tipTimer=setTimeout(()=>$('#tip').hidden=true,4300)
}
function setMode(m){
  mode=['pair','blend','split'].includes(m)?m:'pair'
  for(const el of controls)el.setAttribute('aria-pressed',el.dataset.mode===mode?'true':'false')
  $('#divider').hidden=mode!=='split'
  $('#opacity').hidden=mode!=='blend'
  draw();save()
}
function save(){
  if(!ready)return
  const p=new URLSearchParams()
  for(const [i,key] of ['from','v'].entries())p.set(key,fields[i].value)
  p.set('mode',mode);p.set('focus',$('#focus').value)
  if(mode==='split')p.set('at',pos.toFixed(3))
  if(mode==='blend')p.set('opacity',blend.toFixed(3))
  if(factor!==1||box.manual)p.set('pan',[box.x,box.y,factor].map(x=>x.toFixed(3)).join(','))
  history.replaceState(null,'','#'+p)
  const target=fields[1].value==='ref'?fields[0].value:fields[1].value
  $('#home').href=home+'#v='+target
  const actor=detailLinks.get(target)
  const model=actor?actor.id:target
  $('#model').hidden=!model
  if(model)$('#model').href=home+'#v='+model+'&view=3d&actor=cast&motion=portrait&frame=97'
}
function crop(key){
  const [,x,y,w,h]=positions[key]
  box={x:x+w/2,y:y+h/2,w,h};factor=1
  $('#focus').value=key
  draw();save()
}
function options(){
  for(const field of fields){
    const value=field.value
    field.replaceChildren()
    if(reference)field.add(new Option('Reference','ref'))
    for(const [id,title] of library){
      const o=new Option(title,id);o.title=title;field.add(o)
    }
    if([...field.options].some(o=>o.value===value))field.value=value
  }
}
function imageOf(id){
  const path=id==='ref'?reference:files.get(id)
  if(!path)throw Error('Choose a reference or render.')
  return new Promise((resolve,reject)=>{
    const image=new Image()
    image.onload=()=>{
      if(detailLinks.has(id)){
        // A detail already has its own camera. Fit the full image without
        // applying the taller cast crop, and keep the original proportions.
        const width=image.naturalWidth,height=image.naturalHeight
        const k=Math.min(853/width,877/height)
        resolve({image,top:0,width,height,w:k*width,h:k*height})
        return
      }
      // Locate the cast panel in a Wonderland catalogue screenshot.
      const ratio=image.naturalWidth/image.naturalHeight
      const panel=id==='ref'&&Math.abs(ratio-1487/1058)<.015
      const k=image.naturalWidth/(panel?1487:853)
      const width=853*k,top=panel?85*k:0
      resolve({image,top,width,height:Math.min(image.naturalHeight-top,877*k)})
    }
    image.onerror=()=>reject(Error('Could not read the image. Choose a different file.'))
    if(path.startsWith('https://'))image.crossOrigin='anonymous'
    image.src=path
  })
}
async function render(){
  const rev=++turn
  const values=fields.map(f=>f.value)
  $('#notice').textContent='Loading renders…';$('#notice').hidden=false
  fields.forEach((s,i)=>s.title=label(values[i]))
  try{
    const decoded=await Promise.all(values.map(imageOf))
    if(rev!==turn)return
    selected=decoded
    const detail=values.some(id=>detailLinks.has(id))
    const focus=$('#focus')
    focus.options[0].textContent=detail?'Whole image':'Full cast'
    for(const option of focus.options)option.disabled=detail&&option.value!=='cast'
    if(detail&&focus.value!=='cast')crop('cast')
    $('#notice').hidden=true
    canvas.dataset.left=values[0];canvas.dataset.right=values[1]
    draw();save()
  }catch(e){if(rev===turn){$('#notice').textContent=e.message;$('#notice').hidden=false}}
}
function dims(){
  const w=view.clientWidth,h=view.clientHeight,p=mode==='pair'?w/2:w
  const fit=Math.min(p/box.w,h/box.h)
  return {w,h,p,s:fit*factor}
}
function draw(){
  if(selected.length!==2)return
  const {w,h,p,s}=dims()
  if(!w||!h)return
  const pr=Math.min(2,window.devicePixelRatio||1)
  if(canvas.width!==Math.round(w*pr))canvas.width=Math.round(w*pr)
  if(canvas.height!==Math.round(h*pr))canvas.height=Math.round(h*pr)
  ctx.setTransform(canvas.width/w,0,0,canvas.height/h,0,0)
  ctx.imageSmoothingQuality='high'
  ctx.fillStyle='#efe5d8';ctx.fillRect(0,0,w,h)
  const lim=(value,span,size)=>span>=size?size/2:bounds(value,span/2,size-span/2)
  const cx=lim(box.x,p/s,853),cy=lim(box.y,h/s,877)
  for(const [i,{image,top,width,height,w:fw=853,h:fh=877}] of selected.entries()){
    ctx.save()
    ctx.beginPath()
    if(mode==='pair')ctx.rect(i*p,0,p,h)
    else ctx.rect(i&&mode==='split'?pos*w:0,0,w,h)
    ctx.clip()
    if(i&&mode==='blend')ctx.globalAlpha=blend
    const x=(mode==='pair'?i*p:0)+p/2-s*cx,y=h/2-s*cy
    ctx.drawImage(image,0,top,width,height,x+s*(853-fw)/2,y+s*(877-fh)/2,fw*s,fh*s)
    ctx.restore()
  }
  if(mode==='pair'){
    ctx.fillStyle='#172e20';ctx.fillRect(p-.5,0,1,h)
  }
  $('#divider').style.left=(pos*100)+'%'
  $('#divider button').setAttribute('aria-valuenow',String(Math.round(pos*100)))
  $('#zoom').textContent=Number(factor.toFixed(1))+'×'
}
function pan(dx,dy){
  const {p,h,s}=dims()
  function move(a,delta,px,max){
    const margin=px/(2*s);return 2*margin>=max?max/2:bounds(a-delta/s,margin,max-margin)
  }
  box.x=move(box.x,dx,p,853);box.y=move(box.y,dy,h,877)
  box.manual=true;draw()
}
function zoom(to,x,y){
  const {p,h,s}=dims()
  const f=bounds(to,1,16)
  if(f===factor)return
  factor=f
  if(x!=null&&y!=null){
    const next=dims().s
    box.x+=(x%p-p/2)*(1/s-1/next);box.y+=(y-h/2)*(1/s-1/next)
  }
  if(f===1)crop($('#focus').value)
  else pan(0,0)
  save()
}
function slide(e){
  const r=view.getBoundingClientRect()
  pos=bounds((e.clientX-r.left)/r.width,.025,.975)
  draw()
}
function dragStart(e,type){
  if(e.button!==0||drag)return
  e.currentTarget.setPointerCapture(e.pointerId)
  drag={id:e.pointerId,x:e.clientX,y:e.clientY,type}
  if(type==='slide')slide(e)
}
function dragMove(e){
  if(!drag||drag.id!==e.pointerId)return
  if(drag.type==='slide')slide(e)
  else pan(e.clientX-drag.x,e.clientY-drag.y)
  drag.x=e.clientX;drag.y=e.clientY
}
for(const [el,type] of [[canvas,'pan'],[$('#divider'),'slide']]){
  el.onpointerdown=e=>dragStart(e,type);el.onpointermove=dragMove
  el.onlostpointercapture=el.onpointercancel=el.onpointerup=()=>{drag=null;save()}
}
$('#divider button').onkeydown=e=>{
  if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){
    e.preventDefault();pos=e.key==='Home'?.025:e.key==='End'?.975:bounds(pos+(e.key==='ArrowRight'?.025:-.025),.025,.975)
    draw();save()
  }
}
$('#opacity input').oninput=e=>{blend=+e.target.value/100;draw();save()}
$('#minus').onclick=()=>zoom(factor/1.35)
$('#plus').onclick=()=>zoom(factor*1.35)
$('#reset').onclick=()=>crop('cast')
canvas.onwheel=e=>{
  e.preventDefault()
  const r=view.getBoundingClientRect()
  zoom(factor*Math.exp(-bounds(e.deltaY,-150,150)*.0028),e.clientX-r.left,e.clientY-r.top)
}
canvas.ondblclick=e=>zoom(factor>1?1:2.5,e.offsetX,e.offsetY)
canvas.onkeydown=e=>{
  if(e.key==='+'||e.key==='=')zoom(factor*1.35)
  else if(e.key==='-')zoom(factor/1.35)
  else if(e.key==='0')crop('cast')
  else if(e.key.startsWith('Arrow')){
    const delta=({ArrowUp:[0,31],ArrowDown:[0,-31],ArrowLeft:[31,0],ArrowRight:[-31,0]})[e.key]
    pan(...delta);save()
  }else return
  e.preventDefault()
}
$('#focus').onchange=e=>crop(e.target.value)
for(const field of fields)field.onchange=()=>{if(fields[0].value===fields[1].value)say('Both sides show the same image.');render()}
for(const el of controls)el.onclick=()=>setMode(el.dataset.mode)
$('#swap').onclick=()=>{
  const [a,b]=fields.map(o=>o.value)
  fields[0].value=b;fields[1].value=a;render()
}
async function setReference(file){
  if(!file||!['image/png','image/webp','image/jpeg'].includes(file.type)){
    say('Choose a PNG, JPEG or WebP reference.');return
  }
  const u=URL.createObjectURL(file)
  const test=new Image();test.src=u
  try{await test.decode()}catch{URL.revokeObjectURL(u);say('This image could not be opened.');return}
  if(url)URL.revokeObjectURL(url)
  url=reference=u
  const other=fields.find(o=>o.value!=='ref')?.value
  options()
  if(fields[1].value==='ref'||!fields[1].value)fields[1].value=other||library[0][0]
  fields[0].value='ref'
  await render()
  say('Reference opened on this device. It stays out of shared links.')
}
$('#upload').onchange=e=>setReference(e.target.files[0])
view.ondragover=e=>e.preventDefault()
view.ondrop=e=>{e.preventDefault();setReference(e.dataTransfer.files[0])}
async function start(){
  const cfg=JSON.parse($('#library').textContent)
  local=cfg.items?.length
  home=cfg.home||'./'
  reference=cfg.ref||''
  const args=new URLSearchParams(location.hash.slice(1))
  const history=local?null:await (await fetch('./versions.json')).json()
  const data=local?cfg.items:history.renders
  for(const [id,title,path] of [...data].reverse()){
    const m=/^fit-([a-z]{2}|z)-07$/.exec(id)
    const native=/^(cpp|rust)(?:-([a-z]{2}))?-07$/.exec(id)
    if(!m&&!native&&id!=='tailored-07')continue
    const code=m?'07'+m[1].toUpperCase():native?(native[1]==='cpp'?'C++':'Rust')+' 07'+(native[2]||'').toUpperCase():'07'
    library.push([id,code+' · '+title])
    files.set(id,local?path:plate(history,id))
  }
  if(!local){
    const rows=[...data,...history.studies]
    const requested=[args.get('from')||history.proofs?.[args.get('v')]?.from,args.get('v')]
    for(const key of requested){
      if(!key||files.has(key))continue
      const row=rows.find(([id])=>id===key)
      if(!row)continue
      const [,title,note]=row
      const code=/\b07[A-Z]{1,2}\b/.exec(note||'')?.[0]
      const fit=code?'fit-'+code.slice(2).toLowerCase()+'-07':''
      const model=history.rigs?.[key]?.pair?key:files.has(fit)?fit:''
      detailLinks.set(key,{id:model})
      library.push([key,code?code+' · '+title:title])
      files.set(key,plate(history,key))
    }
  }
  if(library.length<2)throw Error('Two cast images are needed.')
  options()
  const ids=library.map(t=>t[0]),latest=ids.includes('tailored-07')?'tailored-07':ids.find(k=>k.startsWith('fit-'))||ids[0]
  const second=ids.includes(args.get('v'))?args.get('v'):latest
  const alternate=second.replace(/^cpp-/,'C-').replace(/^rust-/,'cpp-').replace(/^C-/,'rust-')
  const prior=ids.slice(ids.indexOf(second)+1).find(k=>k.startsWith('fit-'))
  const first=reference?'ref':alternate!==second&&ids.includes(alternate)?alternate:prior||ids.find(k=>k!==second)
  const from=args.get('from')||history?.proofs?.[second]?.from
  fields[0].value=ids.includes(from)?from:first
  fields[1].value=reference&&args.get('v')==='ref'?'ref':second
  if(!reference&&(args.get('from')==='ref'||args.get('v')==='ref'))say('Choose the reference image again to restore the comparison.')
  for(const [key,[name]] of Object.entries(positions))$('#focus').add(new Option(name,key))
  crop(Object.hasOwn(positions,args.get('focus'))?args.get('focus'):'cast')
  const panArgs=(args.get('pan')||'').split(',').map(Number)
  if(panArgs.length===3&&panArgs.every(Number.isFinite)){
    box.x=bounds(panArgs[0],0,853);box.y=bounds(panArgs[1],0,877)
    box.manual=true;factor=bounds(panArgs[2],1,16)
  }
  if(args.has('at')&&Number.isFinite(+args.get('at')))pos=bounds(+args.get('at'),.025,.975)
  if(args.has('opacity')&&Number.isFinite(+args.get('opacity')))blend=bounds(+args.get('opacity'),0,1)
  $('#opacity input').value=Math.round(blend*100)
  setMode(args.get('mode')||(innerWidth<770?'split':'pair'))
  ready=true
  await render()
  new ResizeObserver(draw).observe(view)
}
start().catch(e=>{console.error(e);$('#notice').hidden=false;$('#notice').textContent='The comparison could not be loaded.'})
