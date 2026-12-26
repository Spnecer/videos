// The studio strip is fixed in the world. The eye normal and view ray
// determine the reflection, so it travels as the actor or camera turns.
const reflected=new WeakSet()
export function windowLight(mat){
  if(reflected.has(mat)||!mat?.isMeshStandardMaterial||!mat.name.includes('Casement'))return
  reflected.add(mat)
  const before=mat.onBeforeCompile,key=mat.customProgramCacheKey()
  mat.customProgramCacheKey=()=>key+'-window01'
  mat.onBeforeCompile=function(shader,renderer){
    before.call(this,shader,renderer)
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
      {
        vec3 dir=normalize(mat3(viewMatrix)*vec3(.960,.178,.125));
        vec3 u=normalize(cross(mat3(viewMatrix)*vec3(0.,1.,0.),dir));
        vec3 v=cross(dir,u);
        vec3 r=reflect(isOrthographic ? vec3(0.,0.,-1.) : -normalize(vViewPosition),normal);
        vec2 p=vec2(dot(r,u)/.103,dot(r,v)/.063);
        float radius=length(p);
        vec2 spread=fwidth(p);
        float edge=min(3.,.34+.42*length(spread));
        float energy=min(1.,3.14159/max(.01,spread.x*spread.y));
        if(dot(r,dir)>.67){
          float lobe=1.-smoothstep(1.-edge,1.+edge,radius);
          outgoingLight+=4.2*lobe*energy*vec3(1.,.98,.91);
        }
      }
      #include <opaque_fragment>`)
  }
  mat.needsUpdate=true
}
