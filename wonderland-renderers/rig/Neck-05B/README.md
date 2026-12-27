# Head and neck · 05B

[Inspect the bearing](https://spnecer.github.io/videos/wonderland/models/rig/neck-05b.html#view=seat&soft=1) or [compare the two assemblies](https://spnecer.github.io/videos/wonderland/models/rig/neck-05b.html#view=compare&clip=bow&f=68).

The green part is the first neck vertebra. The gold occipital includes a ball at the base of its stem. Select **Tissue** to see how four bands connect the two parts. Select **Head** to add the articulated jaw, neck, sternum and two pairs of muscles. The left and right readouts are the lengths of the selected paths in millimetres. Rotate, tilt or bow the head to see them change.

- `Mechanism-05.FCStd` contains 206 individually named rigid parts. It opens directly in FreeCAD. This file is the 05B revision.
- `Wonderland-neck-05.zip` contains standalone HTML files for both iterations. Extract either file and open it in a browser with WebGL 2. They work without Blender or a connection.
- `assembly.json` contains both sets of visible surfaces used by the online comparison plus the measured guide positions and motion tracks.

Study 05A added the cradle and stem. In 05B each side of the upper stem clears the adjacent skull plate by about 0.10 mm. The ideal ball and socket have 0.56 mm of radial clearance. The closest sampled triangulated bearing surfaces are 0.53445 mm apart over 1,885 poses. At the rigid assembly level 1,219 pairs sharing a frame were checked, 495 had overlapping bounding boxes, and none had shared volume.

The head controls work in the frame of the neck. The camera moves with the neck. **Joint limits** takes the controls through their full ranges. The recorded and authored actions use smaller head rotations. **Explode** temporarily raises the ball for inspection and hides the bands.

This is a stylized mechanical puppet for animation. The soft layer lives in the 3D viewer. Its changing radius illustrates the response of guided paths to movement. There is no force simulation in the cutaway.
