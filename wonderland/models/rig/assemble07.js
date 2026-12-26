// Browser and Node. Supply one complete Wonderland 07 actor as an ArrayBuffer.
// Names are exact extras.piece strings. Null selects all relevant clips, [] none.
const GLB = 0x46546c67, JSON_CHUNK = 0x4e4f534a, BIN = 0x004e4942
const align = n => 4 * Math.ceil(n / 4)

function read(buffer) {
  if (!(buffer instanceof ArrayBuffer)) throw new TypeError('Expected an ArrayBuffer containing one actor GLB')
  const view = new DataView(buffer)
  const u32 = n => view.getUint32(n, true)
  if (buffer.byteLength < 28 || u32(0) !== GLB || u32(4) !== 2 ||
      u32(8) !== buffer.byteLength || u32(16) !== JSON_CHUNK) throw Error('Invalid GLB 2.0 header')
  const start = 28 + u32(12)
  if (start > buffer.byteLength || u32(start-4) !== BIN || start + u32(start-8) !== buffer.byteLength)
    throw Error('Expected one embedded binary chunk')
  const g = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, u32(12))))
  if (g.buffers?.length !== 1 || g.buffers[0].uri || g.skins?.length !== 1 ||
      g.images?.length || g.extensionsRequired?.length) throw Error('Expected a self-contained Wonderland 07 actor')
  return {g, start}
}

function write(g, blocks, size) {
  g.buffers[0].byteLength = size
  const json = new TextEncoder().encode(JSON.stringify(g))
  const start = 28 + align(json.length)
  const result = new ArrayBuffer(start + size)
  const bytes = new Uint8Array(result), view = new DataView(result)
  const put = (at, v) => view.setUint32(at, v, true)
  put(0, GLB); put(4, 2); put(8, result.byteLength)
  put(12, align(json.length)); put(16, JSON_CHUNK)
  bytes.set(json, 20)
  bytes.fill(32, 20 + json.length, start - 8)
  put(start - 8, size); put(start - 4, BIN)
  for (const [offset, block] of blocks) bytes.set(block, start + offset)
  return result
}

// Each referenced record is copied once, even when multiple pieces, channels
// or clips share it. The source JSON is private to this operation.
function compact(input, output, prepare = entry => entry) {
  const remap = new Map()
  return index => {
    if (!remap.has(index)) {
      if (!input[index]) throw Error('Missing GLB record at index '+index)
      remap.set(index, output.length)
      output.push(prepare(input[index]))
    }
    return remap.get(index)
  }
}

