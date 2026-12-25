"""Attach additional actions to saved armatures and prepare an editable, layered scene."""
import bpy,sys,numpy as np,math,json
from mathutils import Matrix,Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from kinematics import *
from movement import basis
from forms import Character,world
from body import Pattern
import cage,bind
args=sys.argv[sys.argv.index('--')+1:]
study='study' in args
edition=next((k.split('=')[1] for k in args if k.startswith('version=')),'01')
sc=bpy.context.scene
# Keep all external render locations relative to this project.
sc.render.filepath='//Renders/Invitation-'
for datablock in bpy.data.texts:
    if datablock.filepath:datablock.filepath=''
assert not bpy.data.libraries, 'All source geometry must be local'
assert not any(i.source=='FILE' and i.filepath and not i.packed_file for i in bpy.data.images)
OUT=ROOT/'Motion-lab-06'/('Performance-'+edition)
OUT.mkdir(exist_ok=True,parents=True)
bpy.context.preferences.filepaths.save_version=0
def log(*a):print('PERFORMANCE',*a,flush=True)
def organize(arm):
    cast=bpy.data.collections['Alice']
    outer=bpy.data.collections.new('01 • Costume and body')
    for ch in list(cast.children):
        outer.children.link(ch)
        cast.children.unlink(ch)
    cast.children.link(outer)
    a=Character()
    a.collection.name='02 • Inside Alice'
    cast.children.link(a.collection)
    sc.collection.children.unlink(a.collection)
    a.rig=arm;a.pattern=Pattern(a)
    a.spec,_,_=load()
    cage.import_cad(a,ROOT,2)
    a.finish()
    bind.bind(a);cage.filaments(a)
    a.collection.hide_render=True
    a.collection.hide_viewport=True
    log('Hidden interior fitted',len(a.parts),len(a.strands))
def action(rig,actor,clip,record):
    J,C,info=load(actor)
    # The mechanical rig omits decorative bones, while the clothed one has them.
    J={n:p for n,p in J.items() if rig.data.bones.get(n)}
    act=bpy.data.actions.new(rig.name.split(' •')[0]+' • '+{'steps':'Side steps','drill':'Footwork','suspension':'Suspension test'}[clip])
    act.use_fake_user=True
    act.asset_mark()
    act['source']='Blender rigid bodies' if clip=='suspension' else 'Two-segment inverse kinematics'
    rig.animation_data_create()
    rig.animation_data.action=act
    previous={}
    order=list(J)
    rots={k:rig.data.bones[k].matrix_local.to_quaternion() for k in order}
    for i,pose in enumerate(record['poses']):
        sample=dict(pose)
        if clip=='suspension':sample['shift']=np.array(sample['shift'])+[0,0,66]
        mats,local=evaluate(J,C,sample)
        for k in order:
            pb=rig.pose.bones[k]
            q=rots[k].inverted()@basis(mats[k][:3,:3] if k=='Watch' else local[k])@rots[k]
            if k in previous and previous[k].dot(q)<0:q.negate()
            pb.rotation_quaternion=q
            if i==0 or k in sample or k in ['Root','Watch']:
                pb.keyframe_insert('rotation_quaternion',frame=1+i,group=k)
            previous[k]=q
            if k=='Root':
                pb.location=rots[k].inverted()@world(sample['shift'])
                pb.keyframe_insert('location',frame=1+i,group=k)
    log(act.name,len(record['poses']),'samples')
    return act
def watch(rig):
    prop='Carry watch'
    for act in bpy.data.actions:
        if not act.name.startswith('White Rabbit • '):continue
        rig.animation_data.action=act
        rig[prop]=1. if act.name.split(' • ')[-1] in ('The invitation','Check the time') else 0.
        rig.keyframe_insert(data_path='["'+prop+'"]',frame=1)
    rig.id_properties_ui(prop).update(min=0.,max=1.,description='Follow the watch action for the assembly in the left hand')
    for o in bpy.data.collections['R / Props'].all_objects.values():
        for key in ['hide_render','hide_viewport']:
            f=o.driver_add(key)
            d=f.driver;d.type='SCRIPTED';d.expression='w<0.5'
            v=d.variables.new();v.type='SINGLE_PROP';v.name='w'
            v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]'

