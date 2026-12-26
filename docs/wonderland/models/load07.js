// Load each detailed figure on its own worker, leaving orbit controls responsive.
function unpack(url){
  return new Promise((resolve,reject)=>{
    const worker=new Worker(new URL('./inflate07.js',import.meta.url),{type:'module'})
    const fail=()=>{worker.terminate();reject(Error('Compressed model unavailable'))}
    worker.onerror=event=>{event.preventDefault();fail()}
    worker.onmessage=({data})=>{
      if(!data)return fail()
      worker.terminate()
      resolve(data)
    }
    worker.postMessage(url.href)
  })
}
// Keep uncompressed, self-contained files beside the source archive.
// The Pages build serves the smaller lossless payload first. Local
// previews always use the local .glb fallback, including offline use.
export function sourceURL(file){
  const u=new URL(file,typeof document==='undefined'?self.location.href:document.baseURI)
  const match=u.pathname.match(/\/rig\/(fitting7x|fitting7y|fitting7z|fitting7aa|fitting7ab|fitting7ac|v7|lite7)\/(Alice|Rabbit)\.glb$/)
  if(match&&u.hostname==='spnecer.github.io'&&u.pathname.startsWith('/videos/wonderland/models/')){
    const dir={fitting7x:'Trial-07X',fitting7y:'Trial-07Y',fitting7z:'Trial-07Z',fitting7aa:'Trial-07AA',fitting7ab:'Trial-07AB',fitting7ac:'Trial-07AC',v7:'Tailored-07',lite7:'Lite-07'}[match[1]]
    return 'https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/'+dir+'/'+match[2]+'.glb'
  }
  return u.href
}
export async function readModel(loader,file){
  const url=new URL(file,document.baseURI)
  if(/\/(v7|lite7|fitting7k|fitting7u|fitting7x|fitting7y|fitting7z|fitting7aa|fitting7ab|fitting7ac)\/(Alice|Rabbit)\.glb$/.test(url.pathname)
     &&url.origin===location.origin&&globalThis.DecompressionStream&&globalThis.Worker){
    url.pathname=url.pathname.replace(/\.glb$/,'.w7')
    try{
      const data=await unpack(url)
      return await loader.parseAsync(data,'')
    }catch{ /* The standard, self-contained file also works on older browsers. */ }
  }
  return loader.loadAsync(sourceURL(file))
}
