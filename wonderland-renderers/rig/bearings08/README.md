# Articulated parts · FreeCAD studies 05–08

[Browse the joint studies](https://spnecer.github.io/videos/wonderland/models/rig/studies.html). Each page can download the corresponding native FreeCAD document. The HTML in the companion ZIP works offline.

| Edition | Native assembly | What moves |
| --- | --- | --- |
| 05B | [Neck](../Neck-05B/) | The head rocks and turns in the first vertebra. |
| 06D | [Wrist](../Wrist-06D/) | The radius turns around the ulna and carries the palm and 21 finger controls. |
| 07C | [Elbow](../Elbow-07C/) | A captured axle allows the elbow to bend independently of palm rotation. |
| 07G | [Dressed arm](../Arm-07G/) | The upper sleeve, lining, skin and cuff follow the elbow. This uses the 07 rigid assembly. |
| 08D | [Shoulder](../Shoulder-08D/) | A small open cup sits on the shoulder blade, with a variable centre gap to the head of the arm. |

## Rebuild

Keep this directory next to the study folders. Use the Python interpreter shipped with FreeCAD 26.3 for Windows, including NumPy and SciPy. In this folder, run the following command using that interpreter.

```text
python -B rebuild.py 8 --quick
```

Choose 5, 6, 7 or 8. The program writes to a new `../Mechanism/study-NN` directory and refuses to replace a native assembly. Without `--quick` it takes more samples of forearm rotation. The files distributed for 06, 07 and 08 used the shorter sweep during export. This affects the accompanying distance report. The shaped parts and axes are the same.

The reference for all four builds is the exported frame set in [Shoulder-08D](../Shoulder-08D/frames.json). Each directory includes a neutral assembly, tessellated solids in `bones.json`, the register, joint frames and a separate list of illustrative soft paths. Dates, identifiers and tessellation ordering can vary on regeneration. The supplied checks use geometry and positions.

## Read the assembly

Open the FCStd and select **01 Joint angles** (object name `Motion`). Its properties are the independent angle controls. Change `ClavicleRElevate`, then `UpperArmRLift` and `ForearmRBend` to see how the joints inherit motion. The anatomical labels identify the puppet’s right and left. The model uses 1.75 mm per design unit. FreeCAD uses the reflected forward axis. The axes and joint hierarchy in `frames.json` remain in design coordinates.

The register contains 206 single solid objects. Numbers in this model describe a stylized character. This is a geometric study, unsuitable for medical or manufacturing decisions. Width response, the dressed layers and the extra arm actions appear in the interactive viewers. They are separate from the rigid FreeCAD shapes. A positive nominal gap at a bearing does not guarantee that any combination of manual sliders will keep unrelated parts apart.
