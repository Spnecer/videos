// Geometry extraction only. The portable studio GLBs have translation-only
// part nodes and a common metre scale. All camera and lighting work is in C++.
const fs=require('node:fs'),path=require('node:path')
const folder=process.argv[2]
const fd=fs.openSync(process.argv[3],'w')
function surface(m,actor,node) {
  const name=m.name.toLowerCase(), p=m.pbrMetallicRoughness
  if(p.metallicFactor>.55)return 5
  if(/window/.test(name))return 8
  if(process.argv[4]==='--studio07'){
    if(actor===1&&/ivory undercoat.*face/.test(name))return 11
    if(actor===1&&/ivory filaments/.test(name)&&/^(Face|Chin)$/.test(node.name))return 12
    if(actor===0&&/^Eye\.[LR]$/.test(node.name))return 13
    if(actor===0&&/alice.*(peaches|eyelid|speckles)/.test(name))return 14
  }
  if(process.argv[4]==='--studio07'&&/ivory filaments|fibre • down/.test(name))return 7
  if(/iris|pupil|limbal|sclera|cream$|tea$/.test(name)&&!name.includes('peaches'))return 6
  if(/coffee|auburn|walnut curl|filament/.test(name))return 2
  if(/ivory undercoat|winter white|cream glove/.test(name))return 7
  if(/mallow.*(peach|deep pink|rose down)/.test(name))return 9
  if(/alice.*(peaches|porcelain|freckles|ruddy|eyelid|rose lip|apricot)/.test(name))return 1
  if(/donegal|selvedge/.test(name))return 4
  if(/merlot|brocade|damask|piping|linen|cotton|stockings|cravat/.test(name))return 3
  if(/umber leather|cordovan|sole leather/.test(name))return 10
  return 0
}
function read(filename,actor) {
  const b=fs.readFileSync(path.join(folder,filename)),jlen=b.readUInt32LE(12)
  const gl=JSON.parse(b.toString('utf8',20,20+jlen)), start=28+jlen
  function get(i) {
    const a=gl.accessors[i], v=gl.bufferViews[a.bufferView], off=start+(v.byteOffset||0)+(a.byteOffset||0)
    if(v.byteStride||a.sparse)throw Error('Export default packed studio GLBs before rendering')
    const T={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
    return new T(b.buffer,b.byteOffset+off,a.count*({SCALAR:1,VEC3:3,VEC4:4}[a.type]))
  }
  function part(index,p) {
    const node=gl.nodes[index], pos=p.map((v,i)=>v+(node.translation?.[i]||0))
    if(node.matrix||node.rotation||node.scale)throw Error('Only the studio’s baked local transforms are supported')
    if(node.mesh!==undefined) for(const prim of gl.meshes[node.mesh].primitives) {
      const m=gl.materials[prim.material], mat=m.pbrMetallicRoughness, id=surface(m,actor,node)
      const xyz=get(prim.attributes.POSITION), normal=get(prim.attributes.NORMAL)
      const color=prim.attributes.COLOR_0===undefined?null:get(prim.attributes.COLOR_0)
      const idx=get(prim.indices), c=mat.baseColorFactor
      const output=Buffer.alloc(24+xyz.length*12+idx.length*4)
      const f=new Float32Array(output.buffer,output.byteOffset,output.byteLength/4)
      const u=new Uint32Array(output.buffer,output.byteOffset,output.byteLength/4)
      u[0]=xyz.length/3;u[1]=idx.length;u[2]=id;u[3]=actor
      f[4]=mat.roughnessFactor??1;f[5]=mat.metallicFactor??1
      for(let i=0;i<xyz.length;i+=3)for(let k=0;k<3;k++){
        f[6+3*i+k]=(xyz[i+k]+pos[k])/.00175
        f[9+3*i+k]=normal[i+k]
        f[12+3*i+k]=c[k]*(color?color[i/3*4+k]/(color instanceof Uint8Array?255:1):1)
      }
      u.set(idx,6+3*xyz.length)
      fs.writeSync(fd,output)
    }
    for(const child of (node.children||[]))part(child,pos)
  }
  for(const node of gl.scenes[gl.scene||0].nodes)part(node,[0,0,0])
}
read('Alice.glb',0)
read('White-Rabbit.glb',1)
fs.closeSync(fd)
