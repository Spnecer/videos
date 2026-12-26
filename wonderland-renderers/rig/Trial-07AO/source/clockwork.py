"""Link the existing clock hand joints on demand in an editable Blender rig.

The source pose clips still own the hands when the switch is off. Each
constraint can replace its local hand rotation with the rotation of a
concentric arbor, driven entirely by native numeric Blender expressions.
"""
import bpy
from math import pi

# Measured clockwise from the XII axis on the mesh in timepiece.build().
REST={'Hour':-46.6,'Minute':-4.,'Sweep':166.}
DPS={'Hour':1./120.,'Minute':.1,'Sweep':6.}

def attach(rig,parent):
    if 'Link watch hands' in rig:raise ValueError('Watch already linked')
    tools=bpy.data.collections.new('R / Clock controls')
    parent.children.link(tools)
    rig['Link watch hands']=False
    rig.id_properties_ui('Link watch hands').update(description='Use the starting time below instead of the hand angles in the action.')
    for title,value,low,high,hint in [
        ('Watch hour',10,1,12,'Hour at frame 1.'),
        ('Watch minute',58,0,59,'Minute at frame 1.'),
        ('Watch second',55.,0.,59.999,'Seconds at frame 1.'),
        ('Watch rate',1.,0.,300.,'0 holds the time, 1 runs in real time, 60 moves one minute every second.')]:
        rig[title]=value
        rig.id_properties_ui(title).update(min=low,max=high,soft_min=low,soft_max=high,description=hint)

    def inputs(curve,values,expr):
        d=curve.driver
        d.type='SCRIPTED'
        for var,reference in values.items():
            v=d.variables.new()
            v.name=var
            v.type='SINGLE_PROP'
            if reference.startswith('render.'):
                v.targets[0].id_type='SCENE'
                v.targets[0].id=bpy.context.scene
                v.targets[0].data_path=reference
            else:
                v.targets[0].id=rig
                v.targets[0].data_path='["'+reference+'"]'
        d.expression=expr
        assert d.is_simple_expression,expr

    for key in REST:
        pivot=rig.data.bones[key]
        pb=rig.pose.bones[key]
        axis=pivot.matrix_local.to_3x3().col[1]
        assert abs(axis.y+1.)<1.e-6,axis
        arbor=bpy.data.objects.new('Clock • '+key,None)
        tools.objects.link(arbor)
        arbor.empty_display_type='ARROWS'
        arbor.empty_display_size=.005
        # Use the same parent space if a shot moves the entire character.
        arbor.parent=rig
        arbor.location=pivot.head_local
        arbor.hide_select=True
        arbor.hide_render=True
        arbor.hide_set(True)
        # Local Y of a dial bone points at the viewer. Negative angles
        # are clockwise. Use a cycle reduction before the float32 write.
        inputs(arbor.driver_add('rotation_euler',1),
            {'h':'Watch hour','m':'Watch minute','s':'Watch second','rate':'Watch rate',
             'fps':'render.fps','base':'render.fps_base'},
            '(-fmod((3600*h+60*m+s+rate*(frame-1)*base/fps)*'+repr(DPS[key])+',360.)+('+repr(REST[key])+'))*'+repr(pi/180.))
        follow=pb.constraints.new('COPY_ROTATION')
        follow.name='Linked clock • '+key
        follow.target=arbor
        follow.target_space='LOCAL'
        follow.owner_space='LOCAL'
        follow.mix_mode='REPLACE'
        follow.influence=0.
        inputs(follow.driver_add('influence'),{'on':'Link watch hands'},'on')
    bpy.context.view_layer.update()
    return tools
