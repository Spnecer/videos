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
if 'every' in args:
    step=next((int(s) for s in args if s.isnumeric()),1)
    samples=[(a.name.split(' • ')[1],range(1,int(a.frame_range[1])+1,step)) for a in bpy.data.actions if a.name.startswith('White Rabbit • ')]
# Retain the same rest-space limits on the published check. Filter only
# whole triangles outside the evaluated coat AABB before assembling the BVH.
# Grounded feet and skin detail otherwise dominate the time for a full sweep.
keep={'Tailcoat','Coat lining','Body','Down · Body'}
for obj in bpy.data.objects:
    if obj.type in ('MESH','CURVES','CURVE') and obj.get('piece') not in keep:
        obj.hide_viewport=True
static={}
for k in keep & all_parts.keys():
    src=all_parts[k]
    a=field(src.data.vertices,'co',3)/U
    src.data.calc_loop_triangles()
    faces=field(src.data.loop_triangles,'vertices',3,'i')
    select=(a[:,2]<316) if k in ('Coat lining','Tailcoat') else ((a[:,2]>91)&(a[:,2]<313))
    faces=faces[select[faces].any(axis=1)]
    ids,t=np.unique(faces.ravel(),return_inverse=True)
    static[k]=(ids,t.reshape(-1,3),a[ids])
def tree(k,dg,limit=None):
    idx,t,a=static[k]
    obj=all_parts[k].evaluated_get(dg)
    m=np.asarray(obj.matrix_world)
    v=(field(obj.data.vertices,'co',3)[idx]@m[:3,:3].T+m[:3,3])/U
    box=np.array([v.min(0),v.max(0)])
    if limit is not None:
        inside=np.ones(len(t),bool)
        for dim in [2,0,1]:
            q=v[:,dim]
            low,high=limit[:,dim]
            inside&=~((q<low)[t].all(1)|(q>high)[t].all(1))
        if not inside.any():return None,a,t,box
        ids,i=np.unique(t[inside].ravel(),return_inverse=True)
        t=i.reshape(-1,3)
        v=v[ids]
        a=a[ids]
    return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True),a,t,box

for label,frames in samples:
    rig.animation_data.action=bpy.data.actions['White Rabbit • '+label]
    rows=[]
    for f in frames:
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        layers={k:tree(k,dg) for k in ('Tailcoat','Coat lining') if k in all_parts}
        boxes=np.stack([q[3] for q in layers.values()])
        limit=np.stack([boxes[:,0,:].min(0)-.02,boxes[:,1,:].max(0)+.02])
        st={}
        for name in ('Down · Body','Body'):
            treeB,_,_,_=tree(name,dg,limit)
            if treeB is None:continue
            for layer,(coat,source,tris,_) in layers.items():
                hits=coat.overlap(treeB)
                if hits:
                    faces=np.array(hits)[:,0]
                    q=source[tris[faces]].mean(1)
                    st[layer+' / '+name]={'trianglePairs':len(hits),'bindBounds':np.round([q.min(0),q.max(0)],2).tolist()}
        rows.append(dict(frame=f,contacts=st))
        if st:print(label,f,[(k,v['trianglePairs'],np.round(v['bindBounds']).tolist()) for k,v in st.items()],flush=True)
    print(label,len(rows),'samples',flush=True)
    meas[label]=rows
Path(bpy.data.filepath).with_suffix('.hem.json').write_text(json.dumps(meas,indent=2))
