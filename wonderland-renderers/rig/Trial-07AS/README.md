# The bend of an elbow · 07AS

[Open the portrait](https://spnecer.github.io/videos/wonderland/models/#v=fit-as-07&view=3d&actor=cast&motion=portrait&frame=97) · [Compare the two CPU renderers](https://spnecer.github.io/videos/wonderland/models/review.html#from=cpp-as-07&v=rust-as-07&mode=split&focus=cast) · [Edit the Rabbit](https://spnecer.github.io/videos/wonderland/models/rig/07as.html#actor=rabbit&edition=v7&motion=guard&time=.375&focus=torso&camera=quarter&joint=Revers&side=R&studio=1)

Alice has 74 joint controls. The White Rabbit has 76, including the two coat lapels. The two GLBs here are the lighter interactive edition. Each contains the original ten animated clips. The web player unpacks the same two files from the smaller `.w7` copies. Each JSON file contains its actor's controls, poses and attachments. The Rabbit JSON also carries the Side steps and Boxing footwork exercises. Use **Build a set** in the gallery Files menu to export selected items on their common skeleton.

The 69 Alice pieces and 113 Rabbit pieces include shoes, a lace set for each foot, metal eyelet sets, eyelids, hair, clip, coat, lenses and chain links. The 18 named sets group the same pieces into useful selections. Try removing the shirt, posing the Rabbit's shoulders or neck, then putting the shirt back. The editor suggests a correction when a layer crosses the standing collar. **Restore right arm** or **Restore left arm** adjusts one side when that is enough. Manual edits also test the jaw and shoulders. The forearm check covers the elbow and arm surface. A paw or loose sleeve can still cross another layer.

## A closer look at the fit

[Compare the sleeves](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ar-07&v=fit-as-07&actor=rabbit&piece=rabbit-coat-set&motion=reach&frame=61&angle=quarter&layout=pair). The arm and coat share a hinge. They use different weights across its crease so a larger tube of fabric can fold around a smaller arm. The long red piping keeps its entire run in the lighter model.

[Watch Alice rise onto her toes](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ar-07&v=fit-as-07&actor=alice&motion=rise&frame=48&focus=feet&angle=quarter&layout=pair). Each eyelet travels as a unit with its patch of leather. The laces stretch between their anchor points. The shoes use a flex joint at the toes. Their soles share that axis with the inner foot.

## Play two versions together

[Compare the lift at frame 97](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ar-07&v=fit-as-07&actor=rabbit&motion=portrait&frame=97&focus=torso&angle=quarter&layout=pair). Orbit either side or play both takes at once. Follow the raised wrist, winding bow and jump ring. The chain passes through the waistcoat on a separate guide. The watch follows the palm. Its winding bow touches the pads of the paw. The fingers do not thread through the ring in these poses.

[Watch the footwork](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ar-07&v=fit-as-07&actor=rabbit&motion=drill&frame=139&focus=torso&angle=quarter&layout=pair&play=1) or [compare the two boots](https://spnecer.github.io/videos/wonderland/models/motion.html#from=fit-ar-07&v=fit-as-07&actor=alice&motion=rise&frame=49&focus=feet&angle=left&layout=split). Both sides follow the same frame clock. The animation menu only offers the exercises both editions can perform. The exercise layers live alongside the viewer. They use the joint names in the GLBs here.

## Try the coat

In the Rabbit editor, play **Guard & reach** and pause on a raised arm. Select the coat lapel on that side and move **Fold** between 0° and 22°. The lapels have independent axes. The underlying body carries the coat. The shoulder girdle, chest and lower back now share the turn. Choose **Side steps** or **Boxing footwork** to watch the sleeve bend in motion.

The Rabbit’s watch keeps its fitted pose when you turn off **Secondary motion**. This switch quiets the ear tips and tail. The lapels still fold to clear the arms in **Guard & reach** and **Boxing footwork**, and the coat keeps its fitted shape during **The invitation**. Alice’s skirt and main curls continue to follow her legs and shoulders. The ends of the curls can settle separately.

Try **Add follow-through**, turn **Secondary motion** off and on, then save the current clip. The editor keeps the source in memory so you can switch between that exact motion and the added spring movement. **Save motion** exports the selected joint angles to JSON. The GLB of the current clip also includes the fitted clock, hands and chain when you select those pieces.

Use the layer controls to remove the coat, then move the arm closer to the collar. When the sleeve is visible, the editor also measures the distance to the sleeve. The guard checks cover specific contact pairs. The pose editor still allows some overlaps between accessories and other garments. In the export panel, use the current clip option to save one exercise or the current pose option to keep your joint edits.

Alice’s neutral body, skirt, core curls and the 1,400 visible hair strands in this lighter edition have matching left and right positions. The clip is worn on one side. The smaller model uses a bilateral mesh reduction for the main body and paired parts. The main cloth surfaces of the tailcoat, its lining and waistcoat now share the same reduction on both sides. The pocket, button closures and fine fur are separate details.

## Change clips in Blender

Import **Rabbit.glb** with File → Import → glTF 2.0. Select that armature or one of its meshes and open [select_clip.py](motion07/select_clip.py) in Blender’s Text Editor. Set `CLIP = "portrait"` and run the script. Play frames 1 through 193 at 24 fps. Change the name to `"count"`, run again and inspect frame 85. The tool switches the 41 separate chain objects with the armature. It keeps other rigs and the scene range unchanged.

This edition adds explicit rest keys to properties that were previously absent in some actions. That lets the stop, case and limbs return to their correct transforms even when an application holds the previous action's last value. The helper is for fresh actor imports with their original tracks. Use the paired files together with their own edition of the helper.

## Rebuild the full model

Run from the `wonderland-renderers` directory in a checkout with Blender 5.1.1 and Python with NumPy. Use fresh output names on repeat runs. The following writes full geometry under `rig/Trial-07AS/Rebuilt` and the editable Blender file and image under `rig/work/fit`.

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 \
  -P rig/Trial-07AS/source/build.py -- actions clip=portrait frame=97 \
  export folder=Rebuilt save out=cast07as gap=321.5 \
  crop=-33.4,370.75,857.2864,977.8894 samples=18 scale=1.413895 distance=3500 pitch=2.55
```

## Regenerate the exercises

From the same directory, run `python3 rig/Trial-07AS/motion07/exercises.py`. The two exercises use the joint axes in `Rabbit.json` and the hair, ear and garment response functions under `source`. The script compares every control against the published poses. Add a path to a fresh JSON file to save the generated exercises.

Use `node rig/Trial-07AS/motion07/practice.mjs my-motion-layers ao ap aq ar as` to recreate the motion-only GLBs used for these five studies. The export uses the angles recorded with each Rabbit and the dressed version of Alice’s fourth mechanism study. Alice uses the same additional tracks in all five. The watch and links are stowed for these exercises.

## Retain the swivel through playback

The compact Rabbit GLB includes 4,718 link samples across the ten clips. The body keeps its original timing. The extra samples reduce the error between the ball and its socket to below 0.00251 mm on the tested timeline. Three.js solves the chain from both attachment points during playback. The watch is carried for The invitation, Check the time and Count to five. Hide Props for the other exercises.

For the dense files from the Blender command above, run these from `wonderland-renderers` with Node 22 or later, NumPy and SciPy. Use the original export as input, one time only.

```sh
node rig/Trial-07AS/motion07/refine.mjs rig/Trial-07AS/Rebuilt rig/Trial-07AS/Refined ../docs/wonderland/models/rig/chain.js
python3 rig/Trial-07AS/motion07/intervals.py rig/Trial-07AS/Refined/Rabbit.glb clearances.json
python3 -c "from shutil import copyfile; copyfile('rig/Trial-07AS/Rebuilt/Alice.glb','rig/Trial-07AS/Refined/Alice.glb'); copyfile('rig/Trial-07AS/Rebuilt/Alice.json','rig/Trial-07AS/Refined/Alice.json')"
python3 rig/Trial-07AS/source/rest_keys.py rig/Trial-07AS/Refined rig/Trial-07AS/Ready
```

The **Ready** folder contains full-resolution animated GLBs. For the browser meshes, use Node 22, run `npm ci` in [motion07/lite](motion07/lite) and run the following from the renderer directory. The reduction and checks leave the full-size actors in place.

```sh
for test in reduce verify project; do
  node rig/Trial-07AS/motion07/lite/$test.mjs rig/Trial-07AS/Ready/Alice.glb rig/Trial-07AS/Ready/Rabbit.glb rig/Trial-07AS/Lighter || exit 1
done
```

## Render the same frame in C++ and Rust

Use Bash with Node, g++, zlib and Cargo. In this edition both renderers use a separate sight line at each pixel to calculate highlights. For the original lighting used in 07AO and earlier renders, use the [older renderer source](https://github.com/Spnecer/videos/tree/c7e34c4/wonderland-renderers/native). The updated C++ materials separate the face fibres from the cloth and place a shared window reflection on the eyes. The Rust illustration uses a separate ink treatment for freckles and computes shadows at each of its four samples. The snapshot takes a fraction of the eight-second clip. At 24 frames per second, 0.5 selects frame 97. Use the rebuilt files to match the gallery geometry, or replace `rig/Trial-07AS/Rebuilt` with `rig/Trial-07AS` to try the compact pair without Blender.

```sh
python3 rig/Trial-07AS/source/snapshot.py rig/Trial-07AS/Rebuilt still07as portrait .5 --studio07
bash native/cpp/render.sh still07as copper07as all 1.5 --studio07 --view-rays
cargo run --release --locked --manifest-path native/rust/Cargo.toml -- \
  --studio07 --view-rays --models still07as --out ink07as
```

The paired shot uses a 2.55° tilt and the same perspective and lateral marks as the Blender portrait. Opaque geometry is shaded by each renderer's own material system. The snapshot omits the transparent lenses and watch crystal so the pupils and dial stay visible. The Rust renderer adds illustrated contours. The C++ renderer generates surface fibres. Both programs also write separate portraits with their own framing.
