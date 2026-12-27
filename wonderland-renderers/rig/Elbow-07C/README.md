# Elbow and arm · 07C

[Play the arm](https://spnecer.github.io/videos/wonderland/models/rig/elbow-07c.html#view=arm&clip=count&f=27&soft=1&all=1&play=1) · [Inspect the axle](https://spnecer.github.io/videos/wonderland/models/rig/elbow-07c.html#view=seat&clip=test&f=1&cut=1) · [Compare with 06D](https://spnecer.github.io/videos/wonderland/models/rig/elbow-07c.html#view=compare&clip=test&f=37)

The green barrel and brace are part of the humerus. The gold axle and its two retaining shoulders belong to the ulna. Choose **Joint**, drag **Elbow bend**, then select **Explode** to inspect the two halves. Drag to orbit and scroll or pinch to zoom.

Choose **Arm** to move the elbow, turn the palm, curl the wrist and move it sideways. Expand **Shoulder & collarbone** for six more controls. **Hand** gives each finger its own controls. Moving a joint pauses playback. The address holds the edited angles, frame and display options.

**Tissue** shows two selected paths. The readouts measure the complete path between attachment points in millimetres. Try **Elbow muscles**, bend from 0° to 90° and watch the biceps path shorten from 275.66 to 268.41 mm while the triceps path grows from 184.64 to 197.89 mm. **All paths** shows all 41 routes at once.

## Files

- `Mechanism-07.FCStd` contains 206 individually named rigid parts. It is the same 07B FreeCAD assembly in both elbow viewers. The new elbow pivot has 0.17 mm of radial clearance and 0.16 mm between the barrel and each stop.
- `Wonderland-elbow-07.zip` contains both standalone HTML editions. Extract either file and open it directly in a WebGL 2 browser. 07C adds automatic framing, angle presets, smooth surface normals and the option to see every tissue path in the arm.
- `assembly.json` holds the right arm, earlier elbow surfaces, 31 rotation controls, tissue guides, 14 motions and a range exercise.
- `pivotElbow07B.json` records 22 poses in the reopened FreeCAD file. For each pose, both the ulna and the radius cleared the humerus with no sections or shared solid volume.
- `clearance.json` records a continuous test of the exported triangles. The C++ checker bounded all six upper-arm and forearm pairs through 0–139° of bend and −78° to +78° of palm turn. The tested lower bound was 0.075 mm.

## Limits

The web viewer shows an articulated puppet with rigid bones and geometric tissue paths. The shoulder girdle still uses parented pivots across open spaces. The paths respond to movement but do not transmit force. Cables can cross or overlap. Each slider has its own travel limit. Some combinations bring fingers or other parts together. The maximum recorded bend is 116.65°. An additional stress test against the earlier dressed model showed triceps breakthrough above about 120°.

The cast in the main gallery retains its own saved mechanism so earlier performances remain reproducible.
