# Hand and wrist · 06D

[Pose the fingers](https://spnecer.github.io/videos/wonderland/models/rig/wrist-06d.html#view=hand&clip=count&f=27&soft=1) · [Cross the forearm bones](https://spnecer.github.io/videos/wonderland/models/rig/wrist-06d.html#view=arm&clip=turn&f=109&soft=1) · [Compare 05B and 06D](https://spnecer.github.io/videos/wonderland/models/rig/wrist-06d.html#view=compare&clip=turn&f=109)

Choose **Hand**, pick a finger and drag one of its joint sliders. **Axes** shows the local rotation axes. **Tissue** shows the flexor and extensor paths. Both lengths update in millimetres. To keep a pose, copy the URL after editing. Open the link in another WebGL 2 browser to repeat it.

In **Forearm**, use **Cross bones** to see how the radius carries the hand around the ulna. Turn the camera to look down the shaft. In **Joint**, the green cup belongs to the radius and the gold pin joins the lunate to the ball. **Explode** separates them for inspection. **Compare** plays the same pose on both designs. The opening in 05B is bridged in 06D.

- `Mechanism-06.FCStd` is the 06C FreeCAD assembly used by both hand viewers. It has 206 individually named rigid parts. The right forearm and hand account for 29 of them.
- `Wonderland-wrist-06.zip` contains both offline editions. Extract either HTML file and open it directly in your browser. The 06D edition adds the hand camera and 21 finger controls to the three forearm and wrist controls in 06C.
- `assembly.json` contains the data for the online viewer, including 14 recorded or authored motions, a joint range exercise and 32 guided tissue paths.
- `pivotCheck06D.json` records 18 exact solid tests. `pisiform06D.json` records additional near-contact checks.

The 2.97 mm diameter ball has 0.07 mm of nominal radial clearance. The narrow pin clears the lip of the cup by at least 0.0598 mm within the specified wrist angles. The full assembly passed 1,219 solid pair tests for parts sharing a rigid frame. This demonstration illustrates an animation rig. The paths in the viewer measure changing lengths. They do not simulate the strength of the cables or predict forces in a human wrist.
