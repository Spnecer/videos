//! An ink-and-gouache transfer function. Narrow lighting bands are broken up
//! by paper tooth. Depth discontinuities ink silhouettes and overlapping forms.
use crate::geom::*;
use crate::raster::{View,Sample,Shadow};
use std::f32::consts::TAU;

fn hash(x:i32,y:i32)->f32 {
    let mut z=(x as u32).wrapping_mul(0x1f123bb5)^(y as u32).wrapping_mul(0x5f356495);
    z^=z>>16;
    z=z.wrapping_mul(0x7feb352d);
    z^=z>>15;
    z=z.wrapping_mul(0x846ca68b);
    z^=z>>16;
    z as f32/4294967296.
}
fn ease(x:f32)->f32 {let q=x.clamp(0.,1.);q*q*(3.-2.*q)}
fn band(x:f32,start:f32,stop:f32)->f32 {ease((x-start)/(stop-start))}
fn noise(x:f32,y:f32)->f32 {
    let i=x.floor() as i32;
    let j=y.floor() as i32;
    let a=ease(x-i as f32);let b=ease(y-j as f32);
    let s0=(1.-a)*hash(i,j)+a*hash(i+1,j);
    let s1=(1.-a)*hash(i,j+1)+a*hash(i+1,j+1);
    s0*(1.-b)+s1*b-0.5
}

fn paper(view:&View,x:f32,y:f32,irregular:f32)->V {
    let dx=(x-424.)/525.; let dy=(y-440.)/632.;
    let rim=(0.89*dx*dx+dy*dy).min(1.0)*0.81;
    let wash=noise(x*0.006+8.,y*0.006)*0.024+irregular*0.021;
    let mut paint=V(1.0,0.963,0.866).mix(V(0.923,0.827,0.7),rim);
    paint=paint.mix(V(0.984,0.904,0.781),0.29*band(y,633.,902.));
    let mut shade=0.;
    if y>720. && y<940. {
        for &(cx,cy,w) in &view.feet {
            let footprint=|u:f32,v:f32,rx:f32,ry:f32|(-1.32*((u/rx).powi(2)+(v/ry).powi(2))).exp();
            let x=x-cx;let y=y-cy;
            if x.abs()<w*9. {
                shade+=0.48*footprint(x,y+1.1,w*1.14,3.8);
                shade+=0.27*footprint(x+w*0.43,y+0.9,w*1.62,8.);
                shade+=0.19*footprint(x+w*1.17,y+2.,w*2.7,16.);
            }
        }
    }
    paint=paint.mix(V(0.28,0.16,0.123),(shade*(1.+irregular*0.31)).min(0.93));
    paint+ONE*wash
}

fn contours(view:&View,ix:i32,iy:i32,p:Sample,k:Kind)->(f32,f32) {
    // A pressure-varying outer nib and a lighter, finer inner nib.
    let radius=if k==Kind::Hair {0.82} else {1.30};
    let d=(view.px*radius).round().max(1.) as i32;
    let mut edge=0f32;
    let mut gap=0f32;
    let mut kink=0f32;
    for (dx,dy) in [(d,0),(0,d),(-d,0),(0,-d)] {
        let q=view.at(ix+dx,iy+dy);
        if q.id==0 {
            edge=edge.max(if dy>0 || dx<0 {0.97}else{0.79});
        } else {
            let dz=p.z-q.z;
            // Freckles are tiny raised discs. Treat the adjacent skin as one surface.
            if k==Kind::Face && view.materials[q.mat as usize].kind==Kind::Freckle && dz.abs()<6.8 {
                continue;
            }
            if q.id!=p.id && k==Kind::Rabbit && view.materials[q.mat as usize].kind==Kind::Rabbit {
                // A fitted foot shares its fur with the ankle. Don't ink its hidden seam.
                gap=gap.max(band(dz,7.,17.)*0.48);
            } else if q.id!=p.id {
                gap=gap.max(if dz>0. {0.67} else {0.14});
            } else if dz>6.8 {
                gap=gap.max(band(dz,6.8,16.)*0.73);
            } else if dz>=0. {
                kink=kink.max((1.-p.normal.dot(q.normal)).clamp(0.,1.));
            }
        }
    }
    let strength=match k {
        Kind::Hair=>0.28,Kind::Face=>0.56,Kind::Thread=>0.,Kind::Gold=>0.65,
        Kind::Freckle=>0.,Kind::EyeDetail=>0.56,Kind::Eye|Kind::Glint=>0.11,_=>1.,
    };
    (edge,gap.max(kink*0.52)*strength)
}

