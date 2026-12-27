"""Evaluate the two native D2P rigs through the same studio lens as
the Rust and C++ renderers. Only the presentation marks and camera change.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from duet import *
args=argv
assert len(args)==5
for name,sign in [('Alice',-1),('Rabbit',1)]:
    actor_rig(name).location.x=sign*160.75*U
focus=Vector((-33.4*U,0,370.75*U))
camera=stage.camera
camera.data.lens=camera.data.sensor_width*3500/977.8894
camera.location=focus+Vector((0,-3500*U*math.cos(radians(2.55)),3500*U*math.sin(radians(2.55))))
camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
render(Path(args[0]).resolve(),args[1],int(args[2]),int(args[3]),float(args[4]))
