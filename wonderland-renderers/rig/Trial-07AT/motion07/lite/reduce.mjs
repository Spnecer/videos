// Offline build for the low-power 07 pair. Meshoptimizer is needed at build
// time only. Outputs ordinary GLBs. Arguments are Alice.glb Rabbit.glb outDir.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {join,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {MeshoptSimplifier as simplify} from 'meshoptimizer'

const here=fileURLToPath(new URL('.',import.meta.url))
export const [alice,rabbit,out]=[
  process.argv[2]||resolve(here,'../../Tailored-07/Alice.glb'),
  process.argv[3]||resolve(here,'../../Tailored-07/Rabbit.glb'),
  process.argv[4]||resolve(here,'../../Lite-07')
]
const align=n=>Math.ceil(n/4)*4
const Types={5121:Uint8Array,5123:Uint16Array,5126:Float32Array}
const widths={VEC3:3,VEC4:4,SCALAR:1,MAT4:16}

export function load(path) {
  const raw=readFileSync(path)
  const end=20+raw.readUInt32LE(12)
  const g=JSON.parse(raw.toString('utf8',20,end))
  assert.equal(g.bufferViews.length,g.accessors.length)
  assert.equal(new Set(g.accessors.map(a=>a.bufferView)).size,g.accessors.length)
  const data=g.accessors.map(a=>{
    const v=g.bufferViews[a.bufferView]
    assert(!a.byteOffset&&!a.sparse&&!v.byteStride)
    const Type=Types[a.componentType]
    const arr=new Type(raw.buffer,raw.byteOffset+end+8+(v.byteOffset||0),a.count*widths[a.type])
    assert.equal(arr.byteLength,v.byteLength)
    return arr
  })
  return {g,data,bytes:raw.length}
}

function write(file,{g,data}) {
  let size=0
  for(const [i,a] of g.accessors.entries()){
    const v=g.bufferViews[a.bufferView]
    v.byteOffset=size
    v.byteLength=data[i].byteLength
    size+=align(v.byteLength)
  }
  g.buffers[0].byteLength=size
  const json=Buffer.from(JSON.stringify(g))
  const start=28+align(json.length)
  const raw=Buffer.alloc(start+size)
  raw.write('glTF');raw.writeUInt32LE(2,4);raw.writeUInt32LE(raw.length,8)
  raw.writeUInt32LE(align(json.length),12);raw.write('JSON',16)
  json.copy(raw,20)
  raw.fill(32,20+json.length,start-8)
  raw.writeUInt32LE(size,start-8);raw.writeUInt32LE(0x004e4942,start-4)
  for(const [i,a] of g.accessors.entries()){
    const d=data[i]
    raw.set(new Uint8Array(d.buffer,d.byteOffset,d.byteLength),start+g.bufferViews[a.bufferView].byteOffset)
  }
  writeFileSync(file,raw)
  return raw.length
}

