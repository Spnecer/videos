// Calibrate the cloth, fur and glass to the same diffuse sweep as the native cast.
// Inlay and thread values are attached to the materials and travel with the rig.
const corrected=new WeakSet()
const scaleByName=[
 [/^Shell white • rabbit/,'1.05,1.08,1.12','.012,.014,.017'],
 [/^Shell white/,'1.066,1.044,1.021','.024,.021,.019'],
 [/^Blossom/,'1.244,1.355,1.331','.053,.039,.037'],
 [/^Muzzle crease|^Lower cheek/,'1.39,1.32,1.34','.038,.021,.014'],
 [/^Ear folds|^Warm bisque/,'1.05,1.,.959','.0,.0,.0'],
 [/^Amber iris|^Chestnut iris/,'1.24,1.083,1.13','.003,.001,.0009'],
 [/^Gilt/,'1.088,1.03,1.058','.004,.002,.001'],
 [/^Polished gold|^Old gold|^Warm vermeil/,'1.17,1.121,1.121','.011,.004,.0011'],
 [/^Unbleached stockings/,'.832,.794,.751','.001,.001,.001'],
 [/^Linen|^Oat rib knit|^Two-tone standing collar/,'.992,1.02,1.043','.012,.009,.007'],
 [/^Window light/,'1.24,1.26,1.29','.082,.085,.081'],
 [/^Speckles|^Deep speckles/,'1.042,1.05,1.054','.022,.018,.012'],
 [/^Peaches and cream|^Eyelids/,'1.026,.981,.957','.003,.001,.001'],
 [/^Rose lip|^Apricot lip|^Parted lips/,'1.21,1.208,1.24','.022,.009,.005'],
 [/^Auburn curls|^Walnut curl|^Coffee undercoat|^Copper filament|^Auburn filaments/,'1.069,.932,.795','.002,.001,.0002'],
 [/^Pressed tweed|^Folded selvedge|^Petrol Donegal/,'1.019,1.02,1.009','.001,.001,.001'],
 [/^Ivory linen|^Dove cotton/,'1.032,1.03,1.033','.009,.007,.006'],
 [/^Warm petal|^Deep pink/,'.965,.896,.801','.0,.0,.0'],
 [/^Ivory undercoat • Face|^Ivory filaments/,'1.048,1.054,1.069','.023,.026,.031'],
 [/^Ivory undercoat|^Fibre • Down/,'1.036,1.019,.972','.006,.005,.003'],
 [/^Merlot hopsack|^Pressed merlot/,'1.046,.946,1.019','.0018,.0006,.001'],
 [/^Merlot lining|^Silk cravat/,'1.04,1.07,1.08','.006,.003,.003'],
 [/^White silk/,'1.31,1.41,1.45','.137,.127,.114'],
 [/^Honey brocade/,'1.016,.972,.923','.006,.004,.003']
]
function dye(m,donegal=false){
  if(corrected.has(m))return
  const name=m.name.split(' | ').at(-1).replace(/^W • /,'')
  const t=scaleByName.find(([re])=>re.test(name))
  if(!t)return
  corrected.add(m)
  const [,gain,fill]=donegal&&/^Merlot hopsack|^Pressed merlot/.test(name)
    ?[null,t[1],'.0078,.0043,.00282']
    :donegal&&/^Honey brocade/.test(name)?[null,'.975,.958,.937','.005,.004,.003']:t
  const filter=/^Auburn curls|^Walnut curl|^Coffee undercoat|^Copper filament|^Auburn filaments/.test(name)?'locks':
    /^Ear folds/.test(name)?'ear':/^Peaches and cream|^Eyelids/.test(name)?'face':
    /^Warm bisque/.test(name)?'neck':/^Ivory undercoat • Face/.test(name)?'ruff':
    /^Pressed tweed/.test(name)?'belt':''
  const finish={
    locks:'float crown=smoothstep(696.,817.,v.y);float low=1.-smoothstep(33.,84.,abs(v.x));outgoingLight*=.885+.417*crown-.286*low*(1.-crown);',
    ear:'outgoingLight*=vec3(.795,.648,.495);',
    face:'float lobe=(1.-smoothstep(47.,61.,v.y))*smoothstep(27.,48.,abs(v.x));outgoingLight*=mix(vec3(1.),vec3(.685,.522,.434),lobe);',
    neck:'float throat=smoothstep(653.,696.,v.y);outgoingLight*=mix(vec3(1.),vec3(1.038,.947,.795),throat);',
    ruff:'float top=smoothstep(-5.,58.,v.y)*(1.-smoothstep(195.,365.,v.y));outgoingLight*=1.+.192*top;',
    belt:'outgoingLight*=1.396;'
  }[filter]
  const old=m.onBeforeCompile,key=m.customProgramCacheKey()
  m.customProgramCacheKey=()=>key+'-tint-'+gain+'-'+fill+filter
  m.onBeforeCompile=function(shader,renderer){
    old.call(this,shader,renderer)
    if(finish){
      const decl='varying vec3 studioPoint;\n'
      shader.vertexShader=decl+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nstudioPoint=position/.00175;')
      shader.fragmentShader=decl+shader.fragmentShader
    }
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',
      'outgoingLight=outgoingLight*vec3('+gain+')+vec3('+fill+');\n'+(finish?'{ vec3 v=studioPoint;'+finish+'}\n':'')+'#include <opaque_fragment>')
  }
  m.needsUpdate=true
}
export function studioColour(models,scene){
  const [key,fill,rim]=scene.children.filter(x=>x.isDirectionalLight)
  key.shadow.radius=8.9
  key.shadow.intensity=.64
  key.position.set(2.98,3.71,2.28)
  key.intensity=2.22
  fill.intensity=.528
  rim.intensity=3.58
  for(const model of models)model.stand.traverse(o=>{
    if(o.isMesh&&o.material?.isMeshStandardMaterial&&!o.material.transparent)dye(o.material,model.donegal)
  })
}
