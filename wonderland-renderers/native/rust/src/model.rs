//! Input adapter for the portable meshes in the Wonderland library.
//! Renders the rest pose. Supports embedded arrays and vertex colour, no textures.
use std::{path::Path, fs};
use serde_json::Value as J;
use crate::geom::*;

fn u32le(b:&[u8])->u32 {u32::from_le_bytes(b[0..4].try_into().unwrap())}
fn number(f:&J,default:f32)->f32 {f.as_f64().map(|n| n as f32).unwrap_or(default)}
fn id(j:&J)->usize {j.as_u64().unwrap() as usize}
fn triple(a:&J,default:V)->V {
    if !a.is_array() {return default}
    V(number(&a[0],0.),number(&a[1],0.),number(&a[2],0.))
}
fn transform(n:&J)->Frame {
    if let Some(m)=n["matrix"].as_array(){
        let col=|i:usize| V(number(&m[i],0.),number(&m[i+1],0.),number(&m[i+2],0.));
        return Frame(col(0),col(4),col(8),col(12));
    }
    let scale=triple(&n["scale"],ONE);
    let r=triple(&n["rotation"],V::default());
    let w=number(&n["rotation"][3],1.);
    let rotate=|v:V| v+r.cross(r.cross(v)+v*w)*2.;
    Frame(rotate(X)*scale.0,rotate(Y)*scale.1,rotate(Z)*scale.2,triple(&n["translation"],V::default()))
}

struct View<'a> {
    buf:&'a [u8], kind:usize, stride:usize, count:usize, normalized:bool
}
impl View<'_> {
    fn index(&self,i:usize)->usize {
        let data=&self.buf[i*self.stride..];
        match self.kind {
            5121=>data[0] as usize, 5123=>u16::from_le_bytes([data[0],data[1]]) as usize,
            5125=>u32le(data) as usize, _=>panic!("invalid indices")
        }
    }
    fn vec3(&self,i:usize)->V {
        let b=&self.buf[i*self.stride..];
        let f=|j:usize|->f32 {match self.kind {
            5126 => f32::from_bits(u32le(&b[j*4..])),
            5121 if self.normalized => b[j] as f32/255.,
            5123 if self.normalized => u16::from_le_bytes([b[j*2],b[j*2+1]]) as f32/65535.,
            _=>panic!("unsupported vertex format {}",self.kind)
        }};
        V(f(0),f(1),f(2))
    }
}
struct Model<'a> { doc:J, binary:&'a [u8] }
impl Model<'_> {
    fn view(&self,j:&J)->View<'_> {
        let a=&self.doc["accessors"][id(j)];
        let b=&self.doc["bufferViews"][id(&a["bufferView"])];
        assert_eq!(id(&b["buffer"]),0);
        let start=(b["byteOffset"].as_u64().unwrap_or(0)+a["byteOffset"].as_u64().unwrap_or(0)) as usize;
        let n=match a["type"].as_str().unwrap() { "SCALAR"=>1,"VEC3"=>3,"VEC4"=>4,k=>panic!("attribute {k}") };
        let kind=id(&a["componentType"]);
        let width=match kind {5121=>1,5123=>2,5125|5126=>4,_=>panic!("unsupported component")};
        let stride=b["byteStride"].as_u64().unwrap_or(n*width) as usize;
        let count=id(&a["count"]);
        assert!(start+(count-1)*stride+(n*width) as usize<=self.binary.len());
        View{buf:&self.binary[start..],kind,stride,count,normalized:a["normalized"].as_bool().unwrap_or(false)}
    }
    fn node(&self,num:usize,parent:Frame,out:&mut Vec<Batch>,nesting:usize) {
        assert!(nesting<128,"invalid or cyclic hierarchy");
        let node=&self.doc["nodes"][num];
        let frame=parent.child(transform(node));
        let label=node["name"].as_str().unwrap_or("");
        if let Some(k)=node["mesh"].as_u64(){
            let mesh=&self.doc["meshes"][k as usize];
            for group in mesh["primitives"].as_array().unwrap(){
                assert_eq!(group["mode"].as_u64().unwrap_or(4),4);
                let attrs=&group["attributes"];
                let pos=self.view(&attrs["POSITION"]);
                let normals=self.view(&attrs["NORMAL"]);
                let colors=attrs.get("COLOR_0").map(|v|self.view(v));
                let idx=self.view(&group["indices"]);
                let finish=finish(&self.doc["materials"][id(&group["material"])],label);
                let vertices=(0..pos.count).map(|i|{
                    let color=colors.as_ref().map(|v|v.vec3(i)).unwrap_or(ONE)*finish.albedo;
                    Vertex{pos:frame.point(pos.vec3(i)),norm:frame.normal(normals.vec3(i)),color}
                }).collect();
                assert_eq!(idx.count%3,0);
                let indices=(0..idx.count).step_by(3).map(|i|[idx.index(i),idx.index(i+1),idx.index(i+2)]).collect();
                out.push(Batch{vertices,indices,finish,object:(num+1) as u16});
            }
        }
        if let Some(children)=node["children"].as_array(){
            for c in children {self.node(id(c),frame,out,nesting+1);}
        }
    }
}

