# The invitation · 07AP

[Open the portrait](https://spnecer.github.io/videos/wonderland/models/#v=fit-ap-07&view=3d&actor=cast&motion=portrait&frame=97) · [Compare the two CPU renderers](https://spnecer.github.io/videos/wonderland/models/review.html#from=cpp-ap-07&v=rust-ap-07&mode=split&focus=cast) · [Edit the Rabbit](https://spnecer.github.io/videos/wonderland/models/rig/07ap.html#actor=rabbit&edition=v7&motion=guard&time=.375&focus=torso&camera=quarter&joint=Revers&side=R&studio=1)

Alice has 74 joint controls. The White Rabbit has 76, including the two coat lapels. The two GLBs here are the lighter interactive edition. Each contains the original ten animated clips. The web player unpacks the same two files from the smaller `.w7` copies. Each JSON file contains its actor's controls, poses and attachments. The Rabbit JSON also carries the Side steps and Boxing footwork exercises. Use **Build a set** in the gallery Files menu to export selected items on their common skeleton.

The 69 Alice pieces and 113 Rabbit pieces include shoes, a lace set for each foot, metal eyelet sets, eyelids, hair, clip, coat, lenses and chain links. The 18 named sets group the same pieces into useful selections. Try removing the shirt, posing the Rabbit's shoulders or neck, then putting the shirt back. The editor suggests a correction when a layer crosses the standing collar. **Restore right arm** or **Restore left arm** adjusts one side when that is enough. Manual edits also test the jaw and shoulders. The forearm check covers the elbow and arm surface. A paw or loose sleeve can still cross another layer.

## Play two versions together

[Compare the tucked arm at frame 97](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ao-07&v=fit-ap-07&actor=rabbit&motion=portrait&frame=97&focus=torso&angle=quarter&layout=pair). Orbit either side, use the divider or play both takes at once. The outfit menu on side A lets you see what moves underneath the coat. The chain passes through the waistcoat pocket on a separate guide. The shoulder rotation and elbow position give the right sleeve enough room to pass the waistcoat throughout the portrait. The hand target stays fixed during that correction. In this fitting, the sleeve still touches the coat during a few frames of the footwork drill. The piping under the top cuff stud can sink into the sleeve during a large palm rotation. The top of the V also sits inside the shirt underneath the cravat. Stow the watch for the supplementary exercises.

## Try the coat

In the Rabbit editor, play **Guard & reach** and pause on a raised arm. Select the coat lapel on that side and move **Fold** between 0° and 22°. The lapels have independent axes. The underlying body carries the coat. The shoulder girdle, chest and lower back now share the turn. Choose **Side steps** or **Boxing footwork** to watch the sleeve bend in motion. Switch off **Secondary motion** to see how much the moving folds contribute.

Use the layer controls to remove the coat, then move the arm closer to the collar. When the sleeve is visible, the editor also measures the distance to the sleeve. The guard checks cover specific contact pairs. The pose editor still allows some overlaps between accessories and other garments. In the export panel, use the current clip option to save one exercise or the current pose option to keep your joint edits.

Alice’s locks sweep back over the shoulders, the pleated wool has a new surface finish, and the gaze angles share a small correction. The Rabbit has a longer forefoot, a new weight distribution at the sleeve opening, and individually coloured groups of fibres over the chin and cheeks. The camera, joint scale and timing of the portrait match 07AO.

## Rebuild the full model

Run from the `wonderland-renderers` directory in a checkout with Blender 5.1.1 and Python with NumPy. Use fresh output names on repeat runs. The following writes full geometry under `rig/Trial-07AP/Rebuilt` and the editable Blender file and image under `rig/work/fit`.

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 \
  -P rig/Trial-07AP/source/build.py -- actions clip=portrait frame=97 \
  export folder=Rebuilt save out=cast07ap gap=321.5 \
  crop=-33.4,370.75,857.2864,977.8894 samples=18 scale=1.413895 distance=3500 pitch=2.55
```

## Regenerate the exercises

From the same directory, run `python3 rig/Trial-07AP/motion07/exercises.py`. The two exercises use the joint axes in `Rabbit.json` and the hair, ear and garment response functions under `source`. The script compares every control against the published poses. Add a path to a fresh JSON file to save the generated exercises.

## Retain the swivel through playback

The compact Rabbit GLB includes 4,718 link samples across the ten clips. The body keeps its original timing. The extra samples reduce the error between the ball and its socket to below 0.00251 mm on the tested timeline. Three.js solves the chain from both attachment points during playback. The watch is carried for The invitation, Check the time and Count to five. Hide Props for the other exercises.

For the dense files from the Blender command above, run these from `wonderland-renderers` with Node 22 or later, NumPy and SciPy. Use the original export as input, one time only.

```sh
node rig/Trial-07AP/motion07/refine.mjs rig/Trial-07AP/Rebuilt rig/Trial-07AP/Refined ../docs/wonderland/models/rig/chain.js
python3 rig/Trial-07AP/motion07/intervals.py rig/Trial-07AP/Refined/Rabbit.glb clearances.json
```

## Render the same frame in C++ and Rust

Use Bash with Node, g++, zlib and Cargo. For the original lighting used in 07AO and earlier renders, use the [older renderer source](https://github.com/Spnecer/videos/tree/c7e34c4/wonderland-renderers/native). The updated C++ materials separate the face fibres from the cloth and place a shared window reflection on the eyes. The Rust illustration uses a separate ink treatment for freckles and computes shadows at each of its four samples. The snapshot takes a fraction of the eight-second clip. At 24 frames per second, 0.5 selects frame 97. Use the rebuilt files to match the gallery geometry, or replace `rig/Trial-07AP/Rebuilt` with `rig/Trial-07AP` to try the compact pair without Blender.

```sh
python3 rig/Trial-07AP/source/snapshot.py rig/Trial-07AP/Rebuilt still07ap portrait .5 --studio07
bash native/cpp/render.sh still07ap copper07ap all 1.5 --studio07
cargo run --release --locked --manifest-path native/rust/Cargo.toml -- \
  --studio07 --models still07ap --out ink07ap
```

The paired shot uses a 2.55° tilt and the same perspective and lateral marks as the Blender portrait. Opaque geometry is shaded by each renderer's own material system. The snapshot omits the transparent lenses and watch crystal so the pupils and dial stay visible. The Rust renderer adds illustrated contours. The C++ renderer generates surface fibres. Both programs also write separate portraits with their own framing.
