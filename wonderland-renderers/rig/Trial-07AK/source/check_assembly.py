"""Detect intersecting surfaces between separate moving frames of the CAD puppet.

Use tessellated surfaces at the shared pose keys. Same-frame seats, such as a
rib fitted in its vertebra, are intentionally excluded and reported separately.
"""
import json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from types import SimpleNamespace
from itertools import combinations
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'source07'))
from pose import CLIPS,get_pose
from axes import evaluate
args=sys.argv[sys.argv.index('--')+1:]
folder=next((Path(k) for k in args if Path(k).is_dir()),root/'Mechanism'/'study-04')
stride=next((int(k) for k in args if k.isnumeric()),1)
schema=json.loads((folder/'frames.json').read_text())
controls=schema['controls']
bones=json.loads((folder/'bones.json').read_text())
# Test the independent CAD tessellation by default. Also test the actual
# triangles on the paired render meshes when --mirrored is requested.
mirrored='--mirrored' in args
if mirrored:
    source={b['name']:b for b in bones}
    for obj in bones:
        if not obj['name'].endswith('.R'):continue
        opposite=source[obj['name'][:-2]+'.L']
        obj['points']=(np.asarray(opposite['points'])*[-1,1,1]).tolist()
        obj['faces']=[f[::-1] for f in opposite['faces']]
J=schema['joints']
p=SimpleNamespace(rabbit=False,actor=SimpleNamespace(spec=J))
names=[b['name'] for b in bones]
keys=[b['joint'] for b in bones]
v=[np.array(b['points']) for b in bones]
faces=[b['faces'] for b in bones]
trees=[BVHTree.FromPolygons(x.tolist(),f,all_triangles=True) for x,f in zip(v,faces)]
pairs=np.array([(i,j) for i,j in combinations(range(len(v)),2) if keys[i]!=keys[j]])
a,b=pairs.T
labels=list(J)
ids=np.array([labels.index(k) for k in keys])
lo=np.array([q.min(0) for q in v]);hi=np.array([q.max(0) for q in v])
center=(lo+hi)*.5;size=(hi-lo)*.5
def at_rest(i,j):
    if (hi[i]<lo[j]).any() or (hi[j]<lo[i]).any():return False
    return bool(trees[i].overlap(trees[j]))
fixed=[[names[i],names[j]] for i,j in combinations(range(len(v)),2) if keys[i]==keys[j] and at_rest(i,j)]
cache={}
def inspect(pose):
    m=evaluate(J,controls,pose)[0]
    A=np.array([m[k][:3,:] for k in labels])[ids]
    r=A[:,:,:3];t=A[:,:,3]
    o=np.einsum('ijk,ik->ij',r,center)+t
    q=np.einsum('ijk,ik->ij',np.abs(r),size)
    near=pairs[(np.abs(o[a]-o[b])<=q[a]+q[b]).all(1)]
    hits={}
    for i,j in near:
        # Transform the smaller surface into the local frame of the other.
        if len(v[i])<len(v[j]):i,j=j,i
        R=r[i].T@r[j];T=r[i].T@(t[j]-t[i])
        sig=(i,j,R.round(8).tobytes(),T.round(7).tobytes())
        if sig not in cache:
            count=0
            c=R@center[j]+T;extent=np.abs(R)@size[j]
            if ((c+extent>=lo[i]) & (c-extent<=hi[i])).all():
                x=v[j]@R.T+T
                if ((x.max(0)>=lo[i]) & (x.min(0)<=hi[i])).all():
                    moving=BVHTree.FromPolygons(x.tolist(),faces[j],all_triangles=True)
                    count=len(trees[i].overlap(moving))
            cache[sig]=count
        if cache[sig]:hits[names[i]+' / '+names[j]]=cache[sig]
    return hits
report=dict(mirrored=mirrored,stride=stride,bodies=len(bones),movingPairs=len(pairs),fixedSeats=fixed,clips={})
print('ASSEMBLY',len(bones),'parts',len(fixed),'fixed seats',len(pairs),'pairs to test',flush=True)
seq={k:[(t+1,get_pose(p,k,t/(24*d))) for t in range(0,d*24+1,stride)] for k,(_,d) in CLIPS.items()}
if 'all' in args:
    library=Path(args[args.index('--library')+1]) if '--library' in args else root/'Motion-lab-07'/'Library'/'Alice.json'
    extra=json.loads(library.read_text())
    if '--rise' in args:extra['rise']=json.loads(Path(args[args.index('--rise')+1]).read_text())
    for k in ['steps','drill']+(['rise'] if 'rise' in extra and (folder/'Mechanism-04.FCStd').exists() else []):
        seq[k]=list(enumerate(extra[k]['poses'],1))[::stride]
fout=folder/('assembly'+('-mirrored' if mirrored else '')+('-quick' if stride!=1 else '')+'.json')
for clip,frames in seq.items():
    peak={};bad=0;worst=0
    for f,pose in frames:
        hits=inspect(pose)
        if hits:
            bad+=1;worst=max(worst,sum(hits.values()))
            for pair,h in hits.items():
                entry=peak.setdefault(pair,dict(peakPairs=h,frame=f,frames=0))
                entry['frames']+=1
                if h>entry['peakPairs']:entry.update(peakPairs=h,frame=f)
    print('ASSEMBLY',clip,bad,'of',len(frames),'peak',worst,'contacts',len(peak),list(peak)[:12],flush=True)
    report['clips'][clip]=dict(frames=len(frames),hitFrames=bad,peakTrianglePairs=worst,hits=peak)
    fout.write_text(json.dumps(report,indent=2))
if any(d['hitFrames'] for d in report['clips'].values()):
    raise AssertionError('Moving-frame intersections recorded in '+fout.name)
