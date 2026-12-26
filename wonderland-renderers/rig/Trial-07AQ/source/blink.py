"""Two-joint eyelid fitting for Alice. Evaluate once in the unposed model."""
import numpy as np
from math import asin, radians, sin, sqrt

def fit_blink(lid, origin, r, upper, room, radius, half):
    side=1 if upper else -1
    endpoint=-1.36 if upper else .209
    full=radians(47.15 if upper else 19.61)
    limit=radians(49 if upper else 21)
    middle=asin(side*room/radius)-side*full
    corner=asin(endpoint/sqrt(radius*radius-half*half))
    p=np.asarray(lid.v,dtype=float)-origin
    weights=np.zeros(len(p))
    start=0

    def section(t,n,extra=0.,roll=False):
        nonlocal start
        # The lash, bead and corresponding lid column use the same material
        # coordinate. Keep a tube ring together even at its outermost tip.
        t=np.asarray(t)
        end=start+len(t)*n
        q=p[start:end].reshape(-1,n,3)
        if roll:
            center=q.mean(axis=1,keepdims=True)
            q[:]=center+.64*(q-center)
        z=side*room*np.sqrt(np.maximum(0.,1-t*t))+endpoint*t*t
        initial=np.arcsin(z/np.sqrt(radius*radius-(half*t)**2))
        closed=middle+(corner-middle)*np.abs(t)**2.35
        delta=np.clip(side*(initial-closed),0.,full)
        # Invert the angle of the chord between Head and the lid hinge.
        w=np.sin(delta)/(np.sin(delta)+np.sin(full-delta))
        w[np.abs(t)>=1.-1.e-9]=0.
        weights[start:end]=np.repeat(w,n)
        # Reserve radial clearance through the entire allowed hinge travel.
        shrink=np.sqrt(1-4*w*(1-w)*sin(limit/2)**2)
        u=np.clip((np.abs(t)-.72)/.23,0.,1.)
        keep=(14.98 if upper else 14.95)+extra-.35*u*u*(3-2*u)
        need=np.sqrt(np.maximum(0.,keep[:,None]**2-q[:,:,0]**2))
        width=np.linalg.norm(q[:,:,1:],axis=-1)*shrink[:,None]
        factor=np.maximum(1.,np.max(need/np.maximum(width,1.e-8),axis=1))
        q[:,:,1:]*=factor[:,None,None]
        start=end

    section(np.tile(r,18),1,.24 if upper else .13)
    section(r,8,roll=True)
    section(r,8 if upper else 7)
    if upper:
        section(np.linspace(-.75,.955,19),15)
    # Both return surfaces are seated on the head at every angle.
    assert len(p)-start==2*7*18
    lid.v=(p+origin).tolist()
    lid.blink_weights=weights
    lid.binding=('blink',lid.binding)
