# Motion studio

[Make a movement](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v4&motion=steps&time=.40625&studio=1) · [See the joints](https://spnecer.github.io/videos/wonderland/models/rig/#actor=alice&edition=v4&inside=1&motion=steps&play=1) · [Side steps](https://spnecer.github.io/videos/wonderland/models/#v=steps-04&view=3d&actor=cast&motion=steps&play=1) · [Boxing footwork](https://spnecer.github.io/videos/wonderland/models/#v=drill-04&view=3d&actor=cast&motion=drill&play=1) · [Gravity test](https://spnecer.github.io/videos/wonderland/models/rig/#actor=machine&motion=suspension&camera=quarter&play=1)

## Make a clip in the browser

1. Pause at a frame or choose **Reset pose** for an A-pose. Choose a joint, its side and the angle. Open **Motion studio** under the sliders and select **Add pose**.
2. Move one or more controls. Choose **Add pose** again. Select a numbered pose to recall it. Use **Remove last** to undo the last capture.
3. Pick the time per step. **Play sequence** joins the poses with smooth transitions. Scrub or replay with the bottom controls. **Save motion** downloads the currently selected clip as JSON. Play a new sequence once to make it the selected clip.
4. Save before switching figures. Use **Open BVH or JSON** on a different figure. Corresponding joints move within their own limits. Mouse or touch controls let you orbit, zoom and compare from the back and sides. Only a copied pose link includes angles from an imported motion.

## Motion sources

- **Side steps** and **Boxing footwork** are authored sequences. Each planted ankle is a target. The solver uses that character’s thigh and shin vectors and cancels the accumulated rotation at the foot. The maximum measured planted ankle drift in these edition 04 tracks is 0.00016 mm or less at 24 samples per second. That measures the ankle target. Skin and clothing can still intersect in extreme poses.
- **Suspension test** comes from Blender's rigid body world. A driven pelvis moves sixteen dynamic bodies linked by sixteen constrained joints. The simulation uses simplified collision shapes. It is not a fall, gait controller or muscle-force simulation. The web clip replays the measured angles, raised by 115.5 mm to show the hanging feet. The highest measured joint anchor separation is under 0.35 mm in 169 recorded frames.
- **Try sample** reads the original [Side steps BVH](https://spnecer.github.io/videos/wonderland/models/rig/motion/Side-steps.bvh) through the same importer as a local file. No performance was extracted from footage. The sample uses the [BVH hierarchy and motion format](https://research.cs.wisc.edu/graphics/Courses/cs-838-1999/Jeff/BVH.html). Motion studio accepts named humanoid joints, ordered Euler channels, absolute root travel relative to frame one, and common spelling variants. It infers the up direction and left side, estimates scale from the legs, aligns different arm rest poses, and projects world rotations into the character's ordered joint axes. It ignores per-joint translation away from the root. Unusual names, rest rolls, limbs and proportions can need manual remapping. The importer reports which controls reached a limit. File inputs stay local to the tab.
- The sample round trip compares 15,826 channel values at 193 frames. Alice and the mechanism match the source angles at five decimal places, with less than 0.000006 mm root translation error per component. The test also re-encodes the source with a different scale, Z up, XZY rotation channels and prefixed names. The Rabbit maps 35 joints and reaches both knee limits. The authored Rabbit side steps are solved directly on its leg lengths and give better foot placement than the imported human clip.
- The two motion-only GLBs add animation channels by joint name. The combined performance GLBs include the geometry and all clips. Alice has 11 actions and the Rabbit has 10. The Rabbit's watch and links are stowed at tiny scale during athletic GLB actions. In Blender, the **Carry watch** property drives visibility.

## Native scenes

**Performance-02.blend** has a protected portrait camera. Frame 97 of **The invitation** is the cast portrait. Choose the actor's armature and the same action for each character in the Action Editor. **Side steps** lasts 193 frames. **Footwork** lasts 145. The **Stage** channels set the horizontal mark and framing. For a single figure in another project you can remove those channels. All other movement stays in the armature. Toggle **01 • Costume and body** and **02 • Inside Alice** in both the viewport and render columns to alternate between fitted clothing and internal structure. The two layers use the same rig. **Suspension-01.blend** shows the recorded motion on the mechanism. **Swing-03.blend** contains the original editable physics bodies.

The first performance master is retained for comparison. Its close portrait framing clips parts of two wider actions. The second version checked 498 projected silhouette pairs across the ten shared clips. Sampling at eight frames per second left a positive border and separated the two outlines in every sampled front view. This is a framing check, not a continuous collision guarantee.

## Rebuild

Run from the character workshop folder after the edition 04 build in the parent guide. Use a fresh output directory to keep old motion libraries. The commands use Blender, Python with NumPy and Node.js. The final JavaScript test also uses the site folder in the same repository.

```powershell
blender -b --factory-startup --python-exit-code 1 -P motion/suspension.py -- Swing-03
& $cad motion/kinematics.py
& $cad motion/performances.py
& $cad motion/sample.py
blender -b --factory-startup --python-exit-code 1 -P motion/glbs.py
blender -b ../work/fit/tailored04.blend --python-exit-code 1 -P motion/bake.py -- version=02
blender -b ../work/fit/Mechanism-02.blend --python-exit-code 1 -P motion/bake.py -- study version=01
blender -b Motion-lab/Performance-02/Performance-02.blend --python-exit-code 1 -P motion/reopen.py
blender -b Motion-lab/Performance-02/Performance-02.blend --python-exit-code 1 -P motion/bounds.py
blender -b Motion-lab/Performance-01/Suspension-01.blend --python-exit-code 1 -P motion/reopen.py
node motion/check-motion.mjs ../../docs/wonderland/models
```
