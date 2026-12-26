//! A perspective and orthographic scan converter with a geometry pass and a light-space pass.
//! The design grid is 853x973. All following filters operate in design pixels.
use crate::geom::*;

#[derive(Clone, Copy, Default)]
pub struct Sample {
    pub z:f32, pub normal:V, pub albedo:V, pub id:u16, pub mat:u16,
}
pub struct View {
    pub samples:Vec<Sample>, pub width:usize, pub height:usize,
    inv_distance:f32,
    pub eye_distance_inv:f32,
    pub px:f32, pub materials:Vec<Finish>, pub feet:Vec<(f32,f32,f32)>,
}
const AIM:V=V(426.5,486.5,0.);
const UNIT:f32=973./977.8894;
fn project(p:V,inv:f32)->V {
    AIM+(p-AIM)*(1./(1.-p.2*inv))
}
fn unproject(p:V,inv:f32)->V {
    AIM+(p-AIM)*(1./(1.+p.2*inv))
}
// The depth factor cancels when a projected point is turned into a ray.
// x and y are on the top-left sensor grid. Positions in the studio are y-up.
pub fn towards_eye(x:f32,y:f32,inv:f32)->V {
    if inv==0. {return Z}
    (Z+V(AIM.0-x,AIM.1-973.+y,0.)*inv).unit()
}
impl View {
    pub fn position(&self,x:f32,y:f32,z:f32)->V {
        unproject(V(x,973.-y,z),self.inv_distance)
    }
    pub fn at(&self,x:i32,y:i32)->Sample {
        if x>=0 && y>=0 && x<self.width as i32 && y<self.height as i32 {
            self.samples[y as usize*self.width+x as usize]
        } else {Sample::default()}
    }
}
const DIM:usize=1696;
pub struct Shadow {
    sun:V, u:V, v:V,
    map:Vec<f32>
}
impl Shadow {
    pub fn new()->Self {
        let sun=V(0.61,0.84,0.64).unit();
        let u=Y.cross(sun).unit();
        let v=sun.cross(u).unit();
        Self{sun,u,v,map:vec![-1e5;DIM*DIM]}
    }
    pub fn light(&self)->V {self.sun}
    fn project(&self,point:V)->V {
        let p=point-V(425.,445.,0.);
        V(self.u.dot(p)*1.23+848.,self.v.dot(p)*1.23+848.,self.sun.dot(p))
    }
    pub fn visibility(&self,pos:V,n:V)->f32 {
        let p=self.project(pos+n*1.25);
        let x=p.0 as i32;
        let y=p.1 as i32;
        let mut lit=0;
        if x<2 || y<2 || x as usize>=DIM-2 || y as usize>=DIM-2 {return 1.}
        for j in -1..=1 {
            for i in -1..=1 {
                let t=self.map[(x+i) as usize+(y+j) as usize*DIM];
                if t<=p.2+1.1 {lit+=1;}
            }
        }
        lit as f32/9.
    }
}

// Barycentric interpolation in the sensor plane is exact for an orthographic lens.
fn triangle(width:usize,height:usize,a:V,b:V,c:V,mut write:impl FnMut(usize,f32,V)) {
    let v=b-a; let w=c-a;
    let det=v.0*w.1-v.1*w.0;
    if det.abs()<0.000002 {return;}
    let x0=(a.0.min(b.0).min(c.0)-0.5).ceil().max(0.) as usize;
    let y0=(a.1.min(b.1).min(c.1)-0.5).ceil().max(0.) as usize;
    let x1=(a.0.max(b.0).max(c.0)+0.5).floor().min(width as f32) as usize;
    let y1=(a.1.max(b.1).max(c.1)+0.5).floor().min(height as f32) as usize;
    let dv=w.1/det; let dw=-v.1/det;
    for y in y0..y1 {
        let dy=y as f32+0.5-a.1;
        let dx=x0 as f32+0.5-a.0;
        let mut h=(dx*w.1-dy*w.0)/det;
        let mut k=(v.0*dy-v.1*dx)/det;
        for x in x0..x1 {
            if h>=-1e-6 && k>=-1e-6 && h+k<=1.000001 {
                write(y*width+x,a.2+h*v.2+k*w.2,V(1.-h-k,h,k));
            }
            h+=dv;
            k+=dw;
        }
    }
}

