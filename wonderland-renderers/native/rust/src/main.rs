//! Offline storybook portraits from the two rigged Wonderland GLBs.
mod geom;
mod ink;
mod model;
mod raster;

use std::io::BufWriter;
use std::path::{Path,PathBuf};
use std::fs::{File,create_dir_all};
use std::time::Instant;
use geom::Batch;

fn picture(name:&str,out:&Path,subjects:&[(&[Batch],f32,f32)],preview:bool,studio:bool,rays:bool) {
    let path=out.join(format!("{name}.png"));
    let (width,height,aa)=if preview {(853,973,2)} else {(1280,1460,2)};
    let start=Instant::now();
    let (sensor,shadow)=raster::scan(subjects,width*aa,height*aa,studio,rays);
    let rgb=ink::render(&sensor,&shadow,aa);
    let file=BufWriter::new(File::create(&path).unwrap());
    let mut enc=png::Encoder::new(file,width as u32,height as u32);
    enc.set_color(png::ColorType::Rgb);
    enc.set_depth(png::BitDepth::Eight);
    let mut w=enc.write_header().unwrap();
    w.write_image_data(&rgb).unwrap();
    w.finish().unwrap();
    println!("{} rendered in {:.2}s",path.display(),start.elapsed().as_secs_f32());
}

fn site() -> PathBuf {
    let dir=Path::new(env!("CARGO_MANIFEST_DIR"));
    let local=dir.join("../../public");
    if local.join("models/studio").is_dir() { local } else { dir.join("../../../docs/wonderland/models") }
}

fn main() {
    let root=site();
    let mut src=root.join("models/studio");
    let now=std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_secs();
    let mut out=root.join(format!("versions/rust-{now}"));
    let mut preview=false;
    let mut studio=false;
    let mut rays=false;
    let mut args=std::env::args().skip(1);
    while let Some(arg)=args.next() {
        match arg.as_str() {
            "--models"=>src=PathBuf::from(args.next().expect("expected input directory")),
            "--out"=>out=PathBuf::from(args.next().expect("expected output directory")),
            "--proof"=>preview=true,
            "--studio07"=>studio=true,
            "--view-rays"=>rays=true,
            _=>panic!("Use [--models DIR] [--out DIR] [--proof] [--studio07 [--view-rays]]")
        }
    }
    assert!(studio||!rays,"--view-rays needs --studio07");
    for file in ["cast.png","cast.webp","alice.png","rabbit.png"] {
        assert!(!out.join(file).exists(),"Choose a new version directory for these renders.");
    }
    create_dir_all(&out).unwrap();
    let alice=model::load(&src.join("Alice.glb"));
    let rabbit=model::load(&src.join("White-Rabbit.glb"));
    if studio {
        // Subject marks are relative to the centre of the paired set.
        picture("cast",&out,&[(&alice,-160.75,1.),(&rabbit,160.75,1.)],preview,true,rays);
    } else {
        picture("cast",&out,&[(&alice,300.,1.),(&rabbit,620.,1.)],preview,false,false);
    }
    if !preview {
        picture("alice",&out,&[(&alice,415.,1.)],false,false,false);
        picture("rabbit",&out,&[(&rabbit,431.,1.26)],false,false,false);
    }
}

#[test]
fn portable_cast_has_geometry_and_colours() {
    let src=site().join("models/studio");
    for actor in ["Alice.glb","White-Rabbit.glb"] {
        let groups=model::load(&src.join(actor));
        assert!(groups.len()>10);
        assert!(groups.iter().map(|g|g.indices.len()).sum::<usize>()>10000);
        let mut height=0f32;
        for g in groups {
            for idx in g.indices {assert!(idx.iter().all(|i|*i<g.vertices.len()));}
            for v in g.vertices {
                height=height.max(v.pos.1);
                assert!(v.pos.dot(v.pos).is_finite());
                assert!(v.norm.dot(v.norm).is_finite());
                assert!(v.color.dot(v.color).is_finite());
            }
        }
        assert!((0.8..1.7).contains(&height),"Unexpected height for {actor}");
    }
}
