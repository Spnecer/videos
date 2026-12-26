# C++ studio renderer

Run from the directory containing `native/` on Linux or macOS with Bash,
Node.js 18+, a C++17 compiler available as `g++`, and the zlib development files.
On Windows, run the second command from PowerShell with these tools installed in WSL.

```sh
bash native/cpp/render.sh
```

```powershell
wsl.exe --exec /bin/bash native/cpp/render.sh
```

By default this reads `Alice.glb` and `White-Rabbit.glb` in
`public/models/studio/` and writes `cast.png`, `alice.png` and `rabbit.png` to
a new timestamped folder under `versions/`. It falls back to the adjacent portrait project's
`Portable/` directory if the gallery models are absent. The single-threaded
build uses a temporary directory, removed after each run.

The optional arguments are the input directory, output directory, subject
(`all`, `cast`, `alice` or `rabbit`) and scale from 0.2 to 2. A scale of 1
gives 853 × 973 pixels. The default 1.5 gives 1280 × 1460.

```sh
bash native/cpp/render.sh public/models/studio public/versions/cpp-01 cast 1.5
```

## What is rendered

`prepare.cjs` extracts triangle indices, positions, normals, vertex colors
and material properties from these studio models. The reader expects the
packed, translation-only GLBs produced by the portrait export script. The
characters stay in separate local coordinate systems until the C++ render pass.

`atelier.cpp` uses orthographic projection and a depth buffer to rasterize the
actual meshes. It adds tapered fur and hair triangles, shades fabric and metal,
samples nine shadow maps for the key light, and computes ambient occlusion from
nearby depth samples. The floor uses analytic contact shadows tuned to these
standing poses. Four subpixel samples are combined in linear color before tone
mapping, grain and sRGB encoding. zlib compresses the PNG scanlines.

The GLBs omit Blender's groom curves and shader graphs, so strand placement,
material texture and light response are specific to this rendition.

## Paired perspective

Use `bash native/cpp/render.sh INPUT OUTPUT all 1.5 --studio07` for the fitted Blender camera in `cast.png`. The two independent portraits retain their own framing. Add `--view-rays` after `--studio07` to orient each two-sided surface toward the corresponding camera ray at grazing angles. The earlier editions keep the original shading when the flag is omitted. [Complete 07AK recipe](../../rig/Trial-07AK/README.md#render-the-same-frame-in-c-and-rust).

## Window and fibre study

From [07AP](../../rig/Trial-07AP/README.md#render-the-same-frame-in-c-and-rust), the `--studio07` path uses a shared three-dimensional window for both of Alice’s eyes. Her cheek material has its own diffuse fill. The Rabbit’s facial fibres sample more indirect light than the cloth, and keep the strand pigment from the mesh. The cast and both individual portraits use the same material definitions.

For 07AO and earlier shading, use the renderer at [c7e34c4](https://github.com/Spnecer/videos/tree/c7e34c4/wonderland-renderers/native/cpp).
