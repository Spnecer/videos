"""Thin lenses. Use a dielectric reflection over a transparent surface.
A low-alpha material gives portable previews in ordinary glTF viewers.
"""
import bpy
from forms import *
def material(name,alpha=.112):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(.601,.711,.703,alpha)
    m.metallic=.087
    m.roughness=.107
    m.use_nodes=True
    g=m.node_tree
    bs=g.nodes['Principled BSDF']
    bs.location=(-130,-100)
    bs.inputs['Base Color'].default_value=(.718,.814,.838,1)
    bs.inputs['Metallic'].default_value=1.
    bs.inputs['Roughness'].default_value=.103
    mix=g.nodes.new('ShaderNodeMixShader')
    mix.location=(189,151)
    # The meniscus is modelled on both sides. A full interface Fresnel on
    # either surface of a non-refracting thin shell can give total internal
    # reflection on the back of the far lens. Bound the reflectance instead.
    edge=g.nodes.new('ShaderNodeLayerWeight')
    edge.location=(-660,402)
    gain=g.nodes.new('ShaderNodeMath')
    gain.operation='MULTIPLY_ADD'
    gain.inputs[1].default_value=.0034 if name=='Crown glass' else .018
    gain.inputs[2].default_value=.00076 if name=='Crown glass' else .00183
    gain.location=(-418,398)
    shadow=g.nodes.new('ShaderNodeLightPath')
    shadow.location=(-698,715)
    gate=g.nodes.new('ShaderNodeMath')
    gate.operation='SUBTRACT'
    gate.use_clamp=True
    gate.location=(-161,429)
    g.links.new(edge.outputs['Facing'],gain.inputs[0])
    g.links.new(gain.outputs[0],gate.inputs[0])
    g.links.new(shadow.outputs['Is Shadow Ray'],gate.inputs[1])
    transmission=g.nodes.new('ShaderNodeBsdfTransparent')
    transmission.location=(-128,189)
    transmission.inputs[0].default_value=(.998,.996,.981,1)
    target=g.nodes['Material Output']
    target.location=(457,166)
    g.links.new(gate.outputs[0],mix.inputs[0])
    g.links.new(transmission.outputs[0],mix.inputs[1])
    g.links.new(bs.outputs[0],mix.inputs[2])
    g.links.new(mix.outputs[0],target.inputs[0])
    return m
def spectacle_lenses(a):
    glass=material('Crown glass',.071)
    # Centre and local slope match the round wire rims. The shallow meniscus
    # sits in the rolled groove, with the convex surface facing outwards.
    for s in (-1,1):
        p=a.piece(pair('Lens',s),'Accessories','Head','Eyewear')
        def pt(t,q,surface):
            x,z=q*cos(t),q*sin(t)
            f=66.71-3.86*x-3.39*z+2.55*(1.-q*q)+surface*(.42+.21*(1.-q*q))
            return (s*(31.6+19.36*x),f,a.pattern.crown+13.22+20.47*z)
        rings=[(q,1.) for q in np.linspace(.001,.969,14)]+[(.982,.44),(.982,-.44)]+[(q,-1.) for q in np.linspace(.969,.001,14)]
        p.surface([[pt(t,q,r) for t in cycles(72)] for q,r in rings],glass,cap=True)
def watch_crystal(a,c):
    glass=material('Domed crystal',.087)
    p=a.piece('Watch crystal','Props','Watch','Pocket watch')
    def cap(q,r):return circle(c+[0,9.73+2.16*(1.-q*q)+r*.442,0],26.72*q,n=96)
    rings=[(.002,-1),(.2,-1),(.4,-1),(.6,-1),(.8,-1),(.974,-1),(.996,-.51),(1,.19),(.99,.74),(.974,1),(.8,1),(.6,1),(.4,1),(.2,1),(.002,1)]
    p.surface([cap(q,r) for q,r in rings],glass,cap=True)
