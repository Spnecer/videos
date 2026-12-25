"""Verify the evaluated dependency graph after reopening the native file."""
from pathlib import Path
import bpy,sys,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import chain
from forms import U
scene=bpy.context.scene
rig=bpy.data.objects['White Rabbit • rig']
links=sorted([o for o in bpy.data.objects if o.get('piece','').startswith('Chain link')],key=lambda o:o.name)
assert len(links)==39
poses={}
largest=0
def check():
    bpy.context.view_layer.update()
    w=bpy.data.objects
    group=[w['Chain • Clasp centre']]+links+[w['Chain • Watch centre']]
    p=np.asarray([tuple(v.matrix_world.translation) for v in group])/U
    dist=np.linalg.norm(np.diff(p,axis=0),axis=1)
    arc=w['Chain • Steps']
    pitch=float(np.max(abs(dist-arc.get('pitch',5.32))))
    bad=[f.data_path for ob in list(group)+[arc] if ob.animation_data for f in ob.animation_data.drivers if not f.driver.is_valid]
    if bad:print('invalid',bad[:4])
    return pitch
for act in bpy.data.actions:
    if 'White Rabbit' not in act.name:continue
    rig.animation_data.action=act
    errors=[]
    for frame in range(1,int(act.frame_range[1])+1,4):
        scene.frame_set(frame)
        errors.append(check())
    poses[act.name]=round(max(errors),6)
    largest=max(largest,max(errors))
    print(act.name,poses[act.name],flush=True)
rig.animation_data.action=None
for b in rig.pose.bones:b.matrix_basis.identity()
pb=rig.pose.bones['Forearm.L']
pb.rotation_mode='XYZ'
for angle in (.03,.45,1.1):
    pb.rotation_euler.x=angle
    error=check()
    print('Pose edit',angle,error)
    largest=max(largest,error)
print('Worst link pitch delta in mm',largest*1.75,flush=True)
assert largest<.003
