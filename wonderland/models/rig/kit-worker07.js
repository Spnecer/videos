// A fresh worker owns all temporary buffers and is released on completion.
import {transform} from '../buffer07.js'
import {sourceURL} from '../load07.js?edition=7at'
import {assemble07} from './assemble07.js'
import {bakeTake} from './take07ao.js?edition=7at'

async function actorBuffer(name,source){
  const src=new URL('./'+source+'/'+name,import.meta.url)
  if(self.DecompressionStream){
    try{
      const response=await fetch(sourceURL(src.href+'.w7'))
      if(response.ok){
        const stream=response.body.pipeThrough(new DecompressionStream('gzip'))
        return transform(await new Response(stream).arrayBuffer(),true)
      }
    }catch{ /* The ordinary GLB is independent of the compact copy. */ }
  }
  const response=await fetch(sourceURL(src.href+'.glb'))
  if(!response.ok)throw Error('Model unavailable. Check your connection and try again.')
  return response.arrayBuffer()
}
self.onmessage=async({data:{actor,names,clips,take,source='v7'}})=>{
  try{
    if(!['Alice','Rabbit'].includes(actor))throw Error('Select one character.')
    if(!['v7','fitting7z','fitting7aa','fitting7ab','fitting7ac','fitting7ad','fitting7ae','fitting7af','fitting7ag','fitting7ah','fitting7ai','fitting7aj','fitting7ak','fitting7al','fitting7am','fitting7an','fitting7ao','fitting7ap','fitting7aq','fitting7ar','fitting7as','fitting7at'].includes(source))throw Error('Unknown fitting.')
    const src=await actorBuffer(actor,source)
    const glb=assemble07(src,names,clips,take?bakeTake(take):null)
    self.postMessage({glb},[glb])
  }catch(e){self.postMessage({error:e.message||'Could not assemble the selected pieces.'})}
}
