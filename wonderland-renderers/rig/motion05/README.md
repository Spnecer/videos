# Edition 05 · pose and fitting guide

[The illustrated library](https://spnecer.github.io/videos/wonderland/models/#v=tailored-05) · [Watch the cast](https://spnecer.github.io/videos/wonderland/models/#v=tailored-05&view=3d&actor=cast&motion=portrait&play=1) · [Download all parts](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-portable-05.zip)

## Pose a limb

[Move the watch hand](https://spnecer.github.io/videos/wonderland/models/rig/#actor=rabbit&edition=v5&motion=portrait&time=.5&drag=hands) with the **L** ring. Dragging rotates the upper arm and elbow. The wrist follows the end of the forearm. The watch hangs from the hand, and the other end of the chain stays at the waistcoat. The ring turns amber when the target exceeds the permitted reach. Switch to **Feet** for the thigh and shin.

- Drag in empty space to orbit. The next drag takes place in a plane parallel to this new view. You can also focus a ring and use the arrow keys. Hold Shift to take a larger step.
- For independent roll or flexion choose a joint from the list. The separate palm turn control moves the radius. **Show axis** marks the axis of the selected slider.
- Choose **Both** to enter equal joint angles on each side. The two interactive rings remain independent.
- [Open Alice with the skeleton visible](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v5&inside=1&motion=turn&drag=hands). Click a moving muscle or tendon. The **Parts** panel reports its current path length, neutral length and attachment order.
- In **Motion studio** save two or more poses and select **Play sequence**. **Add follow-through** generates a new take with damped accessory motion. **Save motion** downloads the JSON. The BVH and JSON importer reads local files in the browser. The share button can capture a pose, but it does not upload imported motion.

## Fitting checks

The [frame sweep](../checks/05/tailored05-sweep.json) checks 14 mesh pairs on Alice and 13 on the Rabbit. It skips watch pairs when the prop is stowed. Each actor has nine authored clips and two supplemental actions in this report. The initial **Footwork** guard brings Alice’s fists through each other. That early take is retained here for comparison. No tested pair overlaps in the nine original clips. In the separate Blender [grip check](../checks/05/tailored05.contacts.json), the paw intentionally meets the winding bow. Neither check covers arbitrary poses in the editor.

The [camera report](../checks/05/Performance-02-bounds.json) samples every third frame of the paired Blender stage. **Gap** is the smallest horizontal distance between silhouettes in a common height band. **Margin** is the minimum room to the camera boundary, both measured in model units.

## Inspect the construction

The neutral armatures contain 66 controls for Alice and 52 for the White Rabbit, with 49 mirrored pairs across the two figures. Body weights, garment weights and rigid attachments are created in the neutral frame. A pose is a list of angles in degrees, with optional root travel. Distances in the pose source use 1.75 mm per unit. GLBs use metres.

[A second glance](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v5&motion=curiosity&focus=head&camera=quarter&play=1) uses separate gaze and eyelid channels. Alice has brow controls and a lower-face weight gradient for the jaw. The Rabbit's ear hinges remain independent of the head and glasses. The spectacle frame, each lens and the domed watch crystal are individual downloads. The watch, chain, vest, boots, skirt and blouse also have grouped exports.

The dial, its markings and its hands are distinct meshes. The 39 links between two eyelets use a constant centre spacing of 10.22 mm. The 40 intervals allow a maximum span of 408.8 mm. The editor solves a circular arc each time an attachment moves. In Blender, drivers use the same angle calculation and a constant offset that keeps near-zero driver values out of the translation channels. The inverse parent matrix cancels that offset. A stand-alone GLB plays baked transforms, so a new application needs the runtime solver to respond to new poses.

**The invitation** is posed at frame 97. **Check the time** also carries the watch. The full Rabbit performance GLB stows the watch assembly with a scale track in the remaining actions. The isolated timepiece and individual links retain the attachment hierarchy. The paired stage moves the two rigs farther apart for wider movements. In Blender the Stage group owns this spacing and camera framing. The camera transform is locked against accidental moves.

## What the tests mean

The glTF validation reports cover all 162 parts and sets, the two base GLBs, two full performance GLBs and two motion-only GLBs. Skinning and symmetry checks compare paired joints and selected meshes in bind space. Details such as the single clip, watch, fasteners and flyaway fibres can intentionally differ across sides.

The contact sweep looks at specific pairs of surfaces during authored clips. Hand grips and joins such as a palm meeting the wrist are intentional. The checks do not imply that an arbitrary user-created pose is free from collisions. Clothing has joint weights, separate controllers and optional follow-through. It has no general-purpose cloth collision solver. The interior represents a stylized engineering model. The selected attachment paths show changing length and thickness, without predicting biological forces.

## Rebuild

Run from the workshop root. Use the existing [mechanism build](../README.md) to generate the FreeCAD geometry and the portable mechanism first. Follow the [motion guide](../motion/README.md) for the original Swing-03 rigid-body simulation. Its custom output is used by performances.py. The regular Python commands need NumPy. Use fresh output folders so historical editions remain available.

~~~sh
blender -b --factory-startup --python-exit-code 1 -P source05/build.py -- actions clip=portrait frame=97 export folder=Tailored-05 save out=tailored05 gap=320 crop=-33.5,372.5,853,973 samples=20 scale=1.57
python source05/library.py Tailored-05 Tailored-05/Parts
blender -b ../work/fit/tailored05.blend --python-exit-code 1 -P source05/swatches.py -- Tailored-05/Parts ../work/fit/cards05
python motion05/kinematics.py
python motion05/performances.py
python motion05/sample.py
blender -b --factory-startup --python-exit-code 1 -P motion05/glbs.py
blender -b ../work/fit/tailored05.blend --python-exit-code 1 -P motion05/bake.py -- version=02
blender -b Motion-lab-05/Performance-02/Performance-02.blend --python-exit-code 1 -P motion05/reopen.py
blender -b Motion-lab-05/Performance-02/Performance-02.blend --python-exit-code 1 -P motion05/bounds.py
blender -b ../work/fit/tailored05.blend --python-exit-code 1 -P source05/check_chain.py -- every
blender -b ../work/fit/tailored05.blend --python-exit-code 1 -P source05/check_contacts.py
blender -b ../work/fit/tailored05.blend --python-exit-code 1 -P source05/check_down.py
blender -b --factory-startup --python-exit-code 1 -P source05/landmarks.py
blender -b ../work/fit/tailored05.blend --python-exit-code 1 -P source05/fit_sweep.py -- turn watch reach bow balance guard greeting curiosity portrait steps drill 1 all
python source05/snapshot.py Tailored-05 ../work/fit/native05 portrait .5
~~~

The C++ and Rust renderers take the same frozen mesh snapshot. Their opaque passes omit transparent glass to keep the face and dial visible. The full Blender and browser models retain the curved lenses and crystal.

The motion package includes the validator reports. Run the validation commands before packaging. The JavaScript validation script requires the Khronos gltf-validator package.

~~~sh
node motion05/validate.cjs Tailored-05 Checks/validation05.json
node motion05/validate.cjs Motion-lab-05/Portable-01 Motion-lab-05/validation.json
python motion05/package.py
~~~
