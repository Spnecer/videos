// Deep links contain a revision and a view, so adding a new render never moves an old link.
import {sourceURL} from './load07.js?edition=7at'
import {studyFile,cancelStudy} from './study-piece07.js?edition=7at'
const $=s=>document.querySelector(s)
const icon=name=>'<svg aria-hidden="true"><use href="#'+name+'"/></svg>'
const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-')
const json=async path=>{const r=await fetch(path,{cache:'no-cache'});if(!r.ok)throw Error(path);return r.json()}
const [archive,parts]=await Promise.all([json('./versions.json'),json('./models/studio/parts.json')]).catch(error=>{
  const main=$('main'),note=$('#status')
  main.inert=false
  for(const item of main.querySelectorAll('button,input,select'))item.disabled=true
  for(const tool of main.querySelectorAll('.top-tools,.command,#archive,#find'))tool.hidden=true
  const requested=new URLSearchParams(location.hash.slice(1)).get('v')||'tailored-06'
  const still=new Image()
  if(/^[a-z0-9-]+$/.test(requested)){
    still.alt='Saved render · '+requested
    still.style.cssText='width:100%;height:100%;object-fit:contain;display:block'
    still.onload=()=>$('#still').replaceChildren(still)
    still.src='./versions/'+requested+'/cast.webp'
  }
  note.textContent='Library unavailable.'
  const retry=document.createElement('a')
  retry.href=location.href
  retry.textContent='Try again'
  retry.style.cssText='margin-left:.5em;text-decoration:underline;text-underline-offset:.2em'
  retry.onclick=e=>{e.preventDefault();location.reload()}
  note.append(retry)
  note.style.pointerEvents='auto'
  note.style.background='#fcfaf6'
  note.style.color='#173421'
  note.style.bottom='1.5rem'
  const fallback=document.createElement('a')
  fallback.href='./rig/#actor=machine&edition=v7&motion=turn'
  fallback.textContent='Open the joint controls'
  fallback.style.cssText='text-decoration:underline;text-underline-offset:.2em'
  $('.side-head').append(fallback)
  throw error
})
// Keep full-size studies beside the same immutable model versions in Git.
// The production site only routes published rows. Local previews stay relative.
function plate(book,id,name='cast'){
  const folder=book?.remotePlates?.[id]
  if(location.origin==='https://spnecer.github.io'&&/^((Trial|Tailored)-07[A-Z]{0,2})$/.test(folder)&&/^[a-z0-9-]+$/.test(id)){
    return 'https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/'+folder+'/Gallery/'+id+'/'+name+'.webp'
  }
  return 'versions/'+id+'/'+name+'.webp'
}
const revisions=[...archive.renders,...archive.studies]
const byRevision=new Map(revisions.map(row=>[row[0],row]))
const get=id=>byRevision.get(id)
const detailKeys=new Set([...archive.studies.map(r=>r[0]),...Object.keys(archive.proofs||{})])
const portraits=archive.renders.filter(([id])=>!detailKeys.has(id))
const closeups=revisions.filter(([id])=>detailKeys.has(id))
function renderName(id){
  const [,title,note]=get(id)
  const fit=/^fit-([a-z]{1,2})-07$/.exec(id)
  const code=fit?'07'+fit[1].toUpperCase():/\b07[A-Z]{1,2}\b/.exec(note||'')?.[0]
  const native=/^(cpp|rust)-(?:([a-z]{2})-)?(\d{2})$/.exec(id)
  if(native)return (native[1]==='cpp'?'C++':'Rust')+' '+native[3]+(native[2]||'').toUpperCase()+' · '+title
  return code&&!title.includes(code)?code+' · '+title:title
}
const latest=archive.featured
$('.brand').href='#v='+latest
const person={alice:'Alice',rabbit:'White Rabbit'}
const pieces=[]
function add(actor,label,names,key){
  pieces.push({actor,label,names,key:key||slug(person[actor]+' '+label)})
}
add('alice','Alice',null,'alice-complete')
add('rabbit','White Rabbit',null,'white-rabbit-complete')
add('alice','Hair',['Hair'])
add('alice','Hair clip',['Hair clip'])
add('rabbit','Spectacles',['Spectacles'])
add('alice','Shirt',['Shirt','Right cuff','Left cuff','High collar','Right puff sleeve','Left puff sleeve',...parts.Alice.filter(n=>n.startsWith('Shirt stud'))],'alice-blouse-set')
add('alice','Skirt',['Skirt','Waistband','Skirt hem','Petticoat','Lace edging'],'alice-skirt-set')
add('rabbit','Tailcoat',['Tailcoat','Near lapel','Far lapel','Gilt buttons','Sleeve R','Cuff R','Sleeve L','Cuff L'],'white-rabbit-tailcoat-set')
add('rabbit','Pocket watch',['Pocket watch','Watch chain'],'white-rabbit-watch-set')
add('alice','Boots',parts.Alice.filter(n=>/boot|eyelet|sole/.test(n)),'alice-boots-set')
add('rabbit','Waistcoat',['Waistcoat','Waistcoat buttons','Shirt','Collar','Cravat'],'white-rabbit-waistcoat-set')
add('chain','Chain',null,'chain')
for(const [actor,name] of Object.entries(person)){
  for(const part of parts[name]){
    const key=slug(name+' '+part)
    if(!pieces.some(p=>p.key===key))add(actor,part,[part],key)
  }
}
let collection=pieces,libraryVersion=''
const complete=['alice','rabbit'].map(actor=>({key:actor+'-complete',actor,label:person[actor],names:null}))
const libraries=new Map()
const studyKit="fitting7ar"
const canCut=rig=>rig?.pair&&rig.preview&&/^fitting7(?:z|[a-z]{2})$/.test(rig.edition)
await Promise.all([...new Set(['v4','v5','v6',archive.catalogue,studyKit].filter(Boolean))].map(async number=>{
  try{
    const fitted=await json('./rig/'+number+'/parts/index.json')
    if(number===studyKit||number==='v7'){
      // Group the watch with its chain first. Both are also available on their own.
      const watch=fitted.findIndex(p=>p.key==='rabbit-timepiece')
      const set=fitted.findIndex(p=>p.key==='rabbit-chain-set')
      if(watch>=0&&set>watch)[fitted[watch],fitted[set]]=[fitted[set],fitted[watch]]
    }
    libraries.set(number,[...complete,...fitted].map(p=>({...p,kit:number})))
  }catch{
    // One missing historical index must not disable later editions or the cast.
    libraries.set(number,complete.map(p=>({...p,kit:number})))
  }
}))
const pieceFile=p=>sourceURL('rig/'+p.kit+'/parts/'+p.key+'.glb')
const modes={turntable:'Turntable',rest:'Rest pose · turntable',curious:'Curious glance',watch:'Check the time',greeting:'Greeting',clip:'Chain pull',
  turn:'Palm turn',reach:'Bend & grasp',bow:'Court bow',guard:'Guard & reach',balance:'Ballet balance',curiosity:'A second glance',portrait:'The invitation',
  count:'Count to five',rise:'Rise on toes',steps:'Side steps',drill:'Boxing footwork',suspension:'Suspension test'}
