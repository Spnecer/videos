"""An elbow bearing on the existing fold axis.

A bushing and its brace are fused to the humerus. The pivot, shoulders and
other brace are part of the ulna. Local coordinates in mm use the lateral,
distal and anterior directions in the reference pose on either arm.
"""
from wrist import single

OUTER=1.80
BORE=1.21
SHAFT=1.04
COLLAR=1.49
CAP=.48
X0=-.8
X1=1.2
GAP=.16
ARM_STAY=.72
ELBOW_STAY=.82
AXLE_END=-5.95


def extend(base,extra):
    if base.Volume<0:base.reverse()
    # Trimming a long spline changes the accuracy of the kernel's default
    # volume quadrature. Measure the overlap and gain on the small feature.
    embedded=base.common(extra)
    added=extra.cut(base)
    assert added.isValid() and embedded.isValid()
    assert len(added.Solids)==len(embedded.Solids)==1
    assert min(embedded.Volume,added.Volume)>.05
    assert abs(embedded.Volume+added.Volume-extra.Volume)<.025
    result=single(base.fuse(extra))
    # No open rim or detached solids, and no loss of either input surface.
    assert result.isClosed()
    assert abs(result.Area+embedded.Area-base.Area-extra.Area)<.05
    return result


def margins():
    return dict(radialMM=BORE-SHAFT,axialMM=GAP,retentionMM=COLLAR-BORE,wallMM=OUTER-BORE)


def parts(Part,center,out,down,forward):
    o=out*1.
    d=down*1.
    f=forward*1.
    for u in (o,d,f):u.normalize()
    assert max(abs(o.dot(d)),abs(o.dot(f)),abs(f.dot(d)))<1.e-6
    assert min(margins().values())>.15
    def point(x,t=0.,a=0.):return center+o*x+d*t+f*a
    def axial(r,x,y):return Part.makeCylinder(r,y-x,point(x),o)
    def stay(r,u,v):
        b=v-u
        return Part.makeCylinder(r,b.Length,u,b*(1./b.Length))
    # A saddle on the posterior humeral surface meets an annular barrel.
    # The foot of the stay remains outside the bore.
    lower=point(.2,-1.45,-.634)
    upper=point(.2,-16.,-7.)
    assert (lower-point(.2)).Length>BORE+.3
    barrel=axial(OUTER,X0,X1).cut(axial(BORE,X0-.5,X1+.5))
    cuff=single(barrel.fuse(stay(ARM_STAY,lower,upper)))
    # A shoulder each side of the barrel prevents axial separation.
    post=axial(SHAFT,AXLE_END,X1+GAP+.35)
    post=single(post.fuse(axial(COLLAR,X0-GAP-CAP,X0-GAP)))
    post=single(post.fuse(axial(COLLAR,X1+GAP,X1+GAP+CAP)))
    base=point(-5.5,6.338,-5.438)
    post=single(post.fuse(stay(ELBOW_STAY,point(-5.5),base)))
    return cuff,post
