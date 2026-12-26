# The invitation · 07AN

[Open the portrait](https://spnecer.github.io/videos/wonderland/models/#v=fit-an-07&view=3d&actor=cast&motion=portrait&frame=97) · [Compare the two CPU renderers](https://spnecer.github.io/videos/wonderland/models/review.html#from=cpp-an-07&v=rust-an-07&mode=split&focus=cast) · [Edit the Rabbit](https://spnecer.github.io/videos/wonderland/models/rig/07an.html#actor=rabbit&edition=v7&motion=portrait&time=.5&focus=head&camera=quarter&joint=Neck)

Alice and the White Rabbit each have 74 joints. The two GLBs here are the lighter interactive edition. Each contains the original ten animated clips. The web player unpacks the same two files from the smaller `.w7` copies. Each JSON file contains its actor's controls, poses and attachments. Use **Build a set** in the gallery Files menu to export selected items on their common skeleton.

The 69 Alice pieces and 113 Rabbit pieces include shoes, a lace set for each foot, metal eyelet sets, eyelids, hair, clip, coat, lenses and chain links. The 18 named sets group the same pieces into useful selections. Try removing the shirt, posing the Rabbit's shoulders or neck, then putting the shirt back. The editor suggests a correction when a layer crosses the standing collar. **Restore right arm** or **Restore left arm** adjusts one side when that is enough. Manual edits also test the jaw and shoulders. The forearm check covers the elbow and arm surface. A paw or loose sleeve can still cross another layer.

The Rabbit’s watch chain now passes in front of a curved pocket lining. Test the guide during **The invitation** and take the coat off for a clearer view. The inner shirt has a wider armhole. The loops and short ends of the cravat have been recut. The fuller cheeks keep the original moving jaw and teeth. Alice wears a fitted waistband over the same blouse. Her two irises are a cooler brown and three small freckles on each cheek have a deeper tint.

The editor also checks the actual distance from the upper arm to the collar at high reaches. To see the effect, turn off the props and set left upper arm Lift to −43°, Roll to 79°, then raise Reach gradually. The sleeve, cuffs and cravat are separate layers. They can still overlap at extreme angles, especially when the fur is compressed.

## Rebuild the full model

Run from the `wonderland-renderers` directory in a checkout with Blender 5.1.1 and Python with NumPy. Use fresh output names on repeat runs. The following writes full geometry under `rig/Trial-07AN/Rebuilt` and the editable Blender file and image under `rig/work/fit`.

```sh
blender -b --factory-startup -t 2 --python-exit-code 1 \
  -P rig/Trial-07AN/source/build.py -- actions clip=portrait frame=97 \
  export folder=Rebuilt save out=cast07an gap=321.5 \
  crop=-33.4,370.75,857.2864,977.8894 samples=18 scale=1.413895 distance=3500 pitch=2.55
```

## Render the same frame in C++ and Rust

Use Bash with Node, g++, zlib and Cargo. The snapshot takes a fraction of the eight-second clip. At 24 frames per second, 0.5 selects frame 97. Use the rebuilt files to match the gallery geometry, or replace `rig/Trial-07AN/Rebuilt` with `rig/Trial-07AN` to try the compact pair without Blender.

```sh
python3 rig/Trial-07AN/source/snapshot.py rig/Trial-07AN/Rebuilt still07an portrait .5 --studio07
bash native/cpp/render.sh still07an copper07an all 1.5 --studio07
cargo run --release --locked --manifest-path native/rust/Cargo.toml -- \
  --studio07 --models still07an --out ink07an
```

The paired shot uses a 2.55° tilt and the same perspective and lateral marks as the Blender portrait. Opaque geometry is shaded by each renderer's own material system. The snapshot omits the transparent lenses and watch crystal so the pupils and dial stay visible. The Rust renderer adds illustrated contours. The C++ renderer generates surface fibres. Both programs also write separate portraits with their own framing.