export function assemble07(buffer, names, clips = null, animate = null) {
  if (!Array.isArray(names) || !names.length) throw Error('Select at least one piece')
  if (clips !== null && !Array.isArray(clips)) throw new TypeError('Expected clip names or null')
  const {g, start} = read(buffer)
  const pieces = new Set(names), motions = clips === null ? null : new Set(clips)
  const available = new Set(g.nodes.filter(n => n.mesh !== undefined).map(n => n.extras?.piece))
  for (const name of pieces) if (typeof name !== 'string' || !available.has(name)) throw Error('Unknown piece: '+name)
  if (motions) for (const name of motions) if (!g.animations?.some(a => a.name === name)) throw Error('Unknown clip: '+name)

  const parents = new Map(), nodes = [], nodeIds = new Map(), active = new Set()
  g.nodes.forEach((n, i) => {
    for (const c of n.children || []) parents.set(c, i)
    if (n.mesh !== undefined && !pieces.has(n.extras?.piece)) return
    nodeIds.set(i, nodes.length)
    nodes.push(n)
  })
  const id = i => {
    if (!nodeIds.has(i)) throw Error('Missing rig parent or joint')
    return nodeIds.get(i)
  }
  const children = ids => ids.filter(i => nodeIds.has(i)).map(id)
  function affect(i) {
    while (i !== undefined && !active.has(i)) {
      active.add(i)
      i = parents.get(i)
    }
  }

  // Keep the entire joint palette in its original order, so JOINTS_0 and
  // inverse binds remain exact. Only animate influences with positive weights.
  const skin = g.skins[0], used = new Uint8Array(skin.joints.length)
  function vector(index) {
    const a = g.accessors[index], v = g.bufferViews[a.bufferView]
    const Type = {5121:Uint8Array, 5123:Uint16Array, 5126:Float32Array}[a.componentType]
    if (!Type || v.byteStride || a.sparse || a.type !== 'VEC4') throw Error('Unsupported skin layout')
    return new Type(buffer, start+(v.byteOffset || 0)+(a.byteOffset || 0), 4*a.count)
  }
  if (!motions || motions.size) {
    for (const i of nodeIds.keys()) {
      const n = g.nodes[i]
      if (n.mesh === undefined) continue
      affect(i)
      if (n.skin === undefined) continue
      for (const p of g.meshes[n.mesh].primitives) {
        const j = vector(p.attributes.JOINTS_0), w = vector(p.attributes.WEIGHTS_0)
        for (let k=0; k<w.length; ++k) if (w[k] > 0) used[j[k]] = 1
      }
    }
    used.forEach((on, k) => { if (on) affect(skin.joints[k]) })
  }

  const output = {...g, nodes, meshes:[], materials:[], accessors:[], bufferViews:[], animations:[]}
  const blocks = []
  let size = 0
  const retainView = compact(g.bufferViews, output.bufferViews, v => {
    const block = new Uint8Array(buffer, start + (v.byteOffset || 0), v.byteLength)
    blocks.push([size, block])
    v.byteOffset = size
    size += align(block.length)
    return v
  })
  const retain = compact(g.accessors, output.accessors, a => {
    if (a.sparse) throw Error('Unsupported sparse accessor')
    a.bufferView = retainView(a.bufferView)
    return a
  })
  const material = compact(g.materials, output.materials)
  const attributes = attrs => {
    for (const k of Object.keys(attrs)) attrs[k] = retain(attrs[k])
  }
  const mesh = compact(g.meshes, output.meshes, m => {
    for (const p of m.primitives) {
      attributes(p.attributes)
      for (const target of p.targets || []) attributes(target)
      if (p.indices !== undefined) p.indices = retain(p.indices)
      if (p.material !== undefined) p.material = material(p.material)
    }
    return m
  })
  for (const s of g.scenes) s.nodes = children(s.nodes)
  skin.joints = skin.joints.map(id)
  if (skin.skeleton !== undefined) skin.skeleton = id(skin.skeleton)
  skin.inverseBindMatrices = retain(skin.inverseBindMatrices)
  for (const n of nodes) {
    if (n.mesh !== undefined) n.mesh = mesh(n.mesh)
    if (n.children) {
      n.children = children(n.children)
      if (!n.children.length) delete n.children
    }
  }
  for (const a of g.animations || []) {
    if (motions && !motions.has(a.name)) continue
    const channels = [], samplers = []
    // Link motion can have many more keys than the rest of the same clip.
    // Preserve each sampler's own input, output and interpolation.
    const sampler = compact(a.samplers, samplers, s => ({...s, input:retain(s.input), output:retain(s.output)}))
    for (const c of a.channels) {
      if (!active.has(c.target.node)) continue
      channels.push({...c, sampler:sampler(c.sampler), target:{...c.target, node:id(c.target.node)}})
    }
    if (channels.length) output.animations.push({...a, channels, samplers})
  }
  // A motion captured on this rig can append tracks in place, avoiding
  // a second copy of the complete mesh and its weight table.
  if (animate) animate(output,(data,dims)=>{
    const view = output.bufferViews.length
    const block = new Uint8Array(data.buffer,data.byteOffset,data.byteLength)
    blocks.push([size,block])
    output.bufferViews.push({buffer:0,byteOffset:size,byteLength:block.length})
    size += align(block.length)
    const acc = {bufferView:view,componentType:5126,count:data.length/dims,type:({1:'SCALAR',3:'VEC3',4:'VEC4'})[dims]}
    if (dims===1){acc.min=[data[0]];acc.max=[data.at(-1)]}
    return output.accessors.push(acc)-1
  })
  if (!output.animations.length) delete output.animations
  return write(output, blocks, size)
}
