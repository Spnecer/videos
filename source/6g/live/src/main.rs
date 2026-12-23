// Bake camera poses, moving cargo and radio overlays at the film's 24 fps.
use fframes::{Frame,AnimateRuntimeInput,animation::{AnimationRuntime,Easing}};
fn tween(f:&Frame,t:f32,d:f32,a:f32,b:f32)->f32{
 let easing=AnimationRuntime::new(d,&Easing::EaseInOut);
 f.animate_runtime(AnimateRuntimeInput{on_second:t,from:a,to:b,animation_runtime:&easing})
}
fn smooth(f:&Frame,t:f32,d:f32)->f32{
 let easing=AnimationRuntime::new(d,&Easing::Linear);
 let q:f32=f.animate_runtime(AnimateRuntimeInput{on_second:t,from:0.,to:1.,animation_runtime:&easing});
 q*q*(3.-2.*q)
}
fn main(){
 // Three.js coordinates. Each row has cue time, transition length, camera and focus.
 let shots:[[f32;8];13]=[
 [0.,1.,44.,34.,66.,0.,6.,0.],
 [4.,11.,22.,24.,67.,-1.,6.,0.],
 [15.,36.,-29.,27.,63.,-1.,7.,0.],
 [52.75,4.,35.,21.,31.,16.,12.,-7.],
 [73.,5.,-38.,16.,24.,-24.,8.,1.],
 [86.,9.,-47.,25.,43.,0.,7.,0.],
 [97.,6.,-12.,24.,42.,-10.,5.,3.],
 [119.,6.,-8.,43.,13.,-11.,2.,3.],
 [140.,5.,11.,6.,14.,5.,1.5,4.],
 [184.,6.,36.,29.,47.,0.,7.,0.],
 [220.,6.,-35.,15.,20.,-22.,7.,1.],
 [233.,5.,4.,46.,26.,-6.,4.,-2.],
 [250.,28.,44.,34.,66.,0.,6.,0.]];
 println!("[");
 for i in 0..6794 {
 let f=Frame::new(i,i,24);let t=i as f32/24.;
 let mut p=shots[0][2..].to_vec();
 for (a,b) in shots.iter().zip(shots.iter().skip(1)){
 if t<b[0]{break}
 for k in 0..6{p[k]=tween(&f,b[0],b[1],a[k+2],b[k+2]);}
 }
 p.push(21.*smooth(&f,89.07933,5.556));
 let freq=if t<173.08333 {smooth(&f,151.49583,5.4625)}
 else if t<187.29167 {smooth(&f,180.54208,2.64417)}
 else if t<203.20833 {smooth(&f,196.71958,4.54958)}
 else {smooth(&f,211.26833,6.39167)};
 p.push(100.+300.*freq);
 let q=t%28.;
 p.push(tween(&f,t-q,14.,0.,5.)-tween(&f,t-q+14.,14.,0.,5.));
 println!("[{}]{}",p.iter().map(|x|format!("{x:.3}")).collect::<Vec<_>>().join(","),if i==6793{""}else{","});
 }
 println!("]");
}