let viewer,viewerReady,playing=false,seq=0,state,notice,query='',activeKey=''
const stage=$('#stage'),modal=$('#panel'),webgl=$('#webgl'),still=$('#still')
function message(txt,delay=0){
  clearTimeout(notice)
  $('#status').textContent=txt
  $('#status').hidden=!txt
  if(delay)notice=setTimeout(()=>message(''),delay)
}
function parse(){
  const p=new URLSearchParams(location.hash.slice(1))
  const v=get(p.get('v'))?p.get('v'):latest
  const proof=archive.proofs?.[v]
  const view=p.get('view')==='compare'?'compare':!proof&&p.get('view')==='3d'?'3d':'render'
  const record=archive.rigs?.[v]
  const current=canCut(record)?studyKit:(proof||record?.preview)?archive.catalogue:record?.edition
  collection=libraries.get(current)||pieces
  const piece=collection.find(o=>o.key===p.get('piece'))
  const actor=piece?.actor||(['alice','rabbit','chain'].includes(p.get('actor'))?p.get('actor'):'cast')
  const from=get(p.get('from'))?p.get('from'):previous(v)
  const rig=archive.rigs?.[v]
  const choices=piece?.names?['turntable']:rig?[...(rig.edition==='v1'?[]:['portrait','watch']),'turn','reach','greeting','bow','guard','balance']:actor==='chain'?['clip','turntable']:actor==='alice'?['curious','greeting','turntable']:['curious','watch','greeting','turntable']
  if(rig?.actor==='machine'&&choices.includes('watch'))choices.splice(choices.indexOf('watch'),1)
  if(!piece?.names&&['v5','v6','fitting7','fitting7d','fitting7k','fitting7u','fitting7x','fitting7y','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(rig?.edition))choices.push('curiosity')
  if(!piece?.names&&(['v4','v5','v6','v7'].includes(rig?.edition)||rig?.actor==='machine'||rig?.practice&&actor!=='chain')){
    choices.push('steps','drill')
    if(actor==='alice'&&(rig.edition==='v7'||rig.practice)&&rig.pair)choices.push('rise')
    if(!rig.pair&&rig.actor!=='rabbit')choices.push('suspension')
  }
  if(!piece?.names&&['fitting7d','fitting7k','fitting7u','fitting7x','fitting7y','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(rig?.edition))choices.splice(2,0,'count')
  if(rig?.pair&&!piece?.names&&actor!=='chain'&&/^(v7|fitting7(?:z|[a-z]{2}))$/.test(rig.edition))choices.push('rest')
  const assetPlay=(piece?.kit==='v7'||piece?.kit===studyKit)&&!!piece.names
  if(assetPlay){
    const clips=piece.motions||[]
    const prop=piece.layer==='Props'&&piece.actor==='rabbit'||/rabbit-(timepiece|chain-set|links-set)/.test(piece.key)
    const ordered=prop?['watch','portrait','count','bow','balance']:['portrait','greeting','bow','count','reach','curiosity','watch','guard','balance','turn']
    const id=rig.edition.slice(8)
    choices.push(...ordered.filter(k=>clips.includes(k)&&!piece.held?.[k]?.includes(id)))
  }
  const tracked=(assetPlay||!!rig?.pair&&!piece?.names)&&actor!=='chain'&&p.get('view')==='3d'
  const facing=Array.from($('#facing').options).find(o=>o.value===p.get('facing'))?.value||'front'
  const frame=tracked?Math.max(0,Math.min(500,Math.round(Number(p.get('frame'))||0))):0
  const motion=choices.includes(p.get('motion'))?p.get('motion'):(!piece?.names&&rig?.motion)||choices[0]
  const switchable=tracked&&!assetPlay&&rig.edition==='v7'
  const smaller=matchMedia('(max-width:790px)').matches||navigator.hardwareConcurrency<=8||navigator.connection?.saveData
  const detail=switchable?(['lite','full'].includes(p.get('detail'))?p.get('detail'):smaller?'lite':'full'):null
  const orbit=tracked?p.get('orbit')||'':''
  return {v,view,from,piece,actor,choices,motion,proof,tracked,facing,frame,detail,orbit,assetPlay,run:p.get('play')==='1'}
}
function go(data,replace=false){
  const q=new URLSearchParams()
  for(const key of ['v','view','from','actor','piece','motion','play','facing','frame','detail','orbit'])if(data[key])q.set(key,data[key])
  history[replace?'replaceState':'pushState']({},'','#'+q)
  show()
}
function selection(){
  return {v:state.v,actor:state.actor,piece:state.piece?.key}
}
function live(run=false,motion=state.motion){
  const target=archive.rigs?.[state.v]
  if(state.assetPlay){go({...selection(),view:'3d',motion,play:run?'1':''});return}
  if(target?.pair){
    go({v:state.v,view:'3d',actor:motion==='rise'?'alice':'cast',motion,play:run?'1':''})
    return
  }
  if(target){
    const params=new URLSearchParams(Object.entries(target).filter(([,value])=>value!=null))
    if(run){params.set('play','1');params.set('motion',motion)}
    location.href='rig/#'+params
    return
  }
  const sel=selection()
  if(!get(sel.v)[3])sel.v='studio'
  go({...sel,view:'3d',motion,play:run?'1':''})
}
function progress(current,last){
  if(!state?.tracked||!last)return
  const scrub=$('#frame')
  scrub.max=last
  scrub.value=current
  scrub.setAttribute('aria-valuetext','Frame '+current+' of '+last)
  $('#counter').value=current+' / '+last
}
function remember(){
  if(!state.tracked||!viewerReady)return
  const progress=viewer?.progress()
  if(!progress)return
  const q=new URLSearchParams(location.hash.slice(1))
  q.set('frame',progress[0])
  if(state.tracked){
    if(state.detail)q.set('detail',state.detail)
    if(state.orbit)q.set('orbit',state.orbit);else q.delete('orbit')
  }
  q.set('motion',state.motion)
  if(state.facing==='front')q.delete('facing');else q.set('facing',state.facing)
  history.replaceState({},'','#'+q)
}
$('#detail').onchange=e=>{
  if(!state.detail)return
  const frame=viewerReady?viewer.progress()?.[0]:state.frame
  const run=viewerReady?playing:state.run
  go({...selection(),view:'3d',detail:e.target.value,motion:state.motion,facing:state.facing,orbit:state.orbit,frame,play:run?'1':''},true)
}
$('#frame').oninput=e=>{
  if(!viewerReady||!state.tracked)return
  viewer.seek(state.motion,+e.target.value)
  playing=false
  updateMotion()
}
$('#facing').onchange=e=>{
  state.facing=e.target.value
  if(!viewerReady||!state.tracked)return
  state.orbit=''
  viewer.facing(state.facing)
  remember()
}
function setMotion(mode){
  state.motion=mode
  playing=viewer.setMotion(mode)
  updateMotion()
}
function updateMotion(){
  $('#playback').innerHTML=icon(playing?'stop':'play')+'<span>'+(playing?'Pause':'Play motion')+'</span>'
  $('#motions').title='Animation · '+modes[state.motion]
  if(state.view==='3d'){
    const q=new URLSearchParams(location.hash.slice(1))
    q.set('motion',state.motion)
    if(playing)q.set('play','1');else q.delete('play')
    if(playing)q.delete('frame')
    history.replaceState({},'','#'+q)
    if(!playing)remember()
  }
}
function dialog(title){
  $('#modal-title').textContent=title
  const body=$('#options')
  body.replaceChildren()
  if(!modal.open)modal.showModal()
  modal.scrollTop=0
  return body
}
function row(title,subtitle,action,selected=false,pic=''){
  const link=typeof action==='string'
  const b=document.createElement(link?'a':'button')
  b.className='choice'
  if(pic){
    const img=new Image()
    img.src=pic;img.alt='';img.loading='lazy'
    b.append(img)
  }
  const text=document.createElement('span')
  text.textContent=title
  if(subtitle){const sub=document.createElement('small');sub.textContent=subtitle;text.append(sub)}
  b.append(text)
  if(selected)b.setAttribute('aria-current','true')
  if(link){b.href=action;b.download='';b.insertAdjacentHTML('beforeend',icon('download'))}
  else b.onclick=()=>{modal.close();action()}
  return b
}
function editablePair(){
  const rig=archive.rigs?.[state.v]
  return ['fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at'].includes(rig?.edition)||rig?.edition==='v7'&&rig.pair
}
function editStudy(actor,mode){
  const rig=archive.rigs[state.v]
  const preview=rig.edition.startsWith('fitting7')
  const [frame,last]=state.tracked&&viewerReady?viewer.progress()||[]:[]
  const time=last>1?((frame-1)/(last-1)).toFixed(6):rig.time??.5
  const motion=state.motion==='turntable'?'portrait':state.motion
  const q=new URLSearchParams({actor,edition:'v7',motion,time,camera:state.facing||'front'})
  if(motion==='rest'){
    q.set('motion','turn')
    q.set('time','0')
    q.set('pose','{}')
  }
  if(mode==='toes'){
    q.set('motion','rise');q.set('focus','foot');q.set('camera','left')
    q.set('joint','Toes');q.set('side','L');q.set('time','0')
    q.set('inside','1');q.set('split','50');q.set('play','1')
  }
  if(mode==='watch'){
    q.set('focus','chain');q.set('drag','hands')
    if(!['watch','portrait','count'].includes(motion)){q.set('motion','portrait');q.set('time','.5')}
  }
  if(mode==='split'){
    q.set('split','50')
    if(actor==='alice')q.set('inside','1')
    else q.set('focus','torso')
  }
  if(mode==='kit'||mode==='studio'&&state.assetPlay){
    q.set('kit','1');q.set('take','clip')
    if(state.assetPlay&&state.piece.actor===actor)q.set('set',state.piece.key)
  }
  if(mode==='studio')q.set('studio','1')
  location.href=(preview?'rig/'+rig.edition.replace('fitting7','07')+'.html#':'rig/#')+q
}
function previous(id){
  if(id==='fit-at-07')return 'fit-as-07'
  if(id==='fit-as-07')return 'fit-ar-07'
  if(id==='fit-ar-07')return 'fit-aq-07'
  if(id==='fit-aq-07')return 'fit-ap-07'
  if(id==='fit-ap-07')return 'fit-ao-07'
  if(id==='fit-ao-07')return 'fit-an-07'
  if(id==='fit-an-07')return 'fit-am-07'
  if(id==='fit-am-07')return 'fit-al-07'
  if(id==='fit-al-07')return 'fit-ak-07'
  if(id==='fit-ak-07')return 'fit-aj-07'
  if(id==='fit-aj-07')return 'fit-ai-07'
  if(id==='fit-ai-07')return 'fit-ah-07'
  if(id==='fit-ah-07')return 'fit-ag-07'
  if(id==='fit-ag-07')return 'fit-af-07'
  if(id==='fit-af-07')return 'fit-ae-07'
  if(id==='fit-ae-07')return 'fit-ad-07'
  if(id==='fit-ad-07')return 'fit-ac-07'
  if(id==='fit-ac-07')return 'fit-ab-07'
  if(id==='fit-ab-07')return 'fit-aa-07'
  if(id==='fit-aa-07')return 'fit-z-07'
  if(id==='fit-z-07')return 'inside-y-07'
  if(id==='inside-y-07')return 'balance-x-07'
  if(id==='balance-x-07')return 'ear-motion-07'
  const before=archive.proofs?.[id]?.from
  if(get(before))return before
  const alternate=id.startsWith('rust-')?id.replace('rust-','cpp-'):id.replace('cpp-','rust-')
  if(id!==alternate&&get(alternate))return alternate
  const prior=archive.renders.slice(0,archive.renders.findIndex(r=>r[0]===id)).reverse()
  if(/^tailored-/.test(id))return prior.find(([v])=>/^tailored-/.test(v))?.[0]||'studio'
  if(id==='palm-in'||id==='palm-out')return id==='palm-in'?'palm-out':'palm-in'
  return id===latest?'first-cast':latest
}
function motionComparison(frame){
  return row(state.assetPlay?'Compare this piece in 3D':'Compare in 3D','Play both versions together and orbit the same pose.',()=>{
    const actor=['rabbit','alice'].includes(state.actor)?state.actor:'cast'
    const id=takes.find(([v])=>archive.rigs[v]?.pair&&archive.rigs[v].edition===archive.rigs[state.v]?.edition)?.[0]
    const q=new URLSearchParams({v:id||latest,actor,motion:state.motion||'portrait',frame:frame||viewer?.progress()?.[0]||97,angle:state.facing||'front'})
    if(state.assetPlay)q.set('piece',state.piece.key)
    if(id&&rehearsal(state.motion)&&!hasPractice(previous(id))){
      const other=takes.find(([v])=>v!==id&&hasPractice(v))
      if(other)q.set('from',other[0])
    }
    if(state.orbit)q.set('orbit',state.orbit)
    location.href='motion.html#'+q
  })
}
function inspection(){
  const q=new URLSearchParams({v:state.v,from:state.view==='compare'?state.from:previous(state.v),mode:'split'})
  return row('Inspect details','Zoom both renders or load your own reference.',()=>{location.href='review.html#'+q})
}
function timeline(){
  const box=dialog('Render history')
  const bar=document.createElement('div')
  bar.className='history-tools'
  bar.innerHTML='<label>'+icon('search')+'<input type="search" placeholder="Find a render" aria-label="Find a render" autocomplete="off"></label>'+
    '<select aria-label="Filter history"><option value="all">All renders</option><option value="pairs">Editions</option>'+
    '<option value="fit">Fittings</option><option value="move">Movement</option><option value="close">Details</option>'+
    '<option value="native">C++ &amp; Rust</option></select>'
  const help=document.createElement('small')
  help.className='history-note'
  help.setAttribute('role','status')
  const current=renderName(state.v)
  function make([id,label,note]){
    const item=document.createElement('div')
    item.className='history-item'
    const main=row(renderName(id),note,()=>go({v:id}),state.v===id,plate(archive,id,'thumb'))
    item.append(main)
    if(id!==state.v){
      const swap=document.createElement('button')
      swap.className='pair-against'
      swap.title='Compare '+renderName(id)+' with '+current
      swap.setAttribute('aria-label',swap.title)
      swap.innerHTML=icon('split')
      swap.onclick=()=>go({from:id,v:state.v,view:'compare'})
      item.append(swap)
    }
    const rig=archive.rigs?.[id]
    const tag=detailKeys.has(id)?'close':/^(cpp|rust)-/.test(id)?'native':
      rig?.pair||['first-cast','studio','portrait','linen'].includes(id)?'pairs':
      rig?.motion||/^(steps-04|swing|drill|palm|balance|knee|wrist|grip|reaching|weight)/.test(id)?'move':'fit'
    const text=[renderName(id),note,id,id.replaceAll('-',' '),rig?.motion,modes[rig?.motion],rig?.actor].join(' ').toLowerCase()
    return {item,tag,text}
  }
  const main=portraits.slice().reverse().map(make)
  const detail=closeups.slice().reverse().map(make)
  const group=document.createElement('details')
  const summary=document.createElement('summary')
  group.append(summary,...detail.map(r=>r.item))
  const barInput=bar.querySelector('input'),filter=bar.querySelector('select')
  function refresh(){
    const query=barInput.value.toLowerCase().trim().replace(/\bfit[\s-]([a-z]{2})\b(?!-07)/g,'fit-$1-07')
    const tokens=query.split(/\s+/)
    const category=filter.value
    const count=rows=>rows.filter(({item,text,tag})=>{
      item.hidden=(category!=='all'&&category!==tag)||!tokens.every(word=>text.includes(word))
      return !item.hidden
    }).length
    const regular=count(main),details=count(detail)
    group.hidden=!details
    group.open=!!details&&(!!barInput.value.trim()||category==='close'||detailKeys.has(state.v))
    summary.textContent='Detail studies ('+details+')'
    help.textContent=regular+details?(regular+details)+' found · Use the split icon to compare with '+current:'No matching renders. Try a different name or category.'
    modal.scrollTop=0
  }
  barInput.oninput=filter.onchange=refresh
  box.append(bar,help,...main.map(r=>r.item),group)
  refresh()
}
$('#version').onclick=$('#archive').onclick=timeline
$('#motions').onclick=()=>{
  const box=dialog('Choose animation')
  if(editablePair())box.append(motionComparison())
  for(const mode of state.choices)box.append(row(modes[mode],'',()=>state.view==='3d'&&viewerReady?setMotion(mode):live(true,mode),state.motion===mode))
  if(editablePair()){
    const who=state.actor==='rabbit'?'rabbit':'alice'
    if(who==='alice'&&['fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at','v7'].includes(archive.rigs[state.v].edition)){
      box.append(row('Inside the boot','See the toe hinges and the shoe rise together',()=>editStudy('alice','toes')))
    }
    box.append(row('Motion studio','Pose '+person[who]+' or record a sequence',()=>editStudy(who,'studio')))
    box.append(row('Split view · '+person[who],who==='alice'?'See the skeleton under the dress':'See the layers under the coat',()=>editStudy(who,'split')))
  }else if(['v4','v5','v6','v7'].includes(archive.rigs?.[state.v]?.edition)||archive.rigs?.[state.v]?.actor==='machine')
    box.append(row('Motion studio','Pose, sequence and import a BVH file',()=>{
      const rig=archive.rigs[state.v]
      const actor=rig.actor==='machine'?'machine':state.actor==='rabbit'||state.actor==='alice'?state.actor:'alice'
      const q=new URLSearchParams({actor,edition:rig.edition,studio:'1',motion:state.motion==='turntable'?'steps':state.motion,time:rig.time||0})
      if(state.assetPlay){q.set('kit','1');q.set('set',state.piece.key);q.set('take','clip')}
      location.href='rig/#'+q
    }))
}
$('#files').onclick=()=>{
  const box=dialog('Download files')
  const folder=family()
  if(state.piece?.kit===studyKit&&state.piece.names){
    const piece=state.piece,source=archive.rigs[state.v].edition
    const name=source.replace('fitting7','07').toUpperCase()
    const download=row(piece.label,'Preparing '+name+' · GLB',()=>{})
    download.disabled=true
    box.append(download)
    studyFile(piece,source).then(({url})=>{
      const a=row(piece.label,name+' · Separate 3D asset · GLB',url)
      a.download=name+'-'+piece.key+'.glb'
      download.replaceWith(a)
    }).catch(()=>download.replaceWith(row('Retry download',piece.label,()=>$('#files').click())))
    box.append(row('Animate this asset','Open this fitting, add pieces or save a pose',()=>editStudy(piece.actor,'kit')))
  }else if(state.piece?.kit&&state.piece.names)box.append(row(state.piece.label,'Separate 3D asset · GLB',pieceFile(state.piece)))
  if(state.piece?.kit==='v7'&&state.piece.names)box.append(row('Animate this asset','Open on its rig, add pieces or save a pose',()=>{
    const q=new URLSearchParams({actor:state.piece.actor,edition:'v7',kit:'1',set:state.piece.key,motion:'portrait',time:'.5',take:'clip'})
    location.href='rig/#'+q
  }))
  box.append(row(get(state.v)[1],'Rendered image · WebP',source(state.v)))
  if(state.view==='compare')box.append(row(get(state.from)[1],'Left image · WebP',source(state.from)))
  box.append(inspection())
  box.append(row('Compare watch fittings','Inspect two synchronized chains in 3D',()=>{location.href='links/'}))
  box.append(row('Inside the pocket','Compare the shirt and chain in 07X and 07Y',()=>{location.href='links/pocket.html'}))
  if(state.proof)return
  if(/^(cpp|rust)-/.test(state.v))for(const actor of ['alice','rabbit'])box.append(row(person[actor],'Individual render · WebP',plate(archive,state.v,actor)))
  const rig=archive.rigs?.[state.v]
  if(rig){
    if(editablePair()){
      const order=state.actor==='rabbit'?['rabbit','alice']:['alice','rabbit']
      for(const actor of order){
        box.append(row('Split view · '+person[actor],actor==='alice'?'Dress and skeleton in motion':'Look inside the moving coat',()=>editStudy(actor,'split')))
        box.append(row('Build a set · '+person[actor],'Pick pieces to save on one skeleton',()=>editStudy(actor,'kit')))
      }
    }
    for(const actor of rig.actor==='machine'?['Mechanism']:['Alice','Rabbit'])
      box.append(row(actor,'Joint study · GLB',sourceURL('rig/'+rig.edition+'/'+actor+'.glb')))
    if(rig.pair&&rig.edition==='v7'){
      const chosen=state.actor==='rabbit'?'rabbit':'alice'
      for(const actor of [chosen,chosen==='rabbit'?'alice':'rabbit']){
        const file=actor==='alice'?'Alice':'Rabbit'
        box.append(row(person[actor]+' · Lite','Lower triangle count · GLB',sourceURL('rig/lite7/'+file+'.glb')))

      }
    }
    if(rig.pair&&['fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at'].includes(rig.edition)){
      const kit='https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Mechanism/study-04/'
      box.append(row('FreeCAD skeleton','206 solids and 97 angle controls · FCStd',kit+'Mechanism-04.FCStd'))
      box.append(row('Blender skeleton','124 muscle, tendon and ligament paths · BLEND',kit+'Mechanism-04.blend'))
    }
    if(rig.actor==='machine'&&rig.edition==='v7'){
      const src='https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Mechanism/study-03/'
      box.append(row('FreeCAD assembly','206 solids and 97 angle controls · FCStd',src+'Mechanism-03.FCStd'))
      box.append(row('Blender study','Ten actions with 104 muscle, tendon and band paths · BLEND',src+'Mechanism-03.blend'))
    }
    if(rig.actor!=='machine'&&['v4','v5','v6','v7'].includes(rig.edition)){
      const expressive=rig.edition!=='v4'
      const code='0'+rig.edition.slice(1)
      const library=expressive?'rig/motion'+code+'/':'rig/motion/'
      if(rig.edition==='v7'){
        const src='https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/'
        box.append(row('Offline viewer','Unzip and open Wonderland-07.html in your browser · ZIP',src+'Wonderland-viewer-07.zip'))
        box.append(row('Actors and motion','Two characters, animations, mechanical model and assembly tools · ZIP',src+'Wonderland-portable-07.zip'))
        box.append(row('Individual models','182 pieces and 18 sets as separate GLB files · ZIP',src+'Wonderland-parts-07.zip'))
      }else if(expressive)box.append(row('Complete library','Characters, motion clips, mechanism and '+(rig.edition==='v6'?163:162)+' assets · ZIP',
        'https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-portable-'+code+'.zip'))
      else box.append(row('Complete library','Two characters, mechanism and 151 assets · ZIP · 45 MB',
        'https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-portable-04.zip'))
      if(['v6','v7'].includes(rig.edition)){
        const src='https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/'
        box.append(row('Blender master','Editable characters, actions and mechanical layers · BLEND',src+'Performance-'+code+'.blend'))
        box.append(row('FreeCAD assembly','206 solids and joint controls · FCStd',src+'Mechanism/'+(rig.edition==='v7'?'study-04/Mechanism-04.FCStd':'Mechanism-02.FCStd')))
      }
      const guide=row('Build files & guide','Blender, FreeCAD and GLB sources ↗','https://github.com/Spnecer/videos/tree/main/wonderland-renderers/rig')
      guide.removeAttribute('download')
      guide.querySelector('svg')?.remove()
      guide.target='_blank';guide.rel='noopener'
      box.append(guide)
      if(!expressive)box.append(row('Motion studio kit','Both characters with expanded actions, BVH and JSON · ZIP · 17 MB',
        'https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-motion-01.zip'))
      box.append(row('Side steps','Motion capture format · BVH',(rig.edition==='v7'?library:'rig/motion/')+'Side-steps.bvh'))
      for(const actor of ['Alice','Rabbit'])
        box.append(row(actor+' motion layer','Additional animation tracks · GLB',library+actor+'-motion.glb'))
    }
  }else for(const actor of ['alice','rabbit','chain'])box.append(row(actor==='chain'?'Chain rig':person[actor],'3D model · GLB',model(actor,folder).url))
}
$('#copy').onclick=async()=>{
  remember()
  const href=location.origin+location.pathname+(location.hash||'#v='+latest)
  try{await navigator.clipboard.writeText(href);message('View link copied',1750)}
  catch{const box=dialog('Copy view link');const el=document.createElement('input');el.value=href;el.readOnly=true;el.style.width='100%';box.append(el);el.select()}
}
$('.dismiss').onclick=()=>modal.close()
modal.onclick=e=>{if(e.target===modal){const r=modal.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)modal.close()}}
function selectActor(actor,piece){
  if(actor==='chain'&&!piece&&editablePair())return editStudy('rabbit','watch')
  if(actor==='chain'&&!piece&&['v6','v7'].includes(collection[0]?.kit)){
    location.href='rig/#actor=rabbit&edition='+collection[0].kit+'&focus=chain&motion=portrait&time=.5&drag=hands'
    return
  }
  const preview=archive.rigs?.[state.v]?.preview
  if(preview&&!piece?.names&&['alice','rabbit'].includes(actor)){
    go({v:state.v,view:'3d',actor,motion:state.motion})
    if(matchMedia('(max-width:790px), (max-aspect-ratio:4/5)').matches)window.scrollTo(0,0)
    return
  }
  if(piece?.kit&&piece.names){
    go({v:(state.proof||preview&&piece.kit!==studyKit)?latest:state.v,view:'3d',actor,piece:piece.key})
    if(matchMedia('(max-width:790px), (max-aspect-ratio:4/5)').matches)window.scrollTo(0,0)
    return
  }
  if((state.proof||archive.rigs?.[state.v])&&!piece?.names&&['alice','rabbit'].includes(actor)){
    const info=archive.rigs[state.proof?latest:state.v]
    const q=new URLSearchParams({actor,edition:info.edition})
    if(info.pair&&info.motion){
      q.set('motion',info.motion)
      q.set('time',info.time||0)
    }
    location.href='rig/#'+q
    return
  }
  const folder=actor==='chain'?'first-cast':piece?.names?'studio':get(state.v)[3]?state.v:'studio'
  const v=state.actor==='chain'&&actor!=='chain'?latest:folder
  if(actor==='cast')go({v:state.actor==='chain'?latest:state.v})
  else go({v,view:'3d',actor,piece:piece?.names?piece.key:''})
  if(matchMedia('(max-width:790px), (max-aspect-ratio:4/5)').matches)window.scrollTo(0,0)
}
for(const btn of document.querySelectorAll('nav button'))btn.onclick=()=>selectActor(btn.dataset.actor)
function refreshLibrary(){
  const library=$('#library')
  library.replaceChildren()
  const kit=collection[0]?.kit
  libraryVersion=kit||'studio'
  const first=kit?15:12
  const visible=collection.filter(p=>(p.label+' '+(person[p.actor]||'chain')+' '+(p.layer||'')+' '+p.key.replaceAll('-',' ')+' '+(p.names||[]).join(' ')).toLowerCase().includes(query))
  for(const [label,items] of [['',collection.slice(0,first)],['Alice',collection.slice(first).filter(p=>p.actor==='alice')],
      ['White Rabbit',collection.slice(first).filter(p=>p.actor==='rabbit'&&!p.key.includes('chain-link-'))],
      ['Watch links',collection.filter(p=>p.key.includes('chain-link-'))]]){
    const found=items.filter(p=>visible.includes(p))
    if(!found.length)continue
    if(label){const h=document.createElement('h2');h.className='group-title';h.textContent=label;library.append(h)}
    const grid=document.createElement('div')
    grid.className='grid'
    for(const piece of found){
      const el=document.createElement('button')
      el.className='tile'+(collection.indexOf(piece)<3?' full':'')
      const title=piece.label
      el.title=(person[piece.actor]||'Chain')+' · '+title
      el.dataset.key=piece.key
      const art=piece.key.replace(/chain-link-\d+$/,'chain-link-01')
      const photos=kit===studyKit?(archive.catalogue==='v7'?'v7':piece.photo||studyKit):kit
      const base=photos?'rig/'+photos+'/cards/':'pieces/'
      el.innerHTML='<span class="photo"><img alt="" loading="lazy" src="'+base+art+'.webp"></span><span>'+title+'</span>'
      el.onclick=()=>selectActor(piece.actor,piece)
      grid.append(el)
    }
    library.append(grid)
  }
  if(!visible.length)library.innerHTML='<p class="empty">No pieces found. Try “hair” or “watch”.</p>'
  highlight()
}
function highlight(){
  for(const b of document.querySelectorAll('nav button'))b.toggleAttribute('aria-current',state.actor===b.dataset.actor)
  const key=state.piece?.key||collection.find(p=>p.actor===state.actor)?.key
  for(const b of document.querySelectorAll('.tile'))b.toggleAttribute('aria-current',b.dataset.key===key)
}
$('#find input').oninput=e=>{query=e.target.value.trim().toLowerCase();$('aside').scrollTop=0;refreshLibrary()}
const source=id=>plate(archive,id)
const imagery=new Map()
async function paint(canvas,id){
  const file=source(id)
  canvas.dataset.rev=id
  canvas.setAttribute('aria-label',get(id)[1])
  if(!imagery.has(file)){
    const im=new Image()
    if(file.startsWith('https://'))im.crossOrigin='anonymous'
    im.src=file
    imagery.set(file,im)
    if(imagery.size>4)imagery.delete(imagery.keys().next().value)
  }
  const img=imagery.get(file)
  try{await img.decode()}catch{if(canvas.dataset.rev===id)message('Could not load this render. Try another version.');return}
  if(canvas.dataset.rev!==id||still.hidden)return
  const scale=Math.min(1.7,devicePixelRatio||1)
  const w=canvas.width=Math.round(canvas.clientWidth*scale),h=canvas.height=Math.round(canvas.clientHeight*scale)
  if(!w||!h)return
  const ctx=canvas.getContext('2d',{alpha:false})
  const separated=state.view==='compare'||detailKeys.has(id)||id==='first-cast'
  const top=separated?Math.round(58*scale):w/scale<635?Math.round(36*scale):0
  const bottom=separated?Math.round(65*scale):Math.round(Math.max(0,73*scale-h*.102))
  const f=Math.min(w/img.width,(h-top-bottom)/img.height)
  const dw=Math.round(img.width*f),dh=Math.round(img.height*f),x=Math.floor((w-dw)/2),y=top+Math.floor((h-top-bottom-dh)/2)
  ctx.imageSmoothingEnabled=true
  const edge=Math.max(2,Math.round(Math.min(img.width,img.height)*.028))
  ctx.drawImage(img,0,0,img.width,edge,0,0,w,h)
  ctx.imageSmoothingQuality='high'
  // Extend only the studio's outermost edge into the letterbox on wide displays.
  ctx.save()
  ctx.translate(x,y)
  ctx.scale(-1,1)
  ctx.drawImage(img,0,0,edge,img.height,-1,0,x+1,dh)
  ctx.drawImage(img,img.width-edge,0,edge,img.height,x-w,0,w-x-dw+1,dh)
  ctx.restore()
  ctx.drawImage(img,x,y,dw,dh)
  const lip=Math.max(1,Math.floor(dh*.022))
  ctx.save()
  ctx.scale(1,-1)
  if(y>0)ctx.drawImage(canvas,0,y,w,lip,0,-y,w,y)
  if(y+dh<h)ctx.drawImage(canvas,0,y+dh-lip,w,lip,0,-h,w,h-y-dh)
  ctx.restore()
  canvas.dataset.painted=id
}
function redraw(){
  if(!state||still.hidden)return
  paint($('#right'),state.v)
  if(state.view==='compare')paint($('#left'),state.from)
}
new ResizeObserver(redraw).observe(stage)
function family(){return get(state.v)[3]||'studio'}
function model(actor,folder){
  if(actor==='chain')return {url:'models/original/chain-studio.glb',actor:'part'}
  const rig=archive.rigs?.[state.v]
  if(state.piece?.kit===studyKit&&state.piece.names)return {source:rig.edition,actor:person[actor],edition:rig.edition,isolated:true,item:state.piece.key,motion:state.motion}
  if(state.piece?.kit&&state.piece.names)return {url:pieceFile(state.piece),actor:person[actor],edition:rig.edition,isolated:true,item:state.piece.key,motion:state.motion}
  if(rig?.pair&&!state.piece?.names){
    const assets=state.detail==='lite'?'lite7':rig.edition
    return {url:'rig/'+assets+'/'+(actor==='rabbit'?'Rabbit':'Alice')+'.glb',actor:person[actor],
      motion:state.motion,time:rig.time||0,edition:rig.edition,practice:rig.practice?.[actor]}
  }
  const title=person[actor]
  const file=folder==='original'?slug(title):title.replace(' ','-')
  return {url:'models/'+folder+'/'+file+'.glb',actor:title}
}
async function load3D(ticket,retrying=false){
  const folder=family()
  const specs=state.actor==='cast'?[model('alice',folder),model('rabbit',folder)]:[model(state.actor,folder)]
  if(state.piece?.names)specs[0].parts=state.piece.names
  const key=JSON.stringify(specs)
  viewerReady=false
  webgl.style.visibility='hidden'
  message(retrying?'Trying the other detail level…':'Loading 3D…')
  try{
    if(specs[0].source){
      const cut=await studyFile(state.piece,specs[0].source)
      if(ticket!==seq)return
      specs[0].url=cut.url
      state.choices=state.choices.filter(name=>name==='turntable'||cut.clips.includes(name))
      if(!state.choices.includes(state.motion)){
        state.motion=specs[0].motion='turntable'
        state.frame=1
        $('#motions').title='Animation · '+modes.turntable
      }
      $('#motions').hidden=state.choices.length<2
    }
    const {createViewer}=await import('./viewer.js?edition=7at')
    if(ticket!==seq)return
    if(!viewer)viewer=await createViewer(webgl,{onFrame:progress,onOrbit:key=>{
      if(!viewerReady||!state.tracked)return
      state.orbit=key;remember()
    },onError:()=>message('3D is unavailable. Use Render to see the still.')})
    if(ticket!==seq)return
    if(activeKey!==key)activeKey=''
    const ok=activeKey===key||await viewer.load(specs)
    if(ticket!==seq)return
    if(!ok){
      if(state.detail&&!retrying){
        state.detail=state.detail==='full'?'lite':'full'
        return load3D(ticket,true)
      }
      if(state.detail&&retrying)state.detail=$('#detail').value
      message('3D is unavailable. Use Render to see the still.')
      return
    }
    const notes=[]
    if(retrying){
      $('#detail').value=state.detail
      notes.push('Opened the '+(state.detail==='full'?'full':'lighter')+' model because the other file was unavailable.')
    }
    if(viewer.missingMotion()){
      const available=state.choices.filter(k=>!['steps','drill','rise','suspension'].includes(k))
      if(available.length)state.choices=available
      if(!state.choices.includes(state.motion)){
        state.motion=state.choices[0];state.frame=1
        $('#motions').title='Animation · '+modes[state.motion]
      }
      notes.push('Extra motion files are unavailable. The built-in clips still work.')
    }
    if(activeKey===key)viewer.reset()
    activeKey=key
    viewerReady=true
    if(state.tracked){
      if(state.facing!=='front')viewer.facing(state.facing)
      if(state.frame)viewer.seek(state.motion,state.frame)
      if(state.orbit)viewer.restoreOrbit(state.orbit)
      const now=viewer.progress()
      if(now)progress(...now)
    }
    webgl.style.visibility=''
    webgl.dataset.loaded=state.v
    message(notes.join(' '),notes.length?5500:0)
    if(notes.length)remember()
    if(state.run)setMotion(state.motion)
  }catch{if(ticket===seq)message('3D is unavailable. Use Render to see the still.')}
}
$('#mode').onclick=()=>state.proof?go({v:state.v,from:state.proof.from,view:'compare'}):state.view==='3d'?go({v:state.actor==='chain'?latest:state.v}):live()
$('#playback').onclick=()=>{
  if(state.view!=='3d')return live(true)
  if(!viewerReady)return
  playing=viewer.toggleMotion(state.motion);updateMotion()
}
$('#reset-view').onclick=()=>{
  if(state.view!=='3d'){go({v:latest});return}
  viewer?.reset()
  if(state.tracked){
    state.orbit=''
    $('#facing').value=state.facing='front'
    const now=viewer?.progress()
    if(now)progress(...now)
    if(state.motion!==viewer?.initial())viewer?.seek(state.motion,1)
  }
  playing=false;updateMotion()
}
for(const s of [$('#a'),$('#b')]){
  for(const [label,rows] of [['Cast',portraits],['Details',closeups]]){
    const group=document.createElement('optgroup');group.label=label
    for(const [key] of rows)group.append(new Option(renderName(key),key))
    s.append(group)
  }
  s.onchange=()=>go({v:$('#b').value,from:$('#a').value,view:'compare'})
}
// Match an archived take using its own GLBs. Only the displayed revision is
// kept in GPU memory. Older devices can compare the same point without
// having to run two complete scenes at once.
const takes=[
  ['tailored-07','07','Complete wardrobe'],
  ['fit-at-07','07AT','Two fingers on the watch'],
  ['fit-as-07','07AS','The bend of an elbow'],
  ['fit-ar-07','07AR','Fitting the watch'],
  ['fit-aq-07','07AQ','A turn of the wrist'],
  ['fit-ap-07','07AP','A turn of the shoulder'],
  ['fit-ao-07','07AO','Moving coat lapels'],
  ['fit-an-07','07AN','Waistcoat and cravat'],
  ['fit-am-07','07AM','Fitted shoulders and curls'],
  ['fit-al-07','07AL','Pleats and sleeves'],
  ['fit-ak-07','07AK','Blinks and bootlaces'],
  ['fit-aj-07','07AJ','Blouse and collar'],
  ['fit-ai-07','07AI','A softer fold'],
  ['fit-ah-07','07AH','Gaze and tailoring'],
  ['fit-ag-07','07AG','Palm turn and pleats'],
  ['fit-af-07','07AF','The first step'],
  ['fit-ae-07','07AE','A new line of sight'],
  ['fit-ad-07','07AD','Gold and amber'],
  ['fit-ac-07','07AC','The watchmaker’s bow'],
  ['fit-ab-07','07AB','The dressmaker’s fitting'],
  ['fit-aa-07','07AA','A bow in high linen'],
  ['fit-z-07','07Z','Curls, boots and cutaway coat'],
  ['inside-y-07','07Y','Return inside the pocket'],
  ['balance-x-07','07X','Planted feet and swivel'],
  ['ear-motion-07','07U','Moving ears and curls'],
  ['articulation-07','07K','Jointed hands and hair'],
  ['gesture-07','07D','First finger controls'],
  ['tailored-06','06','Earlier performance']
]
const take=id=>takes.find(row=>row[0]===id&&archive.rigs?.[id]?.pair)
const rehearsal=motion=>['steps','drill','rise'].includes(motion)
function hasPractice(v){
  const rig=archive.rigs[v]
  return rig?.edition==='v7'&&rig.pair||!!rig?.practice
}
function canMatch(){
  return state.tracked&&!state.assetPlay&&take(state.v)&&(!rehearsal(state.motion)||hasPractice(state.v))
}
function comparePose(){
  const stills=()=>go({v:state.v,view:'compare',from:previous(state.v)})
  if(viewerReady&&state.assetPlay&&editablePair()){
    const f=viewer.progress()?.[0]||1
    if(playing){viewer.seek(state.motion,f);playing=false;updateMotion()}
    const box=dialog('Compare '+state.piece.label)
    box.append(motionComparison(f))
    box.append(row('Compare cast renders','Drag the divider between two stills.',stills))
    return
  }
  if(!viewerReady||!canMatch()){stills();return}
  const frame=viewer.progress()?.[0]||1
  if(playing){
    viewer.seek(state.motion,frame)
    playing=false
    updateMotion()
  }
  const box=dialog('Compare this pose')
  const note=document.createElement('small')
  note.className='history-note'
  note.textContent=modes[state.motion]+' · Frame '+frame+' · Choose a model to keep this angle and timing.'
  box.append(note)
  if(editablePair())box.append(motionComparison(frame))
  for(const [id,number,title] of takes){
    if(!take(id)||(state.motion==='count'&&number==='06'))continue
    if(rehearsal(state.motion)&&!hasPractice(id))continue
    if(state.motion==='rest'&&!/^(v7|fitting7(?:z|[a-z]{2}))$/.test(archive.rigs[id].edition))continue
    const pick=row(number+' · '+title,'',()=>{
      if(id===state.v)return
      go({v:id,actor:state.actor,view:'3d',motion:state.motion,facing:state.facing,orbit:state.orbit,frame})
    },id===state.v,plate(archive,id,'thumb'))
    pick.dataset.pose=id
    box.append(pick)
  }
  box.append(row('Compare Blender renders','Drag the divider between two stills.',stills))
  if(editablePair())box.append(inspection())
}
$('#compare').onclick=comparePose
$('#finish').onclick=()=>go({v:state.v})
$('#wipe').oninput=e=>stage.style.setProperty('--split',e.target.value+'%')
function show(){
  const ticket=++seq
  state=parse()
  if(state.piece?.kit!==studyKit||!state.assetPlay)cancelStudy()
  const is3d=state.view==='3d',compare=state.view==='compare'
  message('')
  viewer?.stopMotion();playing=false;viewerReady=false
  if(modal.open)modal.close()
  still.hidden=is3d
  webgl.hidden=!is3d
  delete webgl.dataset.loaded
  $('#strip').hidden=!state.tracked
  $('#detail').hidden=!state.detail
  if(state.detail)$('#detail').value=state.detail
  $('#actions').classList.toggle('tracked',state.tracked)
  $('#facing').value=state.facing
  for(const id of ['#before','#divider','#wipe','.compare-tools','#caption'])$(id).hidden=!compare
  for(const id of ['.top-tools','#actions'])$(id).hidden=compare
  $('#motions').hidden=!!state.proof||state.choices.length<2
  $('#playback').hidden=!!state.proof
  $('#playback').style.paddingRight=state.choices.length<2?'.6em':''
  $('#version span').textContent=is3d?state.piece?.label||person[state.actor]||(state.actor==='chain'?'Chain rig':'Three.js · Cast'):renderName(state.v)
  if(canMatch()){
    const name=state.actor==='cast'?'Cast':person[state.actor]
    $('#version span').textContent=take(state.v)[1]+' · '+name
  }
  $('#compare').title=state.assetPlay?'Compare this piece in 3D or see cast renders':canMatch()?'Compare this pose or still renders':'Compare renders'
  $('#mode').innerHTML=state.proof?icon('split')+'Compare with previous':is3d?icon('image')+'Render':icon('cube')+'View in 3D'
  $('#playback').innerHTML=icon('play')+'<span>Play motion</span>'
  $('#motions').title='Animation · '+modes[state.motion]
  $('#reset-view').hidden=!is3d
  $('#a').value=state.from;$('#b').value=state.v
  $('#caption').textContent='Drag to compare'
  document.title=(compare?'Compare renders':$('#version span').textContent)+' · Wonderland'
  if(libraryVersion!==(collection[0]?.kit||'studio'))refreshLibrary()
  highlight()
  if(is3d)load3D(ticket)
  else redraw()
}
addEventListener('hashchange',show)
show()
$('main').inert=false
for(const button of document.querySelectorAll('button[data-start]'))button.disabled=false
