"""A socket fixed to each shoulder blade for study 08.

The inner surface is concentric with the shoulder pivot. The short stay
ends inside the scapula and is part of the same single solid.
"""
import math
from wrist import single

INNER=12.50
OUTER=13.10
ANGLE=13.
START=12.8
END=20.37
STAY=1.


def direction(vector,side):
    # glTF [right,up,toward] -> FreeCAD [right,away,up].
    n=vector([-side*15.9538,11.9256,4.2643])
    return n*(1./n.Length)


def piece(Part,center,n,inner=INNER):
    assert abs(n.Length-1)<1.e-9
    r=math.radians(ANGLE)
    reach=OUTER+.75
    cone=Part.makeCone(0.,reach*math.tan(r),reach,center,n)
    def sphere(b):return Part.makeSphere(b,center,n)
    shell=single(sphere(OUTER).common(cone).cut(sphere(inner)))
    analytic=(2*math.pi/3)*(1.-math.cos(r))*(OUTER**3-inner**3)
    assert abs(shell.Volume-analytic)<1.e-5,(shell.Volume,analytic)
    brace=Part.makeCylinder(STAY,END-START,center+n*START,n)
    total=single(shell.fuse(brace))
    assert 0.1<shell.Volume+brace.Volume-total.Volume<1.6
    return total


def extend(blade,seat):
    if blade.Volume<0:blade.reverse()
    embedded=blade.common(seat)
    exposed=seat.cut(blade)
    assert embedded.isValid() and exposed.isValid()
    assert len(embedded.Solids)==len(exposed.Solids)==1
    assert min(embedded.Volume,exposed.Volume)>.1
    assert abs(embedded.Volume+exposed.Volume-seat.Volume)<.05
    joint=single(blade.fuse(seat))
    assert joint.isClosed()
    assert abs(joint.Area+embedded.Area-blade.Area-seat.Area)<.08
    return joint
