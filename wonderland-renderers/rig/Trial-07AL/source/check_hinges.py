"""Sweep rigid elbow and knee surfaces in the stationary bone frame.

Output pair counts over triangle faces. Depth estimates are signed samples of
vertices in the other surface and exclude tissue and nominal cartilage.
"""
import json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from itertools import product
from types import SimpleNamespace
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'source07'))
from axes import evaluate
from pose import get_pose,CLIPS
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
folder=next((Path(k) for k in args if Path(k).is_dir()),root/'Mechanism'/'study-04')
stride=next((int(k) for k in args if k.isnumeric()),1)
schema=json.loads((folder/'frames.json').read_text())
controls=schema['controls']
bones={b['name']:b for b in json.loads((folder/'bones.json').read_text())}
dummy=SimpleNamespace(rabbit=False,actor=SimpleNamespace(spec=schema['joints']))
poses={k:[(t+1,get_pose(dummy,k,t/(24*d))) for t in range(0,d*24+1,stride)] for k,(_,d) in CLIPS.items()}
if 'all' in args:
    library=Path(args[args.index('--library')+1]) if '--library' in args else root/'Motion-lab-07'/'Library'/'Alice.json'
    extra=json.loads(library.read_text())
    if '--rise' in args:extra['rise']=json.loads(Path(args[args.index('--rise')+1]).read_text())
    for k in ['steps','drill']+(['rise'] if 'rise' in extra and (folder/'Mechanism-04.FCStd').exists() else []):
        poses[k]=list(enumerate(extra[k]['poses'],1))[::stride]
summary={'framesEachSide':sum(map(len,poses.values())),'stride':stride,'sides':{}}
def mesh(v,b):
    f=np.array(bones[b]['faces'])
    a,b,c=(v[col] for col in f.T)
    if np.sum((np.cross(b-a,c-a))*a)<0:f=f[:,::-1]
    return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True),v,f
def signed_probe(test,key,target,nk,index):
    # Check faces at the boundary, and also the rest of the moving cap.
    m,v,f=test;t,w,g=target
    inside=v[((v>=w.min(0))&(v<=w.max(0))).all(1)]
    if not len(inside):return (0,None)
    values=[]
    for p in inside:
        vec=Vector(p)
        near,n,_,d=t.find_nearest(vec)
        if n.dot(vec-near)<0:values.append((d,p))
    if not values:return (0,None)
    # The nearest facet can have a misleading normal at a concave rim.
    # Require a full winding of the closed CAD boundary for the witness.
    for d,p in sorted(values,key=lambda q:-q[0]):
        a,b,c=(w[col]-p for col in g.T)
        def norm(v):return np.linalg.norm(v,axis=1)
        def dot(v,w):return (v*w).sum(1)
        winding=np.arctan2(dot(a,np.cross(b,c)),norm(a)*norm(b)*norm(c)+
            dot(a,b)*norm(c)+dot(c,a)*norm(b)+dot(b,c)*norm(a)).sum()/(2*np.pi)
        if abs(winding)>.99:
            return (round(d*1.75,5),[key,'in',nk,p.round(5).tolist()])
    return (0,None)
def test(l,parent,files,keys):
    fixed=parent+l
    base=mesh(np.array(bones[fixed]['points']),fixed)
    j={n+l:schema['joints'][n+l][:] for n in keys}
    j[keys[0]+l][0]=None
    report={}
    sec={k:list(seq) for k,seq in poses.items()}
    if 'sockets' not in args:sec['axis']=[(i+1,dict(zip(j,[[float(v)] for v in sample]))) for i,sample in enumerate(product(*[
        sorted(set(list(range(int(controls[k][0][-2]),int(controls[k][0][-1])+1,max(stride,1) if i==0 else 13))+[int(controls[k][0][-1]),0])) for i,k in enumerate(j)]))]
    cache={}
    for clip,seq in sec.items():
        worst={};peak=0;bad=0;deepest=0
        for frame,p in seq:
            sig=tuple(tuple(round(float(n),6) for n in p.get(k,[0.])) for k in j)
            if sig not in cache:
                mats=evaluate(j,controls,p)[0]
                hits={}
                for target in files:
                    name=target+l
                    m=mats[bones[name]['joint']]
                    v=np.array(bones[name]['points'])@m[:3,:3].T+m[:3,3]
                    if ((v.min(0)>base[1].max(0))|(v.max(0)<base[1].min(0))).any():continue
                    other=mesh(v,name)
                    clash=base[0].overlap(other[0])
                    if not clash:continue
                    d,source=max([signed_probe(base,fixed,other,name,0),signed_probe(other,name,base,fixed,1)],key=lambda p:p[0])
                    hits[name]=dict(trianglePairs=len(clash),vertexDepthMM=d,witness=source)
                cache[sig]=hits
            hits=cache[sig]
            if hits:
                bad+=1
                peak=max(peak,sum(v['trianglePairs'] for v in hits.values()))
                for pair,entry in hits.items():
                    d=entry['vertexDepthMM'];deepest=max(deepest,d)
                    if pair not in worst or worst[pair]['vertexDepthMM']<d:
                        worst[pair]=dict(frame=frame,angleDegrees=sig,**entry)
        if bad or clip=='axis':print('HINGE',fixed,clip,bad,'of',len(seq),'peak',peak,'depth',deepest,'mm',[(n,r['angleDegrees']) for n,r in worst.items()],flush=True)
        report[clip]=dict(overlapFrames=bad,frames=len(seq),maxTrianglePairs=peak,deepestSampleMM=deepest,worst=worst)
    return report
for l in ['.L','.R']:
    if 'sockets' in args:
        foot=['Talus','Calcaneus','Navicular','Cuboid']
        summary['sides'][l]=dict(collar=test(l,'Clavicle',['Scapula','Humerus'],['Scapula','UpperArm']),
            shoulder=test(l,'Scapula',['Humerus'],['UpperArm']),hip=test(l,'Hip bone',['Femur'],['Thigh']),
            ankle=test(l,'Tibia',foot,['Foot']),outerAnkle=test(l,'Fibula',foot,['Foot']))
    else:
        summary['sides'][l]=dict(elbow=test(l,'Humerus',['Radius','Ulna'],['Forearm','Radius']),knee=test(l,'Femur',['Tibia','Fibula','Patella'],['Shin']))
stem='sockets' if 'sockets' in args else 'hinges'
(folder/(stem+('-quick' if stride!=1 else '')+'.json')).write_text(json.dumps(summary,indent=2))
