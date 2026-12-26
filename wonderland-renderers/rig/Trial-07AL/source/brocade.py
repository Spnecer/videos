"""The watchmaker's three-piece suit, rig-ready hands and watch."""
import bpy, math, random
from mathutils import Vector
from math import sin,cos,pi,tau,asin,atan2,sqrt,exp
U=.00175
def P(x,y,d):return Vector(((x-620)*U,-d*U,(944-y)*U))
def cat(path,k=4):
    p=[Vector(x) for x in path]; out=[]
    for i in range(len(p)-1):
        a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
        for j in range(k):
            t=j/k
            out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return out+[p[-1]]
def surface(name,rgb,metal=0.,rough=.51,weave=0,sheen=0):
    m=bpy.data.materials.new('W • '+name)
    m.diffuse_color=(*rgb,1);m.roughness=rough;m.metallic=metal
    nt=m.node_tree; nodes=nt.nodes;join=nt.links.new
    bs=nodes.get('Principled BSDF')
    for nm,value in [('Base Color',m.diffuse_color),('Roughness',rough),('Metallic',metal),('Sheen Weight',sheen)]:
        bs.inputs[nm].default_value=value
    bs.inputs['Specular IOR Level'].default_value=.31
    bs.inputs['Sheen Tint'].default_value=tuple([min(1,v**.58) for v in rgb]+[1])
    if weave:
        def node(t,x,y):
            n=nodes.new('ShaderNode'+t);n.location=(x,y);return n
        uv=node('TexCoord',-1220,0)
        grain=node('TexNoise',-955,0)
        grain.inputs['Scale'].default_value=438 if weave!=2 else 304
        grain.inputs['Detail'].default_value=2.2
        grain.inputs['Roughness'].default_value=.68
        join(uv.outputs['Generated'],grain.inputs['Vector'])
        wave=node('TexWave',-954,340)
        wave.bands_direction='DIAGONAL'
        wave.inputs['Scale'].default_value=169 if weave!=2 else 49
        wave.inputs['Distortion'].default_value=11 if weave!=2 else 12
        wave.inputs['Detail Scale'].default_value=2.2
        join(uv.outputs['Generated'],wave.inputs['Vector'])
        yarn=wave.outputs[0]
        if weave==1:
            # Two courses crossing under the loose merino fibres. Generated
            # coordinates move with the cloth through the armature.
            grain.inputs['Scale'].default_value=356.
            wave.inputs['Scale'].default_value=109.
            wave.inputs['Distortion'].default_value=6.9
            course=node('TexWave',-946,-375)
            course.bands_direction='Z'
            course.inputs['Scale'].default_value=136.
            course.inputs['Distortion'].default_value=5.9
            course.inputs['Detail Scale'].default_value=3.63
            join(uv.outputs['Generated'],course.inputs['Vector'])
            cross=node('Math',-716,-207);cross.operation='MULTIPLY'
            join(yarn,cross.inputs[0]);join(course.outputs[0],cross.inputs[1])
            fleck=node('Math',-527,-222);fleck.operation='MULTIPLY_ADD'
            fleck.inputs[1].default_value=1.22;fleck.inputs[2].default_value=.186
            join(cross.outputs[0],fleck.inputs[0])
            yarn=fleck.outputs[0]
        mix=node('MixRGB',-682,245)
        mix.inputs[0].default_value=.268 if weave==1 else .27 if weave==2 else .065
        join(grain.outputs['Fac'],mix.inputs[1]);join(yarn,mix.inputs[2])
        colors=node('ValToRGB',-454,277)
        for e,v,g in zip(colors.color_ramp.elements,[.345,.667],([.58,1.52] if weave==2 else [.633,1.48] if weave==3 else [.275,2.19])):
            e.position=v;e.color=(*[min(1,x*g) for x in rgb],1)
        if weave==1:
            mid=colors.color_ramp.elements.new(.509)
            mid.color=(*(v*.869 for v in rgb),1.)
            colors.color_ramp.elements[2].position=.703
            tip=colors.color_ramp.elements.new(.793)
            tip.color=(*(v*k for v,k in zip(rgb,(3.27,3.54,3.79))),1.)
        join(mix.outputs[0],colors.inputs[0]);join(colors.outputs[0],bs.inputs['Base Color'])
        b=node('Bump',-392,-85)
        b.inputs['Strength'].default_value=.552 if weave==1 else .209 if weave==3 else .33
        b.inputs['Distance'].default_value=.00106 if weave==1 else .00067
        join(mix.outputs[0],b.inputs['Height']);join(b.outputs[0],bs.inputs['Normal'])
    return m
