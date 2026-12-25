# Wonderland model gallery

The [articulated cast](https://spnecer.github.io/videos/wonderland/models/#v=tailored-04&view=3d&actor=cast&motion=portrait&play=1) has a [Blender and FreeCAD build guide](rig/README.md), a [complete portable library](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-portable-04.zip) and a [matching software render comparison](https://spnecer.github.io/videos/wonderland/models/#v=rust-04&view=compare&from=cpp-04). In this edition each of the 141 individual parts and ten sets has a separate GLB. Open its tile and choose **Files**.

[Open the gallery](https://spnecer.github.io/videos/wonderland/models/) · [Compare C++ and Rust](https://spnecer.github.io/videos/wonderland/models/#v=rust-01&view=compare&from=cpp-01) · [Watch the Rabbit](https://spnecer.github.io/videos/wonderland/models/#v=studio&view=3d&actor=rabbit&motion=watch&play=1)

The gallery loads compressed stills first. Choose **History** to revisit a render or **Compare** to slide between two versions. Choose **View in 3D** to load the GLBs and Three.js. Drag to orbit and scroll or pinch to zoom. The arrow beside **Play motion** selects an animation. The link icon copies the selected version, comparison or motion.

The original cast, portrait and studio each have their own pair of GLBs. The C++ and Rust images use the studio pair. Early work-in-progress studies are saved stills. Opening 3D from a study uses the complete studio models. The interactive models use simpler materials and lighter hair than Blender Cycles.

## Files and revisions

The static website is in `docs/wonderland/models` on GitHub Pages and in `public` in the local gallery. Serve the website directory with a local HTTP server to preview changes. No build service is required. The Three.js bundle and its license are included.

1. Give each new version a unique folder under `versions/`. Keep previous folders and IDs intact.
2. Save `cast.webp` and `thumb.webp` there. For new geometry, also add a folder under `models/` with `Alice.glb` and `White-Rabbit.glb`.
3. Append an entry to `versions.json` in the form `["id", "Title", "Description", "model-folder"]`. Omit the model folder for a still study. Change `featured` to choose the landing image. Existing links keep their original IDs.
4. Open the version by its hash, test the comparison slider, then check posing and individual items with the new files.

The [C++](native/cpp/README.md) and [Rust](native/rust/README.md) programs render the geometry offline. Each writes to a new directory by default. The browser does not need a compiler or Blender.
