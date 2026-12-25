# Edition 06 · pose and fitting guide

[The illustrated library](https://spnecer.github.io/videos/wonderland/models/#v=tailored-06) · [Watch the cast](https://spnecer.github.io/videos/wonderland/models/#v=tailored-06&view=3d&actor=cast&motion=portrait&play=1) · [Download all parts](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Wonderland-portable-06.zip)

## Open a project

[Blender master](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Performance-06.blend) · [FreeCAD assembly](https://raw.githubusercontent.com/Spnecer/videos/main/wonderland-renderers/rig/Mechanism/Mechanism-02.FCStd) · [C++ and Rust renders](https://spnecer.github.io/videos/wonderland/models/#v=rust-06&view=compare&from=cpp-06)

In Blender choose **File → Open** and select **Performance-06.blend**. The project opens at the portrait on frame 97. Use Space to play, Numpad 0 to leave the camera and the middle mouse button to orbit. Use the viewport overlays menu if needed to see the rig. The camera transform is locked. The Solid viewport uses flat material colours. Choose **Render → Render Image** for the lit materials, or use the browser library to avoid local rendering.

To work on a costume, open the Outliner and expand **Alice → 01 • Costume and body** or **White Rabbit**. For the mechanism, hide Alice’s costume collection and enable **02 • Inside Alice**. Select the armature and switch to Pose Mode. Both the costume and the hidden assembly use the same local joints. Frame 1 of **The invitation** is the neutral fitting. Change both armatures to the same action for paired playback. The extra suspension test is for Alice alone.

In FreeCAD open **Mechanism-02.FCStd**, expand **01 Joint angles** and edit the forearm and radius angles to examine the crossing bones. The CAD model controls the rigid parts. Blender adds the soft layers and performance tracks. [View the same experiment in the browser](https://spnecer.github.io/videos/wonderland/models/rig/#actor=machine&focus=forearm&motion=turn&camera=quarter&play=1).

## Pose a limb

[Move the watch hand](https://spnecer.github.io/videos/wonderland/models/rig/#actor=rabbit&edition=v6&motion=portrait&time=.5&drag=hands) with the **L** ring. Dragging rotates the upper arm and elbow. The wrist follows the end of the forearm. The watch hangs from the hand, and the other end of the chain stays at the waistcoat. The ring turns amber when the target exceeds the permitted reach. Switch to **Feet** for the thigh and shin.

- Drag in empty space to orbit. The next drag takes place in a plane parallel to this new view. You can also focus a ring and use the arrow keys. Hold Shift to take a larger step.
- For independent roll or flexion choose a joint from the list. The separate palm turn control moves the radius. **Show axis** marks the axis of the selected slider.
- Choose **Both** to enter equal joint angles on each side. The two interactive rings remain independent.
- [Open Alice with the skeleton visible](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v6&inside=1&motion=turn&drag=hands). Click a moving muscle or tendon. The **Parts** panel reports its current path length, neutral length and attachment order.
- In **Motion studio** save two or more poses and select **Play sequence**. **Add follow-through** generates a new take with damped accessory motion. **Save motion** downloads the JSON. The BVH and JSON importer reads local files in the browser. The share button can capture a pose, but it does not upload imported motion.

## Dress the frame

- Each frame begins with the same bilateral landmarks. The Rabbit’s longer hind legs change the knee and hip stations together. The ankle positions remain independent.
- In [**The invitation**](https://spnecer.github.io/videos/wonderland/models/#v=tailored-06&view=3d&actor=cast&motion=portrait&play=1) each figure steps into the portrait in two beats. The solver bends the knee, swivels the upper leg and counter-rotates the shin and foot to reach the planted ankle. [Ankle checks](../checks/06/stance06.json) compare all 193 frames against the requested positions and rotations.
- The [front edge of the tailcoat](https://spnecer.github.io/videos/wonderland/models/#v=step-clear-06&view=compare&from=step-gap-06) rises with the thigh. The vent and trailing corners keep their own left and right controllers. The [hem test](../checks/06/tailored06.hem.json) compares evaluated fur and body triangles with the lower coat in 28 poses.
- [Drag the paw](https://spnecer.github.io/videos/wonderland/models/rig/#actor=rabbit&edition=v6&focus=chain&motion=portrait&time=.5&drag=hands) and choose **See chain only**. A stop travels along a guide inside the waistcoat. Watch the reserve in millimetres as the outer links move. Drag in the opposite direction to take up slack. The [link checks](../checks/06/chain06.txt) test the spacing. The [guide test](../checks/06/tailored06.guide.json) checks exposed links against five surrounding meshes.

## Fitting checks

The [frame sweep](../checks/06/tailored06-sweep.json) checks 14 mesh pairs on Alice and 13 on the Rabbit. It skips watch pairs when the prop is stowed. Each actor has nine authored clips and two supplemental actions in this report. The revised **Footwork** guard changes the upper arms to clear the opposite fist. The [earlier guard](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v5&motion=drill&play=1) and the [revised guard](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v6&motion=drill&play=1) are both available. In the separate Blender [grip check](../checks/06/tailored06.contacts.json), the paw intentionally meets the winding bow. The sampled pairs showed no unintended overlap in the 1,619 frames tested per character. These checks cover the supplied poses. The pocket watch tests include intentional contact at the grip.

The [Blender audit](../checks/06/Performance-06.audit.json) and [reopening test](../checks/06/Performance-06-qa.json) refer to the distributed project. The [browser comparison](../checks/06/links06.json) checks 833 samples in nine animations. At the encoded key times the largest difference between the browser chain calculation and a baked link centre was below 0.0005 mm. Animation players interpolate between samples, which can introduce additional deviations.

The [camera report](../checks/06/Performance-02-bounds.json) samples every third frame of the paired Blender stage. **Gap** is the smallest horizontal distance between silhouettes in a common height band. **Margin** is the minimum room to the camera boundary, both measured in model units.

## Inspect the construction

The neutral armatures contain 66 controls for Alice and 52 for the White Rabbit, with 49 mirrored pairs across the two figures. Body weights, garment weights and rigid attachments are created in the neutral frame. A pose is a list of angles in degrees, with optional root travel. Distances in the pose source use 1.75 mm per unit. GLBs use metres.

[A second glance](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v6&motion=curiosity&focus=head&camera=quarter&play=1) uses separate gaze and eyelid channels. Alice has brow controls and a lower-face weight gradient for the jaw. The Rabbit's ear hinges remain independent of the head and glasses. The spectacle frame, each lens and the domed watch crystal are individual downloads. The watch, chain, vest, boots, skirt and blouse also have grouped exports.

The dial, its markings and its hands are distinct meshes. The 39 links use a nominal centre spacing of 10.22 mm. With the sliding stop and the watch eyelet the 40 intervals give 408.8 mm total reach. The editor computes the amount in the lining and the free arc each time an attachment moves. A transition link changes angle as it passes through the guide. In Blender, drivers use the same angle calculation and a constant offset that keeps near-zero driver values out of the translation channels. The inverse parent matrix cancels that offset. A stand-alone GLB plays baked transforms, so a new application needs the runtime solver to respond to new poses.

**The invitation** is posed at frame 97. **Check the time** also carries the watch. The full Rabbit performance GLB stows the watch assembly with a scale track in the remaining actions. The isolated timepiece and individual links retain the attachment hierarchy. The paired stage moves the two rigs farther apart for wider movements. In Blender the Stage group owns this spacing and camera framing. The camera transform is locked against accidental moves.

## What the tests mean

The glTF validation reports cover all 163 parts and sets, the two base GLBs, two full performance GLBs and two motion-only GLBs. Skinning and symmetry checks compare paired joints and selected meshes in bind space. Details such as the single clip, watch, fasteners and flyaway fibres can intentionally differ across sides.

The contact sweep looks at specific pairs of surfaces during authored clips. Hand grips and joins such as a palm meeting the wrist are intentional. The checks do not imply that an arbitrary user-created pose is free from collisions. Clothing has joint weights, separate controllers and optional follow-through. It has no general-purpose cloth collision solver. The interior represents a stylized engineering model. The selected attachment paths show changing length and thickness, without predicting biological forces.

## Rebuild

Run from the workshop root. Use the existing [mechanism build](../README.md) to generate the FreeCAD geometry and the portable mechanism first. Follow the [motion guide](../motion/README.md) for the original Swing-03 rigid-body simulation. Its custom output is used by performances.py. The regular Python commands need NumPy. Use fresh output folders so historical editions remain available.

~~~sh
blender -b --factory-startup --python-exit-code 1 -P source06/build.py -- actions clip=portrait frame=97 export folder=Tailored-06 save out=tailored06 gap=320 crop=-33.5,372.5,853,973 samples=24 scale=1.684 distance=3200 pitch=2.28
python source06/library.py Tailored-06 Tailored-06/Parts
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P source06/swatches.py -- Tailored-06/Parts ../work/fit/cards06
python motion06/kinematics.py
python motion06/performances.py
python motion06/sample.py
blender -b --factory-startup --python-exit-code 1 -P motion06/glbs.py
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P motion06/bake.py -- version=02
blender -b Motion-lab-06/Performance-02/Performance-02.blend --python-exit-code 1 -P motion06/reopen.py
blender -b Motion-lab-06/Performance-02/Performance-02.blend --python-exit-code 1 -P motion06/bounds.py
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P source06/check_chain.py -- every
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P source06/check_contacts.py
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P source06/check_down.py
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P source06/check_guide.py -- 3
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P source06/check_hem.py -- all
blender -b Motion-lab-06/Performance-02/Performance-02.blend --python-exit-code 1 -P source06/audit_native.py
blender -b --factory-startup --python-exit-code 1 -P source06/landmarks.py
python source06/check_stance.py ../work/fit
blender -b ../work/fit/tailored06.blend --python-exit-code 1 -P source06/fit_sweep.py -- turn watch reach bow balance guard greeting curiosity portrait steps drill 1 all
python source06/snapshot.py Tailored-06 ../work/fit/native06 portrait .5
~~~

The C++ and Rust renderers take the same frozen mesh snapshot. Their opaque passes omit transparent glass to keep the face and dial visible. The full Blender and browser models retain the curved lenses and crystal.

The motion package includes the validator reports. Run the validation commands before packaging. The JavaScript validation script requires the Khronos gltf-validator package.

~~~sh
node motion06/validate.cjs Tailored-06 Checks/validation06.json
node motion06/verify_links.cjs ../../docs/wonderland/models/rig/chain.js
node motion06/validate.cjs Motion-lab-06/Portable-01 Motion-lab-06/validation.json
python motion06/package.py
~~~
