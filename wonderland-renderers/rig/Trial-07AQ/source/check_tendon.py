"""Neutral digit attachments. Run with Python -B and NumPy, optionally supplying a study folder."""
import hashlib
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
for var in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[var] = '1'
import numpy as np

here = Path(__file__).resolve().parent
root = here.parent
src = here
study = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'Mechanism'/'study-04'
sys.path.insert(0,str(src))
from tissue import attachments

hashes={}
def data(path):
    payload=path.read_bytes()
    hashes[path.name]=hashlib.sha256(payload).hexdigest()
    return payload
data(src/'tissue.py')
data(src/'axes.py')
if (study/'Mechanism-04.FCStd').exists():data(src/'toe_cords.py')
schema=json.loads(data(study/'frames.json'))
M=schema['unitMM']
assert M==1.75
joints=schema['joints']
bones={r['name']:r for r in json.loads(data(study/'bones.json'))}
edition=3 if (study/'Mechanism-03.FCStd').exists() else 4
paths=attachments(schema,edition)
by_name={p['name']:p for p in paths}
assert len(paths)==len(by_name)

def dot(u,v):
    return (u*v).sum(axis=-1)

def length(v):
    return np.sqrt(dot(v,v))

def segment2(a,b):
    u=b-a
    ratio=np.clip(-dot(a,u)/np.maximum(dot(u,u),1e-24),0,1)
    return dot(a+ratio[:,None]*u,a+ratio[:,None]*u)

def measure(record,point,near):
    # Coordinates are local to the insertion anchor. Use projected triangle
    # interiors and all three edges. Winding number determines which side.
    vertices=np.array(record['points'])-point
    a,b,c=vertices[np.asarray(record['faces'])].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    valid=dot(n,n)>1e-22
    a,b,c,n=[v[valid] for v in (a,b,c,n)]
    inside=(dot(n,np.cross(a,b))>=0)&(dot(n,np.cross(b,c))>=0)&(dot(n,np.cross(c,a))>=0)
    d2=np.minimum.reduce([segment2(a,b),segment2(b,c),segment2(c,a)])
    d2[inside]=(dot(a,n)**2/dot(n,n))[inside]
    x,y,z=length(a),length(b),length(c)
    w=abs(np.arctan2(dot(a,np.cross(b,c)),x*y*z+dot(a,b)*z+dot(b,c)*x+dot(c,a)*y).sum()/(2*np.pi))
    assert min(abs(w),abs(w-1))<1e-6,(record['name'],w)
    signed=float(M*np.sqrt(d2.min())*(-1 if w>.5 else 1))
    # A finite tendon ends in a transverse disk. Find the distance to the
    # shaft along the terminal plane so an exterior center is not mistaken
    # for a disconnected tendon. The two farthest edge intersections form
    # the exact triangle/plane segment, including a vertex on the plane.
    v=near-point
    v=v/length(v)
    slices=[]
    for p,q in ((a,b),(b,c),(c,a)):
        u,t=dot(p,v),dot(q,v)
        mask=(u*t<=0)&(np.abs(u-t)>1e-14)
        row=np.full_like(p,np.nan)
        row[mask]=p[mask]+(q[mask]-p[mask])*(u[mask]/(u[mask]-t[mask]))[:,None]
        slices.append(row)
    best=np.inf
    for i in range(3):
        u,t=slices[i],slices[(i+1)%3]
        use=np.isfinite(u[:,0])&np.isfinite(t[:,0])
        if use.any():
            best=min(best,float(segment2(u[use],t[use]).min()))
    return signed,float(M*np.sqrt(best)) if np.isfinite(best) else None

segments=[]
for p in paths:
    for (a,start),(b,end) in zip(p['anchors'],p['anchors'][1:]):
        assert a in joints and b in joints,(p['name'],a,b)
        distance=M*float(length(np.subtract(end,start)))
        assert np.isfinite(distance) and distance>1e-6,(p['name'],a,b,distance)
        segments.append((distance,p['name'],a,b))

rows=[]
for digit in ['Thumb','Index','Middle','Ring','Little']:
    for action in ['flexor','extensor']:
        label=f'{digit} {action} tendon'
        row={'name':label}
        for side in ['.L','.R']:
            p=by_name[label+side]
            assert p['kind']=='Tendon'
            keys,pts=zip(*p['anchors'])
            segments_on_hand=['ThumbBase','Thumb','ThumbTip'] if digit=='Thumb' else [digit,digit+'Mid',digit+'Tip']
            seq=['Radius','Radius','Hand']
            if digit!='Thumb' or action=='extensor':seq+=['Hand']
            for bone,repeat in zip(segments_on_hand, (3,3,2) if action=='extensor' else (1,1,1)):
                seq+=[bone]*repeat
            assert list(keys)==[k+side for k in seq],(p['name'],keys)
            shaft=bones[digit+' Distal'+side]
            assert shaft['joint']==keys[-1]
            pts=np.array(pts)
            if side=='.L':
                reflected=pts*[-1,1,1]
            else:
                row['maxAnchorMirrorMM']=float(length(pts-reflected).max()*M)
                assert row['maxAnchorMirrorMM']<1e-6
            signed,plane=measure(shaft,pts[-1],pts[-2])
            actuator=by_name[f'{digit} {action}'+side]
            assert actuator['anchors'][-1]==p['anchors'][0]
            key1,first=actuator['anchors'][0]
            arm=('Ulna' if action=='flexor' else 'Radius')+side
            assert key1==bones[arm]['joint']
            origin,rplane=measure(bones[arm],np.array(first),np.array(actuator['anchors'][1][1]))
            outer=M*p['r']*.98
            inner=outer*float(np.cos(np.pi/12))
            if signed<=0: status='inside'
            elif plane is None or plane>outer: status='detached'
            elif plane<inner: status='touching'
            else: status='check ring orientation'
            row[side]={'joint':keys[-1],'shaft':shaft['name'],'signedMM':signed,
                       'planeDistanceMM':plane,'ringRadiusMM':outer,'status':status,
                       'proximalBone':arm,'muscleRootSignedMM':origin,'proximalPlaneMM':rplane}
        row['surfaceMirrorDifferenceMM']=abs(row['.L']['signedMM']-row['.R']['signedMM'])
        rows.append(row)
assert sum(x['kind']=='Tendon' and x['name'].endswith(('flexor tendon.L','flexor tendon.R',
            'extensor tendon.L','extensor tendon.R')) for x in paths)==20
failed=[r['name']+s for r in rows for s in ('.L','.R') if r[s]['status'] not in ('inside','touching')]
failed+=[r['name']+s+' muscle root' for r in rows for s in ('.L','.R') if r[s]['muscleRootSignedMM']>0]
print(json.dumps(dict(study=study.name,hashes=hashes,scope='Neutral. Negative signedMM is inside the mesh.',
      paths=len(paths),segments=len(segments),shortestMM=min(segments),failed=failed,
      worstMirrorMM=max(r['surfaceMirrorDifferenceMM'] for r in rows),rows=rows),indent=2,allow_nan=False))
if failed: sys.exit(1)
