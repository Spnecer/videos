# Wonderland character workshop

[Cast and model library](https://spnecer.github.io/videos/wonderland/models/#v=tailored-06) · [Play the two armatures together](https://spnecer.github.io/videos/wonderland/models/#v=tailored-06&view=3d&actor=cast&motion=portrait&play=1) · [Joint editor](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v6&motion=portrait&time=.5) · [C++ and Rust](https://spnecer.github.io/videos/wonderland/models/#v=rust-06&view=compare&from=cpp-06)

## Edition 06

[Blender project](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Performance-06.blend) · [FreeCAD assembly](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Mechanism/Mechanism-02.FCStd) · [Portable GLBs](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-portable-06.zip) · [Guide, checks and rebuild steps](motion06/README.md)

From the library, choose **View in 3D** to orbit the pair, **Play motion** to animate or **History** to find and compare an earlier fitting. The default still is a Blender render. Three.js uses a lighter version of the same rig. To use one piece in another project, open it in the library and choose **Files**. The first download is that piece with its own attachments.

- [Step into the pose](https://spnecer.github.io/videos/wonderland/models/#v=tailored-06&view=3d&actor=cast&motion=portrait&play=1). Both feet turn during their swing. The new shin control lets the Rabbit change the knee direction with a planted sole. [Compare the fitted coat](https://spnecer.github.io/videos/wonderland/models/#v=step-clear-06&view=compare&from=step-gap-06).
- [Drag the Rabbit’s left paw](https://spnecer.github.io/videos/wonderland/models/rig/#actor=rabbit&edition=v6&motion=portrait&focus=chain&time=.5&drag=hands). Choose **See chain only** to show the sliding stop. The chain pays out of the lining in fixed pitches of 10.22 mm.
- [Inspect Alice’s interior](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v6&motion=turn&inside=1&focus=forearm&camera=quarter&play=1). Isolate individual parts, view the rotation axes and inspect attachment paths. The anatomical study uses simplified rigid solids and selected soft structures.
- [Pose an arm and build a sequence](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v6&motion=portrait&time=.5&drag=hands&studio=1). Save a take as local JSON or use the included BVH sample.

To open the Blender project, choose **File → Open** and select **Performance-06.blend**. The camera is locked to the stage. Use Space to play and Numpad 0 to leave the camera view. The complete performance archive has 12 Alice actions and 11 White Rabbit actions, with 152 single pieces and 11 assembled sets.

## Edition 05

[Open the new library](https://spnecer.github.io/videos/wonderland/models/#v=tailored-05) · [Pose either hand](https://spnecer.github.io/videos/wonderland/models/rig/#actor=rabbit&edition=v5&motion=portrait&time=.5&drag=hands) · [Look inside the arm](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v5&inside=1&motion=turn&drag=hands) · [Guide and build instructions](motion05/README.md) · [Download all parts](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-portable-05.zip)

Start with a symmetric rest pose, rotate a joint, then pin a pose in **Motion studio**. Each end of the chain follows a different attachment. The gaze, eyelids, ears, costume and other secondary controls can be adjusted separately. The [pair of actors](https://spnecer.github.io/videos/wonderland/models/#v=tailored-05&view=3d&actor=cast&motion=portrait&play=1) and the [render comparison](https://spnecer.github.io/videos/wonderland/models/#v=rust-05&view=compare&from=cpp-05) use the same poses. The ZIP contains two complete actors, 151 separate parts, 11 grouped sets and a separate articulated mechanism. Checks and build sources for this version are in **checks/05**, **source05** and **motion05**.

## Motion studio

[Try the studio](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v4&motion=steps&time=.40625&studio=1) · [Instructions and tests](motion/README.md) · [Motion kit](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-motion-01.zip)

The supplemental edition 04 kit keeps the original eight actions, adds side steps and boxing footwork for both figures, and includes Alice’s suspension test. A BVH sample, JSON poses, motion-only GLBs, two full GLBs and verification reports are included. The separate mechanism shows the results of a Blender rigid body simulation. Only the pelvis is driven in that test. The browser plays the recorded results. The GitHub Pages gallery keeps earlier takes under **History**.

## View or reuse a piece

1. Open a tile in **Model library**. Drag to orbit and scroll or pinch to zoom. **Files** provides the separate GLB for that tile. A set includes related pieces. Search for a component such as a sole, lapel, cuff or winding bow to get just that item.
2. Select **Alice** or **White Rabbit** to see how each layer fits. Use the checkboxes or pick a visible part. **Isolate** centres a single part, **Hide** removes it from the view and **Save GLB** downloads it from edition 04 onward. In Alice's editor **See inside** attaches the mechanical skeleton and the tissue paths to her current joints. **Body outline** adds a translucent fitting guide.
3. Choose a clip at the bottom, scrub it and move an individual joint slider. Switch between left, right and both. **Show axis** marks the selected pivot. Use the link icon to keep a pose in the URL. **Reset pose** restores the symmetric A-pose. The studio camera never defines a body measurement.
4. GLB files use metres, right-handed coordinates and Y up. Import a character and an attachment with unchanged transforms to preserve the bind-space fit. A skinned standalone piece carries its armature. In Blender, to reuse a matching full actor's armature, retarget the piece's Armature modifier and keep the original vertex groups. A rigid object should keep its bone attachment and bind transform. Different body proportions need a fresh fit.
5. Native Blender projects contain asset-marked part collections and separate Actions. Append an entire character collection into a new scene to preserve dependencies. Use the Action Editor on the armature to switch clips. The pose at frame 97 of **The invitation** is the cast portrait. The rest pose is frame 1. Both actors must use the same clip and frame for the paired action. Hide **R / Props** for training poses without a watch.

## Revisions

| Edition | Contents |
| --- | --- |
| 01 | A-pose fitting, independent eyes, hair and ear pieces. The separate mechanism has a 206-part inventory. |
| 02 | First costumes, watch and two moving chain anchors. The balance clip preserves the original skirt and wrist faults. |
| 03 | Thigh clearance, corrected wrist weights, rest symmetry tests and a short fur layer. Some extreme poses can pull its short chain taut. |
| 04 | Revised stance, watch clearance, loose curls, collar, coat and loop geometry. Two actors share a clock in Three.js. This edition includes 141 individual parts plus ten outfit and accessory sets. |
| 05 | Eye, brow and jaw controls, independent lenses, new hand poses, swinging chain, motion layers and hand and foot controls for direct manipulation. |
| 06 | Two planted steps, shin rotation, a guide inside the waistcoat, fitted tails, revised boxing guard and a downloadable Blender project. |

Older portrait studies, GLBs and comparison URLs remain accessible through **History**. The first fitting and the corrections can be compared at the [skirt](https://spnecer.github.io/videos/wonderland/models/#v=knee-03&view=compare&from=knee-02) and [wrist](https://spnecer.github.io/videos/wonderland/models/#v=wrist-03&view=compare&from=wrist-02).

## How the pieces move

- `body.py` defines landmarks, neutral volumes, shoulder and leg profiles and the shared skin-weight fields. `axes.py` defines ordered local rotations, bilateral signs, pivot inheritance and animation limits. The design grid uses 1.75 mm per unit. `symmetry.py` compares mirrored geometry and joint influences in rest space. The decorative clip, the watch and fine hair placement are separate.
- `machine.py` generates native FreeCAD solid parts. In **01 Joint angles**, change the properties for the left forearm and radius to bend the elbow and turn the palm. The radius rotates about an oblique axis near the radial head and the distal ulna. The ulna retains the elbow frame. `cage.py` transfers the tessellated solids to Blender. `tissue.py` supplies 66 illustrative paths using 110 segments attached to different frames. Muscle bellies change width with stretch.
- `wardrobe.py` and `suit.py` derive garments from the same profiles as the figure. The shirt and sleeve use the arm's articulation. The coat tails have independent flare and sway, and the skirt has dedicated motion with added thigh influence. `movement.py` separates joint poses from follow-through.
- `timepiece.py` attaches a watch to the left paw. Its pivot hangs below the grip and its face carries three independent hands. Native constraints and simple numeric Blender drivers position 39 separate links between the waistcoat clasp and jump ring. `chain.py` solves the matching arc in the renderers. Each link centre is 5.76 design units from its neighbour in edition 04, giving about 403 mm between the end rings when taut. Beyond the available span, the web editor shows a warning. The arc does not calculate metal-to-metal or cloth collisions.
- `export.py` writes rigged GLBs with baked action tracks. `library.py` extracts independent GLBs while retaining the necessary skin, hierarchy and tracks. `snapshot.py` evaluates the same pose for the software renderers. The browser uses lighter hair and procedural fabric shading. Blender Cycles is the visual reference.

## Scope of the mechanical study

The skeleton uses the conventional 206-part adult inventory at puppet scale. It is an artistic mechanism. Several solids move together, and the controls use artist-defined ranges. The paths illustrate selected lines of action. Physiological forces, every ligament, clinical geometry and automatic collision handling are outside this model. The rabbit has its own proportions and joint graph. It does not contain Alice's human skeleton.

The motion library is hand-authored. The neutral body and garments share a bind space, so animation can be reused with the appropriate scale, rest-axis mapping and joint names. An arbitrary motion-capture file needs retargeting. The two-dimensional portrait informs styling and pose. It cannot determine hidden surfaces or yield a unique reconstruction.

The [adult skeleton overview](https://openstax.org/books/anatomy-and-physiology/pages/7-chapter-review) informed the inventory. The [forearm rotation study](https://pubmed.ncbi.nlm.nih.gov/8118987/) and [proximal radioulnar joint overview](https://www.ncbi.nlm.nih.gov/books/NBK551614/) informed the pivot design. The [interosseous membrane review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4959899/) and the [upper](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs) and [lower limb](https://openstax.org/books/anatomy-and-physiology-2e/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs) references informed the schematic tissue paths.

## Rebuild edition 04

Use a fresh output directory for a new revision. Blender 5.1.1 and the Python runtime from [FreeCAD 26.3](https://github.com/FreeCAD/FreeCAD/releases/tag/26.3) were used on Windows. The commands below run from the folder containing `source/`. Put Blender on the path or replace `blender` with its executable. Set `$cad` to the path to the Python executable in FreeCAD's bin folder. The CAD and packing steps use NumPy.

```powershell
blender -b --factory-startup --python-exit-code 1 -P source/build.py -- alice body skip
& $cad source/machine.py
blender -b --factory-startup --python-exit-code 1 -P source/check_arm.py
blender -b --factory-startup --python-exit-code 1 -P source/build.py -- alice machine export folder=Portable actions save skip out=Mechanism-02
blender -b --factory-startup --python-exit-code 1 -P source/build.py -- actions clip=portrait frame=97 export folder=Tailored-04 save out=tailored04 gap=320 crop=-33.5,372.5,853,973 samples=12 scale=1.38
& $cad source/library.py Tailored-04 Tailored-04/Parts
blender -b ../work/fit/tailored04.blend --python-exit-code 1 -P source/check_chain.py
blender -b ../work/fit/tailored04.blend --python-exit-code 1 -P source/swatches.py -- Tailored-04/Parts ../work/fit/cards04
& $cad source/snapshot.py Tailored-04 ../work/fit/native04 portrait .5
```

The builder saves Blender projects and stills to `../work/fit/`, GLBs and actor manifests inside the chosen folder, and the FreeCAD file in `Mechanism/`. Move or copy the generated projects to the respective edition folder. Output folders for the part extractor and the static snapshot should be new.

The software renderers accept the pair of frozen GLBs in `../work/fit/native04`. Point the C++ render script's first argument and Rust's `--models` flag at that directory. The live pages use the full rigged versions.

## Checks

The native solid builder checks positive-volume solids and reopens its document. Two additional checks compare joint placement against the kinematic equations and measure radius-to-ulna clearance over 53 sampled angles. The mesh check sweeps both forearms from −78° through +78° at one-degree intervals. It tests that pair only.

The fourth fitting's verification includes mirror tests on 44 paired joint definitions and 42 body and garment mesh entries, chain pitch tests after reopening the project, and Khronos glTF validation of two full figures and 151 standalone files. Test results are stored in the checks folder. Clip-specific inspections cannot guarantee clearance in every user-created pose.
