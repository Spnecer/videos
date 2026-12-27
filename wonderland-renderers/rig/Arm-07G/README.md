# Alice’s right arm

[Open the 3D study](https://spnecer.github.io/videos/wonderland/models/rig/arm-07g.html) or open Wonderland-elbow-07G.html from the [offline collection](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Arm-07G/Wonderland-arm-07.zip). The offline pages run from disk with no server. They use WebGL 2.

## Use the parts

The recommended pair is [Alice-arm-07H.glb](Alice-arm-07H.glb) and [Arm-mechanism-07H.glb](Arm-mechanism-07H.glb). Import either into Blender using **File → Import → glTF 2.0**. Leave both at their imported origin to compare them. Each file has an independent set of joints. Select the same named action and frame on both. In an engine, advance both animation mixers to the same time. Lengths are metres. The shoulder pivot is at the origin.

The arm has twelve individual meshes. Select the upper arm and forearm as one continuous skin section, or select the hand, each of the five nails, gathered linen, undersleeve, cuff or either cufflink. Each mesh travels with the common armature. In Blender, keep that armature with a detached garment to preserve its weights. The skeleton file has 32 rigid pieces with matching motion. [Mechanism-07.FCStd](Mechanism-07.FCStd) contains all 206 pieces in FreeCAD. Change the angles on **Motion** to pose it.

## Examine the movement

- In **Arm**, choose **Bones**, then add **Skin**, **Lining**, **Sleeve** and **Cuff**. Move **Coverage** to reveal the mechanism, or choose **Tissue** and **All paths** to see how the routes change.
- **Joint** shows the elbow bearing. **Cutaway** removes half of the sleeve around the pin. **Explode** separates its components for inspection. **Compare** keeps the two generations of the hinge at the same angle.
- In **Hand**, select a finger and adjust its controls. **Cross bones** turns the radius around the ulna and **Make a fist** loads a keyed hand pose.
- **Full bend** reaches 139 degrees. Rotate the palm and compare **Follow bend** on and off. The shape fades in after 117 degrees. Its matching displacement on the sleeve, lining and cuff keeps the layers together. Both studs are rigid. The earlier recorded takes reach at most 116.65 degrees.
- Copy the link after changing a pose. The fragment stores your settings. Drag to orbit and scroll or pinch to zoom.

The two GLBs have the same 14 movement clips plus a joint-limit exercise. They contain baked joint channels. The dressed arm file also contains the elbow shape targets and their weights in each action. If you animate a new pose by hand in other software, drive the four **Elbow fit.R** weights together. For a bend in degrees, take the following steps.

```js
const t = Math.max(0, Math.min(1, (bend - 117) / 22))
const u = t * (1 + 0.6 * (1 - t) ** 2)
const weight = u * u * (3 - 2 * u)
```

The two carrier joints in the exported shoulder section reproduce spine and neck motion in chest space. This section has a closed inspection face at the shoulder. It is cut from Alice’s full mesh. The live preview shades that surface with the hand colour and adds a light fabric weave. The separate assemblies are useful for rigging and animation. They illustrate relative movement and have no force or material simulation. The hem and lining have existing overlapping folds. Other manual combinations can still bring fingers or cables into contact.

## Earlier fittings

The offline ZIP keeps successive viewers. 07D introduces skin and cloth. 07E adds the seated cuff and the fabric shading. 07F changes the shoulder section. 07G carries the torso weights through the remaining edge of the arm. For the portable files, 07H adds extra blend-shape samples through the deepest bends. The rigid pose keys stay at 24 frames per second. The earlier [elbow](https://spnecer.github.io/videos/wonderland/models/rig/elbow-07c.html), [hand](https://spnecer.github.io/videos/wonderland/models/rig/wrist-06d.html) and [neck](https://spnecer.github.io/videos/wonderland/models/rig/neck-05b.html) studies remain separate.

## Measurements

The 07G viewer was compared to the full character over all 1,450 common keyed poses. Retained source vertices across the twelve pieces differed by less than 0.00022 mm with chest movement removed. Newly cut edges are excluded from that comparison.

Both 07H files passed the glTF validator and were opened with Three.js. Every joint origin was checked at all 2,307 pose keys in each file. The largest drift was under 0.000034 mm. A separate playback check sampled the elbow weight at 200 points per interval of the exercise. The upper bound on the resulting displacement at those samples was 0.00767 mm. See [loaded motion](armLoader07H.json), [validator output](reportArm07H.json) and [file digests](index.json).
