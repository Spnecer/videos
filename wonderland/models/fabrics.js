// Bind-space yarn and fleck patterns. The fibres travel with the original
// cloth and do not require texture downloads, UVs or per-frame CPU updates.
export function finishSurface(m){
  if(!m.isMesh)return
  if(m.isSkinnedMesh)m.frustumCulled=false
  const mat=m.material
  if(!mat||mat.userData.weave)return
  if(mat.name.includes('Oat rib knit'))mat.color.setRGB(.247,.34,.336)
  const kind=/Donegal|selvedge/.test(mat.name)?1:/hopsack|merlot/.test(mat.name)?2:
    /linen|cotton|stockings|knit|Linen/.test(mat.name)?3:/brocade/.test(mat.name)?4:
    /undercoat|Fibre • Down|guard hair/.test(mat.name)?5:0
  if(!kind)return
  mat.userData.weave=kind
  mat.customProgramCacheKey=()=> 'loom-'+kind
  mat.onBeforeCompile=shader=>{
    const decl='varying vec3 bindPoint;\n'
    shader.vertexShader=decl+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nbindPoint = position/.00175;')
    shader.fragmentShader=decl+shader.fragmentShader.replace('#include <color_fragment>',
       '#include <color_fragment>\n'+weave(kind))
  }
}
function weave(k){
  const pale=k===3||k===5
  const tweed=k===1||k===2
  return '{\n'+[
    'vec3 p=bindPoint;',
    'vec2 uv=vec2(p.x+.62*p.z+.23*p.y,p.y-.17*p.x+.17*p.z);',
    'vec2 cell=floor(uv*.78);',
    'vec3 h=fract(cell.xyx*vec3(.1031,.1030,.0973));',
    'h+=dot(h,h.yzx+33.33);',
    'float grain=fract((h.x+h.y)*h.z);',
    'vec2 phase=uv*'+(tweed?'1.59':k===5?'3.52':'2.21')+';',
    'vec2 bands=sin(phase);',
    'float visible=1.0-smoothstep(1.6,6.8,length(fwidth(phase)));',
    'float warp=(bands.x*bands.y*.61+.38*bands.x+.21*bands.y)*visible;',
    'diffuseColor.rgb*=max(.41,1.0+'+(pale?'.067':'.208')+'*warp+'+(pale?'.17':'.5')+'*(grain-.5));',
    tweed?'diffuseColor.rgb+=step(.932,grain)*vec3(.055,.058,.032)*(.46+.54*visible);':'',
    k===4?'diffuseColor.rgb*=1.02+.11*cos(.82*p.x)*sin(.59*p.y);':'',
  ].join('\n')+'\n}'
}
