"""Pose an existing fitting from the shared angle library for a quick proof.

The input Blender file stays unchanged. Use for motion-only trials between
builds. Pass the same shot arguments as plates.py.
"""
import bpy,json,sys,runpy,numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from types import SimpleNamespace
from axes import evaluate
from movement import basis
from pose import get_pose,CLIPS
from forms import world
from mathutils import Quaternion
dir=src.parent.parent/'work'/'fit'
sc=bpy.context.scene
def actor_pose(actor,i,key,f):
    rig=bpy.data.objects[actor+' • rig']
    info=json.loads((dir/('sockets07.json' if i else 'sockets07-alice.json')).read_text())
    J,C=info['joints'],info['controls']
    dummy=SimpleNamespace(rabbit=bool(i),actor=SimpleNamespace(spec=J))
    p=get_pose(dummy,key,(f-1)/(CLIPS[key][1]*24))
    M,R=evaluate(J,C,p)
    rig.animation_data.action=None
    for bone in J:
        b=rig.pose.bones[bone]
        rot=b.bone.matrix_local.to_quaternion()
        b.rotation_quaternion=rot.inverted()@basis(M[bone][:3,:3] if bone=='Watch' else R[bone])@rot
        if bone=='Root':b.location=rot.inverted()@world(p.get('shift',[0]*3))
for action in bpy.data.actions:action.name='Old '+action.name
args=sys.argv[sys.argv.index('--')+1:]
for arg in args:
    frame=arg.split(',')
    for i,actor in enumerate(('Alice','White Rabbit')):actor_pose(actor,i,frame[2],int(frame[3]))
    sys.argv=['proof','--',arg]
    runpy.run_path(str(src/'plates.py'))