fn finish(m:&J,node:&str)->Finish {
    use Kind::*;
    let p=&m["pbrMetallicRoughness"];
    assert!(p.get("baseColorTexture").is_none(),"Expected vertex-coloured Wonderland model");
    let metal=number(&p["metallicFactor"],0.);
    let albedo=triple(&p["baseColorFactor"],ONE);
    let gloss=1.-number(&p["roughnessFactor"],1.);
    let name=m["name"].as_str().unwrap_or("");
    let has=|words:&[&str]|words.iter().any(|w|name.contains(w));
    let kind=if metal>0.6 {Gold}
        else if has(&["Window","Catchlight","Glint"]) {Glint}
        else if node=="Freckles" && has(&["Speckles","Deep speckles"]) {Freckle}
        else if node.starts_with("Eye.") && has(&["Shell white","Hazel rim"]) {EyeDetail}
        else if has(&["Eyelids"]) {EyeDetail}
        else if has(&["iris","Pupil","Sclera","Limbal","Cinnamon","Tea","Cream"]) && node.to_lowercase().contains("eye"){Eye}
        else if node=="Hair" {Hair}
        else if has(&["Peaches","Porcelain","Ruddy ears","Peach bisque"]) {Face}
        else if node.starts_with("Ear ")&&has(&["Peach","Deep pink"]) {Ear}
        else if has(&["undercoat","Winter white","Cream glove","Ivory filaments","Fibre • Down"]) {Rabbit}
        else if has(&["Tweed","tweed","selvedge","Dry flax"]) {Skirt}
        else if has(&["Merlot","merlot","Bias piping","Silk cravat"]) {Coat}
        else if has(&["White silk"]) {Thread}
        else {Cotton};
    Finish{kind,gloss,metal,albedo}
}

pub fn load(path:&Path)->Vec<Batch> {
    let buf=fs::read(path).unwrap_or_else(|e|panic!("{}: {e}",path.display()));
    assert_eq!(&buf[..4],b"glTF");
    assert_eq!(u32le(&buf[4..]),2);
    assert_eq!(u32le(&buf[8..]) as usize,buf.len());
    assert_eq!(&buf[16..20],b"JSON");
    let end=20+u32le(&buf[12..]) as usize;
    let doc=serde_json::from_slice(&buf[20..end]).unwrap();
    assert_eq!(&buf[end+4..end+8],b"BIN\0");
    let model=Model{doc,binary:&buf[end+8..]};
    let mut out=Vec::new();
    let roots=&model.doc["scenes"][id(&model.doc["scene"])]["nodes"];
    for n in roots.as_array().unwrap(){model.node(id(n),Frame(X,Y,Z,V::default()),&mut out,0);}
    let n:usize=out.iter().map(|b|b.indices.len()).sum();
    println!("{}: {n} triangles, {} primitives",path.display(),out.len());
    out
}
