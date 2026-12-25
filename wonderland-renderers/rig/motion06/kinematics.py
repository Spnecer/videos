"""Convert orthonormal joint rotations to and from the puppet's ordered axes."""
from pathlib import Path
import numpy as np,sys,json
from math import degrees,radians,sin,cos,atan2,asin
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source06'))
from axes import evaluate,rotation,unit

def load(actor='Alice',version='06'):
    d=json.loads((ROOT/('Tailored-'+version)/(actor+'.json')).read_text(encoding='utf-8'))
    joint={name:(p,np.asarray(h),np.asarray(t)) for name,(p,h,t) in d['joints'].items()}
    return joint,d['controls'],d

def triad(ch):
    u=unit(ch[0][1])
    v=unit(ch[1][1]) if len(ch)>1 else np.eye(3)[np.argmin(abs(u))]
    w=unit(np.cross(u,v))
    return np.stack((u,np.cross(w,u),w),1)

def angles(R,ch):
    """Inversion of Rx(a) Ry(b) Rz(c), with z signed by the channel."""
    basis=triad(ch)
    m=basis.T@R@basis
    sy=np.clip(m[0,2],-1.,1.)
    a,b,c=atan2(-m[1,2],m[2,2]),asin(sy),atan2(-m[0,1],m[0,0])
    if abs(sy)>.9999999:a,c=atan2(m[2,1],m[1,1]),0
    if len(ch)>2 and np.dot(ch[2][1],basis[:,2])<0:c=-c
    return np.degrees([a,b,c])[:len(ch)]

def limit(v,ch):return np.array([np.clip(a,low,high) for a,(_,_,low,high) in zip(v,ch)])
def unpack(v,ch):
    R=np.eye(3)
    for a,c in zip(v,ch):R=R@rotation(c[1],a)
    return R
def turn_error(first,second):
    return degrees(np.arccos(np.clip(.5*(np.trace(first.T@second)-1),-1,1)))
if __name__=='__main__':
    rng=np.random.default_rng(53);errors=[]
    for actor in ['Alice','Rabbit']:
        j,c,data=load(actor)
        for key,ch in c.items():
            for n in range(50):
                v=[rng.uniform(max(-79,q[2]),min(79,q[3])) for q in ch]
                r=unpack(v,ch);x=angles(r,ch)
                errors.append(turn_error(r,unpack(x,ch)))
    print(len(errors),'channel rotation checks. Worst error in degrees',max(errors))
    assert max(errors)<.00001
