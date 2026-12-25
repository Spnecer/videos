"""Create the armature before fitting. Reserve rigid attachments for non-deforming details."""
from forms import *
from mathutils import Matrix, Euler, Quaternion

def armature(a):
    data=bpy.data.armatures.new(a.name+' • rig')
    rig=bpy.data.objects.new(a.name+' • rig',data)
    a.collection.objects.link(rig)
    rig.show_in_front=False
    data.display_type='OCTAHEDRAL'
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for key,(parent,head,tail) in a.spec.items():
        b=data.edit_bones.new(key)
        b.head=world(head);b.tail=world(tail)
        if parent:
            b.parent=data.edit_bones[parent]
            b.use_connect=(b.parent.tail-b.head).length<1.e-6
        b.align_roll(Vector((0,1,0) if abs(b.vector.normalized().y)<.92 else (0,0,1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.select_set(False)
    groups={}
    for b in data.bones:
        typ=b.name.split('.')[0]
        group=('Timepiece' if typ in ['Watch','Link','Fob'] else
               'Wardrobe' if typ in ['Skirt','Coattail','Curl'] else
               'Hands' if typ in ['Little','Ring','Middle','Index','Thumb'] else
               'Head' if typ in ['Neck','Head','Ear','Eye'] else
               'Legs' if typ in ['Thigh','Shin','Foot'] else
               'Arms' if typ in ['Clavicle','UpperArm','Forearm','Hand'] else 'Core')
        if group not in groups:groups[group]=data.collections.new(group)
        groups[group].assign(b)
        b.color.palette='THEME03' if group=='Wardrobe' else 'THEME04' if b.name.endswith('.L') else 'THEME01' if b.name.endswith('.R') else 'THEME09'
        p=rig.pose.bones[b.name]
        p.rotation_mode='QUATERNION'
        p.lock_scale=(True,True,True)
        p.lock_location=(b.name!='Root',)*3
        if b.name=='Watch':b.use_inherit_rotation=False
    a.rig=rig
    bpy.context.view_layer.update()
    return rig

def bind(a):
    rig=a.rig
    for part in a.parts.values():
        bind=part.binding
        part.collection['layer']=part.layer
        part.collection['group']=part.group
        part.collection.asset_mark()
        part.collection.asset_data.description=a.name+' • '+part.name+' / '+part.layer
        assert part.obs,part.name
        for o in part.obs:
            if isinstance(bind,str):
                assert bind in rig.data.bones,(part.name,bind)
                o.parent=rig;o.parent_type='BONE';o.parent_bone=bind
                bone=rig.data.bones[bind]
                o.matrix_parent_inverse=(bone.matrix_local@Matrix.Translation((0,bone.length,0))).inverted()
                o['socket']=bind
            else:
                assert o.type=='MESH',o.name
                if getattr(part,'strips',False):
                    w={k:np.repeat(v,5) for k,v in a.pattern.weights(xyz(o)[::5],bind).items()}
                else:
                    w=a.pattern.weights(xyz(o),bind)
                part.weights[o.name]=w
                for joint,weights in w.items():
                    assert joint in rig.data.bones,(part.name,joint)
                    g=o.vertex_groups.new(name=joint)
                    # Bucket by approximately 12-bit accuracy for native editing.
                    bucket=np.rint(weights*4095).astype('int32')
                    idx=np.argsort(bucket)
                    cuts=1+np.flatnonzero(np.diff(bucket[idx]))
                    for vs in np.split(idx,cuts):
                        if len(vs) and bucket[vs[0]]:g.add(vs.tolist(),float(bucket[vs[0]]/4095),'REPLACE')
                o.parent=rig
                mod=o.modifiers.new('Follow '+a.name,'ARMATURE')
                mod.object=rig
                mod.use_vertex_groups=True
                o['fit']=bind[0]
    if hasattr(a,'suspension'):
        import timepiece
        timepiece.rig_chain(a)
    bpy.context.view_layer.update()
