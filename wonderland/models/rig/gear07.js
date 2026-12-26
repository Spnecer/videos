// The three spindles are concentric but independent. Angles are measured
// clockwise from XII, relative to the meshes in their fitted rest positions.
const turn=12*60*60
const mod=(a,b)=>a-b*Math.floor(a/b)
const wrap=a=>mod(a+180,360)-180
const rates=[0,1,60,300]
const couple={Hour:1/120,Minute:1/10,Sweep:6}
export const seat={Hour:-46.6,Minute:-4,Sweep:166}
export function rotations(drive,seconds){
  const at=mod(drive.start+drive.rate*seconds,turn),out={}
  for(const name in couple)out[name]=[wrap(at*couple[name]-drive.seat[name])]
  return out
}
export function validDrive(d){
  return d&&Number.isFinite(d.start)&&rates.includes(d.rate)&&Object.keys(couple).every(k=>Number.isFinite(d.seat?.[k]))
}
const pad=v=>String(v).padStart(2,'0')
function parts(t){
  const s=mod(Math.floor(t+1e-7),turn)
  return [Math.floor(s/3600)||12,Math.floor(s/60)%60,s%60]
}
function parse(s){
  const m=/^(0?[1-9]|1[0-2]):([0-5]\d):([0-5]\d(?:\.\d{1,6})?)$/.exec(s)
  return m?Number(m[1])%12*3600+Number(m[2])*60+Number(m[3]):null
}
function format(s){
  const us=mod(Math.round(s*1e6),turn*1e6)
  return parts(us/1e6).map(pad).join(':')+(us%1e6?'.'+String(us%1e6).padStart(6,'0').replace(/0+$/,''):'')
}
// Original portrait hands are posed independently. This gives the nearest
// reading to start a new take without changing those authored channels.
function approximate(pose,rest){
  const angle=k=>mod(rest[k]+(pose[k]?.[0]||0),360)
  const seconds=angle('Sweep')/6
  const minutes=mod(Math.round((angle('Minute')-seconds/10)/6),60)
  return Math.floor(angle('Hour')/30)*3600+minutes*60+seconds
}

// Playback, scrubbing, URL restoration and the GLB worker all read the same
// clip-relative clock. Pausing the scene pauses the escapement as well.
export function mountClock({args,getPose,getTime,apply,save,pause,restore,focus,rest=seat}){
  const $=q=>document.querySelector(q),panel=$('#clock'),rate=$('#clock-rate')
  const sliders=['#clock-h','#clock-m','#clock-s'].map($)
  const minute=$('#clock-setting'),read=$('#clock-display')
  const origin=parse(args.get('dial')||'')
  let drive=origin===null?null:{start:origin,rate:Number(args.get('rate')??1),seat:rest}
  if(!validDrive(drive))drive=null
  panel.hidden=false
  for(const [i,field] of sliders.entries()){
    for(let n=0;n<(i?60:12);n++){
      const label=pad(!i&&!n?12:n)
      field.add(new Option(label,n))
    }
    field.onchange=()=>{
      pause()
      const [h,m,s]=sliders.map(el=>Number(el.value))
      set(h*3600+m*60+s)
    }
  }
  function seconds(){
    return drive?drive.start+getTime()*drive.rate:approximate(getPose(),rest)
  }
  function set(now){
    const speed=rate.value==='clip'?1:Number(rate.value)
    drive={start:mod(now-getTime()*speed,turn),rate:speed,seat:rest}
    apply();save()
  }
  minute.oninput=()=>{
    pause()
    set(Number(minute.value)*60+mod(seconds(),60))
  }
  rate.onchange=()=>{
    if(rate.value==='clip'){
      drive=null
      restore()
      apply();save()
    }else set(seconds())
  }
  const phone=matchMedia('(max-width:790px),(max-aspect-ratio:4/5)')
  function nearby(){
    if(!phone.matches)return
    const heading=$('aside .heading')
    if(heading.nextElementSibling!==panel)heading.after(panel)
  }
  function showStage(){
    if(phone.matches)$('#view').scrollIntoView({block:'start'})
  }
  if(drive||args.get('focus')==='watch'||args.get('clock')==='1')nearby()
  $('#clock-face').onclick=()=>{focus();nearby();showStage();save()}
  function update(pose){
    if(drive)Object.assign(pose,rotations(drive,getTime()))
    const t=seconds(),fields=parts(t)
    const value=drive?fields.map(pad).join(':'):'Independent'
    if(read.textContent!==value)read.textContent=value
    const mode=drive?String(drive.rate):'clip'
    if(rate.value!==mode)rate.value=mode
    for(const [i,el] of sliders.entries()){
      const n=fields[i]%(i?60:12)
      if(Number(el.value)!==n)el.value=n
    }
    const tick=Math.floor(mod(t,turn)/60)
    if(+minute.value!==tick||!minute.getAttribute('aria-valuetext')){
      minute.value=tick
      minute.style.setProperty('--pct',(100*tick/719)+'%')
      minute.setAttribute('aria-valuetext',fields.slice(0,2).map(pad).join(':'))
    }
  }
  panel.open=args.get('clock')==='1'||args.get('clock')!=='0'&&!!drive
  panel.ontoggle=()=>{
    if(panel.open){
      nearby()
      if($('#view').dataset.loaded&&phone.matches&&$('#view').getBoundingClientRect().top<-10)showStage()
    }
    save()
  }
  phone.addEventListener('change',()=>{if(panel.open)nearby()})
  return {
    update,
    gear:()=>drive,
    release:()=>{drive=null},
    store(params,local){
      if(panel.open||drive)params.set('clock',panel.open?'1':'0')
      if(!drive)return
      params.set('dial',format(local?seconds():drive.start))
      params.set('rate',drive.rate)
    }
  }
}
