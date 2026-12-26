"""Render repeatable angles and poses from an existing, unsaved copy in memory.
One or more arguments per run, each one name,actor,motion,frame,yaw,x,z,width,height,scale,samples.
"""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from movement import CLIPS
sc=bpy.context.scene
U=.00175
dest=src.parent.parent/'work'/'fit'
dest.mkdir(exist_ok=True,parents=True)
def shoot(stem,actor,clip,frame,yaw,x,z,w,h,scale,samples,gap=435):
    angle=math.radians(float(yaw))
    x,z,w,h,scale=map(float,(x,z,w,h,scale))
    cam=sc.camera
    cam.data.type="ORTHO"
    cam.data.dof.use_dof=False
    cam.data.ortho_scale=max(w,h)*U
    focus=Vector((x*U,0,z*U))
    cam.location=focus+Vector((0,-5,5*math.tan(math.radians(3.35))))
    cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=round(w*scale)
    sc.render.resolution_y=round(h*scale)
    sc.cycles.samples=int(samples)
    for i,name in enumerate(('Alice','White Rabbit')):
        rig=bpy.data.objects.get(name+' • rig')
        if not rig:continue
        show=actor=='both' or actor==('alice','rabbit')[i]
        bpy.data.collections[name].hide_render=not show
        if not show:continue
        if i and 'R / Props' in bpy.data.collections:
            bpy.data.collections['R / Props'].hide_render=clip not in ('watch','portrait','count')
        action=bpy.data.actions.get(name+' • '+CLIPS[clip][0])
        if action:rig.animation_data.action=action
        rig.location.x=(i-.5)*float(gap)*U if actor=='both' else 0
        rig.rotation_euler.z=-angle
    sc.frame_set(int(frame))
    bpy.context.view_layer.update()
    sc.render.filepath=str(dest/(stem+'.png'))
    print('PLATE',stem,flush=True)
    bpy.ops.render.render(write_still=True)
for path in sys.argv[sys.argv.index('--')+1:]:shoot(*path.split(','))
