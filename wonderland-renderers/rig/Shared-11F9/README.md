# Wonderland 11F9

Extract this folder. Open **Wonderland-studio-11F9.html** in a browser with WebGL 2 for the 3D library. Open **Wonderland-renders-11F9.html** to compare Blender, C++ and Rust without running a 3D scene, or **Wonderland-fittings-11E23.html** to compare 23 stages of the portrait. Keep the fittings folder next to the pages. Viewing and model downloads work offline.

## Dressing the cast

Drag to orbit and zoom with the wheel or pinch. Select Motions for front, three-quarter, side and rear views. Compare Portrait and Neutral. Play Walking, Listening or Bachata, then use the round return arrow for Portrait. Anatomy lets you inspect 691 structures for each fitted body.

Model files saves each full animated GLB. The Neutral files open with the hands relaxed. The 51 watch pieces are set aside when the Rabbit’s paw opens. Select Chain to inspect the complete hanging assembly. Choose Pieces to browse 182 individual objects. Select a piece and use Save pose for a static pose, or With motion for all three clips. A clothing export keeps its attachment to the common armature.

## Inside the pocket watch

In Portrait, choose Chain. Drag Lift the paw, set a time and choose Show in paw. The wrist follows a set of 113 positions at the fitted scale. The forearm turns at the elbow and a small glide of the radius keeps the hand in place on the ring. The 39 links feed through the eyelet as the watch moves. Save Rabbit pose captures that position and time in one GLB. The slider controls single poses. It does not record an animation. The linked motions in the library use their own watch paths.

## Motion and scale

Both characters retain the original 210 D2P deform joints. Walk, attention and bachata retain the 24 fps library timing. The opening is a static composition from existing key poses and proportional joint controls. The Rabbit appears at 95.7 percent of fitted size in the portrait. Motions and downloadable GLBs retain fitted size. The Rabbit’s ears start as a mirrored pair. In the portrait they turn independently about their roots. A pair of shape controls reproduces each circular turn. Use **Motions → Portrait → Pose the eyes and ears** to adjust one or both ears. The sliders labelled left and right refer to the Rabbit’s own sides.

## Eyes and ears

Select Alice or Rabbit. Choose Head or Eyes to frame the details. Look across and Look up change a single target relative to the skull. Focus distance moves that target nearer or further away. Both eyes follow it. Adjust the Rabbit’s ears independently. The ear lining and fibres follow the same pivot as the outer ear. Drag the scene to check the shape from the side.

Save pose downloads a full character at that instant. The Rabbit keeps the current watch position and time. A copied viewer address keeps the face controls for both actors. Reset face restores just the selected character. Selecting Portrait restores both characters and the watch. Playing a motion restores its original pose.

For direct GLB editing, move the two ear keys together. Let t run from 0 to 1, and θ be the node’s angleRad in radians. Set g = sin(tθ/2)/sin(θ/2). Give Set ear angle the weight g cos((1−t)θ/2), and Ear arc the weight g sin((1−t)θ/2). Leave both tip keys at zero for a rigid turn.

## Fit notes

This edition opens on fitting 23. The earlier stills preserve contact tests, including unsuccessful attempts. The C++ and Rust renderers omit transparent glass. The anatomy is illustrative. Some fitted structures extend through the body or clothes in certain poses. The shared humerus has a local surface adjustment on both arms so the forearm can bend around it. Joint positions and the original motion channels stay unchanged. The collar overlaps the tucked shirt. The shoulder seams still intersect where the sleeve joins the coat. The inside of each Rabbit cuff covers the end of its paw. The pocket changes between portrait and motion. The lift study tests the links at 113 discrete positions. It does not simulate fabric forces or link collisions during free dragging. The waistcoat uses a denser mesh to keep the embroidery above the brocade. The coat is open at the back for the tail.

## The forearm

Open Anatomy and select Turn the forearm. Drag the timeline to compare the two characters or isolate one. The teal ulna stays fixed while the rust-coloured radius turns with the hand. The coloured overlay between the bones shows a deformable membrane. The viewer can hide the fingers to make the rotation easier to see.

The two downloadable GLBs contain a left forearm, wrist and hand, together with the original 210-joint hierarchy at each character’s fitted size. They replay the first 36 keys of the existing D2P Hand to roll clip at 24 fps. They animate the radius in its original local coordinates, including its glide. The membrane has a separate download for each character. Enable Interosseous membrane to see it and save the matching GLB. The two files share positions, time and the same bones. Align them at the origin. The soft tissue has a fitted weight field for this turn. Its edge overlaps the bones slightly at their attachments. Thin parts of the web stretch unevenly during rotation. This is a geometric demonstration.


See NOTICE.md for credits. [Blender release 11D](https://spnecer.github.io/videos/wonderland/models/rig/studies-11d.html#files) preserves the earlier linked modelling files.