fn ambient(view:&View,ix:i32,iy:i32,p:Sample)->f32 {
    let mut cavity=0.;
    for radius in [3.3,12.0] {
        let k=(radius*view.px) as i32;
        for (u,v) in [(k,0),(0,k),(-k,0),(0,-k),(k,k),(k,-k),(-k,-k),(-k,k)] {
            let q=view.at(ix+u,iy+v);
            let z=q.z-p.z;
            if q.id!=0 && z>0.25 && z<93. {
                let v=V(u as f32/view.px,-(v as f32)/view.px,z);
                let d=p.normal.dot(v.unit());
                cavity+=band(d,0.12,0.77)*(1.-z*0.009);
            }
        }
    }
    (cavity*0.065).min(0.64)
}

fn pigment(m:Finish,base:V)->V {
    let b=base.map(|t|t.max(0.).sqrt());
    match m.kind {
        Kind::Skirt=>b*V(0.74,1.30,1.26),
        Kind::Coat=>b*V(1.45,0.85,1.03),
        Kind::Face=>b*V(1.17,1.17,1.19)+V(0.022,0.026,0.021),
        Kind::Hair=>b*V(1.17,0.96,0.81),
        Kind::Eye=>b*V(1.10,1.05,1.06),
        Kind::Rabbit=>b*V(1.025,1.054,1.10),
        Kind::Ear=>b.mix(V(0.89,0.559,0.427),0.50),
        _=>b*V(1.02,1.025,1.06)
    }
}
fn wash(m:Finish,base:V,normal:V,eye:V,solar:V,visibility:f32,occ:f32,irregular:f32,x:f32,y:f32)->V {
    use Kind::*;
    let pigment=pigment(m,base);
    let n=normal;
    let half=(eye+solar).unit();
    let facing=n.dot(eye);
    let reflect=n*(2.*facing)-eye;
    let t=n.dot(solar)+0.063*irregular;
    let light=t*(0.6+0.4*visibility)-(1.-visibility)*0.22-occ*0.51;
    let blue=V(0.67,0.64,0.73);
    let honey=V(1.09,1.051,0.978);
    let bounce=band(-n.1,0.18,0.8)*0.062;
    let style=0.28*band(light,-0.37,-0.21)+0.44*band(light,0.079,0.173)
        +0.21*band(light,0.60,0.69)+0.07*band(light,0.82,0.87);
    let s=style*0.81+0.19*band(light,-0.52,0.79);
    let mut shade=blue.mix(honey,s);
    let mut offset=V(0.035,0.009,0.014)*(1.-s)+V(0.98,0.5,0.25)*bounce;
    if matches!(m.kind,Rabbit|Ear) {
        shade=V(0.774,0.738,0.733).mix(V(1.036,1.049,1.065),s);
    }
    if m.kind==Face {
        shade=V(0.82,0.648,0.643).mix(V(1.12,1.17,1.19),s);
        offset=V(0.106,0.036,0.038)*(1.-s);
    }
    let mut paint=(pigment*shade+offset)*(1.-0.51*occ);
    let rim=band(1.-facing,0.62,0.95)*band(n.dot(V(0.75,0.7,-0.11)),0.13,0.73);
    let luster=band(n.dot(half)+irregular*0.023,0.935,0.963);
    if m.kind==Gold {
        let q=reflect.dot(V(0.51,0.82,0.25));
        let strip=band((q+0.095).abs(),0.085,0.10);
        let lit=band(q,-0.64,0.97);
        let dark=V(0.326,0.157,0.037);
        let gilded=dark.mix(V(1.,0.718,0.257),lit*0.74+0.22)*strip;
        let white=band(q,0.768,0.82).max(1.-strip)*0.975;
        let metal=gilded.mix(V(1.,0.96,0.729),white)*(1.-occ*0.26);
        paint=paint.mix(metal,m.metal);
    } else if m.kind==Glint {
        return V(1.,0.997,0.948)
    } else if m.kind==Thread {
        return V(1.,0.992,0.924)
    } else if m.kind==Eye {
        paint=pigment*(0.85+0.29*style)+ONE*(luster*0.146);
    } else {
        // Flecks of paint across curved fabric and polished leather.
        let mut glint=0.35*luster*m.gloss.powi(2);
        if m.kind==Hair {
            glint+=band(n.1,0.18,0.29)*(1.-band(n.1,0.45,0.52))*0.094*visibility;
        }
        paint=paint.mix(V(1.,0.874,0.55),glint+rim*0.27);
    }
    let hatch_phase=(x*0.83+y*0.52)*TAU/4.45 + 1.13*irregular;
    let hatch=band(hatch_phase.cos(),0.66,0.96)*(1.-band(light,-0.35,0.24));
    let h=match m.kind {
        Eye|EyeDetail|Glint|Freckle=>0., Hair|Face=>0.055,
        Rabbit=>0.089, Skirt|Coat=>0.236,_=>0.185
    };
    if matches!(m.kind,Skirt|Coat){
        let warp=band(((x*0.74-y*0.46)*TAU/3.3+irregular).cos(),0.62,0.94);
        paint=paint+ONE*(0.024*warp*style);
    }
    paint*(1.-h*hatch)
}