// Keep small isolated details, eyelashes and highlights, named links, and
// transparent fur cards. Spend more of the budget on faces and fingertips.
function fraction({layer,category,piece},material,t) {
  if(t<160||/Window light|Hazel rim|Pupil|Amber iris|Chestnut iris|Speckles|White silk|Lashes/.test(material))return 1
  if(/filaments|Fibre • Down|guard hair|Soutache/.test(material)||/Chain link|Chain stop|Waistcoat clasp|Jump ring|Swivel pin/.test(piece))return 1
  // Preserve the post and the curved bearing seat. A decimated seat can
  // cut through the pivot ball even when every loop remains interlocked.
  if(piece==='Pocket watch'&&material.includes('Watch case'))return 1
  // Preserve the height and seating of the chapter ring, cannon pinion,
  // glass and hands. The two-weight eyelids need their full return seam.
  if(/^(Enamel dial|Roman chapter ring|Hour hand|Minute hand|Second hand|Watch crystal|Winding bow)$/.test(piece))return 1
  if(/eyelid/.test(piece)&&/Alice/.test(material))return 1
  if(material.includes('Pale horn nose rests'))return 1
  if(piece==='Face')return material.includes('Peaches')?.536:.291
  // Protect all over-and-under crossings and each eyelet rim. The inner
  // darkened eyelet core already has enough overlap after reduction.
  if(/^Bootlaces\.[LR]$/.test(piece)||/^Boot eyelets\.[LR]$/.test(piece)&&material.includes('Warm vermeil'))return 1
  if(/^Leather panels\.[LR]$/.test(piece)&&material.includes('Cordovan quarter'))return .26
  if(piece==='Hair clip')return .39
  // Protect the iris edge and the forward hemisphere. Spend fewer
  // triangles on the back of each globe, enclosed within the skull.
  if(material.includes('Shell white'))return .592
  if(category==='Eyes')return .78
  if(category==='Head'||category==='Ears')return .38
  if(piece==='Body'&&material==='Alice | Oat rib knit')return .089
  if(/^Undersleeve\.[LR]$/.test(piece)&&material==='Alice | Dove cotton')return .30
  if(piece==='Body'&&material==='Mallow | Ivory undercoat')return .083+600/t
  if(/^Sleeve\.[LR]$/.test(piece)&&material==='W • Merlot hopsack')return .264+100/t
  if(category==='Foundation')return .083
  // A wider rabbit ear now carries its own dense groom. Keep the fine
  // strips intact and simplify broader surfaces with locked boundaries.
  if(category==='Hands')return .249
  if(layer==='Hair')return .0835
  if(material.includes('Oat rib knit'))return .137
  if(layer==='Foundations')return .16
  if(piece==='Lace edging')return .15
  if(layer==='Skirt')return .187
  if(layer==='Blouse')return .260
  if(layer==='Coat')return .264
  if(layer==='Accessories')return .52
  if(layer==='Props')return .34
  return .21
}

// Protect the two narrow folds where a wing crosses the rolled neck
// ribbon. Coordinates are metres on the neutral rig. The same two zones
// are retained on both shoulders regardless of GLB vertex ordering.
function collarFold(piece,pos) {
  if(piece!=='Collar'&&piece!=='Neck ribbon')return null
  const keep=new Uint8Array(pos.length/3)
  for(let i=0;i<keep.length;i++){
    const x=Math.abs(pos[3*i]),y=pos[3*i+1],z=pos[3*i+2]
    if(x>=.048&&x<=.0698&&y>=.781&&y<=.796&&z>=.045&&z<=.068||
       x>=.0175&&x<=.032&&y>=.773&&y<=.7835&&z>=.076&&z<=.091)keep[i]=1
  }
  return keep
}

// Preserve complete centre cells for surfaces triangulated differently at
// the seam. Cells are bounded by edges present in both reflected hands.
// A different diagonal of a four-sided patch therefore cannot split a cell.
function seamCells(indices,pos,mirror,halves,spine,partition=false) {
  const count=pos.length/3, edge=(a,b)=>Math.min(a,b)*count+Math.max(a,b)
  const edges=new Map(),cells=Uint32Array.from({length:indices.length/3},(_,i)=>i)
  function findCell(i) {
    while(cells[i]!==i)i=cells[i]=cells[cells[i]]
    return i
  }
  for(let i=0;i<indices.length;i+=3)for(let k=0;k<3;k++){
    const a=indices[i+k],b=indices[i+(k+1)%3]
    edges.set(edge(a,b),i/3)
  }
  for(let i=0;i<indices.length;i+=3)for(let k=0;k<3;k++){
    const a=indices[i+k],b=indices[i+(k+1)%3]
    if(!edges.has(edge(mirror[a],mirror[b])))cells[findCell(i/3)]=findCell(edges.get(edge(a,b)))
  }
  const spans=new Map()
  for(let i=0;i<indices.length;i+=3){
    const c=findCell(i/3)
    let side=spans.get(c)||0
    for(let k=0;k<3;k++) {
      if(partition&&mirror[indices[i+k]]===count)side|=4
      const x=pos[3*indices[i+k]]
      if(x>5.e-8)side|=1
      else if(x< -5.e-8)side|=2
    }
    spans.set(c,side)
  }
  halves.length=spine.length=0
  for(let i=0;i<indices.length;i+=3){
    const side=spans.get(findCell(i/3))
    if(!partition&&side===2)continue
    const list=partition?(side&4?spine:halves):(side===1?halves:spine)
    list.push(indices[i],indices[i+1],indices[i+2])
  }
}

