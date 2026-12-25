const vr=require('gltf-validator'),fs=require('node:fs'),path=require('node:path')
const target=process.argv[2]
async function verify(root){
 const all=[]
 async function scan(dir){
  for(const name of fs.readdirSync(dir)){
   const item=path.join(dir,name)
   if(fs.statSync(item).isDirectory())await scan(item)
   if(!name.endsWith('.glb'))continue
   const r=await vr.validateBytes(new Uint8Array(fs.readFileSync(item)),{uri:name,maxIssues:32})
   const {numErrors,numWarnings,numHints,numInfos,messages}=r.issues
   all.push({file:path.relative(root,item).replaceAll('\\','/'),numErrors,numWarnings,numHints,numInfos,
     messages:messages.filter(m=>m.severity<2).slice(0,5)})
  }
 }
 await scan(root)
 const bad=all.filter(x=>x.numErrors||x.numWarnings)
 console.log(all.length,'models',bad.length,'with errors or warnings',JSON.stringify(bad.slice(0,2)).slice(0,830))
 fs.mkdirSync(path.dirname(process.argv[3]),{recursive:true})
 fs.writeFileSync(process.argv[3],JSON.stringify(all,null,1))
 if(all.some(d=>d.numErrors))process.exitCode=1
}
verify(target)
