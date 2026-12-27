# Alice’s shoulder · 08D

[Move the shoulder](https://spnecer.github.io/videos/wonderland/models/rig/shoulder-08d.html) · [Earlier arm](https://spnecer.github.io/videos/wonderland/models/rig/arm-07g.html) · [All joints](https://spnecer.github.io/videos/wonderland/models/rig/)

Open the HTML in the ZIP with a WebGL 2 browser. It works offline and includes the FreeCAD file. Choose **Socket**, then move **Lift**, **Reach** or **Arm roll**. Use **Cutaway** to inspect the space between the surfaces. **Compare** displays the earlier open blade and the new cup at the same angles. **Arm** lets you add the tissue, outer skin, lining, sleeve and cuff in order. **Hand** gives independent control of each finger.

The arm uses 32 rigid parts from Alice’s 206-part mechanical study. The shoulder cup sits on a stay on the shoulder blade. The blade rides on the collarbone. The arm turns about a shared pivot. The cup covers a 13° half-angle and is open. It cannot retain a loose ball by itself. The gap indicator measures the centre ray to the upper-arm mesh, so its value varies as the arm turns. It does not report the shortest distance between the entire surfaces.

**Files**

- `Mechanism-08.FCStd` opens in FreeCAD. Select **01 Joint angles** (object name `Motion`) to edit the joint angles. The arm surfaces, interactive controls and tissue belong to the viewer.
- `frames.json` contains the axes, angular limits, neutral positions and conversion to millimetres. `register.json` lists the rigid parts and their parent frames.
- `socket.json` records 28 left and right checks in FreeCAD. `sections.json` records the ten upper-arm profiles. Those profiles change width as the paths change length. At the back of the arm the triceps begins inside its mounting surface.
- `assembly.json` supplies the web viewer and is embedded in the offline HTML. The dressed layer follows Alice 07. The two sides of the elbow correction engage separately above 117° when used on the complete character.

This is an animated mechanical character. Soft paths are illustrative. Limits on individual controls do not certify every possible combined pose, cloth contact, material behaviour or manufacturability.
