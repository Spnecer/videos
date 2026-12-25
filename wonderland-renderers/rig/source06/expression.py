"""Spherical eyelid shells fit the actual eye centres and have separate hinges."""
from forms import *
from math import asin,atan2

def lids(a,s,skin,crease,lash):
    rabbit=a.rabbit
    origin=a.spec[pair('Eye',s)][1]
    eye_radius=11.14 if rabbit else 14.27
    half=10.14 if rabbit else 11.46
    room=(8.68,7.77) if rabbit else (7.78,7.77)
    for i,upper in enumerate((True,False)):
        name='UpperLid' if upper else 'LowerLid'
        lid=a.piece(pair('Upper eyelid' if upper else 'Lower eyelid',s),'Body',pair(name,s),'Eyes')
        side=1 if upper else -1
        radius=eye_radius+(.779 if upper else .516)
        def edge(v,j=0,delta=0):
            x=half*v
            width=sqrt(radius*radius-x*x)
            z=side*room[i]*sqrt(max(0,1-v*v))-(.56 if rabbit else (1.29 if upper else .17))*v*v
            ang=asin(max(-.999,min(.999,z/width)))
            theta=ang+j*(side*(2.45 if rabbit else 1.724)-ang)
            result=origin+np.array([s*x,(width+delta)*cos(theta),(width+delta)*sin(theta)])
            return result
        r=np.sin(np.linspace(-pi/2,pi/2,55))
        lid.surface([[edge(t,j) for t in r] for j in np.linspace(0,1,18)],skin,around=False)
        def taper(t):return .21+.79*(1-t*t)**.44
        lid.tube([edge(t,0,.026) for t in r],[taper(t)*(.818 if upper else .46) for t in r],skin,n=8)
        if upper:
            lid.tube([edge(t,-.017,.599) for t in r],[(.658 if rabbit else .676)*taper(t) for t in r],lash,n=8)
            for t in np.linspace(-.75,.955,19):
                base=edge(t,-.009,.423)
                length=2.36+1.54*t
                lid.tube([base,base+[s*t*.37,.7,-.11],base+[s*t*1.23,length,.63+.45*t]],[.172,.098,.007],lash,n=5)
        if rabbit:
            # Close the two side panels of the deeper rabbit orbit.
            for k in (-1,1):
                lid.surface([[edge(k*(1-.025*v),q)+np.array([k*s*2.7*v,-5.7*v,0]) for q in np.linspace(0,1,22)]
                             for v in np.linspace(0,1,5)],skin,around=False)
