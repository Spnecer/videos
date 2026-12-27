"""Bound upper-arm muscle clearance from the two actual Humerus meshes.

The two stations of each of these spans are rigidly attached to the same
moving frame. In its coordinates the only changing quantity is a common
width driver. Allow all moving path lengths to fall to zero, then bound
every possible cross section by the resulting maximum ellipse. Also bound
every triangulation of the neighbouring rings by their joint convex hull.
This checks the moving visual envelope against the rigid triangulation.
It says nothing about adjacent muscles or tendon insertions.
"""
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
import json,sys


def envelope(r):
    pts=np.asarray([pt for _,pt in r['anchors']])*1.75
    joints=[j for j,_ in r['anchors']]
    lengths=np.linalg.norm(pts[1:]-pts[:-1],axis=1)
    fixed=np.sum([l for l,a,b in zip(lengths,joints,joints[1:]) if a==b])
    max_scale=min(1.3,(sum(lengths)/fixed)**.425) if r.get('volumePath') else 1.
    j=r['belly']
    assert joints[j]==joints[j+1]=='UpperArm'+r['name'][-2:]
    a,b=pts[j:j+2]
    d=b-a
    e=d/np.linalg.norm(d)
    cut=r['section']
    minor=np.array(cut['axis'],float)
    assert abs(np.linalg.norm(minor)-1)<1.e-7 and abs(minor@e)<1.e-7
    major=np.cross(minor,e)
    t=np.linspace(0,1,19)
    radius=r['r']*1.75*max_scale*(.196+.804*np.sin(np.pi*t)**1.39)
    # A circumscribed regular polygon contains a disk at arbitrary axial
    # roll. Its affine image contains the oriented ellipse at every station.
    n=48
    phi=np.arange(n)*2*np.pi/n
    ring=(np.cos(phi[:,None])*minor*cut['ratio']+np.sin(phi[:,None])*major*cut['breadth'])/np.cos(np.pi/n)
    # Each ring is homothetic in the two transverse coordinates. The
    # convex hull of its smallest and largest size bounds biased sections
    # even if a translated disk no longer contains the nominal axis.
    indices=np.arange(19.)
    bias=cut['bias']*np.minimum(1.,np.minimum(indices/cut['fadeIn'],(18-indices)/cut['fadeOut']))
    center=a+t[:,None,None]*d
    profile=ring+bias[:,None,None]*minor
    top=center+radius[:,None,None]*profile
    low=center+radius[:,None,None]*profile*(.8/max_scale)
    assert np.linalg.norm(profile,axis=2).max()<1.006
    # The origin ring of Triceps is deliberately seated in the humerus.
    # Measure after its short attachment collar has left the bone.
    first=1 if r['name'].startswith('Triceps.') else 0
    return np.concatenate([top,low],axis=1),max_scale,first


def separation(vertices,p,f,threshold=1.):
    # Every hull plane is a candidate separating plane. This is a sufficient
    # test. Any failure needs separate inspection and is not by itself a hit.
    h=ConvexHull(vertices)
    normals=h.equations[:,:3]
    assert np.abs(np.linalg.norm(normals,axis=1)-1.).max()<1.e-7
    P=p[f]
    bound=vertices.min(axis=0)-threshold,vertices.max(axis=0)+threshold
    ids=np.where(np.all((P.max(axis=1)>=bound[0])&(P.min(axis=1)<=bound[1]),axis=1))[0]
    proof=threshold
    worst=None
    for start in range(0,len(ids),160):
        ind=ids[start:start+160]
        a=P[ind]@normals.T+h.equations[:,3]
        gap=a.min(axis=1).max(axis=1)
        if gap.min()<proof:
            i=gap.argmin()
            proof=float(gap[i])
            worst=int(ind[i])
    return dict(triangles=len(f),planes=len(normals),near=len(ids),
                lowerBoundMM=round(proof-1.e-6,7),witness=worst)


def pieces(v,start,p,f):
    clips=[]
    for j in range(start,18,4):
        end=min(j+4,18)
        note=separation(v[j:end+1].reshape(-1,3),p,f)
        clips.append(dict(first=j,last=end,**note))
    return dict(lowerBoundMM=min(m['lowerBoundMM'] for m in clips),intervals=clips)


def check(src,paths):
    read=lambda p: json.loads(p.read_bytes())
    bones={d['name']:(np.asarray(d['points'])*1.75,np.asarray(d['faces'])) for d in read(src/'bones.json')}
    routes=[r for r in read(paths) if r.get('section')]
    report=[]
    for rec in routes:
        v,cap,first=envelope(rec)
        key=rec['name']
        p,f=bones['Humerus'+key[-2:]]
        row=dict(name=key,maxScale=cap,section=rec['section'],native=pieces(v,first,p,f))
        if key.endswith('.R'):
            p,f=bones['Humerus.L']
            row['visual']=pieces(v,first,p*[-1,1,1],f)
        print(key,'max scale',round(cap,6),'minimum clearance',
              row['native']['lowerBoundMM'],row.get('visual',{}).get('lowerBoundMM',''),flush=True)
        report.append(row)
    assert len(report)>=4 and len(report)%2==0
    return report


if __name__=='__main__':
    report=check(*map(Path,sys.argv[1:3]))
    with Path(sys.argv[3]).open('x') as out:json.dump(report,out,indent=2,allow_nan=False)
    assert all(v['lowerBoundMM']>.1 for rec in report for k,v in rec.items() if k in ('native','visual'))
