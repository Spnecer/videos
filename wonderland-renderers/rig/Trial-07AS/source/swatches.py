"""Create catalogue stills directly from the saved rig. Does not resave the file."""
import bpy,sys,math,json,numpy as np
from mathutils import Vector
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from movement import CLIPS
sc=bpy.context.scene
U=.00175
args=sys.argv[sys.argv.index('--')+1:]
catalog=Path(args[0]).resolve();dest=Path(args[1]).resolve()
dest.mkdir(exist_ok=True,parents=True)
rows=json.loads((catalog/'index.json').read_text(encoding='utf-8'))
rows=[dict(actor=key,key=key+'-complete',names=None,rank=i+1,layer='Cast') for i,key in enumerate(('alice','rabbit'))]+rows
sc.cycles.samples=6
sc.cycles.max_bounces=4
sc.render.resolution_percentage=100
sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
cam=sc.camera
cam.data.type='ORTHO'
cam.data.dof.use_dof=False
cam.data.clip_start=.00008
def paper(cam,center,direction,span):
    # A hanging outfit has no model in it. Move the paper out from
    # underneath it so a long cuff does not look glued to a floor.
    bpy.ops.mesh.primitive_plane_add(size=5,location=center-direction*max(.63,span*.47))
    panel=bpy.context.object
    panel.name='Upright paper'
    panel.rotation_euler=cam.rotation_euler
    panel.visible_shadow=False
    mat=bpy.data.materials.new('Studio • paper')
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.51,.38,.288,1.)
    bs.inputs['Roughness'].default_value=.92
    bs.inputs['Emission Color'].default_value=(.48,.354,.264,1.)
    bs.inputs['Emission Strength'].default_value=.53
    panel.data.materials.append(mat)
    return panel

def wig_block(rig):
    # Smooth hatter’s block made from the same head cross sections as
    # the face. This is a studio accessory, never a part of the hairstyle.
    from linen import spline
    from mathutils import Matrix
    rows=spline([
        (691.17,.72,.72,38.72),(692.44,10.36,13.07,37.03),(695.54,19.92,23.34,33.47),(700.7,28.37,35.47,25.11),
        (705,35.69,43.72,19.49),(712,42.15,49.81,14.91),(724,49.18,56.21,9.38),
        (737,54.29,61.89,2.1),(751,56.73,62.61,.14),(767,58.1,61.1,-.99),
        (782,55,55.78,-1.62),(795,47.48,48.54,-2.36),(805,36.73,38.4,-3.3),
        (812,24.1,25.9,-4),(816,11,12,-4.5),(817,.69,.79,-4.53)
    ],9)
    n=72
    # Recess the front of the wooden wig form, preserving the crown
    # and rear cap that support the inner layer of curls.
    v=[(x*math.sin(t)*U,-(f+y*math.cos(t)-.185*y*max(0.,math.cos(t))**.81)*U,z*U)
       for z,x,y,f in rows for t in (np.arange(n)*math.tau/n)]
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
           for i in range(len(rows)-1) for j in range(n)]
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(v)-n,len(v))))
    mesh=bpy.data.meshes.new('Wig display')
    mesh.from_pydata(v,[],faces)
    for p in mesh.polygons:p.use_smooth=True
    mat=bpy.data.materials.new('Studio • covered block')
    mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(.099,.057,.036,1.)
    bs.inputs['Roughness'].default_value=.94
    bs.inputs['Sheen Weight'].default_value=.096
    mesh.materials.append(mat)
    block=bpy.data.objects.new('Wig block',mesh)
    sc.collection.objects.link(block)
    block.parent=rig
    block.parent_type='BONE'
    block.parent_bone='Head'
    b=rig.data.bones['Head']
    block.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
    return block

