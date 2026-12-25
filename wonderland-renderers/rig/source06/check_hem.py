"""Count intersections of moving leg fibres and coat tails below the waist."""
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
args=sys.argv[sys.argv.index('--')+1:]
samples=[('The invitation',[1,21,34,41,49,56,63,69,76,97,117,131,145,156,169,181])]
if 'all' in args:samples+=[('Ballet balance',[31,54,76,97,124]),('Guard & reach',[35,58,80]),('Court bow',[34,53,72,84])]
for label,frames in samples:
    rig.animation_data.action=bpy.data.actions['White Rabbit • '+label]
    rows=[]
    for f in frames:
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        def tree(k,limit):
            src=all_parts[k]
            obj=src.evaluated_get(dg)
            a=field(src.data.vertices,'co',3)/U
            m=np.array(obj.matrix_world)
            v=(field(obj.data.vertices,'co',3)@m[:3,:3].T+m[:3,3])/U
            obj.data.calc_loop_triangles()
            t=field(obj.data.loop_triangles,'vertices',3,'i')
            select=limit(a)
            t=t[select[t].any(axis=1)]
            ids,idx=np.unique(t.ravel(),return_inverse=True)
            return BVHTree.FromPolygons(v[ids].tolist(),idx.reshape(-1,3).tolist(),all_triangles=True),a,t
        coat,source,tris=tree('Tailcoat',lambda q:q[:,2]<316)
        st={}
        for name in ('Down · Body','Body'):
            treeB,_,_=tree(name,lambda q:(q[:,2]>91)&(q[:,2]<313))
            hits=coat.overlap(treeB)
            if hits:
                faces=np.array(hits)[:,0]
                q=source[tris[faces]].mean(1)
                st[name]={'trianglePairs':len(hits),'bindBounds':np.round([q.min(0),q.max(0)],2).tolist()}
        rows.append(dict(frame=f,contacts=st))
        if st:print(label,f,[(k,v['trianglePairs'],np.round(v['bindBounds']).tolist()) for k,v in st.items()],flush=True)
    print(label,len(rows),'samples',flush=True)
    meas[label]=rows
Path(bpy.data.filepath).with_suffix('.hem.json').write_text(json.dumps(meas,indent=2))
