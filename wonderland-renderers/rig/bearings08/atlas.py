"""Parts for the mechanical neck in study 05.

The atlas cup and occipital ball share the existing Head pivot. This is a
stylised puppet joint. It intentionally retains a single three-axis drive.
All coordinates passed into mm and loft are in rig units.
"""
PIVOT=(0.,0.,687.)
BALL=2.76
CUP=3.08
TOP=.50
CLEARANCE_MM=.10

def seat(Part,mm,M,loft):
    # The lowest face has a clear horizontal landing above the axis (C2).
    # At the rim this socket surrounds the ball from below the equator.
    shell=loft([([0.,y,z],a,b) for z,y,a,b in (
        (683.15,-2.25,4.52,4.13),(683.82,-1.69,5.02,4.33),
        (685.17,-.87,5.82,4.91),(686.55,-.33,5.61,4.87),
        (PIVOT[2]+TOP,0.,5.18,4.49))],axis=(0,0,1))
    if shell.Volume<0:shell.reverse()
    cup=shell.cut(Part.makeSphere(CUP*M,mm(PIVOT)))
    assert cup.isValid() and len(cup.Solids)==1 and 0<cup.Volume<shell.Volume
    return cup.Solids[0]

def head(Part,mm,M,loft,skull):
    # Join the socket end of the occipital to its posterior shell. The
    # narrow waist stays inside the cone left open by the lip of the cup.
    stem=loft([([0.,y,z],a,b) for z,y,a,b in (
        (688.54,0.,1.29,1.26),(689.75,0.,1.38,1.32),
        (693.25,-.04,1.78,1.69),(697.65,-.23,2.54,2.31),
        (702.81,-.83,3.54,3.16),(709.21,-1.94,4.37,3.94),
        (715.53,-4.47,5.32,4.58),(721.72,-9.41,6.69,5.59),
        (727.11,-15.86,7.99,6.89),(733.75,-21.08,8.67,7.33),
        (741.14,-23.18,9.25,7.52))],axis=(0,0,1))
    if stem.Volume<0:stem.reverse()
    # Relieve the stem just around the temporal sectors' lower edges.
    # Work in the skull frame, keeping the original loft and ball intact.
    from math import radians, sin
    bottom=760.-47.*sin(radians(49.))
    for sign in (-1,1):
        block=Part.makeBox(30*M,60*M,25*M,mm((-CLEARANCE_MM/M,30.,bottom-CLEARANCE_MM/M)))
        block.rotate(mm((0.,0.,0.)),mm((0.,0.,1.)),-90.+sign*45.625)
        block.translate(mm((0.,-3.,0.)))
        stem=stem.cut(block)
    ball=Part.makeSphere(BALL*M,mm(PIVOT))
    if skull.Volume<0:skull.reverse()
    occ=stem.fuse(ball).fuse(skull)
    assert occ.isValid() and len(occ.Solids)==1 and occ.Volume>skull.Volume
    return occ.Solids[0]

def sacral_cap(Part,vector,M,shape):
    # The original sacrum must still cut the unchanged L5. Trim the visible
    # solid after taking that copy. The mating plane can then be triangulated
    # independently by the two exports without overlapping the lumbar seat.
    plane=(515.-.496*8.15)*M-CLEARANCE_MM
    cap=Part.makeBox(160,160,45,vector((-80,-80,plane)))
    result=shape.cut(cap)
    assert result.isValid() and len(result.Solids)==1 and .999<result.Volume/shape.Volume<1
    return result.Solids[0]