def shoot(row):
    actor=row['actor']
    parts=row['names']
    key=row['key']
    path=dest/(key+'.png')
    if path.exists():return
    if key.startswith('rabbit-chain-link-') and not key.endswith('-01'):return
    if 'first' in args and not row['rank']:return
    choice=next((k.split('=',1)[1] for k in args if k.startswith('only=')),'')
    if choice and key not in choice.split(','):return
    if 'opening' in args and (not row['rank'] or row['rank']>9):return
    if 'coil' in args and key!='rabbit-chain-set':return
    if 'barrette' in args and key!='alice-hair-clip':return
    full=parts==None
    print('CARD',key,flush=True)
    quality=bool(row['rank'])
    near=quality and row['rank']<=9
    sc.cycles.samples=15 if full else 13 if near else 8 if quality else 5
    sc.render.resolution_x=680 if full else 576 if near else 408 if quality else 274
    sc.render.resolution_y=710 if full else 601 if near else 426 if quality else 286
    ground=bpy.data.objects['Linen']
    ground.hide_render=False
    pose='portrait' if full else 'turn'
    yaw={'hair-clip':-35,'spectacles':-18,'timepiece':-17,'chain-set':-12,'vest-set':-16,
         'hair':-23,'coat-set':-27,'skirt-set':-7,'boots-set':-32,'blouse-set':-12,'long-blouse-set':-12}.get(key.split('-',1)[1],-20)
    if full:yaw=2 if actor=='alice' else -1
    if key=='alice-blouse-set':parts=[n for n in parts if not n.startswith('Undersleeve')]
    if '-nail-' in key:yaw=-58
    if key.endswith('-r'):yaw=-yaw
    name='Alice' if actor=='alice' else 'White Rabbit'
    other='White Rabbit' if actor=='alice' else 'Alice'
    bpy.data.collections[name].hide_render=False
    bpy.data.collections[other].hide_render=True
    rig=bpy.data.objects[name+' • rig']
    rig.location=(0,0,0)
    rig.rotation_euler=(0,0,math.radians(-yaw))
    if key=='alice-hair-clip':
        from mathutils import Matrix
        rig.rotation_euler=(Matrix.Rotation(math.radians(26),3,'Z') @
                            Matrix.Rotation(math.radians(-13),3,'X') @
                            Matrix.Rotation(math.radians(-46),3,'Y') @
                            Matrix.Rotation(math.atan2(.812,.519),3,'Z')).to_euler()
    rig.animation_data.action=bpy.data.actions[name+' • '+CLIPS[pose][0]]
    visible=[]
    for o in list(bpy.data.collections[name].all_objects):
        if o is None or 'piece' not in o:continue
        show=full or o.get('piece') in parts
        o.hide_render=not show
        if show and o.type=='MESH':visible.append(o)
    if key=='rabbit-chain-set':
        import tabletop
        if 'coil' in args:
            sc.render.resolution_x=736
            sc.render.resolution_y=769
            sc.cycles.samples=14
        tabletop.stage(sc,rig,visible,path)
        return
    sc.frame_set(97 if full else 1)
    if not full and key.endswith(('coat-set','blouse-set','long-blouse-set')):
        import axes
        from movement import basis
        info=json.loads((catalog.parent/('Alice.json' if actor=='alice' else 'Rabbit.json')).read_text(encoding='utf-8'))
        saved_action=rig.animation_data.action
        rig.animation_data.action=None
        if key=='rabbit-coat-set':
            # Present the unworn coat at a slight angle. The tail vent is
            # open at the back. Keep the two sleeves clear of the front.
            angles={joint+suffix:values for suffix in ('.L','.R') for joint,values in
                    [('Clavicle',[0.,13.]),('UpperArm',[-14.,13.,0.])]}
            _,local=axes.evaluate(info['joints'],info['controls'],angles)
            saved_coat={k:rig.pose.bones[k].rotation_quaternion.copy() for k in angles}
            for k in angles:
                q=rig.data.bones[k].matrix_local.to_quaternion()
                rig.pose.bones[k].rotation_quaternion=q.inverted()@basis(local[k])@q
        else:
            for suff in ('.L','.R'):
                k='UpperArm'+suff
                q=rig.data.bones[k].matrix_local.to_quaternion()
                axis=info['controls'][k][0][1]
                rig.pose.bones[k].rotation_quaternion=q.inverted()@basis(axes.rotation(axis,-16 if actor=='rabbit' else -24))@q
    bpy.context.view_layer.update()
    deps=bpy.context.evaluated_depsgraph_get()
    points=[]
    for o in visible:
        ev=o.evaluated_get(deps)
        v=np.empty(len(ev.data.vertices)*3,np.float32)
        ev.data.vertices.foreach_get('co',v)
        mat=np.array(ev.matrix_world)
        points.append(v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3])
    v=np.concatenate(points)
    lo=v.min(0);hi=v.max(0)
    shift=np.array([-(lo[0]+hi[0])*.5,-(lo[1]+hi[1])*.5,-lo[2]])
    rig.location=Vector(shift)
    size=hi-lo
    height=(3.1 if full else 5.3 if key=='alice-hair' else 8.5)
    if key.endswith(('hair-clip','timepiece','spectacles')):height={'alice-hair-clip':24.5,'rabbit-spectacles':8.9}.get(key,12.1)
    if key=='rabbit-coat-set':height=17.
    if key=='alice-hair':height=8.9
    phi=math.radians(height)
    center=Vector((0,0,size[2]*.50))
    up=np.array([0,math.sin(phi),math.cos(phi)])
    high=(v+shift)@up
    delta=(high.min()+high.max())*.5-center.z*math.cos(phi)
    center.z+=delta/math.cos(phi)
    direction=Vector((0,-math.cos(phi),math.sin(phi)))
    cam.location=center+direction*3.1
    cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    extent=max(size[0]*1.047,np.ptp(high),.0014)
    extra={'alice-hair-clip':1.279,'alice-hair':1.133,'alice-blouse-set':1.135,'alice-skirt-set':1.165,'rabbit-coat-set':1.11}
    cam.data.ortho_scale=extent*((1.062 if actor=='alice' else 1.077) if full else extra.get(key,1.152))
    props=[]
    if not full and not key.endswith(('hair-clip','timepiece','spectacles','boots-set')):
        ground.hide_render=True
        props.append(paper(cam,center,direction,extent))
    if key=='alice-hair':props.append(wig_block(rig))
    sc.render.filepath=str(path)
    bpy.context.view_layer.update()
    try:bpy.ops.render.render(write_still=True)
    finally:
        for p in props:bpy.data.objects.remove(p,do_unlink=True)
        ground.hide_render=False
        if key=='rabbit-coat-set':
            for k,rotation in saved_coat.items():
                rig.pose.bones[k].rotation_quaternion=rotation
            rig.animation_data.action=saved_action
for rec in rows:shoot(rec)
