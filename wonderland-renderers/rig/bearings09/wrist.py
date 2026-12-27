"""Concentric wrist seats on the two forearms.

The cup belongs to Radius, and a narrow pin joins the bearing ball to the
lunate. All lengths are in millimetres. Neither parent nor axis
changes relative to the fifth study. The small socket is intended for the
animated puppet, without assumptions about materials or fabrication.
"""
import math
BALL=1.485
INNER=1.555
OUTER=1.79
STEM=.26
APERTURE=70.
SHAFT_LENGTH=3.
BRACE_LENGTH=7.70
BRACE_SHIFT=3.10


def single(shape):
    assert not shape.isNull() and shape.isValid() and len(shape.Solids)==1
    s=shape.Solids[0]
    if s.Volume<0:s.reverse()
    assert s.Volume>0
    return s


def margins():
    # The two rotation axes are perpendicular in the neutral frame.
    bound=math.degrees(math.acos(math.cos(math.radians(55))*math.cos(math.radians(23))))
    return dict(maxTilt=bound,stemClearanceMM=INNER*math.sin(math.radians(APERTURE-bound))-STEM,
                radialClearanceMM=INNER-BALL,retentionMM=BALL-INNER*math.sin(math.radians(APERTURE)))


def parts(Part,center,direction,forward):
    d=direction*1.
    d.normalize()
    f=forward*1.
    f.normalize()
    assert abs(d.dot(f))<1.e-10
    assert min(margins().values())>.01
    sphere=lambda r:Part.makeSphere(r,center,d)
    # The retainer is formed from two concentric spheres. Trim it in a
    # radial cone, so the mouth has no sharp axial shoulder for the pin.
    h=OUTER+.6
    cone=Part.makeCone(0.,h*math.tan(math.radians(APERTURE)),h,center,d)
    seat=single(sphere(OUTER).cut(cone).cut(sphere(INNER)))
    brace=-d*BRACE_LENGTH+f*BRACE_SHIFT
    length=brace.Length
    b=brace*(1./length)
    foot=Part.makeCone(.45,.62,length-1.6,center+b*1.6,b)
    cup=single(seat.fuse(foot))
    stem=Part.makeCylinder(STEM,SHAFT_LENGTH-1.25,center+d*1.25,d)
    pin=single(sphere(BALL).fuse(stem))
    return cup,pin


def extend(base,extra):
    if base.Volume<0:base.reverse()
    joint=single(base.fuse(extra))
    assert base.Volume<joint.Volume<base.Volume+extra.Volume-.0002
    return joint