// A single garment can also be bilateral. Detect the authored point pairs in
// bind space. Complete curls can cross the centre, so group connected strands
// first. Never cut a triangle on the midline or move any source vertex.
function bilateral(indices,pos,collapse,piece) {
  const count=pos.length/3, lookup=new Map(), mirror=new Uint32Array(count)
  // The two independently sewn halves have coincident back seam vertices.
  // Keep the side in the lookup and reflect each side only onto its partner.
  const halvesByOrder=piece==='Tailcoat'||piece==='Coat lining'
  const occurrences=new Map()
  const cell=(i,flip=1)=>[Math.round(pos[3*i]*1.e7*flip),Math.round(pos[3*i+1]*1.e7),
    Math.round(pos[3*i+2]*1.e7)].join('/')
  function key(i,flip) {
    const xyz=cell(i,flip)
    if(!halvesByOrder)return xyz
    // At binding corners two different strips can share a point on one side.
    const k=(i<count/2?flip:-flip)+'/'+xyz
    const serial=occurrences.get(k)??0
    occurrences.set(k,serial+1)
    return k+'/'+serial
  }
  for(let i=0;i<count;i++)lookup.set(key(i,1),i)
  if(lookup.size!==count)return
  occurrences.clear()
  for(let i=0;i<count;i++){
    const j=lookup.get(key(i,-1))
    if(j===undefined&&piece!=='Waistcoat')return
    mirror[i]=j??count
  }
  // The vest has a functional chain pocket on one side. Separate complete
  // cells touching that opening or omitted motifs before mirroring the rest.
  const odd=[]
  const initial=indices
  if(piece==='Waistcoat'){
    const regular=[]
    seamCells(indices,pos,mirror,regular,odd,true)
    indices=regular
  }
  const parents=Uint32Array.from({length:count},(_,i)=>i)
  function find(i){
    while(parents[i]!==i)i=parents[i]=parents[parents[i]]
    return i
  }
  for(let i=0;i<indices.length;i+=3) {
    const a=indices[i]
    parents[find(indices[i+1])]=find(a)
    parents[find(indices[i+2])]=find(a)
  }
  const halves=[],spine=[]
  for(let i=0;i<indices.length;i+=3) {
    const a=indices[i],b=indices[i+1],c=indices[i+2]
    const first=find(a),second=find(mirror[a])
    if(find(mirror[b])!==second||find(mirror[c])!==second)return
    if(first!==second) {
      if(first<second)halves.push(a,b,c)
      continue
    }
    const l=pos[3*a],m=pos[3*b],r=pos[3*c]
    const lo=Math.min(l,m,r),hi=Math.max(l,m,r)
    if(lo>=-5.e-8&&hi>5.e-8)halves.push(a,b,c)
    else if(hi>5.e-8||lo>=-5.e-8)spine.push(a,b,c)
  }
  if(2*halves.length+spine.length!==indices.length)seamCells(indices,pos,mirror,halves,spine)
  if(!halves.length||2*halves.length+spine.length!==indices.length)return
  const [cut,error]=collapse(new Uint32Array(halves))
  if(!cut?.length||cut.length>=halves.length)return
  const [unpaired,extra]=odd.length?collapse(new Uint32Array(odd)):[[],0]
  const both=new Uint32Array(2*cut.length+spine.length+unpaired.length)
  both.set(unpaired,2*cut.length+spine.length)
  both.set(cut);both.set(spine,2*cut.length)
  for(let i=0;i<cut.length;i+=3){
    both[cut.length+i]=mirror[cut[i]]
    both[cut.length+i+1]=mirror[cut[i+2]]
    both[cut.length+i+2]=mirror[cut[i+1]]
  }
  // Check directed boundaries against the original surface. A seam built from
  // unmatched stitches, a one-sided dart or a reversed normal must opt out.
  const sides=new Map()
  function record(array,sign){
    for(let i=0;i<array.length;i+=3)for(let k=0;k<3;k++){
      const a=array[i+k],b=array[i+(k+1)%3]
      const key=Math.min(a,b)*count+Math.max(a,b)
      const delta=(sides.get(key)||0)+(a<b?sign:-sign)
      if(delta)sides.set(key,delta)
      else sides.delete(key)
    }
  }
  record(initial,1)
  record(both,-1)
  if(!sides.size)return [both,Math.max(error,extra)]
}

