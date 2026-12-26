// A tile of crossing yarn, random slubs, dyed fibres and fine guard hairs.
// Project in the neutral mesh's local space. The pattern bends with the skin.
// Each generation shares one 256 KiB tile between the two figures.
const fitted=new WeakSet()
const tiles=[]
function yarn(T,tweed){
  const n=256, px=new Uint8Array(n*n*4),tau=Math.PI*2
  let seed=840964
  function next(){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    return seed/4294967296
  }
  const bolts=Array.from({length:1024},next)
  const dye=(x,y)=>bolts[(x&31)+(y&31)*32]
  function byte(v){return Math.min(255,Math.max(0,Math.round(v*255)))}
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){
    const u=x/n*tau,v=y/n*tau
    const k=4*(y*n+x)
    let ridge,grain
    if(tweed){
      // Offset alternate rows. The flecks sit on the rounded tops of short floats.
      const warp=x/8+0.096*Math.sin(3*u+5*v)+.06*Math.sin(11*u-2*v)+.032*(next()-.5)
      const weft=y/8+0.134*Math.sin(2*u-8*v)+0.116*Math.sin(3*v+17*u)+.061*(next()-.5)
      const j=Math.floor(weft),lock=warp+.4*(j&1),i=Math.floor(lock)
      const a=lock-i,b=weft-j
      const width=a,length=b
      const core=Math.max(0,Math.sin(width*Math.PI))
      const crossover=.26+.74*Math.max(0,Math.sin(length*Math.PI))
      ridge=core**.68*crossover**1.05
      grain=(next()-.5)*.8+(next()-.5)*.44
      const strand=Math.cos(tau*(3*width+.124*Math.sin(14*u+9*v)+.24*length))
      const tint=.217*(dye(i,j)-.5)+.079*(dye(i,0)-.5)+.085*(dye(0,j)-.5)
      const dent=0.215*(Math.cos(width*tau)-.167*Math.cos(2.*length*tau))
      px[k]=byte(.243+.507*ridge+.084*strand+.399*grain+.7*tint-dent*.67)
      px[k+1]=byte(.43+.38*grain+.245*tint+.061*Math.cos(21*v+11*u)+.067*strand-.17*dent)
      px[k+2]=byte(Math.max(0,dye(i+4,j-1)-.655)*2.65*ridge*(.63+.64*next()))
    }else{
      // Each repeat has 32 threads each way. Use a two-over, two-under twill.
      const warp=x/8+.077*Math.sin(3*u+5*v)+.06*Math.sin(11*u-2*v)+.032*(next()-.5)
      const weft=y/8+.12*Math.sin(2*u-8*v)+.06*Math.sin(3*v+17*u)+.061*(next()-.5)
      const i=Math.floor(warp),j=Math.floor(weft)
      const up=((i-j)&3)<2
      const a=warp-i,b=weft-j
      const width=up?a:b,length=up?b:a
      const core=Math.max(0,Math.sin(width*Math.PI))
      const crossover=.39+.61*Math.max(0,Math.sin(length*Math.PI))
      ridge=core**.53*crossover**.47
      grain=(next()-.5)*.8+(next()-.5)*.44
      const strand=Math.cos(tau*(3*width+.124*Math.sin(14*u+9*v)+.23*length))
      const tint=.42*(dye(i,j)-.5)+.28*(dye(i,up?0:j)-.5)+.25*(dye(up?i:0,j)-.5)
      px[k]=byte(.19+.497*ridge+.064*strand+.298*grain+.69*tint)
      px[k+1]=byte(.43+.331*grain+.36*tint+.128*Math.cos(21*v+11*u)+.086*strand)
      px[k+2]=byte(Math.max(0,dye(i+4,j-1)-.816)*4.76*core*crossover*(.53+.88*next()))
    }
    px[k+3]=byte(.38+.45*Math.sin(v*27+.77*Math.cos(14*u))*.5+.48*grain+.193*ridge)
  }
  const t=new T.DataTexture(px,n,n)
  t.name=tweed?'Donegal and hopsack':'Melange and twill'
  t.wrapS=t.wrapT=1000 // RepeatWrapping
  t.minFilter=1008     // LinearMipmapLinearFilter
  t.magFilter=1006     // LinearFilter
  t.generateMipmaps=true
  t.anisotropy=2
  t.needsUpdate=true
  return t
}
const swatches={
  1:[68, 'diffuseColor.rgb *= max(.19,1.04+2.42*(textile.r-.52)+.93*(textile.g-.43)); diffuseColor.rgb+=vec3(.135,.138,.093)*textile.b;'],
  2:[53, 'diffuseColor.rgb *= max(.17,1.09+2.31*(textile.r-.52)+1.08*(textile.g-.43)); diffuseColor.rgb+=vec3(.133,.065,.052)*textile.b;'],
  3:[42, 'diffuseColor.rgb *= max(.62,.975+.687*(textile.r-.52)+.398*(textile.g-.43));'],
  4:[65, 'diffuseColor.rgb *= max(.45,1.0+1.411*(textile.r-.52)+.64*(textile.g-.43)+.129*cos(.44*threadPos.x)*sin(.424*threadPos.y)); diffuseColor.rgb+=vec3(.21,.132,.066)*textile.b;'],
  5:[48, 'diffuseColor.rgb *= max(.62,1.+.282*(textile.a-.516)+.348*(textile.g-.43));'],
  6:[49, 'diffuseColor.rgb *= max(.72,1.0+.45*(textile.r-.52)+.18*(textile.g-.43));']
}
const tailored={
  1:[83, 'diffuseColor.rgb *= max(.19,.967+3.100*(textile.r-.52)+.93*(textile.g-.43)); diffuseColor.rgb+=vec3(.146,.135,.091)*textile.b;'],
  2:[53, 'diffuseColor.rgb *= max(.17,1.147+2.841*(textile.r-.52)+1.08*(textile.g-.43)); diffuseColor.rgb+=vec3(.273,.122,.096)*textile.b;'],
  3:[53, 'diffuseColor.rgb *= max(.62,.97+1.123*(textile.r-.476)+.593*(textile.g-.43));'],
  4:[65, `
    diffuseColor.rgb *= max(.45,1.0+1.166*(textile.r-.52)+.576*(textile.g-.43)+.129*cos(.44*threadPos.x)*sin(.424*threadPos.y)); diffuseColor.rgb+=vec3(.14,.099,.048)*textile.b;
    vec2 f=threadPos.xy*vec2(.165,.145);
    float z=sin(f.y)+.79*sin(f.x);
    float glint=1.-smoothstep(.032,.19,abs(sin(z*2.7)));
    float fleck=glint*.102-.047;diffuseColor.rgb*=1.+fleck;
  `]
}
export function textile07(T,o,filtered=false,tuned=false,donegal=false) {
  const m=o.material
  if(!o.isMesh||!m?.isMeshStandardMaterial||fitted.has(m))return
  fitted.add(m)
  const k=/Merlot lining|Silk cravat|Bias piping/.test(m.name)?6:m.userData.weave
  if(!k||k===5&&!/Ivory undercoat/.test(m.name))return
  const tweed=donegal&&k<=4
  const which=tweed?1:0
  const tile=tiles[which]??=yarn(T,tweed)
  const [initial,finish]=(tweed?tailored:swatches)[k]
  const scale=tuned&&!tweed?({1:76,2:57}[k]||initial):initial
  const gain=tuned&&k<=2?(tweed?'1.2':'1.224'):'.75'
  const twill=filtered&&k<=3
  m.customProgramCacheKey=()=> 'woven07-'+k+(twill?'-twill':'')+(tuned?'-tuned':'')+(tweed?'-donegal':'')
  m.onBeforeCompile=shader=>{
    shader.uniforms.yarnMap={value:tile}
    const decl='varying vec3 threadPos;\nvarying vec3 threadNormal;\n'
    shader.vertexShader=decl+shader.vertexShader.replace('#include <begin_vertex>',
      '#include <begin_vertex>\nthreadPos=position/.00175; threadNormal=normal;')
    shader.fragmentShader='uniform sampler2D yarnMap;\n'+decl+shader.fragmentShader.replace('#include <color_fragment>',
      '#include <color_fragment>\n{\n'+[
        'vec3 p=threadPos/'+scale+'.0;',
        'vec3 w=abs(threadNormal);w*=w;w*=w;w/=max(.001,dot(vec3(1.),w));',
        tweed?'mat2 lean=mat2(.997,.073,-.073,.997);':'mat2 lean=mat2(.991,.133,-.133,.991);',
        'vec4 textile=w.x*texture2D(yarnMap,lean*p.zy)+w.y*texture2D(yarnMap,lean*p.xz)+w.z*texture2D(yarnMap,lean*p.xy);',
        // Restore mid-distance yarn contrast after trilinear filtering.
        // Taper at glancing angles and when a pixel spans a full thread.
        twill ? `
          float footprint=32.*max(length(dFdx(p)),length(dFdy(p)));
          float gain=1.+${gain}*smoothstep(.20,.38,footprint)*(1.-smoothstep(.72,1.30,footprint));
          vec2 dye=vec2(.52495,.43282);
          textile.rg=dye+gain*(textile.rg-dye);
        ` : '',
        finish
      ].join('\n')+'\n}')
  }
}
