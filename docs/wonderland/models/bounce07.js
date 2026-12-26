// Approximate the warm bounce of the Blender sweep in the lower-cost
// viewer. Masks use the original mesh positions, so they follow the
// performance and work for front, back and freely rotated views.
const finished=new WeakSet()
function bounce(material){
  if(finished.has(material))return
  finished.add(material)
  const name=material.name
  const filter=/Ivory undercoat .*Face|Ivory filaments/.test(name)?'ruff':
    /Ivory undercoat|Fine guard hair|Oat guard hair|Fibre • Down/.test(name)?'fleece':
    /Deep pink|Warm petal/.test(name)?'ears':
    /Ivory linen|Dove cotton/.test(name)?'shirt':
    /Honey brocade|Fawn thread|Damask trim|Soutache/.test(name)?'waistcoat':
    /Merlot hopsack|Pressed merlot/.test(name)?'wine':
    /Donegal tweed|selvedge|Pressed tweed/.test(name)?'skirt':
    /Coffee undercoat|Auburn curls|Walnut curl|Auburn filaments|Copper filament/.test(name)?'hair':
    /Waxed umber leather|Cordovan quarter/.test(name)?'leather':
    /Peaches and cream|Ear folds|Warm bisque/.test(name)?'porcelain':
    /Buffed toe/.test(name)?'cap':''
  if(!filter)return
  const pass={
    ruff:[
      'float ear=smoothstep(220.,500.,p.y);',
      'float muzzle=smoothstep(39.,92.,p.z)*(1.-ear);',
      'float glow=1.295+.425*muzzle-.16*ear;',
      'outgoingLight*=glow*vec3(1.0,1.015,1.02);',
      'outgoingLight+=diffuseColor.rgb*(.073+.121*muzzle)*vec3(.994,1.048,1.136);'
    ],
    fleece:[
      'float blend=smoothstep(26.,86.,p.y);',
      'outgoingLight*=mix(vec3(.89,.934,.957),vec3(1.221,1.171,1.084),blend);',
      'outgoingLight+=diffuseColor.rgb*(.052*blend);'
    ],
    ears:['outgoingLight=outgoingLight*vec3(1.20,1.086,.976)+diffuseColor.rgb*.017;'],
    shirt:[
      'float roll=smoothstep(51.,89.,abs(p.x));',
      'outgoingLight*=mix(vec3(1.058,1.092,1.183),vec3(1.354,1.331,1.368),roll);',
      'outgoingLight+=vec3(.006,.008,.009)+diffuseColor.rgb*(.039*roll);'
    ],
    waistcoat:['outgoingLight=outgoingLight*vec3(1.666,1.713,1.711)+diffuseColor.rgb*vec3(.022,.031,.048);'],
    wine:['outgoingLight*=vec3(.902,.983,.937);'],
    skirt:['outgoingLight*=vec3(1.153,1.142,1.063);'],
    hair:[
      'float top=smoothstep(-38.,43.,p.y)*(1.-smoothstep(134.,370.,p.y))+smoothstep(710.,807.,p.y);',
      'outgoingLight*=mix(vec3(1.042,1.014,.935),vec3(1.154,1.081,.87),clamp(top,0.,1.));'
    ],
    porcelain:['outgoingLight*=vec3(1.035,1.032,1.12);'],
    leather:['outgoingLight*=vec3(.91,.891,.922);'],
    cap:['outgoingLight*=vec3(.85,.862,.866);']
  }[filter].join('\n')
  const decl='varying vec3 neutralPoint;\n'
  const original=material.onBeforeCompile,key=material.customProgramCacheKey()
  material.customProgramCacheKey=()=>key+'-bounce1-'+filter
  material.onBeforeCompile=function(shader,renderer){
    original.call(this,shader,renderer)
    shader.vertexShader=decl+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nneutralPoint=position/.00175;')
    shader.fragmentShader=decl+shader.fragmentShader.replace('#include <opaque_fragment>',
      '{ vec3 p=neutralPoint;\n'+pass+'\n}\n#include <opaque_fragment>')
  }
  material.needsUpdate=true
}
export function reflectedLight(model){
  model.stand.traverse(o=>{
    if(o.isMesh&&o.material?.isMeshStandardMaterial&&!o.material.transparent)bounce(o.material)
  })
}
