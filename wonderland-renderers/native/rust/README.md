# Wonderland in ink and gouache

This single-threaded Rust program renders the gallery’s two portable models offline. It reads geometry, transforms, normals, vertex colours and material factors directly from `Alice.glb` and `White-Rabbit.glb`. Three.js can display the resulting PNGs. The renderer does not require Blender, a browser or a GPU.

## Rebuild

From this directory, using stable Rust and Cargo, run the following commands.

```sh
cargo test --locked --release
cargo run --locked --release
```

By default the renderer reads `../../public/models/studio/` and writes `cast.png`, `alice.png` and `rabbit.png` to a new timestamped folder under `versions/`. Existing renders are preserved. Each image is 1280 × 1460 pixels. For a smaller 853 × 973 cast proof in an alternate directory, run

```sh
cargo run --locked --release -- --models ../../public/models/studio --out target/proof --proof
```

Once Cargo has downloaded the locked dependencies, you can add `--offline` before the argument separator. The supplied renders used Rust 1.100.1 on Linux under WSL.

## Rendering details

1. `model.rs` traverses the glTF scene hierarchy in its rest pose and reads indexed triangles from the embedded binary chunk. It supports the included models, which use opaque, vertex-coloured geometry. Textures, skeletal animation, morph targets and Blender hair curves are outside this renderer’s scope.
2. `raster.rs` projects the meshes through an orthographic camera with a two-degree downward tilt, interpolates normals and colours and resolves occlusion with a depth buffer. A second projection toward the light supplies the shadow map. Foot contact shadows are estimated from the lowest vertices.
3. `ink.rs` uses normal and depth changes to draw outlines, then adds stepped light, colour washes, hatching, metallic highlights and deterministic grain. The image background is generated procedurally. Each output pixel combines four geometric samples.

The style choices are specific to this production. The renders illustrate one possible art direction for the shared geometry.

## Paired perspective

Pass `--studio07` after Cargo’s `--` to use the paired Blender camera for the cast. Screen-space barycentric weights are corrected for perspective before shading. Add `--view-rays` after `--studio07` to use the ray through each sample for normal orientation, rim light and the reflections on the watch, hair clip and glasses. Omit it for earlier editions. [Complete 07AK recipe](../../rig/Trial-07AK/README.md#render-the-same-frame-in-c-and-rust).

## Face and sample study

From [07AP](../../rig/Trial-07AP/README.md#render-the-same-frame-in-c-and-rust), skin and small freckles use a lighter ink treatment. The eye surfaces omit cloth hatching. Each of the four samples evaluates shadows and grain at its own position. The geometry, camera and number of samples are unchanged.

For 07AO and earlier shading, use the renderer at [c7e34c4](https://github.com/Spnecer/videos/tree/c7e34c4/wonderland-renderers/native/rust).
