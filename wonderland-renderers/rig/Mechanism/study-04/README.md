# Articulated figure · Study 04

[Raise the heel](https://spnecer.github.io/videos/wonderland/models/rig/07ag.html#actor=machine&edition=v7&study=04&focus=foot&motion=rise&side=L&camera=left&play=1) · [See through the boot](https://spnecer.github.io/videos/wonderland/models/rig/07ag.html#actor=alice&edition=v7&focus=foot&motion=rise&camera=left&joint=Toes&side=L&split=50&inside=1&play=1) · [Trace the big toe](https://spnecer.github.io/videos/wonderland/models/rig/07ag.html#actor=machine&edition=v7&study=04&focus=foot&motion=rise&side=L&camera=quarter&show=Skeleton,Tissue&time=.5&part=Hallux%20dorsal%20cord.L&trace=1) · [Turn the palm](https://spnecer.github.io/videos/wonderland/models/rig/07ag.html#actor=machine&edition=v7&study=04&motion=turn&focus=forearm&camera=front&side=L&show=Skeleton,axis&play=1) · [Follow the biceps](https://spnecer.github.io/videos/wonderland/models/rig/07ag.html#actor=machine&edition=v7&study=04&motion=reach&focus=arm&joint=Forearm&side=L&camera=quarter&show=Skeleton,Tissue&time=.5&part=Biceps.L&trace=1)

## Inspect the moving assembly

Pause **Rise on toes** at two seconds. Alice's heel is raised and the five toe sockets share a 24° turn. Drag **Flex** to change the angle. Switch to **Both** for a paired adjustment. In the boot view, slide the divider to compare the leather, the foot and the pivots at the same instant.

Select **Hallux dorsal cord** in **Parts**. Choose **With bones** to follow the cord through its moving guides. The readout shows the sum of the segment lengths. Choose **Zoom** to keep a selected piece in view. **Show all** restores the surrounding assembly. The link icon saves the view and pose in the URL.

For the arm, **Palm turn** moves the radius around an oblique axis while the ulna follows the elbow. The hand follows the full turn. A passive guide distributes the rotation through the forearm skin and sleeve. **Elbow bend** and **Wrist curl** are separate adjustments. In the biceps view, the active span changes width with the length of the entire guided path.

## Use the files

- [FreeCAD assembly](Mechanism-04.FCStd) contains 206 individually named solids on 57 moving frames. Open **01   Joint angles** and use the Data properties. Try `ToesLFlex` between −12° and 28°, `RadiusLPalmturn` between −78° and 78°, or `ForearmLBend` between 0° and 139°. Expressions limit the 97 angle inputs. The document was saved and reopened with FreeCAD 26.3. All CAD lengths are millimetres.
- [Blender project](Mechanism-04.blend) adds 124 guided muscle, tendon and band paths, split into 512 segments. Press Space to play. Select the armature, then choose one of the 13 actions in the Action Editor. Move a joint in Pose Mode to see the insertion targets follow. The file loads with automatic script execution disabled. Its render directory is relative to the project.
- [Animated GLB](https://spnecer.github.io/videos/wonderland/models/rig/v7/structure04/Mechanism.glb) works independently. [Controls and motions](https://spnecer.github.io/videos/wonderland/models/rig/v7/structure04/Mechanism.json) supply the custom editor. The browser recalculates attachments as you edit a pose. Standalone players use sampled tracks.
- [Part register](register.json), [pivots](frames.json) and [routes](routes.json) describe how the layers attach. One model unit is 1.75 mm. Coordinates are lateral, forward and up. FreeCAD reverses the second coordinate. glTF uses metres with height on Y.
- [Earlier hand study](../study-03/) and the **02 Forearm** and **03 Hands** buttons preserve previous versions. The mechanical figure follows Alice's proportions. The Rabbit has its own rig.

## What was measured

| Evidence | Result |
| --- | --- |
| [CAD placement](cad-placements.json) | 430,464 point comparisons across 57 frames, with neutral, 1,885 poses and two control-limit tests. The file called Alice.json during the test is [practice.json](practice.json) here. |
| [Fixed mounts](seat-check.json) | 1,219 pairs sharing a frame. The 495 candidates with overlapping bounds had zero common solid volume in the CAD test. Matching cut faces can touch. |
| [Moving assembly](assembly.json) and [mirrored assembly](assembly-mirrored.json) | No moving-pair triangle intersections detected across 1,885 keys per assembly. Each has 19,896 different-frame pairs. |
| [Radius and ulna](forearm.json) | The minimum sampled normal separation on both native lofts was 0.462 mm at −78° over 225 positions per side. The general distance query missed that interior minimum. The direct solid check at the closest sample found no common volume. |
| [Wrists](wrist.json) | Minimum keyed gap 3.978 mm at Greeting 51, right hand. The 5,197 additional angle combinations per side reached 0.509 mm at the left wrist. |
| [Toe sockets](foot-seats.json) | Ten sockets at 41 whole-degree positions from −12° to 28°. All measured 0.525 mm within rounding. The 50 additional volume tests showed no shared material. |
| [Toe cords](toe-cords.json) | 20 paths, 110 segments and 40 seated ends. Across 321 angles per foot, the closest sampled clearance to the skin after cable thickness was 0.636 mm. That occurred under the left big toe at 28°. |
| [Finger attachments](digits.json) | 20 fingertip insertions and their related routes checked in the neutral assembly. |
| [Inside the skin](envelope-cad.json) and [mirrored mesh](envelope-render.json) | Bone vertices tested in the 07AG skin at neutral and all 1,885 keys. No failed samples. |
| [Reopened Blender file](native-release.json) · [Dependencies](Mechanism-04.audit.json) | 1,885 keyed poses and four scale tests. The largest measured attachment error was under 0.00048 mm. The file has 92 width drivers and no external dependencies. |
| [GLB keys and half-frames](path-check.json) · [Finer sampling](subframes.json) · [Validator](validator.json) | Only the tissue tracks received extra samples. The largest measured segment-end error was 0.01273 mm across 30,677,504 tests. The validator reported no errors or warnings. |

The hard shapes approximate a puppet's anatomy. Some bones share a pivot, including the five toes of each foot. The gauge describes path length and an illustrative change in thickness. Forces, material stresses and muscle activation are outside this model. Terminal guides deliberately enter their mounts. The clearance tests cover the named cases and sampled motion. New poses, external motion, track reduction and animation blending need fresh checks.

## Rebuild the hard parts

From the rig directory use FreeCAD's Python with the included [generator](../../source07/machine.py). The command below uses a new output directory and leaves the study intact.

```sh
python -B source07/machine.py --study 4 --frames Mechanism/study-04/frames.json --trial new-study04
```

The generated assembly and tessellations go into `../work/fit/new-study04`. The [forearm](../../source07/check_forearm.py) test also uses SciPy. The [path refinement tool](../../source07/refine_paths.py) takes an unmodified exported GLB, writes a new GLB and optionally records an interval report. Its inputs and outputs are identified by SHA-256 in [subframes.json](subframes.json).
