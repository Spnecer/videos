// Install after assemble() and before display(). Replaces the two fixed
// contact patches. The viewer still owns the plane, map and broad shadow.
export function trackFootShadows(T, model, rabbit, plane, shadowMaterial) {
  const {pivot, begin, animate, dispose} = model
  const joints = []
  pivot.traverse(o => {
    if (o.isBone && /^Foot\.[RL]$/.test(o.userData.joint)) joints.push(o)
  })
  if (joints.length !== 2) return

  // Two support points per foot in the bind pose, in metres relative to
  // the ankle. Rabbit has a longer paw and a lower ankle than Alice's boot.
  const sole = rabbit ? .06688 : .07875
  const length = rabbit ? .136 : .111
  const feet = joints.map(joint => {
    const patch = new T.Mesh(plane, shadowMaterial.clone())
    patch.material.color.setHex(0x251206)
    patch.rotation.set(-Math.PI/2, 0, 0, 'YXZ')
    pivot.add(patch)
    return {joint,patch}
  })
  model.contacts.length = 0
  const heel = new T.Vector3(), toe = new T.Vector3()
  const local = pivot.matrixWorld.clone()
  function update() {
    for (const {joint,patch} of feet) {
      // Only refresh the joint's ancestor chain. In pivot space the floor
      // stays at y = 0, including during side views and camera movement.
      joint.updateWorldMatrix(true, false)
      local.copy(pivot.matrixWorld).invert().multiply(joint.matrixWorld)
      heel.set(0, -sole, 0).applyMatrix4(local)
      toe.set(0, -sole, length).applyMatrix4(local)
      const lift = Math.max(0, Math.min(heel.y, toe.y))
      const falloff = 1 / (1 + (lift / .018) ** 2)
      const spread = 1 + .68 * (1 - falloff)
      const weight = Math.max(.18, Math.min(.85, .55 + 4*(heel.y - toe.y)))
      patch.position.lerpVectors(heel, toe, weight)
      patch.position.y = -.0006
      patch.rotation.y = Math.atan2(toe.x - heel.x, toe.z - heel.z)
      patch.scale.set((rabbit ? .25 : .22)*spread, (rabbit ? .41 : .375)*spread, 1)
      patch.material.opacity = .98 * falloff
      patch.visible = falloff > .02
    }
  }
  model.begin = clip => { begin(clip); update() }
  model.animate = (mode,t) => { animate(mode,t); update() }
  model.dispose = () => {
    for (const {patch} of feet) {
      pivot.remove(patch)
      patch.material.dispose()
    }
    dispose()
  }
}
