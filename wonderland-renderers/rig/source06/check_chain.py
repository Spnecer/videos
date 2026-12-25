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
    stop=next(o for o in bpy.data.objects if o.get('piece')=='Chain stop')
    group=[stop]+links+[w['Chain • Watch centre']]
    p=np.asarray([tuple(v.matrix_world.translation) for v in group])/U
    dist=np.linalg.norm(np.diff(p,axis=0),axis=1)
    arc=w['Chain • Steps']
    pitch=float(np.max(abs(dist-arc.get('pitch',5.32))))
    bad=[f.data_path for ob in list(group)+[arc] if ob.animation_data for f in ob.animation_data.drivers if not f.driver.is_valid]
    if bad:print('invalid',bad[:4])
    if pitch>1.e-4:
        a=np.array(w['Chain • Suspension arc'].matrix_world)
        line=p[-1]-np.array(w['Chain • Clasp centre'].matrix_world.translation)/U
        distance=float(np.linalg.norm(line))
        print('CHECK',scene.frame_current,'peak',pitch,'link',np.argmax(abs(dist-arc['pitch'])),
            'span',round(distance,4),'driver',round(arc['span']/U,4),'axis error',np.round(a[:3,0]-line/distance,7),
            'r',round(arc['radius']/U,6),'delta endpoints',np.round([dist[0],dist[-1],np.median(dist)],7),flush=True)
    return pitch
targets=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for act in bpy.data.actions:
    if 'White Rabbit' not in act.name:continue
    if targets and 'every' not in targets and not any(k in act.name for k in targets):continue
    rig.animation_data.action=act
    errors=[]
    for frame in range(1,int(act.frame_range[1])+1,1 if targets else 4):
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
