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
        group=('Timepiece' if typ in ['Watch','Link','Fob','Hour','Minute','Sweep'] else
               'Wardrobe' if typ in ['Skirt','Coattail','Panel','Hair','Curl','CurlTip'] else
               'Hands' if typ.startswith(('Little','Ring','Middle','Index','Thumb')) else
               'Head' if typ in ['Neck','Head','Ear','EarTip','Eye','UpperLid','LowerLid','Brow','Jaw'] else
               'Legs' if typ in ['Thigh','Shin','Foot'] else
               'Arms' if typ in ['Clavicle','Scapula','UpperArm','Forearm','Radius','HalfRoll','Hand'] else 'Core')
        if group not in groups:groups[group]=data.collections.new(group)
        groups[group].assign(b)
        b.color.palette='THEME03' if group=='Wardrobe' else 'THEME04' if b.name.endswith('.L') else 'THEME01' if b.name.endswith('.R') else 'THEME09'
        p=rig.pose.bones[b.name]
        p.rotation_mode='QUATERNION'
        p.lock_scale=(True,True,True)
        p.lock_location=(b.name!='Root',)*3
        if b.name=='Watch':b.use_inherit_rotation=False
        if typ=='HalfRoll':
            # Identical local axes and rest transforms. Keeping the owner
            # unkeyed lets the artist rotate Radius manually in Pose Mode.
            c=p.constraints.new('TRANSFORM')
            c.name='Half the palm turn'
            c.target=rig;c.subtarget='Radius'+b.name[-2:]
            c.target_space='LOCAL';c.owner_space='LOCAL'
            # Map the oblique shaft's local Y angle directly. Blending a
            # copy-rotation constraint loses precision around zero degrees.
            c.map_from='ROTATION';c.map_to='ROTATION'
            c.from_rotation_mode='XYZ';c.to_euler_order='XYZ'
            c.from_min_y_rot=-1.52;c.from_max_y_rot=1.52
            c.to_min_y_rot=-.76;c.to_max_y_rot=.76
            c.mix_mode_rot='REPLACE'
            p.lock_rotation=(True,True,True);p.lock_rotation_w=True
            b.hide=True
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
            if o.type=='MESH':
                # Generated coordinates use the unposed vertex positions.
                # This unit box preserves our metre-based weave and pore
                # spacing at rest, including outside the unit interval.
                o.data.use_auto_texspace=False
                o.data.texspace_size=(.5,.5,.5)
                o.data.texspace_location=(.5,.5,.5)
            if isinstance(bind,str):
                assert bind in rig.data.bones,(part.name,bind)
                o.parent=rig;o.parent_type='BONE';o.parent_bone=bind
                bone=rig.data.bones[bind]
                o.matrix_parent_inverse=(bone.matrix_local@Matrix.Translation((0,bone.length,0))).inverted()
                o['socket']=bind
            else:
                if bind[0]=='blink':
                    follow=part.blink_weights
                    assert len(follow)==len(o.data.vertices)
                    w={'Head':1.-follow,bind[1]:follow}
                elif bind[0]=='lining':
                    assert len(part.pull)==len(o.data.vertices)
                    w={'Head':1.-part.pull,bind[1]:part.pull}
                elif bind[0]=='locks':
                    import locks
                    if o.type=='CURVES':
                        locks.bind_strands(a,o)
                        continue
                    w=locks.weights(xyz(o))
                elif bind[0]=='pinna':
                    import locks
                    if o.type=='CURVES':
                        locks.bind_ear(a,o,bind[1])
                        continue
                    w=locks.ear_weights(a.spec,bind[1],xyz(o))
                elif hasattr(part,'eyelet_seats'):
                    from wardrobe import lacing_weights
                    w=lacing_weights(a.pattern,part,xyz(o))
                elif bind[0]=='hand':
                    import skin
                    if getattr(part,'strips',False):
                        w=skin.on_fur(a.parts[pair('Paw',bind[1])],o)
                    else:
                        w=skin.spread(a.pattern,bind[1],o,a.pattern.weights(xyz(o),bind))
                elif getattr(part,'strips',False):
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
        import clockwork
        clockwork.attach(a.rig,a.collection)
    bpy.context.view_layer.update()
