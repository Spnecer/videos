"""Concentric rotating upper arm with a tangent collar.

All sizes in millimetres. Keep the existing shaft from just below the neck
through to the elbow, including its non-circular sections and distal pivot.
"""
import math
from wrist import single

BALL=10.20
CLEARANCE=.26
SEAT=BALL+CLEARANCE
T=10.3
R=8.
FLARE=.70


def profile():
    # The small circle of the throat is externally tangent to the head,
    # and internally tangent to the cone that meets the shaft.
    distance=math.hypot(T,R)
    fillet=distance-BALL
    first=T*BALL/distance,R*BALL/distance
    second=T+FLARE*fillet/math.hypot(1,FLARE),R-fillet/math.hypot(1,FLARE)
    return first,(T,R-fillet),second


def shape(part,raw,p,down,forward):
    d=down*(1./down.Length)
    f=forward*(1./forward.Length)
    assert abs(d.dot(f))<1.e-10
    def a(t,r):return p+d*t+f*r
    join,base,(t1,r1)=profile()
    top=a(-BALL,0.)
    foot=a(t1,0.)
    edge=a(t1,r1)
    section=part.Wire([part.Arc(top,a(0.,BALL),a(*join)).toShape(),
                       part.Arc(a(*join),a(*base),edge).toShape(),
                       part.makeLine(edge,foot),part.makeLine(foot,top)])
    head=single(part.Face(section).revolve(p,d,360.))
    # Initially the whole cone is within the old arm. Further down, the
    # arm is entirely within the cone and preserves its original surface.
    mask=part.makeCone(r1,r1+230.*FLARE,230.,foot,d)
    if raw.Volume<0:raw.reverse()
    shaft=single(raw.common(mask))
    total=single(shaft.fuse(head))
    # The default CAD volume quadrature changes when a loft is split.
    # Check the topology of the join instead. Exactly the two circular
    # planar seams must disappear, with every other surface intact.
    assert abs(head.Area+shaft.Area-total.Area-2.*math.pi*r1*r1)<.0001
    assert len(head.Faces)+len(shaft.Faces)-len(total.Faces)==2
    assert abs(head.Volume+shaft.Volume-total.Volume)/total.Volume<.00025
    assert raw.Volume*.84<total.Volume<1.10*raw.Volume
    assert total.isClosed()
    return total
