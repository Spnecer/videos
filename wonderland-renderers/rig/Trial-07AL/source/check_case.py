"""Independent watch travel through the jacket, using the rest mesh cache from fit_sweep.
Compare the pocket case's triangles, including raised trim, to the skinned jacket.
Distances are closest sampled jacket vertices to actual metal triangles. For crossings
also give a sampled depth against the solid of revolution of the case shell in mm.
"""
import numpy as np,json,sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pose import get_pose,CLIPS
from axes import evaluate
args=sys.argv[sys.argv.index('--')+1:]
cache=Path(args[0]);d=np.load(cache)
schema=json.loads((cache.parent/'sockets07.json').read_text())
j,c=schema['joints'],schema['controls'];s=schema['suspension']
p=SimpleNamespace(rabbit=True,actor=SimpleNamespace(spec=j))
if 'early' in args:
    import seat
    seat.clearance=lambda out,t:None
pivot=np.array(s['pivot'])
def mesh(k):
    root='1.'+k+'.'
    joints=d[root+'b'].tolist()
    w=d[root+'w'];pts=d[root+'v']
    mesh=[]
    for ix,key in enumerate(joints):
        ids=np.where(w[:,ix]>0)[0]
        if len(ids):mesh.append((key,ids,np.column_stack([pts[ids],np.ones(len(ids))])*w[ids,ix,None]))
    def pose(m):
        pp=np.zeros_like(pts,dtype=float)
        for key,ids,v in mesh:pp[ids]+=v@m[key][:3].T
        return pp
    return pose,d[root+'t'],pts
show,tri,p0=mesh('Tailcoat')
watch,polys,hull=mesh('Pocket watch')
v=hull-pivot
tree=BVHTree.FromPolygons(v.tolist(),polys.tolist(),all_triangles=True)
low=v.min(0);high=v.max(0)
R=np.linalg.norm(v,axis=1).max()
profile=np.array([(0,-8.7),(12,-8.42),(22,-7.7),(28,-5.7),(30.5,-4),(31.2,-2.62),
                 (31.46,.86),(31.1,2.1),(30.15,3.54),(29.83,5.17),(28.92,5.82),(25.7,5.82),(24.5,4.1),(0,4.1)])
def inside(x):
    # Positive depth only for samples within the revolved shell.
    u=np.array([np.hypot(x[0],x[2]),x[1]])
    depths=[];crossings=0
    for a,b in zip(profile,profile[1:]):
        if bool(a[1]>u[1])!=bool(b[1]>u[1]):
            if a[0]+(b[0]-a[0])*(u[1]-a[1])/(b[1]-a[1])>u[0]:crossings+=1
        e=b-a
        depths.append(np.linalg.norm(u-a-e*np.clip(((u-a)@e)/(e@e),0,1)))
    return min(depths) if crossings%2 else 0.
records={}
for name in ['portrait','watch','count'] if 'all' in args else ['portrait']:
    end=CLIPS[name][1]*24
    rows=[]
    for f in range(end+1):
        m=evaluate(j,c,get_pose(p,name,f/end))[0]
        mat=m['Watch'];v=(show(m)-mat[:3,3])@mat[:3,:3]-pivot
        # The nearest jacket vertex provides an upper bound. Only
        # vertices within that distance of the watch box can improve it.
        q=np.maximum(np.maximum(low-v,v-high),0.)
        d2=np.sum(q*q,axis=1)
        ix=d2.argmin()
        best=tree.find_nearest(v[ix])[-1]+.0001
        ids=np.flatnonzero(d2<best*best)
        distances=[tree.find_nearest(v[i])[-1] for i in ids]
        closest=min(distances)
        hits=[]
        if np.any(d2<36.):
            a=v[tri]
            relevant=tri[((a.min(1)<=high)&(a.max(1)>=low)).all(1)]
            if len(relevant):
                jacket=BVHTree.FromPolygons(v.tolist(),relevant.tolist(),all_triangles=True)
                hits=tree.overlap(jacket)
        depth=0.
        if hits:
            hit_ids=np.unique(relevant[np.unique(np.array(hits)[:,1])])
            depth=max(inside(x) for x in v[hit_ids])
        rows.append(dict(frame=f+1,trianglePairs=len(hits),gapSampleMM=round(closest*1.75,6),depthSampleMM=round(depth*1.75,6)))
    records[name]=rows
    print(name,len(rows),'frames','overlap',sum(r['trianglePairs']>0 for r in rows),
          'deepest',max(rows,key=lambda a:a['depthSampleMM']),'closest',min(rows,key=lambda a:a['gapSampleMM']),flush=True)
Path(args[1]).write_text(json.dumps(records,indent=2))
