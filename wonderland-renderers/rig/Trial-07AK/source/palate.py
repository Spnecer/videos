"""A folded cheek lining between a rigid skull and a rigid chin.

Cross sections use the jaw hinge at the origin. The leading surface faces
the teeth, the outside rolls under the near cheek. The upper and lower
rings are sewn inside the corresponding parts. Only the lining stretches.
"""
import numpy as np
from math import tau

def pattern(rows=11,n=64):
    t=np.arange(n)*tau/n
    # Clamp the centre of the seam to the mirror plane.
    a,b=np.sin(t),np.cos(t)
    a[np.abs(a)<1.e-10]=0
    q=np.linspace(0,1,rows)[:,None]
    root=a**2
    roll=np.sin(np.pi*q)
    # From the back of the mouth at the centre to a folded lip at
    # either corner. The two sides of the U form a closed section.
    x=17.87*a*(1.+.026*roll)
    f=40.37+19.18*root**2*(3.-2.*root)+4.12*b
    f=f-1.6*roll*(1.-root)+.65*root*roll
    upper=3.92+5.33*(1.-root)
    lower=29.59-7.75*root**2+3.46*root*(1.-root)
    drop=(1.-q)*upper+q*lower
    weights=.816*q+.184*q*q*(3.-2*q)+0.*a
    return np.stack((x,f,drop),axis=-1),weights

def add(mouth,origin,outside,lining):
    first=len(mouth.v)
    pts,w=pattern()
    rows,n=w.shape
    p=pts*np.array([1.,1.,-1.])+np.array([0.,0.,origin])
    base=np.arange(n*rows).reshape(rows,n)
    i=base[:-1]
    j=np.roll(i,-1,axis=1)
    faces=np.stack([i,j,j+n,i+n],axis=-1).reshape(-1,4).tolist()
    # Close both turned edges in short sections. A single fan would
    # bridge the two cheeks and cut across the palate.
    for ring in [base[0],base[-1]]:
        for i in range(-n//4,n//4):
            loop=[ring[j%n].item() for j in (i,i+1,n//2-i-1,n//2-i)]
            faces.append(list(dict.fromkeys(loop)))
    mouth.add(p.reshape(-1,3),faces,lining)
    if outside not in mouth.slots:mouth.slots.append(outside)
    start=len(mouth.m)-len(faces)
    for k in range((rows-1)*n):
        if np.cos((k%n+.5)*tau/n)<.42:mouth.m[start+k]=mouth.slots.index(outside)
    for k in range(n):mouth.m[-1-k]=mouth.slots.index(outside)
    mouth.pull=np.r_[np.zeros(first),w.ravel()]
    assert len(mouth.pull)==len(mouth.v)
