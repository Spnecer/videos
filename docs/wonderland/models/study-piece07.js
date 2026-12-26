// A study GLB already includes the joints, geometry and actions. Build only
// the visitor's selection with exactly the same worker as the pose editor.
const trialFiles=new Map()
export function cancelStudy(){
  for(const entry of trialFiles.values())entry.cancel?.()
}
export function studyFile(piece,source){
  const key=source+'/'+piece.key
  if(trialFiles.has(key)){
    const entry=trialFiles.get(key)
    trialFiles.delete(key)
    trialFiles.set(key,entry)
    return entry.ready
  }
  cancelStudy()
  const task=new Worker(new URL('./rig/kit-worker07.js?edition=7ar',import.meta.url),{type:'module'})
  const entry={}
  entry.ready=new Promise((resolve,reject)=>{
    const finish=()=>{clearTimeout(timer);task.terminate();entry.cancel=null}
    function fail(){
      finish()
      trialFiles.delete(key)
      reject(new Error('The selected fitting could not be opened.'))
    }
    entry.cancel=fail
    const timer=setTimeout(fail,150000)
    task.onerror=task.onmessageerror=fail
    task.onmessage=({data})=>{
      const bytes=data?.glb
      if(!(bytes instanceof ArrayBuffer))return fail()
      finish()
      try{
        const n=new DataView(bytes).getUint32(12,true)
        const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,n)))
        const selected=new Set(doc.nodes.filter(node=>node.mesh!==undefined).map(node=>node.extras?.piece))
        if(selected.size!==piece.names.length||piece.names.some(name=>!selected.has(name)))return fail()
        const clips=(doc.animations||[]).map(clip=>clip.name)
        const url=URL.createObjectURL(new Blob([bytes],{type:'model/gltf-binary'}))
        entry.url=url
        // Keep the most recent selections until they leave the small cache.
        for(const [k,item] of trialFiles){
          if(trialFiles.size<=3)break
          if(!item.url||k===key)continue
          URL.revokeObjectURL(item.url)
          trialFiles.delete(k)
        }
        resolve({url,clips})
      }catch{fail()}
    }
    task.postMessage({actor:piece.actor==='alice'?'Alice':'Rabbit',names:piece.names,source})
  })
  trialFiles.set(key,entry)
  return entry.ready
}
