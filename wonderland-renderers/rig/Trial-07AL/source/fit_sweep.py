"""Broad-phase inspection of the moving clothing before running the native validation.

Evaluate the identical rig weights in model space. Editing a revolute channel
or a timing curve can be tested without regenerating the clothing. The final
native checks run against Blender's evaluated meshes, independently.
"""
from pathlib import Path
import bpy,sys,numpy as np,json
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from axes import evaluate
from forms import field,U,AXIS
from movement import get_pose,CLIPS
from types import SimpleNamespace
from mathutils.bvhtree import BVHTree
options=sys.argv[sys.argv.index('--')+1:]
full='all' in options
other={}
for label in ['steps','drill']:
    if label in options:
        other[label]=[json.loads((src.parent/'Motion-lab-07'/'Library'/(actor+'.json')).read_text())[label]['poses'] for actor in ['Alice','Rabbit']]
motions=[k for k in options if k in CLIPS or k in other] or ['portrait']
stride=next((int(k) for k in options if k.isnumeric()),5)
base=Path(bpy.data.filepath).parent
cache=base/(Path(bpy.data.filepath).stem+'-sweep.npz') if bpy.data.filepath else Path(next(v for v in options if v.endswith('.npz')))
requirements=[
    [('Hand.L','Hand.R'),('Hand.L','Skirt'),('Hand.R','Skirt'),('Hand.R','Hair'),('Hand.L','Hair'),('Boot.L','Boot.R'),
     ('Hand.R','Shirt'),('Hand.L','Shirt'),('Hand.R','Face'),('Hand.L','Face'),
     ('Undersleeve.L','Skirt'),('Undersleeve.R','Skirt'),('Gathered sleeve.L','Skirt'),('Gathered sleeve.R','Skirt'),
     ('Gathered sleeve.L','Waistband'),('Gathered sleeve.R','Waistband')],
    [('Paw.R','Cotton tail'),('Paw.R','Tailcoat'),('Paw.L','Tailcoat'),('Foot.L','Foot.R'),
     ('Pocket watch','Tailcoat'),('Pocket watch','Waistcoat'),('Paw.L','Pocket watch'),('Paw.R','Paw.L'),
     ('Paw.R','Face'),('Paw.L','Face'),('Paw.L','Cotton tail'),('Paw.R','Waistcoat'),('Paw.L','Waistcoat'),
     ('Paw.R','Coat lining'),('Paw.L','Coat lining'),('Pocket watch','Coat lining'),
     ('Foot.L','Coat lining'),('Foot.R','Coat lining'),
     ('Cuff.R','Tailcoat'),('Cuff.R','Coat lining'),('Cuff.L','Tailcoat'),('Cuff.L','Coat lining')]+
    [('Sleeve stud %02d.'%idx+s,cloth) for s in ('R','L') for idx in (1,2,3) for cloth in ('Tailcoat','Coat lining')]]
names=['Alice','White Rabbit']
if not cache.exists():
    out={}
    for i,actor in enumerate(names):
        root=bpy.data.collections.get(actor)
        if root is None:continue
        objs={o['piece']:o for o in root.all_objects if o.type=='MESH' and 'piece' in o}
        arm=bpy.data.objects[actor+' • rig']
        for k in sorted(set(k for p in requirements[i] for k in p)):
            o=objs[k]
            v=field(o.data.vertices,'co',3)/U*AXIS
            o.data.calc_loop_triangles()
            T=field(o.data.loop_triangles,'vertices',3,'i')
            prefix=str(i)+'.'+k+'.'
            out[prefix+'v']=v
            out[prefix+'t']=T
            if 'socket' in o:
                out[prefix+'b']=np.array([o['socket']])
                out[prefix+'w']=np.ones((len(v),1),dtype='f')
            else:
                w=np.zeros((len(v),len(o.vertex_groups)),dtype='f')
                for j,pt in enumerate(o.data.vertices):
                    for inf in pt.groups:w[j,inf.group]=inf.weight
                keep=w.max(0)>0
                w=w[:,keep]
                out[prefix+'b']=np.array([x.name for x in o.vertex_groups])[keep]
                out[prefix+'w']=w/np.maximum(w.sum(1,keepdims=True),1.e-9)
    np.savez(cache,**out)
    print('Stored rest meshes in',cache.name,flush=True)
d=np.load(cache)
report={}
def read(i,k):
    key=str(i)+'.'+k+'.'
    joints=d[key+'b'].tolist()
    pts=d[key+'v']
    tris=d[key+'t'].tolist()
    weights=d[key+'w']
    ops=[]
    for j,bone in enumerate(joints):
        w=weights[:,j]
        select=np.where(w>0)[0]
        ops.append((bone,select,w[select,None]*np.column_stack((pts[select],np.ones(len(select))))))
    def calc(m):
        p=np.zeros_like(pts,dtype=float)
        for bone,ids,x in ops:p[ids]+=x@m[bone][:3,:].T
        return p
    def tree(v):return BVHTree.FromPolygons(v.tolist(),tris,all_triangles=True)
    return calc,tree
for i,actor in enumerate(names):
    if not any(n.startswith(str(i)+'.') for n in d.files):continue
    manifest=json.loads((base/('sockets07.json' if i else 'sockets07-alice.json')).read_text()) if (base/'sockets07.json').exists() else json.loads((cache.parent/('sockets07.json' if i else 'sockets07-alice.json')).read_text())
    J,C=manifest['joints'],manifest['controls']
    dummy=SimpleNamespace(rabbit=bool(i),actor=SimpleNamespace(spec=J))
    alg={k:read(i,k) for k in sorted(set(k for p in requirements[i] for k in p))}
    report[actor]={'pairs':requirements[i],'clips':{}}
    for motion in motions:
        count=len(other[motion][i])-1 if motion in other else CLIPS[motion][1]*24
        frames=list(range(0,count+1,stride))
        if count//2 not in frames:frames.append(count//2)
        collisions={}
        for f in sorted(frames):
            p=other[motion][i][f] if motion in other else get_pose(dummy,motion,f/count)
            m=evaluate(J,C,p)[0]
            vals={};trees={};bounds={}
            def vertices(k):
                if k not in vals:
                    vals[k]=alg[k][0](m)
                    bounds[k]=(vals[k].min(0),vals[k].max(0))
                return vals[k]
            def tree(k):
                if k not in trees:trees[k]=alg[k][1](vertices(k))
                return trees[k]
            for a,b in requirements[i]:
                if not full and a.startswith(('Gathered','Undersleeve')):continue
                va=vertices(a);vb=vertices(b)
                if np.any(bounds[a][0]>bounds[b][1]) or np.any(bounds[a][1]<bounds[b][0]):continue
                overlap=tree(a).overlap(tree(b))
                if overlap:collisions.setdefault(a+' / '+b,[]).append((f+1,len(overlap)))
        report[actor]['clips'][motion]={'frames':len(frames),'collisions':collisions}
        summary=cache.with_suffix('.json')
        summary.write_text(json.dumps(report,indent=2))
        print(actor,motion,len(frames),'frames',flush=True)
        for k,z in collisions.items():
            f=[v[0] for v in z]
            print(k,'peak',max(z,key=lambda v:v[1]),'at',*f[:27],('…'+str(f[-1]) if len(f)>27 else ''),flush=True)
