"""Blender action tracks for the shared pose controls."""
import numpy as np
from axes import evaluate,axes,manifest,rotation
from mathutils import Matrix,Vector,Quaternion
import bpy
from forms import world,U,AXIS
from pose import CLIPS,get_pose

def basis(q):
    return Matrix((q*AXIS[:,None]*AXIS[None,:]).tolist()).to_quaternion()
def program(a):
    choices=CLIPS.copy()
    titles={'steps':'Side steps','drill':'Boxing footwork','rise':'Rise on toes'}
    for k,item in getattr(a,'practice',{}).items():
        choices[k]=(titles[k],item['seconds'])
    return choices

def animate(a,which,start=1):
    """Key the actual rotation channels, never camera-facing offsets."""
    rig=a.rig
    title,duration=program(a)[which]
    extra=getattr(a,'practice',{}).get(which)
    length=24*duration
    act=bpy.data.actions.new(a.name+' • '+title)
    act.use_fake_user=True
    rig.animation_data_create()
    rig.animation_data.action=act
    act.asset_mark()
    controls=axes(a.pattern)
    previous={}
    for i in range(length+1):
        pose=extra['poses'][i] if extra else get_pose(a.pattern,which,i/length)
        mats,local=evaluate(a.spec,controls,pose)
        for key in a.spec:
            if key.startswith('HalfRoll.'):continue
            pb=rig.pose.bones[key]
            rot=rig.data.bones[key].matrix_local.to_quaternion()
            q=rot.inverted()@basis(mats[key][:3,:3] if key=='Watch' else local[key])@rot
            if key in previous and previous[key].dot(q)<0:q.negate()
            pb.rotation_quaternion=q
            previous[key]=q
            pb.keyframe_insert('rotation_quaternion',frame=start+i,group=key)
            if key=='Root':
                pb.location=rot.inverted()@world(pose.get('shift',[0]*3))
                pb.keyframe_insert('location',frame=start+i,group=key)
    return act
