// Three.js studio for the new jointed cast. Bind-space fibres and the crease
// shadows are evaluated on each real mesh in the current pose.
const touched=new WeakSet()
function finishPortrait(m){
  if(touched.has(m))return
  touched.add(m)
  const name=m.name
  const hair=/Auburn curls|Walnut curl|Coffee undercoat/.test(name)
  const skin=/Peaches|Eyelids|Warm bisque|Ear folds/.test(name)
  const knit=/stockings|Pressed tweed|Unbleached/.test(name)
  const fur=/Ivory undercoat|undercoat.*white|Fine guard hair/i.test(name)&&!hair
  const iris=/Pupil|Hazel rim|Amber iris|Chestnut iris/.test(name)
  let changes=''
  const modifier=hair?'outgoingLight*=vec3(.891,.965,1.08);':
    skin?'outgoingLight*=vec3(1.046,1.079,1.112);':
    iris?'outgoingLight*=.662;':
    /Merlot hopsack|Pressed merlot/.test(name)?'outgoingLight*=vec3(1.39,1.33,1.36);':
    /Pressed tweed/.test(name)?'outgoingLight*=vec3(1.16,1.12,1.09);':
    /Donegal|selvedge/.test(name)?'outgoingLight*=vec3(.96,1.053,1.055);':
    /Ivory linen|Dove cotton/.test(name)?'outgoingLight*=vec3(1.07,1.102,1.134);':''
  if(hair)changes='float swirl=cos(.041*bPoint.y+.031*bPoint.x+.037*bPoint.z);float k=bPoint.x*.73+bPoint.z*.53+3.1*swirl+knot*.31;float band=cos(4.14*k+1.63*swirl);float strand=sin(k*.59+swirl*1.1);outgoingLight*=max(.41,1.0+.342*knot+.13*strand+.213*band*(1.-smoothstep(.21,1.56,fwidth(k))));'
  if(knit||skin||fur)changes='outgoingLight*=1.0+'+(skin?'.102':knit?'.28':'.219')+'*knot;'
  if(!changes&&!modifier)return
  const previous=m.onBeforeCompile
  const key=m.customProgramCacheKey()
  m.customProgramCacheKey=()=>key+'-plate-01'+modifier+changes
  m.onBeforeCompile=function(shader,renderer){
    previous.call(this,shader,renderer)
    if(changes){
      shader.vertexShader='varying vec3 bPoint;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbPoint=position/.00175;')
      shader.fragmentShader='varying vec3 bPoint;\n'+shader.fragmentShader
      shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',[
        '{vec3 kHash=fract(floor(bPoint*1.16)*vec3(.1683,.1727,.213));',
        'kHash+=dot(kHash,kHash.zxy+31.491);',
        'float knot=fract((kHash.x+kHash.z)*kHash.y)-.5;',
        changes,'}','#include <opaque_fragment>'].join('\n'))
    }
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',modifier+'\n#include <opaque_fragment>')
  }
}

export function portraitStudio(scene,renderer) {
  const canvas=renderer.domElement
  const [key,fill,rim]=scene.children.filter(x=>x.isDirectionalLight)
  const hemi=scene.children.find(x=>x.isHemisphereLight)
  const paper=canvas.style.background
  let grain=''
  function card(){
    if(grain)return grain
    const tile=document.createElement('canvas')
    tile.width=tile.height=192
    const ctx=tile.getContext('2d')
    if(!ctx)return ''
    const data=ctx.createImageData(192,192)
    let seed=3617
    for(let i=0;i<data.data.length;i+=4){
      seed=(Math.imul(seed,1664525)+1013904223)>>>0
      const x=(seed>>>8)&255
      data.data[i]=data.data[i+1]=data.data[i+2]=x
      data.data[i+3]=5
    }
    ctx.putImageData(data,0,0)
    return grain='url('+tile.toDataURL()+'),'
  }
  const soft=key.shadow
  Object.assign(soft.camera,{left:-.87,right:.87,bottom:-.87,top:.87,near:3.1,far:7.6})
  soft.camera.updateProjectionMatrix()
  const edge=canvas.parentElement.clientWidth<540?896:1280
  soft.mapSize.set(edge,edge)
  // A camera orbit leaves all light-space positions unchanged.
  soft.autoUpdate=false
  soft.bias=-.00015
  soft.normalBias=.0014
  soft.intensity=.78
  soft.radius=6.9
  scene.add(key.target)
  function relight(models,studio){
    renderer.shadowMap.enabled=key.castShadow=studio
    soft.needsUpdate=studio
    if(studio){
      scene.environmentIntensity=.773
      renderer.toneMappingExposure=1.057
      hemi.intensity=.904
      key.position.set(3.21,3.98,2.4);key.target.position.y=.43
      key.color.setHex(0xffefdf);key.intensity=2.582
      fill.position.set(-2.87,1.22,2.9);fill.intensity=.449
      rim.position.set(1.11,2.03,-1.62);rim.intensity=3.12
      canvas.style.background=card()+'linear-gradient(180deg,transparent 70%,#deccbc6f 93%,#e4d1c48c),radial-gradient(ellipse at 61% 45%,#ddcbbc 0%,#d1bdac 54%,#c2af9e 100%)'
    }else{
      scene.environmentIntensity=.8
      renderer.toneMappingExposure=1.02
      hemi.intensity=.81
      key.position.set(4,6,6);key.target.position.y=0
      key.color.setHex(0xffeee0);key.intensity=1.96
      fill.position.set(-4,3,2);fill.intensity=.61
      rim.position.set(3,5,-4);rim.intensity=2.14
      canvas.style.background=paper
      return
    }
    for(const m of models)m.stand.traverse(o=>{
      if(!o.isMesh||o.material?.transparent||o.material?.isMeshBasicMaterial)return
      o.receiveShadow=true
      o.castShadow=!/filament|White silk|glass|[Ff]ibre|Window light/i.test(o.material.name)
      finishPortrait(o.material)
    })
  }
  return {relight,pose(){soft.needsUpdate=true},dispose(){soft.dispose()}}
}
