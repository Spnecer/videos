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
cam.data.clip_start=.00008
def shoot(row):
    actor=row['actor']
    parts=row['names']
    key=row['key']
    path=dest/(key+'.png')
    if path.exists():return
    if key.startswith('rabbit-chain-link-') and not key.endswith('-01'):return
    if 'first' in args and not row['rank']:return
    if 'opening' in args and (not row['rank'] or row['rank']>9):return
    full=parts==None
    print('CARD',key,flush=True)
    quality=bool(row['rank'])
    sc.cycles.samples=7 if quality else 4
    sc.render.resolution_x=408 if quality else 253
    sc.render.resolution_y=426 if quality else 266
    pose='portrait' if full else 'turn'
    yaw={'hair-clip':-35,'spectacles':-13,'timepiece':-17,'chain-set':-12,'vest-set':-16,
         'hair':-29,'coat-set':-13,'skirt-set':-13,'boots-set':-32,'blouse-set':11}.get(key.split('-',1)[1],-20)
    if full:yaw=0
    if key=='alice-blouse-set':parts=[n for n in parts if not n.startswith('Undersleeve')]
    if key.endswith('-r'):yaw=-yaw
    name='Alice' if actor=='alice' else 'White Rabbit'
    other='White Rabbit' if actor=='alice' else 'Alice'
    bpy.data.collections[name].hide_render=False
    bpy.data.collections[other].hide_render=True
    rig=bpy.data.objects[name+' • rig']
    rig.location=(0,0,0)
    rig.rotation_euler.z=math.radians(-yaw)
    rig.animation_data.action=bpy.data.actions[name+' • '+CLIPS[pose][0]]
    visible=[]
    for o in list(bpy.data.collections[name].all_objects):
        if o is None or 'piece' not in o:continue
        show=full or o.get('piece') in parts
        o.hide_render=not show
        if show and o.type=='MESH':visible.append(o)
    sc.frame_set(97 if full else 1)
    if not full and key.endswith(('coat-set','blouse-set')):
        import axes
        from movement import basis
        info=json.loads((catalog.parent/('Alice.json' if actor=='alice' else 'Rabbit.json')).read_text(encoding='utf-8'))
        rig.animation_data.action=None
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
    height=(3.1 if full else 8.5)
    if key.endswith(('hair-clip','timepiece','spectacles')):height=12.1
    phi=math.radians(height)
    center=Vector((0,0,size[2]*.50))
    direction=Vector((0,-math.cos(phi),math.sin(phi)))
    cam.location=center+direction*3.1
    cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
    extent=max(size[0]*1.053,size[2]*math.cos(phi)+size[1]*math.sin(phi),.0014)
    cam.data.ortho_scale=extent*(1.112 if full else 1.149)
    sc.render.filepath=str(path)
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
for rec in rows:shoot(rec)
