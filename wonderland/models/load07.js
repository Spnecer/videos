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
// Public editions keep standalone GLBs beside the source files in Git.
// The same URLs resolve to the adjacent files on a local/offline preview.
export function sourceURL(file){
  const u=new URL(file,typeof document==='undefined'?self.location.href:document.baseURI)
  if(u.origin!=='https://spnecer.github.io'||!u.pathname.startsWith('/videos/wonderland/models/rig/'))return u.href
  const root='https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/'
  const part=u.pathname.match(/\/rig\/v7\/parts\/([a-z0-9_-]+\.glb)$/)
  if(part)return root+'Tailored-07/Parts/'+part[1]
  const actor=u.pathname.match(/\/rig\/(fitting7(?:x|y|z|[a-z]{2})|v7|lite7)\/(Alice|Rabbit)\.(glb|w7|json)$/)
  if(!actor)return u.href
  const [,edition,name,ext]=actor
  const trial=edition.startsWith('fitting7')?edition.slice(8).toUpperCase():''
  // Keep the earlier archive paths, and serve the compact 07 cast
  // directly on Pages. In later studies the joint tables live next to
  // the binary meshes. These paths also work from the preview server.
  if(ext==='json'&&(trial.length!==2||trial<'AK'))return u.href
  if(ext==='w7'&&edition!=='v7'&&(trial.length<2||trial<='AC'))return u.href
  const dir=trial?'Trial-07'+trial:edition==='v7'?'Tailored-07':'Lite-07'
  return root+dir+'/'+name+'.'+ext
}
export async function readModel(loader,file){
  const url=new URL(file,document.baseURI)
  if(/\/(v7|lite7|fitting7(?:k|u|x|y|z|[a-z]{2}))\/(Alice|Rabbit)\.glb$/.test(url.pathname)
     &&url.origin===location.origin&&globalThis.DecompressionStream&&globalThis.Worker){
    url.pathname=url.pathname.replace(/\.glb$/,'.w7')
    try{
      const data=await unpack(new URL(sourceURL(url)))
      return await loader.parseAsync(data,'')
    }catch{ /* The standard, self-contained file also works on older browsers. */ }
  }
  return loader.loadAsync(sourceURL(file))
}