// Paired surfaces in the native rig have the same point order, but Blender
// can choose the opposite diagonal for a reflected quad. Share the retained
// indices and reverse the winding. Copy skin weights and normals exclusively
// from the matching side of the original mesh.
function partnerPlans(g,data) {
  const match=new Map()
  const byName=new Map(g.nodes.filter(n=>n.mesh!==undefined).map(n=>[n.extras.piece,n]))
  for(const [name,left] of byName){
    if(!name.endsWith('.L'))continue
    const right=byName.get(name.slice(0,-1)+'R')
    if(!right)continue
    g.meshes[left.mesh].primitives.forEach((p,index)=>{
      const q=g.meshes[right.mesh].primitives[index]
      if(!q||data[p.indices].length!==data[q.indices].length)return
      const a=data[p.attributes.POSITION],b=data[q.attributes.POSITION]
      if(a.length!==b.length)return
      for(let j=0;j<a.length;j++)if(a[j]!==b[j]*(j%3===0?-1:1))return
      if(p.material!==q.material)return
      match.set(p,q)
      match.set(q,p)
    })
  }
  return match
}
// Keep the narrow facing under the pair of moving eyelets on each boot.
// These are world metres on the neutral figure. Mirroring reuses one plan.
function laceBacking(piece,material,pos) {
  if(!/^Leather panels\.[LR]$/.test(piece)||!material.includes('Cordovan quarter'))return null
  const keep=new Uint8Array(pos.length/3)
  for(let i=0;i<keep.length;i++){
    const height=pos[3*i+1],front=pos[3*i+2]
    if(height>=.064&&height<=.101&&front>.033)keep[i]=1
  }
  return keep
}
// Keep the two small contact patches directly under the horn pads.
// Head-local coordinates share the same 1.75 mm unit as the face sculpt.
function bridgeContact(piece,material,pos){
  if(piece!=='Face'||!material.includes('Ivory undercoat • Face'))return null
  const keep=new Uint8Array(pos.length/3)
  for(let i=0;i<keep.length;i++){
    const dx=Math.abs(pos[3*i])/.00175-8.4
    const dy=pos[3*i+1]/.00175-56.2
    const dz=pos[3*i+2]/.00175-71.1414
    if(dx*dx+dy*dy+dz*dz<4.8**2)keep[i]=1
  }
  return keep
}
// Keep the back and the inside of the elbow smooth during full flexion.
// The Rabbit and Alice have distinct rest stations. Both sides use one field.
function elbowBand(piece,material,pos) {
  const arm=piece==='Body'&&material==='Mallow | Ivory undercoat'
  const coat=/^Sleeve\.[LR]$/.test(piece)&&material==='W • Merlot hopsack'
  if(arm||coat){
    const keep=new Uint8Array(pos.length/3)
    const angle=38*Math.PI/180,s=Math.sin(angle),c=Math.cos(angle)
    for(let i=0;i<keep.length;i++){
      const x=Math.abs(pos[3*i])/.00175-54,y=pos[3*i+1]/.00175-421
      const u=Math.abs(x*s-y*c-79),f=pos[3*i+2]/.00175,o=x*c+y*s
      if(Math.hypot(f,o)>(arm?17.75:26))continue
      // Six narrow circumferential bands preserve the turn under the coat.
      if(arm&&u<=25.5&&Math.abs(u%10-5)<=.5&&Math.abs(f)<=16)keep[i]=1
      // Retain the two shoulder-to-wrist folds at the elbow.
      if(coat&&u<=6&&(f>=0&&f<=14&&o>=-24&&o<=-10||f>=-25&&f<=-19))keep[i]=1
    }
    return keep
  }
  // Alice uses a 37 degree axis. The shell and lining have separate radii.
  const knit=piece==='Body'&&material==='Alice | Oat rib knit'
  const lining=/^Undersleeve\.[LR]$/.test(piece)&&material==='Alice | Dove cotton'
  if(!knit&&!lining)return null
  const keep=new Uint8Array(pos.length/3)
  const angle=37*Math.PI/180,s=Math.sin(angle),c=Math.cos(angle)
  for(let i=0;i<keep.length;i++){
    const x=Math.abs(pos[3*i])/.00175-47,y=pos[3*i+1]/.00175-628
    const station=1.75*(x*s-y*c-116)
    const front=pos[3*i+2]*1000,radius=Math.hypot(1.75*(x*c+y*s),front)
    if(radius<=(knit?25:32)&&Math.abs(station)<=(knit?13:20))keep[i]=1
    // Keep the curved transition to the rolling forearm and both wrist seats.
    if(knit&&radius<=25&&station>0&&station<=43&&front>=9&&front<=18)keep[i]=1
    if(knit&&radius<=18&&Math.abs(station-169)<=9&&Math.abs(front)>=9)keep[i]=1
    // Preserve the inner crease as each knee takes a deep bend. Avoid a
    // long triangle bridging the flexion axis between the thigh and shin.
    if(knit){
      const X=Math.abs(pos[3*i]),Y=pos[3*i+1],Z=pos[3*i+2]
      if(X>=.026&&X<=.033&&Y>=.434&&Y<=.483&&Z>=-.003&&Z<=.015)keep[i]=1
    }
  }
  return keep
}
// A fan along the inside of the knee lets five closely spaced rows
// follow the flexion axis. A single long diagonal through these rows
// buckles at deep flexion. Preserve the directed six-edge boundary,
// including the original winding of the opposite leg.
function kneeFan(pos,indices){
  // Rest positions in millimetres. Use geometry, independent of vertex IDs.
  const stations=[[31.997,442.962,14.865],[31.040,451.098,13.744],
    [30.750,454.844,13.521],[30.524,458.722,13.537],
    [31.533,479.762,19.732],[35.469,456.165,23.687]]
  const changes=[]
  for(const side of [1,-1]){
    const match=new Array(stations.length).fill(-1)
    for(const i of new Set(indices)){
      const x=pos[3*i]*side*1000,y=pos[3*i+1]*1000,z=pos[3*i+2]*1000
      if(x<30||x>36||y<442||y>480||z<13||z>24)continue
      const slot=stations.findIndex(([a,b,c])=>Math.hypot(x-a,y-b,z-c)<.005)
      if(slot<0)continue
      if(match[slot]!==-1)return false
      match[slot]=i
    }
    if(match.includes(-1))return false
    const vertices=new Set(match),faces=[],boundary=new Map()
    const anchor=match[5]
    for(let i=0;i<indices.length;i+=3){
      const a=indices[i],b=indices[i+1],c=indices[i+2]
      if(!vertices.has(a)||!vertices.has(b)||!vertices.has(c))continue
      faces.push(i)
      for(const [u,v] of [[a,b],[b,c],[c,a]]){
        if(!boundary.delete(v+','+u))boundary.set(u+','+v,[u,v])
      }
    }
    if(faces.length!==4||boundary.size!==6)return false
    const rim=[...boundary.values()].filter(([a,b])=>a!==anchor&&b!==anchor)
    if(rim.length!==4||rim.some(([a,b])=>Math.abs(match.indexOf(a)-match.indexOf(b))!==1))return false
    for(const [i,[a,b]] of rim.entries())changes.push([faces[i],a,b,anchor])
  }
  for(const [offset,a,b,c] of changes)indices.set([a,b,c],offset)
  return true
}

