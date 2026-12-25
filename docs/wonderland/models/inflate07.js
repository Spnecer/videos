// Unpack only a static, local companion file. The original GLB is always available.
import {transform} from './buffer07.js'
self.onmessage=async({data:url})=>{
  try{
    const response=await fetch(url)
    if(!response.ok)throw Error(response.statusText)
    const stream=response.body.pipeThrough(new DecompressionStream('gzip'))
    const buffer=transform(await new Response(stream).arrayBuffer(),true)
    self.postMessage(buffer,[buffer])
  }catch{self.postMessage(null)}
}
