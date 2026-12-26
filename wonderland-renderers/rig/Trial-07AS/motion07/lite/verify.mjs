// Same arguments as reduce.mjs. Test the actual files after reloading.
import {readFileSync,writeFileSync} from 'node:fs'
import {join} from 'node:path'
import {gzipSync,gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import {validateBytes,version} from 'gltf-validator/module.mjs'
import {existsSync} from 'node:fs'
const root=new URL('../../../../',import.meta.url)
const pub=existsSync(new URL('wonderland-gallery/public/buffer07.js',root))?'wonderland-gallery/public/':'../docs/wonderland/models/'
const {transform}=await import(new URL(pub+'buffer07.js',root))
import {alice,rabbit,out,load} from './reduce.mjs'

// Keep edges used by a single triangle. Count by original vertex index
// rather than by rounded coordinates, so even submillimetre gaps are visible.
function boundary(indices,map){
  const amounts=new Map()
  function mark(a,b){
    if(map){a=map[a];b=map[b]}
    const key=a<b?a*65536+b:b*65536+a
    amounts.set(key,(amounts.get(key)||0)+1)
  }
  for(let i=0;i<indices.length;i+=3){
    const a=indices[i],b=indices[i+1],c=indices[i+2]
    mark(a,b);mark(b,c);mark(c,a)
  }
  const result=new Set()
  for(const [key,n] of amounts)if(n===1)result.add(key)
  return result
}

function compare(original,variant) {
  const src=load(original),dst=load(variant)
  const report={pieces:0,primitives:0,unchangedPrimitives:0,materials:dst.g.materials.length,
    vertices:0,weightedVertices:0,triangles:0,links:0,channels:0,
    exactNonGeometryBytes:0,openEdgesTested:0,changedBoundaries:[]}
  const geometry=new Set()
  for(const field of ['asset','scene','scenes','nodes','meshes','skins','materials','animations']){
    assert.equal(JSON.stringify(dst.g[field])===JSON.stringify(src.g[field]),true,field)
  }
  for(const clip of dst.g.animations)report.channels+=clip.channels.length
  for(const n of dst.g.nodes.filter(n=>n.mesh!==undefined)){
    const name=n.extras.piece
    report.pieces++
    if(/^Chain link/.test(name))report.links++
    for(const p of dst.g.meshes[n.mesh].primitives){
      report.primitives++
      const entries=Object.values(p.attributes)
      const before=src.data[p.indices],after=dst.data[p.indices]
      const count=dst.g.accessors[p.attributes.POSITION].count
      assert(after.length&&after.length%3===0)
      report.triangles+=after.length/3
      report.vertices+=count
      if(p.attributes.WEIGHTS_0!==undefined)report.weightedVertices+=count
      for(const id of [p.indices,...entries])geometry.add(id)
      for(const id of entries)assert.equal(dst.g.accessors[id].count,count)
      for(const v of after)assert(v<count)
      if(after.length===before.length){
        report.unchangedPrimitives++
        for(const id of [p.indices,...entries])assert.deepEqual(src.data[id],dst.data[id])
        continue
      }
      assert(!/^Chain link/.test(name))
      const oldCount=src.g.accessors[p.attributes.POSITION].count
      // Check the whole retained vertex tuple (all attributes, including
      // joints and weights), using raw bytes to include signed zero.
      const streams=entries.map(id=>{
        const a=src.data[id], b=dst.data[id]
        assert.equal(a.byteLength/oldCount,b.byteLength/count)
        return {a:new Uint8Array(a.buffer,a.byteOffset,a.byteLength),
          b:new Uint8Array(b.buffer,b.byteOffset,b.byteLength),stride:b.byteLength/count}
      })
      const remap=new Uint32Array(count)
      function same(i,j){
        for(const {a,b,stride} of streams)for(let k=0;k<stride;k++)if(a[i*stride+k]!==b[j*stride+k])return false
        return true
      }
      for(let j=0,i=0;j<count;j++){
        while(i<oldCount&&!same(i,j))++i
        assert(i<oldCount,'Unmatched vertex on '+name)
        remap[j]=i++
      }
      const from=boundary(before),to=boundary(after,remap)
      report.openEdgesTested+=from.size
      let lost=0,added=0
      for(const e of from)if(!to.has(e))lost++
      for(const e of to)if(!from.has(e))added++
      if(lost||added)report.changedBoundaries.push({name,material:dst.g.materials[p.material].name,lost,added})
    }
  }
  for(const [i,d] of src.data.entries())if(!geometry.has(i)){
    assert.equal(JSON.stringify(src.g.accessors[i]),JSON.stringify(dst.g.accessors[i]))
    assert.deepEqual(d,dst.data[i])
    report.exactNonGeometryBytes+=d.byteLength
  }
  return report
}

async function validate(original,name){
  const file=join(out,name+'.glb')
  const report=compare(original,file)
  const bytes=readFileSync(file)
  const raw=bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length)
  const packed=gzipSync(new Uint8Array(transform(raw,false)),{level:4})
  const decoded=gunzipSync(packed)
  assert.equal(decoded.buffer.byteLength,bytes.length)
  assert(Buffer.from(transform(decoded.buffer,true)).equals(bytes))
  report.buffer07={bytes:packed.length,exactRoundTrip:true}
  const result=await validateBytes(new Uint8Array(bytes),{uri:name+'.glb',maxIssues:12})
  report.validation={version:version(),...result.issues}
  const {numErrors,numWarnings}=result.issues
  console.log(name,report.triangles,'triangles',packed.length,'packed bytes',
    numErrors,'errors',numWarnings,'warnings',report.changedBoundaries.length,'changed boundaries')
  if(numErrors||numWarnings)console.log(result.issues.messages.slice(0,4))
  if(report.changedBoundaries.length)console.log(report.changedBoundaries.slice(0,6))
  if(numErrors)process.exitCode=1
  return report
}
const result={Alice:await validate(alice,'Alice'),Rabbit:await validate(rabbit,'Rabbit')}
writeFileSync(join(out,'verify.json'),JSON.stringify(result,null,2))
assert(result.Alice.triangles+result.Rabbit.triangles<650000)
