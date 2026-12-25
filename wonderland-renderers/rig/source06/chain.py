"""A chain with a linear take-up guide sewn into the waistcoat.

The chord distance between adjacent centres, rather than the length of the
smooth arc, determines the pitch. Everything below works in the Root frame.
"""
import numpy as np
from math import sin,cos,pi,sqrt,acos
from axes import rotation,unit

def suspension(p):
    grip=p.wrist+16.3*p.down+[0,1.91,0]-4.1*p.out
    return dict(pitch=5.84,intervals=40,fall=[.0,.585,-1.],
                takeup=dict(maximum=19.,slack=14.4),
                grip=grip.tolist(),pivot=(grip-[0,0,73]).tolist(),
                start=['Pelvis',[1.87,81.1,279.]],end=['Watch',(grip-[0,0,110]).tolist()])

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
    # Dragging the hand pays out the weight hidden in the lining. The
    # free arc can have a non-integer number of pitches. One link at the
    # mouth of the guide eases from the straight run to the arc.
    h=spec['pitch'];feed=spec['takeup']
    tucked=np.clip(n-feed['slack']-dist/h,0.,feed['maximum'])
    free=n-tucked
    alpha=arc_angle(free,dist/(free*h))
    radius=dist*.5/sin(alpha) if dist>1.e-6 else h*.5/sin(alpha/free)
    j=int(np.floor(tucked))
    t=tucked-j
    delta=-acos(float(np.clip(x@unit(spec['fall']),-1.,1.)))
    def at(i):return alpha*(2*(i-tucked)/free-1)
    def arc(v):return np.array([dist*.5+radius*sin(v),0.,-radius*(cos(v)-cos(alpha))])
    def step(v):return h*np.array([cos(v),0.,sin(v)])
    transition=at(j+1)-alpha/free
    pt=arc(at(j+1))-step(transition+t*(delta-transition))
    solution=[]
    for i in [*range(1,n),0]:
        if i<=j:
            p=pt+(i-j)*step(delta)
            phi=delta if i<j else at(j)+t*(delta-at(j))
        else:
            phi=at(i)
            p=arc(phi)
        point=start+basis@p
        matrix=basis@rotation((0,1,0),-phi*180/pi)
        solution.append((point,matrix))
    return solution
