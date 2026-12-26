"""Spherical eyelid shells fit the actual eye centres and have separate hinges."""
from forms import *
from math import asin,atan2

def lids(a,s,skin,crease,lash):
    rabbit=a.rabbit
    origin=a.spec[pair('Eye',s)][1]
    eye_radius=11.14 if rabbit else 14.27
    half=10.14 if rabbit else 10.89
    room=(8.68,7.77) if rabbit else (7.919,7.594)
    for i,upper in enumerate((True,False)):
        name='UpperLid' if upper else 'LowerLid'
        lid=a.piece(pair('Upper eyelid' if upper else 'Lower eyelid',s),'Body',pair(name,s),'Eyes')
        side=1 if upper else -1
        radius=eye_radius+(.779 if upper else .516)
        def edge(v,j=0,delta=0):
            x=half*v
            width=sqrt(radius*radius-x*x)
            z=side*room[i]*sqrt(max(0,1-v*v))-(.56 if rabbit else (1.36 if upper else -.209))*v*v
            ang=asin(max(-.999,min(.999,z/width)))
            theta=ang+j*(side*(2.45 if rabbit else 1.724)-ang)
            result=origin+np.array([s*x,(width+delta)*cos(theta),(width+delta)*sin(theta)])
            return result
        r=np.sin(np.linspace(-pi/2,pi/2,55))
        lid.surface([[edge(t,j) for t in r] for j in np.linspace(0,1,18)],skin,around=False)
        def taper(t):return .21+.79*(1-t*t)**.44
        lid.tube([edge(t,0,.026) for t in r],[taper(t)*(.792 if upper else .43) for t in r],skin,n=8)
        if not upper and not rabbit:
            lid.tube([edge(t,-.003,.39) for t in r],[.296*taper(t) for t in r],crease,n=7)
        if upper:
            lid.tube([edge(t,-.017,.599) for t in r],[(.698 if rabbit else 1.073*(1.+.136*t))*taper(t) for t in r],lash,n=8)
            for t in np.linspace(-.75,.955,19):
                base=edge(t,-.009,.423)
                length=3.12+1.66*t if rabbit else 3.17+1.89*t
                lid.tube([base,base+[s*t*.37,.7,-.11],base+[s*t*1.23,length,.63+.45*t]],([.216,.143,.011] if rabbit else [.247,.174,.009]),lash,n=5)
        if not rabbit:
            # Turn the eyelid at each canthus into the socket. Join the
            # straight side to the curved face with a short rolled edge.
            for k in (-1,1):
                lid.surface([[edge(k,q)+np.array([k*s*1.76*sin(v*1.38),-(2.93 if upper and k==1 else 2.71)*v,0])
                              for q in np.linspace(0,1,18)] for v in np.linspace(0,1,7)],skin,around=False)
            from blink import fit_blink
            fit_blink(lid,origin,r,upper,room[i],radius,half)
        if rabbit:
            # Continue each lid around both corners on its own sphere.
            # The last ring tucks inside the face throughout the blink.
            start=np.arccos(half/radius)
            rim=asin(-.56/sqrt(radius*radius-half*half))
            def corner(k,v,q):
                if v==0:return edge(k,q)
                t=start*(1-v)+np.radians(3.5)*v
                a=rim+side*np.radians(34 if upper else 44)*v**.84
                theta=a*(1-q)+side*2.45*q
                w=radius*sin(t)
                return origin+np.array([k*s*radius*cos(t),w*cos(theta),w*sin(theta)])
            # Match all 18 samples of the adjacent spherical shell.
            for k in (-1,1):
                lid.surface([[corner(k,v,q) for q in np.linspace(0,1,18)]
                             for v in np.linspace(0,1,6)],skin,around=False)
