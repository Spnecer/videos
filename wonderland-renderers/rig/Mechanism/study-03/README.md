# Articulated figure · Study 03

[Turn the forearm](https://spnecer.github.io/videos/wonderland/models/rig/#actor=machine&edition=v7&motion=turn&focus=forearm&camera=front&side=L&show=Skeleton,axis&play=1) · [Follow a finger tendon](https://spnecer.github.io/videos/wonderland/models/rig/#actor=machine&edition=v7&focus=hand&side=R&motion=count&time=.38&camera=quarter&show=Skeleton,Tissue&part=Ring%20flexor%20tendon.R&trace=1) · [Compare two frames](https://spnecer.github.io/videos/wonderland/models/#v=count-b-03&view=compare&from=count-a-03)

## Try it in a browser

1. In the forearm view, pause and drag **Palm turn**. The brass radius turns across the green ulna. Drag **Elbow bend** and **Wrist curl** separately. Choose **Both** to mirror the next adjustment.
2. Open the tendon view. **With bones** shows the selected route, its companion actuator and the rigid parts carried by its attachment frames. The small dots mark the guides. The readout sums all segments of the selected path. Distances are millimetres at puppet scale.
3. Under **Parts**, choose a joint from the path. Set a new angle or drag the timeline to watch the route change. Select **Show all** to see it in context. The link icon copies this view and pose.
4. Switch between **02 Forearm** and **03 Hands** to compare earlier and later mechanisms. Each gallery study retains its own model and camera settings.

## Edit the source

- [FreeCAD assembly](Mechanism-03.FCStd) was saved and reopened with portable FreeCAD 26.3. In the tree select **01   Joint angles** and use the Data properties. For example, edit **RadiusLPalmturn** between −78° and 78° and **ForearmLBend** between 0° and 139°. The joint hierarchy carries the mounted parts. The assembly is in millimetres.
- [Blender project](Mechanism-03.blend) contains the rigid parts, the modeled soft tissues, a studio camera and ten actions. Open it in Blender 5.1 and press Space. Select the Alice armature and choose an action in the Action Editor. To inspect motion manually, switch to Pose Mode and use the joints. The target empties drive the ends of the stretch constraints.
- [Browser model](https://spnecer.github.io/videos/wonderland/models/rig/v7/Mechanism.glb) and [control data](https://spnecer.github.io/videos/wonderland/models/rig/v7/Mechanism.json) are self-contained geometry and the matching joint definitions. The static gallery reads these two files. No running FreeCAD or Blender process is needed.
- The [part register](register.json) names each solid and the frame that carries it. [Joint controls](frames.json) and [guide paths](routes.json) use a shared bind space. Multiply a coordinate by 1.75 to obtain millimetres. FreeCAD uses the negative of the second component for its Y coordinate. The mechanical figure uses Alice’s dimensions. The rabbit has its own articulated proportions.

## Verification

The study has 206 separate single-solid parts, 57 rigid frames and 97 scalar controls. Multiple bones can share a frame. The 104 selected muscle, tendon and band routes are made from 318 guided segments. A flexor and an extensor run independently to each fingertip. These are stylized mechanisms for animation. They illustrate relative motion and do not establish anatomical accuracy, force, joint safety or a clinical range of motion.

| Check | Result |
| --- | --- |
| [Solid placement and forearm clearance](control-check.json) | Minimum clearance 0.609 mm over 157 whole-degree positions of the left radius |
| [Fixed mounts](seat-check.json) | 1,219 pairs sharing a frame, zero common solid volume in the FreeCAD check |
| [Moving surfaces](assembly.json) | 19,896 different-frame pairs per pose, no triangle intersections detected in 1,788 poses across 12 clips |
| [Hands](hand-check.json), [elbows and knees](hinges.json), [shoulders and hips](sockets.json) | Separate checks on the two sides |
| [Wrist](wrist.json) | Minimum animated clearance 3.928 mm. The tested angle combinations reached 0.509 mm at an extreme. |
| [Finger anchors](digits.json) | All 20 distal endpoints, joining tendons, muscle origins and left–right guide positions checked in the neutral assembly |
| [Blender dependencies](Mechanism-03.audit.json) | Ten native actions and no external files required |

Fixed parts with matching cut faces can touch in the tessellated mesh. Their CAD volume test is recorded separately. Motion checks concern the sampled hard surfaces. Flexible strands have thickness, and their paths can still enter other geometry in some poses. Unseen angles or imported motions need their own checks. The extra footwork clips used in the assembly tests are provided by the browser motion library.
