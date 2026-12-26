# The invitation · 07AQ

[Open the portrait](https://spnecer.github.io/videos/wonderland/models/#v=fit-aq-07&view=3d&actor=cast&motion=portrait&frame=97) · [Compare the two CPU renderers](https://spnecer.github.io/videos/wonderland/models/review.html#from=cpp-aq-07&v=rust-aq-07&mode=split&focus=cast) · [Edit the Rabbit](https://spnecer.github.io/videos/wonderland/models/rig/07aq.html#actor=rabbit&edition=v7&motion=guard&time=.375&focus=torso&camera=quarter&joint=Revers&side=R&studio=1)

Alice has 74 joint controls. The White Rabbit has 76, including the two coat lapels. The two GLBs here are the lighter interactive edition. Each contains the original ten animated clips. The web player unpacks the same two files from the smaller `.w7` copies. Each JSON file contains its actor's controls, poses and attachments. The Rabbit JSON also carries the Side steps and Boxing footwork exercises. Use **Build a set** in the gallery Files menu to export selected items on their common skeleton.

The 69 Alice pieces and 113 Rabbit pieces include shoes, a lace set for each foot, metal eyelet sets, eyelids, hair, clip, coat, lenses and chain links. The 18 named sets group the same pieces into useful selections. Try removing the shirt, posing the Rabbit's shoulders or neck, then putting the shirt back. The editor suggests a correction when a layer crosses the standing collar. **Restore right arm** or **Restore left arm** adjusts one side when that is enough. Manual edits also test the jaw and shoulders. The forearm check covers the elbow and arm surface. A paw or loose sleeve can still cross another layer.

## Play two versions together

[Compare the cuff at frame 37](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ap-07&v=fit-aq-07&actor=rabbit&motion=turn&frame=37&focus=torso&angle=quarter&layout=pair). Orbit either side, use the divider or play both takes at once. The outfit menu on side A lets you see what moves underneath the coat. The chain passes through the waistcoat pocket on a separate guide. The shirt cuff, coat sleeve and upper cuff turn together as the radius moves around the ulna. The lower cuff and its three fasteners keep their original mounts. At the V of the waistcoat the woven border turns out over the shirt. In the footwork exercise the elbow follows a shallower arc around the coat while the fist keeps its target. The two supplementary exercises use the outfit with the watch stowed.

[Watch the footwork](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ap-07&v=fit-aq-07&actor=rabbit&motion=drill&frame=139&focus=torso&angle=quarter&layout=pair&play=1) or [compare the two boots](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ap-07&v=fit-aq-07&actor=alice&motion=rise&frame=49&focus=feet&angle=left&layout=split). Both sides follow the same frame clock. The animation menu only offers the exercises both editions can perform. The exercise layers live alongside the viewer. They use the joint names in the GLBs here.

## Try the coat

In the Rabbit editor, play **Guard & reach** and pause on a raised arm. Select the coat lapel on that side and move **Fold** between 0° and 22°. The lapels have independent axes. The underlying body carries the coat. The shoulder girdle, chest and lower back now share the turn. Choose **Side steps** or **Boxing footwork** to watch the sleeve bend in motion.

The Rabbit’s watch stays seated when you turn off **Secondary motion**. This switch quiets the ear tips and tail. The lapels still fold to clear the arms in **Guard & reach** and **Boxing footwork**, and the coat keeps its fitted shape during **The invitation**. Alice’s skirt and main curls continue to follow her legs and shoulders. The ends of the curls can settle separately.

Try **Add follow-through**, turn **Secondary motion** off and on, then save the current clip. The editor keeps the source in memory so you can switch between that exact motion and the added spring movement. **Save motion** exports the selected joint angles to JSON. The GLB of the current clip also includes the fitted clock, hands and chain when you select those pieces.

Use the layer controls to remove the coat, then move the arm closer to the collar. When the sleeve is visible, the editor also measures the distance to the sleeve. The guard checks cover specific contact pairs. The pose editor still allows some overlaps between accessories and other garments. In the export panel, use the current clip option to save one exercise or the current pose option to keep your joint edits.

Both sides of Alice’s crown share the same new sweep. The hair below the crown keeps its earlier movement. Her jaw has a softer transition from the cheek to the chin. Alice’s lips, the shape of the nose and the pigment on the ear folds are separate changes to the sculpt. The cheek pile on the Rabbit is shorter and the rims of the ears have a warmer guard hair. The original joints, timing and perspective of the portrait match 07AP.

## Rebuild the full model

Run from the `wonderland-renderers` directory in a checkout with Blender 5.1.1 and Python with NumPy. Use fresh output names on repeat runs. The following writes full geometry under `rig/Trial-07AQ/Rebuilt` and the editable Blender file and image under `rig/work/fit`.

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 \
  -P rig/Trial-07AQ/source/build.py -- actions clip=portrait frame=97 \
  export folder=Rebuilt save out=cast07aq gap=321.5 \
  crop=-33.4,370.75,857.2864,977.8894 samples=18 scale=1.413895 distance=3500 pitch=2.55
```

## Regenerate the exercises

From the same directory, run `python3 rig/Trial-07AQ/motion07/exercises.py`. The two exercises use the joint axes in `Rabbit.json` and the hair, ear and garment response functions under `source`. The script compares every control against the published poses. Add a path to a fresh JSON file to save the generated exercises.

Use `node rig/Trial-07AQ/motion07/practice.mjs my-motion-layers ao ap aq` to recreate the motion-only GLBs used for these three studies. The export uses the angles recorded with each Rabbit and the dressed version of Alice’s fourth mechanism study. Alice uses the same additional tracks in all three. The watch and links are stowed for these exercises.

## Retain the swivel through playback

The compact Rabbit GLB includes 4,718 link samples across the ten clips. The body keeps its original timing. The extra samples reduce the error between the ball and its socket to below 0.00251 mm on the tested timeline. Three.js solves the chain from both attachment points during playback. The watch is carried for The invitation, Check the time and Count to five. Hide Props for the other exercises.

For the dense files from the Blender command above, run these from `wonderland-renderers` with Node 22 or later, NumPy and SciPy. Use the original export as input, one time only.

```sh
node rig/Trial-07AQ/motion07/refine.mjs rig/Trial-07AQ/Rebuilt rig/Trial-07AQ/Refined ../docs/wonderland/models/rig/chain.js
python3 rig/Trial-07AQ/motion07/intervals.py rig/Trial-07AQ/Refined/Rabbit.glb clearances.json
```

## Render the same frame in C++ and Rust

Use Bash with Node, g++, zlib and Cargo. For the original lighting used in 07AO and earlier renders, use the [older renderer source](https://github.com/Spnecer/videos/tree/c7e34c4/wonderland-renderers/native). The updated C++ materials separate the face fibres from the cloth and place a shared window reflection on the eyes. The Rust illustration uses a separate ink treatment for freckles and computes shadows at each of its four samples. The snapshot takes a fraction of the eight-second clip. At 24 frames per second, 0.5 selects frame 97. Use the rebuilt files to match the gallery geometry, or replace `rig/Trial-07AQ/Rebuilt` with `rig/Trial-07AQ` to try the compact pair without Blender.

```sh
python3 rig/Trial-07AQ/source/snapshot.py rig/Trial-07AQ/Rebuilt still07aq portrait .5 --studio07
bash native/cpp/render.sh still07aq copper07aq all 1.5 --studio07
cargo run --release --locked --manifest-path native/rust/Cargo.toml -- \
  --studio07 --models still07aq --out ink07aq
```

The paired shot uses a 2.55° tilt and the same perspective and lateral marks as the Blender portrait. Opaque geometry is shaded by each renderer's own material system. The snapshot omits the transparent lenses and watch crystal so the pupils and dial stay visible. The Rust renderer adds illustrated contours. The C++ renderer generates surface fibres. Both programs also write separate portraits with their own framing.
