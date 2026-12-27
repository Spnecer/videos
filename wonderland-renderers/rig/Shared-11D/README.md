# Wonderland 11D · Linked wardrobe

Open Wonderland-renders-11D.html for the lightweight comparison of Cycles, C++ and Rust.
Open Wonderland-studio-11D.html in a browser with WebGL 2. Both figures are inside the file.
Use the cast tabs to choose a character. Drag to turn it, scroll to zoom, and
switch between Dressed, Overlay and Bones. Pick a motion and press Play, or
drag the frame slider. In the Pieces tab you can hide or isolate separate objects.
Choose Model files to save either complete animated GLB. Use the same control
in each edition to export the models for that edition.

Three approved actions drive the same shared D2P hierarchy on both characters. Explore all 691 displayed anatomical structures per character in Anatomy. They illustrate the rig. The skull, fingers, shins and portions of the shoulder can extend beyond skin. The coat can touch a shin at the back. The watch hands in this edition are decorative, and the second hand is off its proper axis. The chain return runs under the waistcoat. The next fitting is a separate edition.

## Using the production files

Look under [Shared 11D](https://github.com/Spnecer/videos/tree/main/wonderland-renderers/rig/Shared-11D).
The Blender set is separate from this web download. Use the Model files
button in the 3D viewer to save the three Blender files as a ZIP with an
internet connection. Alternatively put Alice.blend, Rabbit.blend and
Linked.blend from the native folder alongside each other. Open Linked.blend
to play the pair. Its two sets of controls and motion curves are local,
while meshes and grooms are linked from Alice.blend and Rabbit.blend.
Edit the individual source, then reload the pair. Use the numbered actions
in the Action Editor. Set the end frame to 105, 81 or 193 respectively.
Switch Follow characters off for the real root travel and use Numpad 0 to
leave the lens. The combined scene has been checked in Blender 5.1.1.

To use one component, pick it from Pieces in the browser. Save part gives a
reusable GLB and With motion retains motion keys. The pieces ZIP contains
182 separate pieces and 16 convenient sets. The lower-detail GLBs are for
real-time playback and the native Blender sources retain higher detail.
The CPU comparison renders use opaque geometry from the same walking
frame. Glass is omitted in those two backends. The Blender image uses the
original curve grooms and Cycles.

## Rig and timing

Both figures use the 210 deform bones of the [D2P Skeleton](https://github.com/Spnecer/skeleton).
The public reference used here is ec7272588d2ed18848d868243e0f40bb4ce35589.
The original meshes and individual material parts were refitted in metres.
The two character folders include the proportion profiles, fitting pose, motion
arrays in skeleton.local/1 and measured serialization results. They can be used
with NumPy and the existing rig.core.Body, for example

    from pathlib import Path
    from rig.core import Body, read
    path = Path("Rabbit")
    body = Body(read(path / "profile.json"))
    motion = body.load(path / "walk.npz")
    matrices = body.decode(motion)

The motion axes are Blender Z-up and forward along negative Y. GLB is Y-up.
Actions adapt the approved library walk, attention and bachata at 24 frames
per second. The walk includes a terminal sample with one complete cycle of
root translation. Bachata repeats its opening pose at the final sample.
Follow keeps the cast centred in the browser. Full path shows root travel.
Any supplemental support files contain dense local leg keys for GLB playback.
The watch and gripping fingers share the left palm socket. The cloth uses
skin weights. The individual links follow the palm and pelvis in the exported
actions. An edited action needs updated link tracks in GLB.

## Credits and changes

The adapted anatomy and motion data, including these adaptations of the shared
rig, are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
See NOTICE.md for attribution to BodyParts3D, Z-Anatomy and their contributors.
Changes include fitted proportions, garment binding, foot support, grip and
camera follow. The overlay displays the parent connections of the actual rig.
This is a character animation study. The anatomy and joint limits have no
clinical or predictive use. Third-party viewer code retains its notices.
