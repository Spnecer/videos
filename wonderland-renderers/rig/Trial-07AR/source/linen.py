"""Individually cut 3D garments and footwear for the Wonderland portrait."""
import bpy
from math import sin,cos,tau,pi,sqrt,exp,radians,copysign
from mathutils import Vector

U=.00175
def P(x,y,d):
    return (U*(x-300), -U*d, U*(944-y))

def spline(points,k=3,loop=False):
    if k==1: return list(points)
    n=len(points)
    out=[]
    for i in range(n if loop else n-1):
        a,b,c,d=[points[j%n if loop else min(n-1,max(j,0))] for j in (i-1,i,i+1,i+2)]
        for j in range(k):
            t=j/k
            out.append(tuple(v+.5*t*(w-u+t*(2*u-5*v+4*w-r+t*(3*v-u-3*w+r))) for u,v,w,r in zip(a,b,c,d)))
    if not loop: out.append(points[-1])
    return out

def material(name,col,rough=.7,metal=0,weave=None,grain=0.,coat=0.):
    ma=bpy.data.materials.new('Alice | '+name)
    ma.diffuse_color=(*col,1)
    ma.metallic=metal
    ma.roughness=rough
    nodes=ma.node_tree.nodes
    link=ma.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=ma.diffuse_color
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Coat Weight'].default_value=coat
    if not weave and not grain:return ma
    def node(t,x,y):
        n=nodes.new('ShaderNode'+t)
        n.location=(x,y)
        return n
    def math(op,a,b,x,y):
        n=node('Math',x,y)
        n.operation=op
        for i,k in enumerate([a,b]):
            if isinstance(k,(int,float)):n.inputs[i].default_value=k
            else:link(k,n.inputs[i])
        return n.outputs[0]
    coord=node('TexCoord',-1670,-20)
    noise=node('TexNoise',-1150,-500)
    noise.inputs['Scale'].default_value=307 if weave else 620
    noise.inputs['Detail'].default_value=3.0
    noise.inputs['Roughness'].default_value=.68
    link(coord.outputs['Generated'],noise.inputs['Vector'])
    fac=noise.outputs['Fac']
    if weave:
        pitch,alt=weave
        tweed=name in ('Petrol Donegal tweed','Folded selvedge','Pressed tweed')
        # Two courses of slightly slanted yarn, marled fibres and granular highlights.
        rot=node('VectorRotate',-1400,300)
        rot.rotation_type='EULER_XYZ'
        rot.inputs['Rotation'].default_value=(.165,.137,.351) if tweed else (.08,.085,.25)
        link(coord.outputs['Generated'],rot.inputs['Vector'])
        wires=[]
        for i,axis in enumerate(('X','Z')):
            wave=node('TexWave',-1150,600-i*460)
            wave.bands_direction=axis
            wave.inputs['Scale'].default_value=tau*.1/(pitch*U)*[1.13,1.][i]
            wave.inputs['Distortion'].default_value=6.31 if tweed else 6.46
            wave.inputs['Detail'].default_value=2.
            wave.inputs['Detail Scale'].default_value=3.12 if tweed else 2.27
            link(rot.outputs['Vector'],wave.inputs['Vector'])
            wires.append(wave.outputs[0])
        a=math('MULTIPLY',*wires,-890,320)
        b=math('ADD',a,math('MULTIPLY',fac,1.84 if tweed else 1.71,-895,-220),-680,140)
        fac=math('MULTIPLY',b,.374 if tweed else .387,-485,240)
        bs.inputs['Sheen Weight'].default_value=.127
        bs.inputs['Sheen Roughness'].default_value=.68
        bs.inputs['Sheen Tint'].default_value=(*(v*.84 for v in alt),1)
    else:
        alt=tuple(min(1,v*1.6) for v in col)
    shade=node('ValToRGB',-280,550)
    ramp=shade.color_ramp
    ramp.elements[0].position=.199 if weave else .27
    ramp.elements[0].color=(*(v*(.328 if weave and tweed else .313 if weave else .62) for v in col),1)
    ramp.elements[1].position=.782 if weave else .76
    ramp.elements[1].color=(*alt,1)
    ramp.elements.new(.47 if weave else .5).color=(*col,1)
    link(fac,shade.inputs['Fac'])
    link(shade.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump',-245,-65)
    bump.inputs['Strength'].default_value=grain or .34
    bump.inputs['Distance'].default_value=U*(.785 if weave and tweed else .76 if weave else .22)
    link(fac,bump.inputs['Height'])
    link(bump.outputs['Normal'],bs.inputs['Normal'])
    return ma
