// Build motion-only layers for the interactive fitting archive.
// Use the exact joint hierarchy and exercise table saved with each fitting.
import {readFileSync as file,writeFileSync as write,existsSync as exists,mkdirSync as mkdir} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {dirname,join,resolve} from 'node:path'
import assert from 'node:assert/strict'
import {bakeTake} from '../../../../docs/wonderland/models/rig/take07ao.js'
const here=dirname(fileURLToPath(import.meta.url))
const pub=resolve(here,'../../../../docs/wonderland/models')
const [, ,root,...tags]=process.argv
const dest=resolve(root)
assert.ok(tags.length&&tags.every(t=>/^[a-z]{2}$/.test(t)))
mkdir(dest,{recursive:true})
const parse=f=>JSON.parse(file(f,'utf8'))
const common=parse(join(pub,'rig/v7/structure04/dressed.json'))
const glb=(doc,payload)=>{
  const raw=Buffer.from(JSON.stringify(doc))
  const meta=Buffer.concat([raw,Buffer.alloc((4-raw.length%4)%4,32)])
  const head=Buffer.alloc(20)
  head.write('glTF')
  head.writeUInt32LE(2,4)
  head.writeUInt32LE(28+meta.length+payload.length,8)
  head.writeUInt32LE(meta.length,12)
  head.write('JSON',16)
  const bin=Buffer.alloc(8)
  bin.writeUInt32LE(payload.length,0)
  bin.write('BIN',4)
  return Buffer.concat([head,meta,bin,payload])
}
for(const t of tags)for(const actor of ['Alice','Rabbit']){
  const root=resolve(here,'../../Trial-07'+t.toUpperCase())
  const src=file(join(root,actor+'.glb'))
  const {nodes}=JSON.parse(src.subarray(20,20+src.readUInt32LE(12)))
  const joints=nodes.filter(n=>n.extras?.joint)
  assert.equal(joints.length,actor==='Rabbit'?76:74)
  assert.equal(joints[0].extras.joint,'Root')
  assert(joints.every((n,i)=>n===nodes[i]&&n.mesh===undefined))
  for(const n of joints){
    if(n.children)n.children=n.children.filter(i=>i<joints.length)
    if(!n.children?.length)delete n.children
  }
  const doc={asset:{generator:'Wonderland • rehearsal',version:'2.0'},scene:0,scenes:[{nodes:[0]}],nodes:joints,accessors:[],animations:[],bufferViews:[]}
  const {controls,exercises}=parse(join(root,actor+'.json'))
  const source=actor==='Alice'?common:exercises
  const blocks=[]
  let total=0
  function append(arr,dimensions){
    assert(arr instanceof Float32Array&&arr.every(Number.isFinite))
    const b=Buffer.from(arr.buffer,arr.byteOffset,arr.byteLength)
    const v=doc.bufferViews.push({buffer:0,byteOffset:total,byteLength:b.length})-1
    total+=b.length
    blocks.push(b)
    const type=['','SCALAR','','VEC3','VEC4'][dimensions]
    const accessor={bufferView:v,componentType:5126,count:arr.length/dimensions,type}
    if(dimensions===1){
      accessor.min=[arr[0]]
      accessor.max=[arr.at(-1)]
    }
    return doc.accessors.push(accessor)-1
  }
  for(const name of actor==='Alice'?['steps','drill','rise']:['steps','drill']){
    const {seconds,poses,clipping}=source[name]
    assert.equal(Object.keys(clipping||{}).length,0,name)
    assert.equal(poses.length,seconds*24+1)
    bakeTake({name,poses,seconds,controls})(doc,append)
    const anim=doc.animations.at(-1)
    assert.equal(doc.accessors[anim.samplers[0].input].count,poses.length)
  }
  doc.buffers=[{byteLength:total}]
  const bytes=glb(doc,Buffer.concat(blocks))
  const path=join(dest,(actor==='Alice'?'04':t.toUpperCase())+'-'+actor+'-motion.glb')
  // Only share an archived take if the entire layer is byte-for-byte identical.
  if(exists(path))assert(file(path).equals(bytes),'Changed existing take '+path)
  else write(path,bytes,{flag:'wx'})
  console.log(t,actor,bytes.length,doc.animations.map(a=>[a.name,a.channels.length]))
}
