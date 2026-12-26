// Small fur and fibre finishes for the articulated portrait. The same
// viewer can still switch back to a preceding light study.
import {portraitStudio} from './portrait07.js'

// The studio finishes are evaluated in the undeformed coordinates of each
// vertex. Close thread detail filters out as the viewer zooms away.
const finished=new WeakSet()
export function fitMaterial(m){
  if(finished.has(m)||!m.isMeshStandardMaterial)return
  finished.add(m)
  const name=m.name
  const shade=/Ivory undercoat|Deep pink|Warm petal/.test(name)?'down':
      /Auburn curls|Walnut curl|Coffee undercoat/.test(name)?'curls':
      /Peaches and cream|Eyelids|Warm bisque|Ear folds/.test(name)?'face':
      /Merlot hopsack|Pressed merlot|Donegal tweed|selvedge/.test(name)?'wool':
      /Honey brocade|Fawn thread|Silk cravat/.test(name)?'silk':''
  const gain=/Copper brow/.test(name)?'1.18,1.196,1.258':
    /Ivory undercoat .*Face/.test(name)?'1.003,.99,.974':
    /Ivory undercoat/.test(name)?'.898,.863,.868':
    /Deep pink/.test(name)?'1.18,1.31,1.34':
    /Shell white/.test(name)?'1.247,1.288,1.223':
    /Amber iris|Chestnut iris|Hazel rim/.test(name)?'1.646,1.688,1.55':
    /Speckles/.test(name)?'1.263,1.338,1.414':
    /Merlot hopsack|Pressed merlot/.test(name)?'1.061,1.071,1.082':
    /Donegal tweed|selvedge/.test(name)?'1.11,1.116,1.163':
    /Bronze|Old gold|Chased rim|Worn brass/.test(name)?'1.04,1.024,1.001':
    /Gilt|Warm vermeil/.test(name)?'.933,.981,.991':
    /Auburn|Walnut curl|Coffee undercoat/.test(name)?'1.146,1.174,1.232':
    /Oat rib knit|Ivory linen|Linen|Dove cotton/.test(name)?'1.116,1.102,1.097':
    /Unbleached stockings/.test(name)?'1.203,1.237,1.294':''
  if(/Amber iris|Chestnut iris/.test(name)){
    m.emissive.setRGB(.074,.029,.012)
    m.emissiveIntensity=.9
  }
  if(!gain&&!shade)return
  const previous=m.onBeforeCompile,key=m.customProgramCacheKey()
  m.customProgramCacheKey=()=>key+'-press-a-'+shade+gain
  m.onBeforeCompile=function(shader,renderer){
    previous.call(this,shader,renderer)
    let brush=''
    if(shade){
      const decl='varying vec3 fitPoint;\n'
      shader.vertexShader=decl+shader.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\nfitPoint=position/.00175;')
      shader.fragmentShader=decl+shader.fragmentShader
      const strokes={
        face:[
          'outgoingLight=outgoingLight*vec3(1.055,1.093,1.14)+diffuseColor.rgb*vec3(.039,.042,.053);',
          'outgoingLight*=1.0+.087*lint;'
        ],
        wool:[
          'outgoingLight*=1.0+.277*lint;',
          'outgoingLight+=vec3(.012,.009,.007)*pow(offAxis,2.1);'
        ],
        silk:['outgoingLight*=1.066+.203*lint;'],
        curls:[
          'float wave=sin(.047*fitPoint.x+.032*fitPoint.y+.044*fitPoint.z);',
          'float a=sin(.32*fitPoint.x+.29*fitPoint.z+wave*1.93+.055*fitPoint.y);',
          'outgoingLight*=1.0+.123*a+.128*lint;',
          'outgoingLight+=vec3(.015,.006,.003)*pow(offAxis,1.9);'
        ],
        down:[
          'vec3 v=fitPoint;',
          'float sweep=.54*sin(.36*v.x-.011*v.y+.076*v.z)+.68*sin(.13*v.z+.125*v.y);',
          'float phase=v.x*.936+v.y*.113+v.z*.675+sweep;',
          'vec3 brushPoint=vec3(phase,.16*v.y-.19*v.z,v.z*.876-.18*v.x)*1.127;',
          'vec3 cell=floor(brushPoint);',
          'vec3 comb=fract(cell*vec3(.1031,.1717,.1269));',
          'comb+=dot(comb,comb.yzx+33.33);',
          'float h=fract((comb.x+comb.y)*comb.z)-.5;',
          'float small=1.0-smoothstep(.72,2.4,fwidth(phase));',
          'outgoingLight*=max(.34,1.0+.32*h*(.58+.42*small)+.11*lint+.123*cos(phase*4.74+h*1.723)*small);',
          'outgoingLight+=pow(offAxis,2.4)*vec3(.032,.024,.021);'
        ]
      }
      brush=[
        'vec3 hashFit=fract(floor(fitPoint*1.179)*vec3(.1761,.1272,.223));',
        'hashFit+=dot(hashFit,hashFit.zxy+24.791);',
        'float lint=fract((hashFit.x+hashFit.z)*hashFit.y)-.5;',
        'float offAxis=1.0-clamp(dot(normal,normalize(vViewPosition)),0.0,1.0);',
        ...strokes[shade]
      ].join('\n')
    }
    const tone=gain?'outgoingLight*=vec3('+gain+');':''
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',
      '{\n'+brush+'\n'+tone+'\n}\n#include <opaque_fragment>')
  }
}

export function printRoom(scene,renderer){
  const legacy=portraitStudio(scene,renderer)
  const [key,fill,rim]=scene.children.filter(x=>x.isDirectionalLight)
  const hemi=scene.children.find(x=>x.isHemisphereLight)
  const original=key.shadow.radius,shadowStrength=key.shadow.intensity
  return {
    ...legacy,
    relight(models,studio){
      key.shadow.radius=original
      key.shadow.intensity=shadowStrength
      legacy.relight(models,studio)
      if(!studio||!models.every(m=>m.fine))return
      renderer.toneMappingExposure=1.055
      key.shadow.radius=8.6
      key.shadow.intensity=.63
      key.color.setHex(0xfff0e2)
      key.intensity=2.31
      fill.intensity=.561
      hemi.intensity=.844
      rim.intensity=3.3
      for(const model of models)model.stand.traverse(o=>{
        if(o.isMesh&&!o.material?.transparent&&o.material?.isMeshStandardMaterial)fitMaterial(o.material)
      })
    }
  }
}