function reduce(source,primitive,ratio,piece,partner,plans) {
  const {g,data}=source
  const a=primitive.attributes
  const idx=data[primitive.indices],pos=data[a.POSITION],normal=data[a.NORMAL]
  const weights=data[a.WEIGHTS_0],joints=data[a.JOINTS_0],color=data[a.COLOR_0]
  const n=pos.length/3, tris=idx.length/3
  if(ratio===1)return [tris,0]
  if(plans.has(primitive)){
    const plan=plans.get(primitive)
    plans.delete(primitive)
    if(!plan)return [tris,0]
    const flipped=plan.slice()
    for(let i=0;i<flipped.length;i+=3){
      flipped[i+1]=plan[i+2];flipped[i+2]=plan[i+1]
    }
    return compact(source,primitive,flipped,0)
  }
  const active=new Int16Array(256).fill(-1)
  let columns=color?6:3
  // Dense weight vectors are used only for the simplifier's error metric.
  // A vertex blending two bones must not be mistaken for a different pair.
  if(weights)for(let i=0;i<weights.length;i++){
    if(weights[i]>0&&active[joints[i]]===-1)active[joints[i]]=columns++
  }
  assert(columns<=32)
  const attrs=new Float32Array(columns*n),importance=Array(columns).fill(1.7)
  importance.fill(.23,0,3)
  if(color)importance.fill(.72,3,6)
  for(let i=0;i<n;i++){
    const k=i*columns
    for(let c=0;c<3;c++){
      attrs[k+c]=normal[3*i+c]
      if(color)attrs[k+c+3]=color[4*i+c]/255
    }
    if(weights)for(let c=4*i;c<4*i+4;c++)if(weights[c]>0)attrs[k+active[joints[c]]]=weights[c]
  }
  const fabric=g.materials[primitive.material].name
  // Keep the Rabbit's long axial pipe intact. The disconnected welt
  // circles at the shoulder and wrist remain eligible for simplification.
  const axial=/^Sleeve\.[LR]$/.test(piece)&&fabric==='W • Bias piping'
  let keep=bridgeContact(piece,fabric,pos)||elbowBand(piece,fabric,pos)||
    laceBacking(piece,fabric,pos)||collarFold(piece,pos)||
    (fabric.includes('Shell white')?Uint8Array.from({length:n},(_,i)=>normal[3*i+2]>.455?1:0):null)
  // Protect the inside of the middle knuckle through full flexion.
  // The reflected hand reuses this reduction with reversed winding.
  if(/^Hand\.[LR]$/.test(piece)&&fabric.includes('Warm bisque')){
    keep??=new Uint8Array(n)
    for(let i=0;i<n;i++){
      const x=Math.abs(pos[3*i]),y=pos[3*i+1],z=pos[3*i+2]
      if(x>=.352&&x<=.357&&y>=.735&&y<=.743&&z>=.011&&z<=.013)keep[i]=1
      if(x>=.3455&&x<=.348&&y>=.739&&y<=.746&&z>=.025&&z<=.027)keep[i]=1
    }
  }
  let pipeTris=0
  if(axial){
    keep=new Uint8Array(n)
    const station=i=>((Math.abs(pos[3*i])/.00175-54)*Math.sin(38*Math.PI/180)
                     +(421-pos[3*i+1]/.00175)*Math.cos(38*Math.PI/180))
    for(let i=0;i<n;i++)if(Math.abs(station(i)-79)<10)keep[i]=1
    // Flood this component. Independent of index or vertex ordering.
    for(let go=true;go;){
      go=false
      for(let i=0;i<idx.length;i+=3){
        const a=idx[i],b=idx[i+1],c=idx[i+2],sum=keep[a]+keep[b]+keep[c]
        if(sum>0&&sum<3){keep[a]=keep[b]=keep[c]=1;go=true}
      }
    }
    for(let i=0;i<idx.length;i+=3)pipeTris+=keep[idx[i]]
    assert(pipeTris>0&&pipeTris<tris)
  }
  function collapse(indices){
    const target=3*Math.max(indices.length===idx.length?60:30,Math.floor((indices.length/3-pipeTris)*ratio)+pipeTris)
    return simplify.simplifyWithAttributes(indices,pos,3,attrs,columns,importance,
      keep,target,.006,['LockBorder','ErrorAbsolute'])
  }
  const paired=!partner&&/^(Hair|Body|Face|Skirt|Skirt hem|Petticoat|Shirt|High collar|Collar|Neck ribbon|Cotton tail|Waistcoat|Tailcoat|Coat lining)$/.test(piece)
    ?bilateral(idx,pos,collapse,piece):null
  if(paired)source.mirrored.push({piece,material:g.materials[primitive.material].name,triangles:paired[0].length/3})
  const [next,error]=paired||collapse(new Uint32Array(idx))
  const kept=next.length&&next.length<idx.length
  if(kept&&piece==='Body'&&fabric==='Alice | Oat rib knit'){
    if(kneeFan(pos,next))console.log('Reconnected both inside knee rows')
  }
  if(partner)plans.set(partner,kept?next:null)
  if(!kept)return [tris,0]
  return compact(source,primitive,next,error)
}

