"""Small-scale contact shadows for selected cloth, skin and leather shaders.

Lengths are in metres. No camera coordinates, baked lighting or images.
Near-field occlusion varies with the articulated wardrobe and the layer
visibility. Keep diffuse controls separate from the metal and glass.
"""
def falloff(mat,distance,depth,lift,local=False):
    nt=mat.node_tree
    if 'Short fibre contact' in nt.nodes:return
    shader=nt.nodes.get('Principled BSDF')
    if not shader:return
    target=shader.inputs['Base Color']
    previous=target.links[0].from_socket if target.is_linked else None
    original=tuple(target.default_value)
    def node(t,x,y,label):
        n=nt.nodes.new('ShaderNode'+t)
        n.name=n.label=label
        n.location=(x,y)
        return n
    # Keep each shader readable in a detached asset.
    x=shader.location.x
    y=shader.location.y+244
    shader.location.x+=556
    for o in nt.nodes:
        if o.type=='OUTPUT_MATERIAL':o.location.x+=556
    dark=node('AmbientOcclusion',x,y+415,'Short fibre contact')
    dark.samples=3
    dark.only_local=local
    dark.inputs['Distance'].default_value=distance
    gain=node('Math',x+212,y+435,'Bounce in folds')
    gain.operation='MULTIPLY_ADD'
    gain.inputs[1].default_value=depth*lift
    gain.inputs[2].default_value=(1.-depth)*lift
    dye=node('MixRGB',x+309,y+125,'Shaded dye')
    dye.blend_type='MULTIPLY'
    dye.inputs[0].default_value=1.
    nt.links.new(dark.outputs['AO'],gain.inputs[0])
    nt.links.new(gain.outputs[0],dye.inputs[2])
    if previous:nt.links.new(previous,dye.inputs[1])
    else:dye.inputs[1].default_value=original
    nt.links.new(dye.outputs[0],target)

def finish(materials):
    targets={
        'Petrol Donegal tweed':(.111,.476,1.191),
        'Folded selvedge':(.078,.336,1.177),
        'Petticoat linen':(.052,.37,1.172),
        'Dove cotton':(.031,.429,1.079),
        'Ivory linen':(.034,.401,1.053),
        'Unbleached stockings':(.052,.374,.951),
        'Warm bisque':(.038,.488,.948),
        'Buffed toe':(.028,.29,1.478),
        'Merlot hopsack':(.038,.409,1.095),
        'Pressed merlot':(.038,.549,1.403),
        'Merlot lining':(.047,.291,1.377),
        'Silk cravat':(.026,.419,1.026),
        'Linen':(.046,.383,1.029),
        'Honey brocade':(.019,.445,1.068),
        'Shell white':(.012,.518,1.007),
        'Shell white • rabbit':(.018,.644,.902),
        'Peaches and cream':(.017,.244,1.014),
        'Eyelids':(.014,.226,1.018),
    }
    for m in materials:
        name=m.name
        for prefix in ('Alice | ','Mallow | ','W • '):
            name=name.removeprefix(prefix)
        if name in targets:falloff(m,*targets[name])
