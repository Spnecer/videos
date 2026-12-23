import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const $=s=>document.getElementById(s),v=document.querySelector('video'),stage=$('stage'),view=$('view'),dock=$('dock');
const tips=[
'A teal link delivers the video. Orange paths show echoes. Select a label to move closer.',
'IMT-2030 includes sensing among six usage scenarios. The port illustrates one possible design.',
'The teal path connects the base station to the crane cab. The film shows how symbols carry the picture.',
'Eight antenna elements steer a beam. The translucent fan shows its direction schematically.',
'The first echo travels 60 metres in 200 ns. Half the journey is the return trip.',
'The posts differ in range by one metre. Watch the white trace split as the bandwidth increases.',
'More spectrum admits more noise. The capacity readout assumes fixed received power and white noise.',
'An indirect path via the quay can mimic another target. Look for the second station as the camera moves.',
'The network has two jobs. Deliver the video and distinguish reflections from real obstacles.',
'Explore the port at your own pace. The viewing guide contains the references and the calculations.'
];
let following=true,labels=true,manual=false,cc=false,chapter=-1,current=-1,ready=false,fly=null,renderer,controls,world,cam,objects,base;
const V=(...a)=>new T.Vector3(...a),tx=V(-24,9,4),cab=V(11,17.7,4.3),p1=V(Math.sqrt(851)-24,2,4),p2=V(Math.sqrt(912)-24,2,4),relay=V(30,7,-10),wall=V(-8,0,-15);
const views={Port:[[40,36,64],[0,6,0]],Radio:[[-32,13,16],[-24,8,4]],Crane:[[4,20,20],[13,15,2]],Posts:[[7.8,3.8,8.2],[5.7,1.48,4]]};
const pad=x=>String(Math.floor(x)).padStart(2,'0'),fmt=t=>pad(t/60)+':'+pad(t%60);
guide.chap.forEach(([t,s],i)=>$('chap').add(new Option(fmt(t)+'  '+s,i)));
function play(){if(v.paused)v.play().catch(e=>$('error').textContent=e.message);else v.pause()}
v.onclick=play;$('play').onclick=play;v.onplay=()=>$('play').textContent='Ⅱ Pause';v.onpause=()=>$('play').textContent='▶ Play';
$('seek').oninput=e=>{v.currentTime=+e.target.value;tick(true)};
$('chap').onchange=e=>{v.currentTime=guide.chap[+e.target.value][0]+.01;manual=false;tick(true)};
$('speed').onchange=e=>v.playbackRate=parseFloat(e.target.value);
$('cc').onclick=()=>{cc=!cc;$('cc').classList.toggle('on',cc);tick(true)};
$('mute').onclick=()=>{v.muted=!v.muted;$('mute').textContent=v.muted?'Unmute':'Mute'};
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
$('range').oninput=()=>{manual=true;tick(true)};$('sync').onclick=()=>{manual=false;tick(true)};
function follow(val){following=val;fly=null;$('follow').classList.toggle('on',val);$('tip').textContent=val?'Drag to orbit　·　Scroll to zoom　·　Right-drag to pan':'Free camera　·　F to resume the guided view'}
$('follow').onclick=()=>{follow(true);tick(true)};
function go(k){if(!ready)return;follow(false);fly={time:performance.now(),from:cam.position.clone(),focus:controls.target.clone(),end:V(...views[k][0]),to:V(...views[k][1])}}
for(const b of document.querySelectorAll('[data-view]'))b.onclick=()=>go(b.dataset.view)
$('tags').onclick=()=>{labels=!labels;$('tags').textContent=labels?'Labels':'Labels off';tick(true)};
$('swap').onclick=()=>{
 const sw=document.body.classList.toggle('swap');
 const dest=sw?stage:dock,playing=!v.paused;
 if(dest.moveBefore)dest.moveBefore(v,null);else {dest.append(v);if(playing)setTimeout(()=>{if(v.paused)v.play().catch(()=>{})},0)}
 (sw?dock:stage).append(view);
 $('type').textContent=sw?'LIVE MODEL':'ORIGINAL FILM';$('swap').textContent=sw?'Enlarge model ⇄':'Enlarge film ⇄';size()
};
document.addEventListener('keydown',e=>{
 if(e.target.matches('input,select')||e.ctrlKey||e.altKey||e.metaKey)return;
 if(e.code==='Space'){e.preventDefault();play()}
 if(e.code==='KeyF')$('follow').click();
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();v.currentTime=Math.max(0,Math.min(v.duration,v.currentTime+(e.key==='ArrowRight'?5:-5)))}
});
const scope=$('scope').getContext('2d');
let lastB=-1;
function plot(B){
 if(lastB===B)return;lastB=B;$('range').value=B;
 $('results').innerHTML='<span>'+B+' MHz</span><span>'+(150/B).toFixed(3)+' m</span><span>'+Math.round(B*Math.log2(1+1500/B))+' Mb/s</span>';
 scope.clearRect(0,0,680,196);scope.font='22px monospace';scope.textAlign='center';
 for(let i=0;i<4;i++){let x=55+i*190;scope.fillStyle=i===1||i===2?'#ffd14c':'#afc9ca';scope.fillRect(x,10,2,144);scope.fillText(i+29+' m',x,184)}
 let sinc=x=>x===0?1:(Math.sin(Math.PI*x)/(Math.PI*x))**2;
 scope.lineWidth=5;scope.strokeStyle='#fffdf6';scope.beginPath();
 for(let x=0;x<=680;x++){let q=(x-245)/190;scope.lineTo(x,153-76*(sinc(q*B/150)+sinc((q-1)*B/150)))}
 scope.stroke()
}
const pins=[],paths=[],keys=new Set();
const moves=['KeyW','KeyS','KeyA','KeyD','KeyQ','KeyE'];
document.addEventListener('keydown',e=>{
 if(e.ctrlKey||e.metaKey||e.altKey||!ready||!moves.includes(e.code)||e.target.matches('input,select'))return;
 e.preventDefault();follow(false);keys.add(e.code)
});
document.addEventListener('keyup',e=>keys.delete(e.code));window.addEventListener('blur',()=>keys.clear());
let lastMove=performance.now();
function move(){
 const now=performance.now(),dt=Math.min(.12,(now-lastMove)/1000);lastMove=now;
 if(!keys.size||!ready)return;
 const step=(a,b)=>Number(keys.has('Key'+a))-Number(keys.has('Key'+b));
 const dir=cam.getWorldDirection(new T.Vector3());dir.y=0;dir.normalize();
 const right=dir.clone().cross(cam.up);
 const delta=dir.multiplyScalar(step('W','S')).addScaledVector(right,step('D','A'));
 delta.y=step('E','Q');delta.normalize().multiplyScalar(dt*Math.min(17,Math.max(3,cam.position.distanceTo(controls.target)*.34)));
 delta.y=Math.max(.4-cam.position.y,delta.y);
 cam.position.add(delta);controls.target.add(delta);current=-1
}
function pin(label,pos,key){
 const b=document.createElement('button');b.textContent=label;b.onclick=()=>go(key);view.append(b);pins.push({b,pos})
}
function route(pts,col,start,end=999){
 let g=new T.Group();world.add(g);
 let curve=new T.CurvePath();
 for(let i=1;i<pts.length;i++)curve.add(new T.LineCurve3(pts[i-1],pts[i]));
 let m=new T.MeshBasicMaterial({color:col});
 g.add(new T.Mesh(new T.TubeGeometry(curve,64,.072,6,false),m));
 const dots=Array.from({length:6},()=>{let obj=new T.Mesh(new T.SphereGeometry(.21,10,8),m);g.add(obj);return obj});
 paths.push({g,curve,dots,start,end})
}
function size(){if(!renderer||!cam)return;let w=view.clientWidth,h=view.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();tick(true)}
function draw(t,frame){
 const m=motion[frame],stamp=performance.now();
 if(following){
  cam.position.fromArray(m);controls.target.fromArray(m,3);
  cam.position.sub(controls.target).multiplyScalar(Math.max(1,1.45/cam.aspect)).add(controls.target)
 }else if(fly){
  let x=Math.min(1,(stamp-fly.time)/760);x=x*x*(3-2*x);
  cam.position.lerpVectors(fly.from,fly.end,x);controls.target.lerpVectors(fly.focus,fly.to,x);if(x===1)fly=null
 }
 controls.update();cam.updateMatrixWorld();
 objects.Truck.position.x=(t*2.7+16)%61-32;
 objects.Hoist.position.y=m[8];objects.Ropes.scale.y=1-m[8]/11.35;objects.Ropes.position.y=17.2*(1-objects.Ropes.scale.y);
 objects.Relay.visible=t>=242.792;
 for(const {g,curve,dots,start,end} of paths){
  g.visible=t>=start&&t<end;if(g.visible)dots.forEach((v,i)=>v.position.copy(curve.getPointAt((t*.43+i/6)%1)))
 }
 base.visible=t>=76&&t<97;base.rotation.y=(m[6]-21)*Math.PI/180;
 for(const {b,pos} of pins){
  const q=pos.clone().project(cam);
  b.hidden=!labels||q.z>1||q.z<0||Math.abs(q.x)>.87||q.y>.67||q.y<-.91;
  b.style.left=(q.x+1)*50+'%';b.style.top='calc('+(1-q.y)*50+'% - 16px)'
 }
 renderer.render(world,cam)
}
function tick(force=false){
 const t=v.currentTime,frame=Math.min(motion.length-1,Math.floor(t*24));
 if(!force&&frame===current&&!fly)return;current=frame;
 $('clock').textContent=fmt(t);$('seek').value=t;
 let n=guide.chap.findLastIndex(([a])=>t>=a);
 if(n!==chapter){chapter=n;$('name').textContent=guide.chap[n][1];$('description').textContent=tips[n];$('chap').value=n}
 $('caption').textContent=cc?(guide.cues.find(([a,b])=>a<=t&&t<b)?.[2]||''):'';
 plot(manual?+$('range').value:Math.round(motion[frame][7]));
 if(ready)draw(t,frame)
}
function loop(){move();tick();requestAnimationFrame(loop)}
function setup(model){
 world=new T.Scene();world.background=new T.Color('#f6f2e7');world.add(model);
 objects=Object.fromEntries(['Radio','Relay','Hoist','Ropes','Truck','Cab','Crane','Post30','Post31'].map(k=>[k,model.getObjectByName(k)]));
 model.traverse(o=>{if(o.isMesh){o.castShadow=o.receiveShadow=true;o.material=new T.MeshLambertMaterial({color:o.material.color,side:T.DoubleSide})}});
 world.add(new T.HemisphereLight(0xfffcf3,0xffefd8,1.75));
 const sun=new T.DirectionalLight(0xfff8ec,2.05);sun.position.set(-32,56,24);sun.castShadow=true;
 Object.assign(sun.shadow.camera,{top:47,bottom:-47,left:-51,right:51,near:1,far:155});sun.shadow.mapSize.set(renderer.getPixelRatio()<1?768:2048,renderer.getPixelRatio()<1?768:2048);sun.shadow.normalBias=.05;world.add(sun);
 cam=new T.PerspectiveCamera(42,1,.08,550);cam.position.set(44,34,66);
 controls=new OrbitControls(cam,renderer.domElement);controls.minDistance=1.2;controls.maxDistance=164;controls.maxPolarAngle=Math.PI*.493;
 controls.addEventListener('start',()=>follow(false));
 controls.addEventListener('change',()=>{if(!following&&!fly)current=-1});
 pin('BASE STATION',V(-24,10.5,4),'Radio');pin('CRANE CAB',V(11,17.7,4.3),'Crane');pin('TWO POSTS',V(5.7,2.06,4),'Posts');
 route([tx,cab],0x008874,0);route([tx,p1],0xee5627,0,52.75);route([tx,p1],0xee5627,97);
 route([p1,tx.clone().add(V(0,-.52,0))],0xb43520,97);route([tx,p2],0xff932d,131);
 route([tx,wall,p1],0x173247,236.333);route([relay,p1],0x008874,242.792);
 base=new T.Group();base.position.copy(tx);world.add(base);
 let cone=new T.Mesh(new T.ConeGeometry(4.5,36,40,1,true),new T.MeshBasicMaterial({color:0x00c98e,transparent:true,opacity:.2,depthWrite:false,side:T.DoubleSide}));
 cone.position.copy(cab).sub(tx).normalize().multiplyScalar(18);cone.quaternion.setFromUnitVectors(V(0,-1,0),cone.position.clone().normalize());base.add(cone);
 ready=true;size();$('error').textContent='';window.loaded=true;
}
function fail(err){$('error').textContent='The 3D view requires WebGL 2. Use Enlarge film to continue. '+err.message;console.error(err)}
loop();
try{
 renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'});
 const gl=renderer.getContext(),dbg=gl.getExtension('WEBGL_debug_renderer_info');
 const soft=dbg&&/swiftshader|llvmpipe|software/i.test(gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL));
 renderer.setPixelRatio(soft?.8:Math.min(1.6,devicePixelRatio));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
 view.append(renderer.domElement);new ResizeObserver(size).observe(view);
 const bytes=Uint8Array.from(atob(window.mesh),c=>c.charCodeAt(0));window.mesh=null;
 new GLTFLoader().parse(bytes.buffer,'',g=>setup(g.scene),fail)
}catch(e){fail(e)}
