"""Assemble the two finished D2P editions. The actor rigs and original root
curves survive unchanged. The presentation offsets can be switched off at
the top level for full, measured root movement.
"""
import bpy as b, sys, json, math, time
from pathlib import Path
from mathutils import Vector, Matrix
from functools import partial
from math import radians
argv=sys.argv[sys.argv.index('--')+1:]
stage=b.context.scene
U=.00175

def actor_rig(label):
    one,=[o for o in stage.objects if o.type=='ARMATURE' and o.get('Character')==label]
    return one

def entry(label,action):
    return next(x for x in b.data.actions if x.get('Character')==label and x.get('Clip')==action)

def play(action,f):
    for name in ['Alice','Rabbit']:
        r=actor_rig(name)
        act=entry(name,action)
        r.animation_data.action=act
        r.animation_data.action_slot=act.slots[0]
    stage.frame_start=1;stage.frame_end=int(act.frame_end)
    stage.frame_set(int(f))
    b.context.view_layer.update()

def layout(action,f):
    sc=stage
    sc['Follow characters']=True
    for name,position in [('Alice',-.302),('Rabbit',.302)]:
        rig=actor_rig(name);rig.name='D2P / '+name
        col=rig.users_collection[0]
        offset=b.data.objects.new('Follow / '+name,None)
        col.objects.link(offset);offset.empty_display_size=.035
        rig.parent=offset;rig.location.x=position
        for axis in (0,1):
            c=offset.driver_add('location',axis)
            d=c.driver;d.type='SCRIPTED'
            for vname,obj,path in [('d',rig,'["Studio travel"]['+str(axis)+']'),('t',sc,'["Follow characters"]')]:
                v=d.variables.new();v.name=vname;v.type='SINGLE_PROP'
                if obj==sc:v.targets[0].id_type='SCENE'
                v.targets[0].id=obj;v.targets[0].data_path=path
            d.expression='-d if t else 0'
            assert d.is_simple_expression
    follow=b.data.objects['Studio / travelling dolly']
    follow.animation_data_clear()
    follow.location=(0,0,0)
    play(action,f)
    cam=sc.camera
    focus=Vector((-.05845,0.,.712))
    cam.data.type='PERSP'
    cam.data.sensor_fit='AUTO'
    cam.data.dof.use_dof=False
    cam.data.lens=cam.data.sensor_width*3500/973
    cam.location=focus+Vector((0,-3500*U*math.cos(radians(2.55)),3500*U*math.sin(radians(2.55))))
    cam.rotation_euler=(focus-cam.location).to_track_quat('-Z','Y').to_euler()
    print('Camera',list(cam.location),cam.data.lens,flush=True)
    sc.render.resolution_x=853;sc.render.resolution_y=973;sc.render.resolution_percentage=100
    sc.render.filepath='//Dance.png'
    sc.cycles.samples=24
    sc.render.fps=24
    sc.name='Wonderland / Movement studies'
    for s in b.data.screens:
        for a in s.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_offset=(0.,0.)
                sp.region_3d.view_camera_zoom=3.0
                sp.shading.type='SOLID';sp.overlay.show_overlays=False
    txt=b.data.texts['START HERE']
    guide=txt.as_string();txt.clear()
    txt.write('WONDERLAND   /   THE TWO FITTED CHARACTERS\n\n')
    txt.write('Select D2P / Alice or D2P / Rabbit. In the Action Editor select the numbered motion for that character. For a duet, choose the same motion for both. In Scene custom properties turn off Follow characters for actual root travel. Press Numpad 0 to leave the camera. Enable an Anatomy collection and hide that character’s wardrobe to see the D2P surfaces. Rig overlays are off for clarity.\n\n')
    txt.write(guide)
    print('All controls',len(b.data.actions),'actions',len(b.data.objects),'objects',flush=True)

def combine(src,dest,action='walk',f=3):
    sc=stage
    if dest.exists():raise FileExistsError(dest)
    assert len(b.data.armatures)==1 and actor_rig('Alice')
    for a in list(b.data.actions):
        a.name='Alice / '+a.name;a['Character']='Alice'
    for p in list(b.data.collections):
        if p.name.startswith(('00   Motion controls','01   Anatomy')):p.name='Alice / '+p.name
    with b.data.libraries.load(str(src),link=False) as (available,take):
        groups=[k for k in available.collections if k.startswith(('00   Motion controls','01   Anatomy')) or k=='White Rabbit']
        print('Collections',groups,'actions',available.actions,flush=True)
        assert len(groups)==3
        take.collections=groups
        take.actions=list(available.actions)
        take.texts=[k for k in available.texts if k in ('Fitting record','Rest profile','START HERE')]
    for group in take.collections:
        if group.name!='White Rabbit':group.name='Rabbit / '+group.name
        sc.collection.children.link(group)
    for act in take.actions:
        act.name='Rabbit / '+act.name
        act['Character']='Rabbit';act.use_fake_user=True
    for txt in take.texts:
        txt.name='Rabbit / '+txt.name;txt.use_fake_user=True
    b.context.view_layer.update()
    assert len(b.data.armatures)==2 and len(b.data.actions)==6
    layout(action,f)
    assert all(len([k for k in rig.data.bones if k.use_deform])==210 for rig in [actor_rig('Rabbit'),actor_rig('Alice')])
    for key in ('attention','bachata','walk'):
        play(key,38)
        for obj in [actor_rig('Alice'),actor_rig('Rabbit')]:
            assert abs(obj.matrix_world.translation.y+obj['Studio travel'][1])<.0001
    play(action,f)
    assert sum('Structure' in o for o in sc.objects)==1382
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print('Saved',dest.name,dest.stat().st_size,flush=True)

def render(path,action,f,n,scale):
    sc=stage
    if path.exists():raise FileExistsError(path)
    play(action,f)
    sc.render.engine='CYCLES';sc.cycles.samples=n
    sc.cycles.use_denoising=True
    sc.render.resolution_x=round(853*scale);sc.render.resolution_y=round(973*scale)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.render.filepath=str(path)
    sc.render.use_overwrite=False
    print('Rendering',path.name,n,'samples',action,f,flush=True)
    b.ops.render.render(write_still=True)
    print('Done',path.name,path.stat().st_size,flush=True)
if __name__=='__main__':
    if argv[0]=='combine':combine(Path(argv[1]).resolve(),Path(argv[2]).resolve())
    else:render(Path(argv[1]).resolve(),argv[2],int(argv[3]),int(argv[4]),float(argv[5]))