function compact({g,data},primitive,next,error){
  const a=primitive.attributes,idx=data[primitive.indices],n=data[a.POSITION].length/3
  // Compact in the original vertex order. Copy complete source tuples, never
  // interpolate a new vertex, alter a normal or renormalise a skin weight.
  const remap=new Int32Array(n).fill(-1)
  for(const k of next)remap[k]=0
  let count=0
  for(let i=0;i<n;i++)if(remap[i]===0)remap[i]=count++
  const indices=new idx.constructor(next.length)
  for(let i=0;i<next.length;i++)indices[i]=remap[next[i]]
  data[primitive.indices]=indices
  g.accessors[primitive.indices].count=indices.length
  for(const id of Object.values(a)){
    const desc=g.accessors[id],src=data[id],d=widths[desc.type]
    assert.equal(desc.count,n)
    const reduced=new src.constructor(count*d)
    const lo=Array(d).fill(Infinity),hi=Array(d).fill(-Infinity)
    for(let i=0;i<n;i++){
      if(remap[i]<0)continue
      for(let j=0;j<d;j++){
        const x=src[i*d+j]
        reduced[remap[i]*d+j]=x
        if(x<lo[j])lo[j]=x
        if(x>hi[j])hi[j]=x
      }
    }
    if(desc.min)desc.min=lo
    if(desc.max)desc.max=hi
    desc.count=count
    data[id]=reduced
  }
  return [next.length/3,error]
}
function build(name,file) {
  const start=performance.now()
  const source=load(file),{g,data}=source
  const paired=partnerPlans(g,data),plans=new Map()
  source.mirrored=[]
  const totals={pairedPrimitives:paired.size/2,mirrored:source.mirrored,bytesIn:source.bytes,verticesIn:0,verticesOut:0,trianglesIn:0,trianglesOut:0,primitives:0,pieces:0,layers:{}}
  for(const node of g.nodes.filter(n=>n.mesh!==undefined)){
    const layer=node.extras.layer
    const sum=totals.layers[layer]??={before:0,after:0}
    totals.pieces++
    for(const p of g.meshes[node.mesh].primitives){
      const t=data[p.indices].length/3
      totals.primitives++
      totals.trianglesIn+=t
      totals.verticesIn+=data[p.attributes.POSITION].length/3
      const ratio=fraction(node.extras,g.materials[p.material].name,t)
      const [after]=reduce(source,p,ratio,node.extras.piece,paired.get(p),plans)
      totals.trianglesOut+=after
      totals.verticesOut+=data[p.attributes.POSITION].length/3
      sum.before+=t;sum.after+=after
    }
  }
  assert.equal(plans.size,0,'Unpaired mesh plan')
  totals.bytesOut=write(join(out,name+'.glb'),source)
  totals.elapsedMs=Math.round(performance.now()-start)
  console.log(name,totals)
  return totals
}
if(resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  await simplify.ready
  mkdirSync(out,{recursive:true})
  const report={Alice:build('Alice',alice),Rabbit:build('Rabbit',rabbit)}
  writeFileSync(join(out,'size.json'),JSON.stringify(report,null,2))
}