pub fn scan(models:&[(&[Batch],f32,f32)],width:usize,height:usize,studio:bool,rays:bool)->(View,Shadow) {
    let px=height as f32/973.;
    let inv_distance=if studio {1./(3500.*UNIT)} else {0.};
    let eye_distance_inv=if rays {inv_distance} else {0.};
    let mut view=View{inv_distance,eye_distance_inv,px,width,height,feet:Vec::new(),samples:vec![Sample::default();width*height],materials:Vec::new()};
    let mut shadow=Shadow::new();
    let pitch:f32=if studio {2.55} else {2.};
    let (s,c)=pitch.to_radians().sin_cos();
    let rotate=|p:V|V(p.0,c*p.1-s*p.2,c*p.2+s*p.1);
    let mut id_offset=0;
    for &(batches,center,zoom) in models {
        let mut contact_points:Vec<V>=Vec::new();
        for b in batches {
            let mat=view.materials.len() as u16;
            view.materials.push(b.finish);
            let mut sensor=Vec::with_capacity(b.vertices.len());
            let mut sun=Vec::with_capacity(b.vertices.len());
            for vert in &b.vertices {
                let pos=vert.pos*(zoom/0.00175);
                let p=if studio {
                    rotate(pos+V(center+33.4,-370.75,0.))*UNIT+AIM
                } else {rotate(vert.pos)*(zoom/0.00175)+V(center,114.,0.)};
                let uv=if studio {project(p,inv_distance)} else {p};
                if if studio {pos.1<7.} else {p.1<121.} {contact_points.push(uv);}
                sensor.push(V(uv.0*px,(973.-uv.1)*px,uv.2));
                sun.push(shadow.project(p));
            }
            for &[i,j,k] in &b.indices {
                triangle(DIM,DIM,sun[i],sun[j],sun[k],|idx,z,_|{
                    if z>shadow.map[idx] {shadow.map[idx]=z;}
                });
                let (a,t,u)=(b.vertices[i],b.vertices[j],b.vertices[k]);
                triangle(width,height,sensor[i],sensor[j],sensor[k],|idx,z,w|{
                    let target=&mut view.samples[idx];
                    if target.id==0 || z>target.z {
                        let w=if studio {
                            // Convert screen weights to object weights before shading.
                            let r=V(sensor[i].2,sensor[j].2,sensor[k].2)*inv_distance+ONE;
                            w*r*(1./(1.+z*inv_distance))
                        } else {w};
                        let mut normal=rotate(a.norm*w.0+t.norm*w.1+u.norm*w.2).unit();
                        let eye=towards_eye(((idx%width) as f32+0.5)/px,((idx/width) as f32+0.5)/px,eye_distance_inv);
                        if normal.dot(eye)<0. {normal=normal*(-1.);}
                        let albedo=a.color*w.0+t.color*w.1+u.color*w.2;
                        *target=Sample{z,normal,albedo,mat,id:id_offset+b.object};
                    }
                });
            }
        }
        // Estimate foot contact patches from the lowest vertices, without a floor mesh.
        contact_points.sort_by(|a,b|a.0.total_cmp(&b.0));
        let mut start=0;
        for i in 1..=contact_points.len() {
            if i==contact_points.len() || contact_points[i].0-contact_points[i-1].0>4. {
                let row=&contact_points[start..i];
                let lo=row[0].0; let hi=row.last().unwrap().0;
                let bottom=row.iter().map(|p|973.-p.1).fold(f32::NEG_INFINITY,f32::max);
                if hi-lo>5. {view.feet.push(((lo+hi)*0.5,bottom,(hi-lo)*0.5));}
                start=i;
            }
        }
        id_offset+=256;
    }
    (view,shadow)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn perspective_points_round_trip() {
        let d=1./(3500.*UNIT);
        for p in [V(125.,14.,-79.),AIM,V(734.,780.,109.)] {
            let e=unproject(project(p,d),d)-p;
            assert!(e.dot(e)<1e-6);
        }
    }

    #[test]
    fn depth_decides_which_surface_is_visible() {
        let surface=|z:f32,object:u16| {
            let vertices=[(-0.2,0.3),(0.2,0.3),(0.,0.9)].map(|(x,y)|Vertex{
                pos:V(x,y,z),norm:Z,color:ONE
            }).to_vec();
            Batch{vertices,indices:vec![[0,1,2]],object,
                finish:Finish{albedo:ONE,kind:Kind::Cotton,gloss:0.,metal:0.}}
        };
        let mut geometry=[surface(0.,1),surface(0.12,2)];
        for _ in 0..2 {
            let(view,_)=scan(&[(&geometry,125.,1.)],250,973,false,false);
            assert_eq!(view.at(125,548).id,2);
            assert_eq!(view.at(125,20).id,0);
            geometry.reverse();
        }
    }

    #[test]
    fn raster_weights_interpolate_vertex_depth() {
        let mut covered=0;
        triangle(4,4,V(0.,0.,1.),V(4.,0.,5.),V(0.,4.,9.),|index,z,w|{
            let x=(index%4) as f32+0.5;
            let y=(index/4) as f32+0.5;
            assert!((z-(1.+x+2.*y)).abs()<1e-6);
            assert!((w.dot(ONE)-1.).abs()<1e-6);
            covered+=1;
        });
        assert_eq!(covered,10);
    }
}

#[test]
fn view_ray_follows_projected_geometry() {
    let inv=1./(3500.*UNIT);
    for dx in [-300.,0.,300.] {
        for dy in [-370.,0.,370.] {
            for z in [-150.,0.,150.] {
                let p=AIM+V(dx,dy,z);
                let pixel=project(p,inv);
                let d=towards_eye(pixel.0,973.-pixel.1,inv)-(Z+(AIM-p)*inv).unit();
                assert!(d.dot(d)<1e-12);
                assert_eq!(towards_eye(pixel.0,973.-pixel.1,0.).2,1.);
            }
        }
    }
    assert!(V(1.,0.,0.04).dot(towards_eye(AIM.0+300.,AIM.1,inv))<0.);
}
