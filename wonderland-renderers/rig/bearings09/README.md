# Connected shoulders · 09A and 09B

[Pose the pair](https://spnecer.github.io/videos/wonderland/models/rig/girdle-09b.html) · [See the blade turn on the pin](https://spnecer.github.io/videos/wonderland/models/rig/girdle-09b.html#view=hinge&clip=arc&f=55) · [Other joints](https://spnecer.github.io/videos/wonderland/models/rig/studies.html)

Open **Wonderland-girdle-09B.html** in a browser with WebGL 2. Drag the model to orbit, scroll to zoom and press Play. Choose **Fit arms** to keep both upper arms in view. **Mirror** applies an edit to both shoulders. Turn it off, select **Right** or **Left**, then try **High reach** and **Turn arm**. The frame slider plays the corresponding shoulder channels of 14 movement clips and two study sequences. Editing a saved pose changes the URL. Each offline HTML file includes the corresponding FreeCAD document.

- **Collar** shows a ball on the inner end of the collarbone in a cup attached to the breastbone. The nominal radial gap is 0.23 mm.
- **Blade** follows the pin at the other end. The raised band turns inside a groove. Radial clearance is 0.20 mm and axial clearance to either shoulder of the groove is 0.17 mm.
- **Ball** shows the spherical top of the upper arm in the open cup on the shoulder blade. The design radii in 09B are 10.20 and 10.46 mm.
- **08D** shows the earlier surfaces at the current angles. In **Pair**, the six axis arrows belong to the side you select.

**09A** connects both ends of each collarbone and keeps the earlier upper arm. Its FreeCAD controls are independent. In 09A, some simultaneous extreme poses can put the arm through the collarbone. The HTML player limits reach. **09B** reshapes the head and neck of each upper arm and applies that stop in both FreeCAD and the player. Maximum reach in degrees is `min(130, 130 − 0.70 × blade rotation)`. It falls from 130° at rest to 104.8° at 36° of blade rotation. The limit leaves all 2,054 existing shoulder samples unchanged.

## Using the parts

Open **09B/Mechanism-09.FCStd** in FreeCAD and select **01 Joint angles** in the tree. Change the shoulder blade's upward rotation and the upper arm's reach. The reach input can remain at 130° as the placement expression limits the resulting motion. Each collarbone follows the chest, each blade follows its collarbone, and each arm follows its blade. The document includes all 206 rigid pieces. The browser isolates 28 of them.

The assembly is a simplified character mechanism. Joint frames constrain the pieces. The open cup does not hold a loose ball by itself. The reader shows the nominal clearances at specific bearings. Other parts can still collide at combined manual extremes. No manufacturing tolerances, contact forces or tissue mechanics are implied.

## Checking the model

Each FreeCAD file reopens with 729 objects and one solid per rigid piece. The included checks cover 28 poses across the two sides. In 09B the checks report no common volume or intersection curves at the sampled bearings. The continuous bounds on the tessellated surfaces give at least 0.252 mm at the ball and cup and at least 0.221 mm between collarbone and upper arm within the coupled range. They bound the separation over a range of poses.

The [source directory](https://github.com/Spnecer/videos/tree/main/wonderland-renderers/rig/bearings09) contains the builder, control expressions, contact tests and surface checks. With the repository layout intact, use the Python interpreter bundled with FreeCAD and run `python -B rebuild.py 9 --quick` from that directory. The script creates a new `Mechanism/study-09` folder and refuses to replace an existing one. Omit `--quick` for the denser forearm sweep. To rebuild 09A separately, pass `--open-head` to `machine.py` with `--study 9` and an explicit `--frames` file in a fresh copy. The study inputs are the joint frames and control limits in `frames.json`.
