"""Convert joint rotations to and from the puppet's ordered axes."""
from pathlib import Path
import numpy as np,sys,json
from math import degrees,radians,sin,cos,atan2,asin
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source'))
from axes import evaluate,rotation,unit

def load(actor='Alice',version='07'):
    d=json.loads((ROOT/(actor+'.json')).read_text(encoding='utf-8'))
    joint={name:(p,np.asarray(h),np.asarray(t)) for name,(p,h,t) in d['joints'].items()}
    return joint,d['controls'],d

def triad(ch):
    u=unit(ch[0][1])
    v=unit(ch[1][1]) if len(ch)>1 else np.eye(3)[np.argmin(abs(u))]
    w=unit(np.cross(u,v))
    return np.stack((u,np.cross(w,u),w),1)

def thumb_angles(R,ch):
    """Factor R around curl, opposition and the fitted oblique roll axis."""
    u,v,w=[unit(c[1]) for c in ch]
    # The last rotation leaves w unchanged. The first preserves its component
    # on u. Solve that one scalar equation for the middle angle first.
    dest=R@w
    offset=(u@v)*(v@w)
    co=u@w-offset
    si=u@np.cross(v,w)
    magnitude=np.hypot(co,si)
    if magnitude<1.e-10:raise ValueError('Coincident axes')
    x=(u@dest-offset)/magnitude
    if abs(x)>1.+1.e-7:raise ValueError('Unreachable thumb orientation')
    phase=atan2(si,co)
    step=np.arccos(np.clip(x,-1.,1.))
    solutions=[]
    for mid in (phase-step,phase+step):
        b=degrees(atan2(sin(mid),cos(mid)))
        mat=rotation(v,b)
        first=mat@w
        a=degrees(atan2(u@np.cross(first,dest),first@dest-(u@first)*(u@dest)))
        remaining=mat.T@rotation(u,-a)@R
        c=degrees(atan2(w@np.array([remaining[2,1]-remaining[1,2],
                                   remaining[0,2]-remaining[2,0],
                                   remaining[1,0]-remaining[0,1]]),
                        np.trace(remaining)-1))
        solutions.append(np.array([a,b,c]))
    # At a singular posture more than one triplet can describe the rotation.
    # Prefer a reachable solution inside the authored control limits.
    return min(solutions,key=lambda s:(round(float(np.linalg.norm(limit(s,ch)-s)),8),abs(s[1])))

def angles(R,ch):
    """Recover rotations in the authored order, including a fitted thumb axis."""
    basis=triad(ch)
    if len(ch)==3 and abs(unit(ch[2][1])@basis[:,2])<1.-1.e-10:
        return thumb_angles(R,ch)
    m=basis.T@R@basis
    sy=np.clip(m[0,2],-1.,1.)
    a,b,c=atan2(-m[1,2],m[2,2]),asin(sy),atan2(-m[0,1],m[0,0])
    if np.hypot(m[1,2],m[2,2])<1.e-9:a,c=atan2(m[2,1],m[1,1]),0
    if len(ch)>2 and np.dot(ch[2][1],basis[:,2])<0:c=-c
    return np.degrees([a,b,c])[:len(ch)]

def limit(v,ch):return np.array([np.clip(a,low,high) for a,(_,_,low,high) in zip(v,ch)])
def unpack(v,ch):
    R=np.eye(3)
    for a,c in zip(v,ch):R=R@rotation(c[1],a)
    return R
def turn_error(first,second):
    return degrees(np.arccos(np.clip(.5*(np.trace(first.T@second)-1),-1,1)))