def stage():
    # Keep both outlines in shot when selecting matching actions. Preserve the
    # original close mark for the middle of the invitation.
    camera=sc.camera.data
    perspective=camera.type=='PERSP'
    # Keep the compositor geometry and the principal point fixed. The same
    # per-action shot height drives either focal length or orthographic scale.
    product=camera.ortho_scale*camera.lens
    sc.camera['Aim distance']=product/camera.sensor_width
    d=camera.driver_add('lens' if perspective else 'ortho_scale').driver
    d.type='SCRIPTED';d.expression=f'{product}/max(.01,a,b)' if perspective else 'max(a,b)'
    for i,actor in enumerate(('Alice','White Rabbit')):
        rig=bpy.data.objects[actor+' • rig']
        current=rig.animation_data.action
        for act in bpy.data.actions:
            if not act.name.startswith(actor+' • '):continue
            rig.animation_data.action=act
            label=act.name.split(' • ')[1]
            wide=label in ['Ballet balance','Side steps']
            pose=label=='The invitation'
            scale=1300 if wide else 1095
            gap=513 if wide else 423
            # The translation is on the stage object, outside each armature.
            for f,m in ([(1,0),(48,.0),(76,1),(118,1),(146,0),(193,0)] if pose else [(1,0)]):
                rig.location.x=(i-.5)*.00175*(gap+(320-gap)*m)
                rig['Shot height']=.00175*(scale+(973-scale)*m)
                rig.keyframe_insert('location',index=0,frame=f,group='Stage')
                rig.keyframe_insert('["Shot height"]',frame=f,group='Stage')
        rig.id_properties_ui('Shot height').update(description='Shot height at the focus plane in metres')
        rig.animation_data.action=current
        v=d.variables.new();v.name='ab'[i];v.type='SINGLE_PROP'
        v.targets[0].id=rig;v.targets[0].data_path='["Shot height"]'
    guide=bpy.data.texts.new('Read me • Acting with the cast')
    guide.write("""Frame 97 is the invitation portrait. Press Space to play.
Choose the same action name for Alice and White Rabbit in the Action Editor.
Each rig has its own channels and a Stage group for its mark on the studio floor.
The shot uses the larger of the two actors' requested heights.
To see the bones in Alice, hide 01 • Costume and body and enable 02 • Inside Alice
for viewport and render. Toggle overlays to see the selected rig in Pose Mode.
The suspension test is for Alice alone. The motion comes from the Swing physics scene.
The watch and chain appear in Check the time and The invitation.
A second glance moves the eyes first. The upper and lower lids have their own
controls. Alice also has paired brow pivots and a weighted jaw.
For a clean editing copy, duplicate an action before changing the pose.
The chain pays out of the waistcoat. The first mesh is a sliding stop, then
39 individual links lead to the jump ring. Its nominal reach is 408.8 mm.
The two steps rotate each foot while it is off the ground.
Rendering writes to the Renders folder next to this file.
""")

if not study:organize(bpy.data.objects['Alice • rig'])
for actor in (['Alice'] if study else ['Alice','Rabbit']):
    rig=bpy.data.objects[('Alice' if actor=='Alice' else 'White Rabbit')+' • rig']
    tracks=json.loads((ROOT/'Motion-lab-06'/'Library'/(actor+'.json')).read_text())
    for name,r in tracks.items():action(rig,actor,name,r)
    if actor=='Rabbit':watch(rig)
    rig.animation_data.action=bpy.data.actions[('Alice' if actor=='Alice' else 'White Rabbit')+' • '+('Suspension test' if study else 'The invitation')]
    rig.show_in_front=False
    rig.data.display_type='STICK'
if not study and int(edition)>=2:
    stage()
    for title,f in [('A-pose',1),('Lift',46),('The invitation',97),('Return',149)]:
        sc.timeline_markers.new(title,frame=f)
    for name in ('Alice','White Rabbit'):
        arm=bpy.data.objects[name+' • rig']
        group=arm.data.collections.new('Facial expression')
        for b in arm.data.bones:
            if b.name.startswith(('Brow','UpperLid','LowerLid','Eye','Jaw')):
                if b.name=='Jaw' and name=='White Rabbit':continue
                for c in list(b.collections):c.unassign(b)
                group.assign(b)
                b.color.palette='THEME09'
sc.frame_start=1
sc.frame_end=169 if study else 193
sc.frame_set(53 if study else 97)
sc.render.resolution_percentage=100
sc.camera.lock_location=(True,True,True);sc.camera.lock_rotation=(True,True,True)
if study:
    sc.camera.location.z+=.116
    sc.camera.data.ortho_scale=1.75
    sc.render.resolution_x=660;sc.render.resolution_y=904
else:
    sc.render.resolution_x=853;sc.render.resolution_y=973
sc.cycles.samples=10
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=4
        space.overlay.show_overlays=False
        space.shading.type='SOLID';space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.shading.show_shadows=True
        space.lock_camera=False
        space.clip_start=.001
for c in bpy.data.collections:
    if c.name in ('Alice','White Rabbit'):c.asset_mark()
bpy.context.view_layer.update()
path=OUT/(('Suspension' if study else 'Performance')+'-'+edition+'.blend')
if path.exists():raise FileExistsError(path)
bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
log(path)
