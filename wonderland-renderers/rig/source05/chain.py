"""A tension-limited, circular suspension between two moving eyelets.

The chord distance between adjacent centres, rather than the length of the
smooth arc, determines the pitch. Everything below works in the Root frame.
"""
import numpy as np
from math import sin,cos,pi,sqrt
from axes import rotation,unit

def suspension(p):
    grip=p.wrist+16.3*p.down+[0,1.91,0]-4.1*p.out
    return dict(pitch=5.84,intervals=40,fall=[.10,.44,-1.],
                grip=grip.tolist(),pivot=(grip-[0,0,73]).tolist(),
                start=['Pelvis',[19.,82.,272.]],end=['Watch',(grip-[0,0,110]).tolist()])

def arc_angle(n,d):
    d=min(.99999,d)
    a=sqrt(1-d)*(pi+(sqrt(6)-pi)*d)
    for _ in range(4):
        a-=(sin(a)-n*d*sin(a/n))/(cos(a)-d*cos(a/n))
    return a

def solve(spec,mat):
    root=mat['Root']
    def eyelet(ref):
        key,pt=ref
        m=mat[key]
        return root[:3,:3].T@(m[:3,:3]@pt+m[:3,3]-root[:3,3])
    start=eyelet(spec['start'])
    span=eyelet(spec['end'])-start
    dist=np.linalg.norm(span)
    x=unit(span) if dist>1.e-6 else np.array([1.,0,0])
    cross=np.cross(x,spec['fall'])
    if np.linalg.norm(cross)<1.e-8:cross=np.cross(x,[1.,0,0])
    y=unit(cross)
    basis=np.stack((x,y,np.cross(x,y)),axis=1)
    n=spec['intervals']
    alpha=arc_angle(n,dist/(n*spec['pitch']))
    radius=dist*.5/sin(alpha) if dist>1.e-6 else spec['pitch']*.5/sin(alpha/n)
    solution=[]
    for i in range(1,n):
        phi=(2*i/n-1)*alpha
        point=start+basis@[dist*.5+radius*sin(phi),0,-radius*(cos(phi)-cos(alpha))]
        matrix=basis@rotation((0,1,0),-phi*180/pi)
        solution.append((point,matrix))
    return solution
