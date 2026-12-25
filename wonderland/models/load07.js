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
export async function readModel(loader,file){
  const url=new URL(file,document.baseURI)
  if(/\/(v7|lite7|fitting7k|fitting7u)\/(Alice|Rabbit)\.glb$/.test(url.pathname)
     &&url.origin===location.origin&&globalThis.DecompressionStream&&globalThis.Worker){
    url.pathname=url.pathname.replace(/\.glb$/,'.w7')
    try{
      const data=await unpack(url)
      return await loader.parseAsync(data,'')
    }catch{ /* The standard, self-contained file also works on older browsers. */ }
  }
  return loader.loadAsync(file)
}
