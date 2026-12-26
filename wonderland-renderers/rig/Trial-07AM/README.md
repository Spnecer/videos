# The invitation · 07AM

[Open the portrait](https://spnecer.github.io/videos/wonderland/models/#v=fit-am-07&view=3d&actor=cast&motion=portrait&frame=97) · [Compare the two CPU renderers](https://spnecer.github.io/videos/wonderland/models/review.html#from=cpp-am-07&v=rust-am-07&mode=split&focus=cast) · [Edit the Rabbit](https://spnecer.github.io/videos/wonderland/models/rig/07am.html#actor=rabbit&edition=v7&motion=portrait&time=.5&focus=head&camera=quarter&joint=Neck)

Alice and the White Rabbit each have 74 joints. The two GLBs here are the lighter interactive edition. Each contains the original ten animated clips. The web player unpacks the same two files from the smaller `.w7` copies. Each JSON file contains its actor's controls, poses and attachments. Use **Build a set** in the gallery Files menu to export selected items on their common skeleton.

The 69 Alice pieces and 113 Rabbit pieces include shoes, a lace set for each foot, metal eyelet sets, eyelids, hair, clip, coat, lenses and chain links. The 18 named sets group the same pieces into useful selections. Try removing the shirt, posing the Rabbit's shoulders or neck, then putting the shirt back. The editor suggests a correction when a layer crosses the standing collar. **Restore right arm** or **Restore left arm** adjusts one side when that is enough. Manual edits also test the jaw and shoulders. The forearm check covers the elbow and arm surface. A paw or loose sleeve can still cross another layer.

Alice’s paired eyes now reflect a single studio light. Both curls sit lower, with extra space between the outer locks. The Rabbit has separate turned armholes in his shirt and waistcoat and a broader blend from the upper arm to the torso. Compare the coat under the raised paw at frame 71 of **Count to five** with the same pose in [07AL](https://spnecer.github.io/videos/wonderland/models/#v=roll-al-07). The hind legs and the pose that sets the feet on the floor have changed together.

The physical highlights depend on your lighting. The Blender scene uses a light linked to both eyes. The web viewer computes the highlight from the eye surface, the camera and a fixed studio direction.

## Rebuild the full model

Run from the `wonderland-renderers` directory in a checkout with Blender 5.1.1 and Python with NumPy. Use fresh output names on repeat runs. The following writes full geometry under `rig/Trial-07AM/Rebuilt` and the editable Blender file and image under `rig/work/fit`.

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 \
  -P rig/Trial-07AM/source/build.py -- actions clip=portrait frame=97 \
  export folder=Rebuilt save out=cast07am gap=321.5 \
  crop=-33.4,370.75,857.2864,977.8894 samples=18 scale=1.413895 distance=3500 pitch=2.55
```

## Render the same frame in C++ and Rust

Use Bash with Node, g++, zlib and Cargo. The snapshot takes a fraction of the eight-second clip. At 24 frames per second, 0.5 selects frame 97. Use the rebuilt files to match the gallery geometry, or replace `rig/Trial-07AM/Rebuilt` with `rig/Trial-07AM` to try the compact pair without Blender.

```sh
python3 rig/Trial-07AM/source/snapshot.py rig/Trial-07AM/Rebuilt still07am portrait .5 --studio07
bash native/cpp/render.sh still07am copper07am all 1.5 --studio07
cargo run --release --locked --manifest-path native/rust/Cargo.toml -- \
  --studio07 --models still07am --out ink07am
```

The paired shot uses a 2.55° tilt and the same perspective and lateral marks as the Blender portrait. Opaque geometry is shaded by each renderer's own material system. The snapshot omits the transparent lenses and watch crystal so the pupils and dial stay visible. The Rust renderer adds illustrated contours. The C++ renderer generates surface fibres. Both programs also write separate portraits with their own framing.
