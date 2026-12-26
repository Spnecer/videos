// A single pose and camera drive both exposures. Only visibility changes.
// The original outfit is always on the left. The editor owns the right.
export function compareLayers({view,parts,outside,markers,axes,save,schedule}){
  const button=document.querySelector('#split-view')
  const track=document.querySelector('#layer-divider')
  const grip=document.querySelector('#divide')
  const note=document.querySelector('#split-hint')
  const saved=[]
  let position=50,on=false
  function move(value){
    position=Math.max(0,Math.min(100,Math.round(value)))
    track.style.setProperty('--divide',position+'%')
    grip.setAttribute('aria-valuenow',position)
    grip.setAttribute('aria-valuetext',position+'% dressed')
    schedule()
  }
  function set(active,value=position){
    on=active
    button.setAttribute('aria-pressed',String(on))
    button.textContent=on?'Close split':'Split view'
    track.hidden=note.hidden=!on
    if(on)move(value)
    schedule()
  }
  function drag(e){
    if(!grip.hasPointerCapture(e.pointerId))return
    const box=view.getBoundingClientRect()
    move((e.clientX-box.x)*100/box.width)
  }
  grip.onpointerdown=e=>{
    if(e.button!==0)return
    e.preventDefault()
    grip.setPointerCapture(e.pointerId)
    grip.focus({preventScroll:true})
    drag(e)
  }
  grip.onpointermove=drag
  grip.onlostpointercapture=()=>save()
  grip.onkeydown=e=>{
    const jump=e.shiftKey?10:2
    const steps={ArrowLeft:-jump,ArrowDown:-jump,ArrowUp:jump,ArrowRight:jump,PageUp:10,PageDown:-10,Home:-position,End:100-position}
    if(!Object.hasOwn(steps,e.key))return
    e.preventDefault()
    move(position+steps[e.key]);save()
  }
  function draw(renderer,scene,camera){
    if(!on){renderer.render(scene,camera);return}
    const width=view.clientWidth,height=view.clientHeight
    const cut=width*position/100
    renderer.setScissorTest(true)
    try{
      if(cut<width){
        renderer.setScissor(cut,0,width-cut,height)
        renderer.render(scene,camera)
      }
      if(cut<=0)return
      saved.length=0
      for(const ob of parts){
        const full=outside(ob)
        if(ob.visible!==full){saved.push([ob,'visible',ob.visible]);ob.visible=full}
        if(full&&ob._guide)ob.traverse(m=>{
          if(m._solid){saved.push([m,'material',m.material]);m.material=m._solid}
        })
      }
      for(const pin of markers)if(pin.visible){
        saved.push([pin,'visible',true]);pin.visible=false
      }
      // Keep joint indicators only in the inspected half of the image.
      axes(false)
      renderer.setScissor(0,0,cut,height)
      renderer.render(scene,camera)
    }finally{
      for(const [object,k,original] of saved)object[k]=original
      saved.length=0
      axes(true)
      renderer.setScissorTest(false)
    }
  }
  return {set,draw,get active(){return on},get position(){return position},
    isOutfit(x){return on&&(x-view.getBoundingClientRect().x)*100<position*view.clientWidth}}
}
