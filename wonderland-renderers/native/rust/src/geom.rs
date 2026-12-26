//! Small orthographic geometry toolkit. Colours are linear until shading.
use std::ops::{Add, Sub, Mul};

#[derive(Clone, Copy, Default, Debug)]
pub struct V(pub f32,pub f32,pub f32);

impl V {
    pub fn dot(self,b:V)->f32 { self.0*b.0+self.1*b.1+self.2*b.2 }
    pub fn cross(self,b:V)->V {
        V(self.1*b.2-self.2*b.1,self.2*b.0-self.0*b.2,self.0*b.1-self.1*b.0)
    }
    pub fn unit(self)->V { self * self.dot(self).max(1e-18).sqrt().recip() }
    pub fn map(self,f:impl Fn(f32)->f32)->V {V(f(self.0),f(self.1),f(self.2))}
    pub fn mix(self,b:V,t:f32)->V {self+(b-self)*t}
}
impl Add for V { type Output=V; fn add(self,b:V)->V{ V(self.0+b.0,self.1+b.1,self.2+b.2) } }
impl Sub for V { type Output=V; fn sub(self,b:V)->V{ V(self.0-b.0,self.1-b.1,self.2-b.2) } }
impl Mul<f32> for V { type Output=V; fn mul(self,b:f32)->V{ V(self.0*b,self.1*b,self.2*b) } }
impl Mul for V { type Output=V; fn mul(self,b:V)->V{ V(self.0*b.0,self.1*b.1,self.2*b.2) } }
pub const ONE:V=V(1.,1.,1.);
pub const X:V=V(1.,0.,0.);
pub const Y:V=V(0.,1.,0.);
pub const Z:V=V(0.,0.,1.);

#[derive(Clone,Copy)]
pub struct Frame(pub V,pub V,pub V,pub V);
impl Frame {
    pub fn vec(&self,p:V)->V {self.0*p.0+self.1*p.1+self.2*p.2}
    pub fn point(&self,p:V)->V {self.vec(p)+self.3}
    pub fn normal(&self,n:V)->V {
        let x=self.1.cross(self.2);
        let y=self.2.cross(self.0);
        let z=self.0.cross(self.1);
        (x*n.0+y*n.1+z*n.2).unit()*x.dot(self.0).signum()
    }
    pub fn child(&self,c:Frame)->Frame {
        Frame(self.vec(c.0), self.vec(c.1), self.vec(c.2), self.point(c.3))
    }
}

#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Kind { Cotton, Face, Freckle, Rabbit, Ear, Hair, Skirt, Coat, Eye, EyeDetail, Glint, Gold, Thread }

#[derive(Clone,Copy)]
pub struct Finish {pub kind:Kind, pub albedo:V, pub gloss:f32, pub metal:f32}

#[derive(Clone,Copy)]
pub struct Vertex {pub pos:V,pub norm:V,pub color:V}
pub struct Batch {
    pub vertices:Vec<Vertex>, pub indices:Vec<[usize;3]>, pub object:u16, pub finish:Finish
}
