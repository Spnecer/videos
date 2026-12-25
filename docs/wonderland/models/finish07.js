// Apply once per GLTF material, immediately after finishSurface(mesh).
// Restricted to the new fitted editions so older saved views keep their lighting.
const treated = new WeakSet()

export function finish07(mesh) {
  const m = mesh.material
  if (!mesh.isMesh || !m?.isMeshStandardMaterial || treated.has(m)) return
  treated.add(m)
  const name = m.name
  let lighting = '', thread = 1, silk = false
  if (/Ivory undercoat/.test(name)) {
    lighting = 'outgoingLight = outgoingLight * vec3(.55,.55,.57) + diffuseColor.rgb * vec3(.13,.12,.12);'
  } else if (/Ivory filaments|Fibre • Down|guard hair/.test(name)) {
    // Blend the fringe once, including its back faces, to soften the bright
    // sub-pixel flecks where the strands cross the shadow side of the coat.
    m.transparent = true
    m.depthWrite = false
    m.forceSinglePass = true
    m.opacity = .55
    lighting = 'outgoingLight = outgoingLight * .14 + diffuseColor.rgb * vec3(.49,.50,.53);'
  } else if (/Deep pink/.test(name)) {
    lighting = 'outgoingLight *= vec3(.60,.60,.66);'
  } else if (/White silk/.test(name)) {
    silk = true
    lighting = 'outgoingLight = diffuseColor.rgb * .90;'
  } else if (/Peaches and cream|Eyelids|Warm bisque|Ear folds|Rose lip|Apricot lip/.test(name)) {
    // Keep baked complexion and any vertex occlusion in both lighting terms.
    lighting = 'outgoingLight = outgoingLight * .56 + diffuseColor.rgb * vec3(.50,.52,.56);'
  } else if (/Speckles|Contour/.test(name)) {
    lighting = 'outgoingLight = outgoingLight * .45 + diffuseColor.rgb * .64;'
  } else if (/Auburn|Walnut curl|Copper filament|Coffee undercoat/.test(name)) {
    lighting = 'outgoingLight = outgoingLight * vec3(.77,.74,.85) + diffuseColor.rgb * .14;'
  } else if (m.userData.weave === 1 || m.userData.weave === 2) {
    thread = .46
    lighting = m.userData.weave === 1
      ? 'outgoingLight *= vec3(1.38,1.16,1.09) * (.99 + .34 * normal.x);'
      : 'outgoingLight *= vec3(1.08,1.31,1.28) * (1.01 + .26 * normal.x);'
  } else if (/Ivory linen|Dove cotton|Oat rib knit|W • Linen/.test(name)) {
    lighting = 'outgoingLight *= vec3(.92,.97,1.05);'
  } else return
  const previous = m.onBeforeCompile
  const key = m.customProgramCacheKey()
  m.customProgramCacheKey = () => 'finish07-' + key + thread + lighting
  m.onBeforeCompile = function(shader,renderer) {
    previous.call(this,shader,renderer)
    if (silk) {
      // The whiskers have a ~0.19 mm radius at their roots, less than one
      // raster sample at gallery scale. Give them a 0.24 mm shader outset.
      shader.vertexShader = shader.vertexShader.replace('#include <begin_vertex>',
        '#include <begin_vertex>\ntransformed += normal * .00024;')
    }
    if (thread < 1) {
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <color_fragment>', '#include <color_fragment>\nvec3 plainYarn = diffuseColor.rgb;')
        .replace('#include <alphamap_fragment>', 'diffuseColor.rgb = mix(plainYarn, diffuseColor.rgb, '+thread+');\n#include <alphamap_fragment>')
    }
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>',lighting+'\n#include <opaque_fragment>')
  }
}
