"""Neutral elliptical sections of rigidly guided upper-arm muscle spans.

Both anchors are on the same humerus frame. Local +X is the thinner
direction of the ellipse, local +Y follows the span. Mirror the axis before
posing. The same whole-path width response is then applied on both axes.
"""
from math import sin,cos,radians
import numpy as np


SECTIONS={
    # Orientation in the local cross-section plane, minor / major radius
    'Anterior deltoid':(45,.36,1.,0.,1,1),
    'Posterior deltoid':(155,.48,1.,0.,1,1),
    'Biceps':(18,.39,.75,.44,3,2),
    'Brachialis':(-42,.35,.64,.31,3,3),
    'Triceps':(-164,.36,.73,.515,1,2),
}


def fitted_section(name,record,side):
    if name not in SECTIONS:return
    i=record['belly']
    (a,start),(b,end)=record['anchors'][i:i+2]
    assert a==b and a.startswith('UpperArm.')
    mirror=np.array([-side,1.,1.])
    y=mirror*(np.asarray(end)-start)
    y/=np.linalg.norm(y)
    x=np.cross(y,[0.,0.,1.])
    x/=np.linalg.norm(x)
    z=np.cross(x,y)
    angle,ratio,breadth,bias,begin,end=SECTIONS[name]
    v=mirror*(cos(radians(angle))*x+sin(radians(angle))*z)
    record['section']=dict(axis=v.round(10).tolist(),ratio=ratio,breadth=breadth,
                           bias=bias,fadeIn=begin,fadeOut=end)


def ring(cut,j,theta):
    # Bring the centre back to the tendon seats as the ends narrow.
    offset=cut['bias']*min(1.,j/cut['fadeIn'],(18-j)/cut['fadeOut'])
    return (offset+cut['ratio']*cos(theta),cut['breadth']*sin(theta))


def basis(cut,delta,transform):
    # 'transform' sends design-space directions to the target's coordinates.
    # Rebuild a right-handed transverse frame, including after reflections.
    axis=np.asarray(transform(cut['axis']),float)
    y=np.asarray(delta,float)
    y=y/np.linalg.norm(y)
    z=np.cross(axis,y)
    z/=np.linalg.norm(z)
    x=np.cross(y,z)
    return np.column_stack((x,y,z))
