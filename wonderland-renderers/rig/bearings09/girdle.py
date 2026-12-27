"""Two connected collarbones for the articulated study.

The inner bearing has a narrow circular mouth and follows the original two
command axes.  The outer pivot is a one-axis journal with a retaining ridge.
Both ridges and sleeves are rotationally symmetric. Dimensions in millimetres.
"""
import math
from wrist import single,extend

BALL=2.85
BORE=3.08
OUTER=3.64
OPEN=50.
POST=1.05
PIVOT=1.15
SLEEVE=2.45
PLAY=.20
RIDGE=1.73
AXIAL_PLAY=.17
CUP_STEM=1.1
BRIDGE=1.30


def frame(vector,side):
    def p(x,y,z):return vector([x*side,-z,y])
    centre=p(10.5,1102.5,0.)
    foot=p(20.5,1107.,29.3)
    inward=foot-centre
    inward=inward*(1./inward.Length)
    def axle(z):return p(61.25,1097.25,z)
    return centre,inward,foot,axle,p(59.84,1106.14,7.)


def rod(part,a,b,radius):
    axis=b-a
    return part.makeCylinder(radius,axis.Length,a,axis*(1./axis.Length))


def join(first,second):
    # Reject touching shells, nested solids, inverted solids or extra slivers.
    total=single(first.fuse(second))
    assert max(first.Volume,second.Volume)<total.Volume<first.Volume+second.Volume-.0002
    return total


def cup(part,p,n):
    h=OUTER+.6
    mouth=part.makeCone(0.,h*math.tan(math.radians(OPEN)),h,p,n)
    seat=single(part.makeSphere(OUTER,p,n).cut(mouth).cut(part.makeSphere(BORE,p,n)))
    assert abs(seat.Volume-2.*math.pi/3.*(1+math.cos(math.radians(OPEN)))*(OUTER**3-BORE**3))<1e-4
    return seat


def sternum(part,vector,base):
    # Continuous Y on the Chest frame. Both seats open towards the
    # anterior ends of the collarbones.
    junction=vector([0,5.,1094.])
    anchor=vector([0,-40.,1090.])
    fork=join(part.makeSphere(BRIDGE,junction),rod(part,junction,anchor,BRIDGE))
    for sign in (-1,1):
        p,n,_,_,_=frame(vector,sign)
        branch=rod(part,junction,p-n*3.4,CUP_STEM)
        # Trim the oblique foot before the union so it never intrudes
        # into the cup while still keeping a .34 mm overlap in the wall.
        branch=single(branch.cut(part.makeSphere(3.30,p,n)))
        fork=join(fork,branch)
        fork=join(fork,cup(part,p,n))
    return extend(base,fork)


def clavicle(part,vector,sign,base):
    p,n,k,a,foot=frame(vector,sign)
    medial=join(part.makeSphere(BALL,p,n),rod(part,p+n*1.9,k,POST))
    body=extend(base,medial)
    # A coaxial ridge is caught inside a recess in the blade.
    pin=join(rod(part,a(-13.5),a(7.),PIVOT),rod(part,a(-12.),a(-11.),RIDGE))
    pin=join(pin,part.makeSphere(PIVOT,a(7.)))
    pin=join(pin,rod(part,a(7.),foot,PIVOT))
    return extend(body,pin)


def sleeve(part,vector,sign,base):
    a=frame(vector,sign)[3]
    b=extend(base,rod(part,a(-14.6),a(-3.),SLEEVE))
    channel=rod(part,a(-13.8),a(-2.5),PIVOT+PLAY)
    groove=rod(part,a(-12.-AXIAL_PLAY),a(-11.+AXIAL_PLAY),RIDGE+PLAY)
    cut=single(b.cut(join(channel,groove)))
    assert 0<cut.Volume<b.Volume
    return cut
