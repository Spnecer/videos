// Optional 07 static .bin sidecar. The GLB is reconstructed byte-for-byte.
// Delta adjacent rows, grouping equal byte lanes into short runs for gzip.
// The temporary workspace is 64 KiB, independent of geometry size.
const glTF=0x46546c67, packed=0x31533757
export function transform(buffer,decode) {
  const header=new DataView(buffer)
  if(header.getUint32(0,true)!==(decode?packed:glTF) || header.getUint32(8,true)!==buffer.byteLength)
    throw Error('Unexpected 07 file')
  const jsonSize=header.getUint32(12,true)
  const g=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,jsonSize)))
  const data=new Uint8Array(buffer,28+jsonSize), tmp=new Uint8Array(65536)
  // This exporter uses one tightly packed buffer view per accessor.
  const seen=new Set()
  for(const a of g.accessors) {
    const v=g.bufferViews[a.bufferView]
    if(v.byteStride || a.byteOffset || seen.has(a.bufferView))throw Error('Requires independent tightly packed views')
    seen.add(a.bufferView)
    const stride=a.type==='SCALAR'&&a.componentType===5123?6:v.byteLength/a.count
    if(!Number.isInteger(stride)||stride<1||stride>64||v.byteLength%stride)throw Error('Bad stride')
    const end=(v.byteOffset||0)+v.byteLength
    const chunk=tmp.length-tmp.length%stride
    for(let start=v.byteOffset||0;start<end;start+=chunk) {
      const len=Math.min(chunk,end-start)
      tmp.set(data.subarray(start,start+len))
      let n=0
      for(let j=0;j<stride;j++) {
        let last=0
        if(decode) {
          for(let i=j;i<len;i+=stride) data[start+i]=last+=tmp[n++]
        }else{
          for(let i=j;i<len;i+=stride) {
            data[start+n++]=tmp[i]-last
            last=tmp[i]
          }
        }
      }
    }
  }
  header.setUint32(0,decode?glTF:packed,true)
  return buffer
}
