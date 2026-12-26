"""Compare every evaluated native link, including the stop, with the portable chain
solver. Check both chord length and which way the moving plane actually hangs.
"""
from pathlib import Path
import sys,bpy,json,numpy as np
from mathutils import Vector
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import chain
from forms import U,AXIS,world
args=sys.argv[sys.argv.index('--')+1:]
info=json.loads(Path(args[0]).read_text())
s=info['suspension']
rig=bpy.data.objects['White Rabbit • rig']
sc=bpy.context.scene
objects={o['piece']:o for o in bpy.data.objects if 'piece' in o}
links=[objects['Chain link '+str(i).zfill(2)] for i in range(1,40)]+[objects['Chain stop']]
if s.get('takeup',{}).get('swivel'):links.append(objects['Jump ring'])
gravity=bpy.data.objects['Chain • Gravity']
for ob in bpy.data.objects:
    if ob.type in ('MESH','CURVES') and ob not in links:
        ob.hide_viewport=True
if 'basis' in args:gravity.location=rig.data.bones['Root'].matrix_local.to_3x3().inverted()@world(s['fall'])*100
report={}
def frame():
    bpy.context.view_layer.update()
    inv=rig.matrix_world.inverted()
    A=np.diag(AXIS)
    def converted(v):
        m=np.identity(4)
        m[:3,:3]=A@v[:3,:3]@A
        m[:3,3]=AXIS*v[:3,3]/U
        return m
    M={k:converted(np.array(rig.pose.bones[k].matrix@rig.data.bones[k].matrix_local.inverted())) for k in ('Root','Watch','Pelvis')}
    root=M['Root']
    expected=chain.solve(s,M)
    items=[converted(np.array(inv@ob.matrix_world)) for ob in links]
    assert len(items)==len(expected)
    err=[]
    for act,(pos,ori) in zip(items,expected):
        v=root[:3,:3].T@(act[:3,3]-root[:3,3])
        R=root[:3,:3].T@act[:3,:3]
        err.append((np.linalg.norm(v-pos)*1.75,np.max(abs(R-ori))))
    gravityDirection=(inv@gravity.matrix_world).translation-(inv@bpy.data.objects['Chain • Clasp centre'].matrix_world).translation
    fall=root[:3,:3].T@(np.array(gravityDirection)*AXIS/U*.01)
    return dict(maxPositionMM=float(max(v[0] for v in err)),rotationDelta=float(max(v[1] for v in err)),
                link=int(np.argmax(np.array(err)[:,0]))+1,fall=fall.round(7).tolist())
for act in bpy.data.actions:
    if 'White Rabbit • ' not in act.name:continue
    label=act.name.split(' • ')[1]
    if label not in ('The invitation','Check the time','Count to five') and 'all' not in args:continue
    rig.animation_data.action=act
    rows=[]
    for i in range(1,1+int(act.frame_range[1]),1 if 'every' in args else 24):
        sc.frame_set(i)
        rows.append(dict(frame=i,**frame()))
    peak=max(rows,key=lambda a:a['maxPositionMM'])
    report[label]=dict(frames=len(rows),peak=peak,rotationDelta=max(x['rotationDelta'] for x in rows))
    print(label,report[label],flush=True)
Path(args[1]).write_text(json.dumps(report,indent=2))
if 'report' not in args:
    assert all(v['peak']['maxPositionMM']<.01 and v['rotationDelta']<.00017 for v in report.values()),report