pub fn render(view:&View,sm:&Shadow,aa:usize)->Vec<u8> {
    let mut pixels=vec![0u8;3*view.width*view.height/(aa*aa)];
    for j in 0..view.height/aa {
        for i in 0..view.width/aa {
            let x=(i as f32+0.5)*aa as f32/view.px;
            let y=(j as f32+0.5)*aa as f32/view.px;
            let grain=hash(i as i32,j as i32)-0.5;
            let irregular=noise(x*0.126,y*0.126)*0.7+noise(x*0.427,y*0.427)*0.38+grain*0.27;
            let mut paint=V::default();
            let mut paper_sample=None;
            let mut extra_tooth=0.;
            for v in 0..aa {
                for u in 0..aa {
                    let ix=(i*aa+u) as i32;
                    let iy=(j*aa+v) as i32;
                    let p=view.at(ix,iy);
                    if p.id==0 {
                        let ground=paper_sample.get_or_insert_with(||paper(view,x,y,irregular));
                        paint=paint+*ground;
                        continue
                    }
                    let m=view.materials[p.mat as usize];
                    if !matches!(m.kind,Kind::Face|Kind::Freckle|Kind::EyeDetail|Kind::Eye|Kind::Glint) {
                        extra_tooth+=1.;
                    }
                    let (edge,kink)=contours(view,ix,iy,p,m.kind);
                    let occ=ambient(view,ix,iy,p);
                    // Match each depth and normal to its own sample on the sensor.
                    let sx=(ix as f32+0.5)/view.px;
                    let sy=(iy as f32+0.5)/view.px;
                    let visibility=sm.visibility(view.position(sx,sy,p.z),p.normal);
                    let eye=crate::raster::towards_eye(sx,sy,view.eye_distance_inv);
                    let col=wash(m,p.albedo,p.normal,eye,sm.light(),visibility,occ,irregular,sx,sy);
                    let mut density=edge.max(kink)*(0.922+0.17*irregular);
                    if matches!(m.kind,Kind::Gold | Kind::Eye) {density*=0.58;}
                    if m.kind==Kind::Hair {density*=0.69;}
                    if m.kind==Kind::Thread {density=edge*0.48;}
                    if m.kind==Kind::Glint {density=0.;}
                    let ink=V(0.085,0.031,0.033)+col*0.119;
                    paint=paint+col.mix(ink,density.clamp(0.,1.));
                }
            }
            let n=(aa*aa) as f32;
            paint=paint*(1./n);
            let tint=grain*(0.031+0.024*extra_tooth/n)+irregular*0.02;
            let pos=(j*(view.width/aa)+i)*3;
            for (dst,s) in pixels[pos..pos+3].iter_mut().zip([paint.0,paint.1,paint.2]){
                *dst=((s+tint)*255.+0.5).clamp(0.,255.) as u8;
            }
        }
    }
    pixels
}
