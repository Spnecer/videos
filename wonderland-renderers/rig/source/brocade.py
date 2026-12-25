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
        join(uv.outputs['Object'],grain.inputs['Vector'])
        wave=node('TexWave',-954,340)
        wave.bands_direction='DIAGONAL'
        wave.inputs['Scale'].default_value=169 if weave!=2 else 49
        wave.inputs['Distortion'].default_value=11 if weave!=2 else 12
        wave.inputs['Detail Scale'].default_value=2.2
        join(uv.outputs['Object'],wave.inputs['Vector'])
        mix=node('MixRGB',-682,245);mix.inputs[0].default_value=.05 if weave!=2 else .24
        join(grain.outputs['Fac'],mix.inputs[1]);join(wave.outputs[0],mix.inputs[2])
        colors=node('ValToRGB',-454,277)
        for e,v,g in zip(colors.color_ramp.elements,[.345,.667],[.28,1.9]):
            e.position=v;e.color=(*[min(1,x*g) for x in rgb],1)
        join(mix.outputs[0],colors.inputs[0]);join(colors.outputs[0],bs.inputs['Base Color'])
        b=node('Bump',-392,-85)
        b.inputs['Strength'].default_value=.65 if weave==1 else .49
        b.inputs['Distance'].default_value=.00148 if weave==1 else .00093
        join(mix.outputs[0],b.inputs['Height']);join(b.outputs[0],bs.inputs['Normal'])
    return m
