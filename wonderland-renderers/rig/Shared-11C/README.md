# Wonderland 11C · Wrist and skirt

Open Wonderland-shared-11C.html in a browser with WebGL 2. Both figures are inside the file.
Use the cast tabs to choose a character. Drag to turn it, scroll to zoom, and
switch between Dressed, Overlay and Bones. Pick a motion and press Play, or
drag the frame slider. In the Pieces tab you can hide or isolate separate objects.
Choose Model files to save either complete animated GLB. Use the same control
in each edition to export the models for that edition.

Reduced the wrist bend, gave the skirt a little extra room behind the heel and shared the wrist turn through the radius. The watch bow clears the sleeves. The short stored end of the chain can still cross the waistcoat and its buttons.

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
