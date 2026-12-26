"""Sample the gap from skinned fibre roots to the deformed base, in Blender."""
import bpy,numpy as np,sys,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from forms import field,U
sc=bpy.context.scene
rig=bpy.data.objects['White Rabbit • rig']
all_parts={o['piece']:o for o in bpy.data.collections['White Rabbit'].all_objects if o.type=='MESH' and 'piece' in o}
meas={}
for label,frames in [('The invitation',[1,37,69,97,145,179]),('Check the time',[49,85,121]),('Count to five',[36,53,65,82,92,111,125,155]),('Ballet balance',[31,67,103]),('Guard & reach',[35,58,80])]:
    rig.animation_data.action=bpy.data.actions['White Rabbit • '+label]
    for f in frames:
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        hit={}
        for k in ('Body','Foot.L','Foot.R','Paw.L','Paw.R'):
            base=all_parts[k]
            down=all_parts['Down · '+k]
            tree=BVHTree.FromObject(base,dg)
            posed=down.evaluated_get(dg)
            xform=np.array(base.matrix_world.inverted()@down.matrix_world)
            vertices=field(posed.data.vertices,'co',3).reshape(-1,5,3)
            roots=vertices[::max(1,len(vertices)//2250),:2].mean(axis=1)
            pts=roots@xform[:3,:3].T+xform[:3,3]
            d=np.array([tree.find_nearest(p)[-1]*1000 for p in pts])
            hit[k]=dict(count=len(pts),medianMM=round(float(np.median(d)),5),p99MM=round(float(np.percentile(d,99)),5),maxMM=round(float(d.max()),5))
        meas[label+' '+str(f)]=hit
        print(label,f,*[v['p99MM'] for v in hit.values()],flush=True)
path=Path(bpy.data.filepath).with_suffix('.fur.json')
path.write_text(json.dumps(meas,indent=2))
assert max(e['p99MM'] for row in meas.values() for e in row.values())<4
