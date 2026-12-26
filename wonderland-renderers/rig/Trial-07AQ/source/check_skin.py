"""Measure stretch of individual skin edges as digits close or fan out."""
from pathlib import Path
import bpy,numpy as np,sys,json
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from forms import field,U,AXIS
from types import SimpleNamespace
import body,digits
from mathutils.bvhtree import BVHTree
sc=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
out={}
for rabbit in (False,True):
    actor='White Rabbit' if rabbit else 'Alice'
    rig=bpy.data.objects.get(actor+' • rig')
    if not rig:continue
    parts={o['piece']:o for o in bpy.data.collections[actor].all_objects if o.type=='MESH' and 'piece' in o}
    row=out[actor]={}
    part=body.Pattern(SimpleNamespace(rabbit=rabbit,spec={}))
    palm=parts['Paw.R' if rabbit else 'Hand.R']
    rest=field(palm.data.vertices,'co',3)/U*AXIS
    if rabbit:rest[:,2]-=47.
    hints=np.column_stack(digits.coordinates(part,-1,rest))
    ix=field(palm.data.edges,'vertices',2,'i')
    def length(a):return np.linalg.norm(a[ix[:,0]]-a[ix[:,1]],axis=1)
    original=length(rest)
    assert original.min()>0.
    for title in ['Count to five','The invitation','Bend & grasp','Guard & reach']:
        act=bpy.data.actions.get(actor+' • '+title)
        if not act:continue
        rig.animation_data.action=act
        data=[]
        if 'full' in args:frames=range(1,int(act.frame_range[1])+1)
        elif title=='Count to five':frames=[23,35,43,49,57,65,71,77,88,94,105,117,123,136,146]
        else:frames=[31,54,71,89,101]
        for frame in frames:
            sc.frame_set(frame)
            dg=bpy.context.evaluated_depsgraph_get()
            mesh=palm.evaluated_get(dg)
            posed=field(mesh.data.vertices,'co',3)/U
            r=length(posed)/original
            i=int(np.argmax(r))
            sample=dict(frame=frame,peak=round(float(r[i]),4),q99=round(float(np.percentile(r,99)),4),
                        worst=np.round(np.mean(hints[ix[i]],axis=0),2).tolist(),double=int(np.sum(r>2.0)))
            if 'nails' in args and not rabbit:
                tree=BVHTree.FromObject(palm,dg)
                gaps=[]
                for name,nail in parts.items():
                    if not name.endswith(' nail.R'):continue
                    n=nail.evaluated_get(dg)
                    T=np.asarray(mesh.matrix_world.inverted()@n.matrix_world)
                    points=field(n.data.vertices,'co',3)@T[:3,:3].T+T[:3,3]
                    d=[tree.find_nearest(v)[-1]*1000 for v in points[::6]]
                    gaps.append([name,round(min(d),3),round(max(d),3)])
                if gaps:sample['nails']=gaps
            data.append(sample)
        row[title]=data
        best=max(data,key=lambda d:d['peak'])
        print('SKIN',actor,title,best,flush=True)
Path(bpy.data.filepath).with_suffix('.skin.json').write_text(json.dumps(out,indent=2))
