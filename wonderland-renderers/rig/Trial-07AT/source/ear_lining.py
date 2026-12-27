"""Rose shading carried by the surface of each ear in rest coordinates."""
import numpy as np
from forms import cycles,smooth
from fibre import _paint as paint

def line(ear,rows,knots):
    # A continuous base below the rose fibres. Vary the blush by depth
    # inside the cup and fade out at both ends, keeping the back unpainted.
    t=np.asarray(knots)[:,0,None]
    theta=np.array(cycles(len(rows[0])))[None,:]
    front=np.sin(theta)
    hollow=smooth((front-.575)/.304)*smooth((t-11.)/27.)*smooth((152.-t)/24.)
    bowl=smooth((front-.78)/.21)*smooth((t-8.)/24.)*smooth((161.-t)/36.)
    dark=smooth((front-.55)/.3)*smooth((t-25.)/56.)*smooth((151.-t)/18.)
    root=smooth((t-6.)/18.)*smooth((62.-t)/42.)*smooth((front-.71)/.22)
    inner=np.array([.628,.412,.311])-(.56*bowl+.244*dark+.38*root)[...,None]*[.261,.197,.159]
    ivory=np.array([.688,.54,.402])-(.046*np.cos(theta)**4)[...,None]*[1.,.84,.7]
    colour=ivory+hollow[...,None]*(inner-ivory)
    colour*=1.+(.016*np.cos(5*theta+.21*t)+.010*np.cos(9*theta-.37*t))[...,None]
    rgba=np.column_stack([colour.reshape(-1,3),np.ones(colour.shape[0]*colour.shape[1])])
    ear.colors=rgba
    m=paint('Rose velvet lining',(.86,.86,.86),.867,sheen=.095,texture=.375)
    nt=m.node_tree
    if 'Cup pigment' not in nt.nodes:
        bs=nt.nodes['Principled BSDF']
        dye=nt.nodes.new('ShaderNodeVertexColor')
        dye.layer_name='Blush'
        dye.name=dye.label='Cup pigment'
        dye.location=(-525,451)
        mix=nt.nodes.new('ShaderNodeMixRGB')
        mix.location=(-201,390)
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=1.
        old=bs.inputs['Base Color'].links[0].from_socket
        nt.links.new(old,mix.inputs[1])
        nt.links.new(dye.outputs['Color'],mix.inputs[2])
        nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
    ear.surface(rows,m,cap=True)
