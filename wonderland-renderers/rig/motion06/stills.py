from pathlib import Path
import runpy,sys
source=Path(__file__).resolve().parents[1]/'source06'
sys.path.insert(0,str(source))
from movement import CLIPS
CLIPS.update(steps=('Side steps',8),drill=('Footwork',6),suspension=('Suspension test',7))
runpy.run_path(str(source/'plates.py'))
