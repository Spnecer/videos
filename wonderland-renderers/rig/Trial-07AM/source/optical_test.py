"""Re-shade the existing lenses for a visual test, without saving over a fitting."""
import sys,bpy,runpy
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import optics
for name,alpha in [('Crown glass',.071),('Domed crystal',.087)]:
    old=bpy.data.materials[name]
    old.user_remap(optics.material(name,alpha))
runpy.run_path(str(src/'plates.py'))
