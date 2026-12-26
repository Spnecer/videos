"""Blender 5.1 studio for a native, art-directed Wonderland cast."""
import bpy, sys, os, math, time, importlib, json
from mathutils import Vector, Matrix
from pathlib import Path
S=Path(__file__).resolve().parent
ROOT=S.parent
CHECK=ROOT.parent/'work'/'fit'
CHECK.mkdir(exist_ok=True,parents=True)
sys.path.insert(0,str(S))
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
U=.00175
def opt(key,default):
    a=next((x for x in args if x.startswith(key+'=')),None)
    if a:return a[len(key)+1:]
    return default
def log(*x):print('STUDIO',*x,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.name='Wonderland'
sc.render.engine='CYCLES'
sc.cycles.use_denoising='raw' not in args
sc.cycles.samples=int(opt('samples',5))
sc.cycles.preview_samples=12
sc.cycles.filter_width=1.321
sc.cycles.max_bounces=4
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=2
sc.cycles.transparent_max_bounces=8
sc.cycles.sample_clamp_indirect=3.0
sc.cycles.adaptive_threshold=.055
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.fps=24
sc.frame_start=1
sc.frame_end=121
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=-.698
sc.world=bpy.data.worlds.new('Parchment bounce')
bg=sc.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(1.,.9818,.9581,1)
bg.inputs[1].default_value=.542
def col(name,par=None):
    c=bpy.data.collections.new(name)
    (par or sc.collection).children.link(c)
    if not par:bpy.context.view_layer.active_layer_collection=bpy.context.view_layer.layer_collection.children[name]
    return c
def obj(c,name,data,pos=(0,0,0)):
    o=bpy.data.objects.new(name,data)
    c.objects.link(o)
    o.location=pos
    return o
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(c,name,pos,t,w,h,energy,rgb,spread=180.):
    d=bpy.data.lights.new(name,'AREA')
    d.shape='RECTANGLE'
    d.size=w
    d.size_y=h
    d.color=rgb
    d.energy=energy
    d.spread=math.radians(spread)
    o=obj(c,name,d,pos)
    aim(o,t)
def card(c,name,receiver,pos,target,width,height,watts,tint,gloss=False):
    if not receiver:
        return None
    d=bpy.data.lights.new(name,'AREA')
    d.shape='ELLIPSE'
    d.size=width
    d.size_y=height
    d.energy=watts
    d.color=tint
    ob=obj(c,name,d,pos)
    aim(ob,target)
    ob.visible_diffuse=not gloss
    ob.visible_transmission=False
    ob.visible_volume_scatter=False
    members=bpy.data.collections.new(name+' • receivers')
    for o in receiver:
        members.objects.link(o)
    ob.light_linking.receiver_collection=members
    return ob

def reflections(c):
    def group(actor,names):
        source=bpy.data.collections.get(actor)
        return [o for o in source.all_objects if o.type=='MESH' and o.get('piece') in names] if source else []
    eyes=group('Alice',('Eye.L','Eye.R'))
    cuffs=group('White Rabbit',('Cuff.L','Cuff.R','Sleeve.L','Sleeve.R'))
    pane=card(c,'Casement',eyes,(2.690,-.437,1.849),(-.237,-.066,1.306),.62,.35,402.,(1.,.989,.944),True)
    carded=card(c,'Fold light',cuffs,(-.576,-.435,.745),(.254,-.015,.562),.831,.738,13.5,(1.,.893,.853))
    return pane,carded

def setup():
    c=col('Studio')
    m=bpy.data.materials.new('Biscuit linen')
    m.diffuse_color=(.54,.389,.286,1)
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.88
    bs.inputs['Specular IOR Level'].default_value=.18
    uv=nt.nodes.new('ShaderNodeTexCoord');uv.location=(-940,0)
    n=nt.nodes.new('ShaderNodeTexNoise');n.location=(-710,0)
    n.inputs['Scale'].default_value=380
    n.inputs['Detail'].default_value=2
    nt.links.new(uv.outputs['Object'],n.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump');bump.location=(-375,-110)
    nt.links.new(n.outputs['Fac'],bump.inputs['Height'])
    bump.inputs['Strength'].default_value=.13
    bump.inputs['Distance'].default_value=.0008
    nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-460,180)
    r=ramp.color_ramp
    r.elements[0].color=(.211,.147,.099,1)
    r.elements[1].color=(.351,.247,.171,1)
    nt.links.new(n.outputs[0],ramp.inputs[0])
    geom=nt.nodes.new('ShaderNodeNewGeometry');geom.location=(-1040,-470)
    split=nt.nodes.new('ShaderNodeSeparateXYZ');split.location=(-823,-470)
    nt.links.new(geom.outputs['Normal'],split.inputs[0])
    grain=nt.nodes.new('ShaderNodeTexNoise');grain.location=(-725,445)
    grain.inputs['Scale'].default_value=92
    grain.inputs['Detail'].default_value=3
    nt.links.new(uv.outputs['Object'],grain.inputs['Vector'])
    floor=nt.nodes.new('ShaderNodeValToRGB');floor.location=(-434,500)
    floor.color_ramp.elements[0].color=(.198,.139,.108,1)
    floor.color_ramp.elements[1].color=(.316,.217,.167,1)
    nt.links.new(grain.outputs['Fac'],floor.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-118,328)
    strength=nt.nodes.new('ShaderNodeMath');strength.location=(-601,-479)
    strength.operation='POWER'
    strength.inputs[1].default_value=7
    nt.links.new(split.outputs['Z'],strength.inputs[0])
    nt.links.new(strength.outputs[0],mix.inputs[0])
    # Cool the far edge of the paper roll on the shaded side of the studio.
    xyz=nt.nodes.new('ShaderNodeSeparateXYZ');xyz.location=(-1320,461)
    nt.links.new(geom.outputs['Position'],xyz.inputs[0])
    fade=nt.nodes.new('ShaderNodeMapRange');fade.location=(-1110,611)
    fade.inputs['From Min'].default_value=-.685
    fade.inputs['From Max'].default_value=.92
    fade.inputs['To Min'].default_value=1
    fade.inputs['To Max'].default_value=.017
    nt.links.new(xyz.outputs['X'],fade.inputs[0])
    roll=nt.nodes.new('ShaderNodeMixRGB');roll.location=(-229,122)
    roll.blend_type='MULTIPLY'
    roll.inputs[2].default_value=(1.718,1.927,2.139,1)
    nt.links.new(fade.outputs[0],roll.inputs[0])
    nt.links.new(ramp.outputs[0],roll.inputs[1])
    nt.links.new(roll.outputs[0],mix.inputs[1])
    roll2=nt.nodes.new('ShaderNodeMixRGB');roll2.location=(-256,583)
    roll2.blend_type='MULTIPLY'
    roll2.inputs[2].default_value=(1.614,1.879,1.988,1)
    nt.links.new(fade.outputs[0],roll2.inputs[0])
    nt.links.new(floor.outputs[0],roll2.inputs[1])
    near=nt.nodes.new('ShaderNodeMapRange');near.location=(-876,810)
    near.inputs['From Min'].default_value=-1.14
    near.inputs['From Max'].default_value=-.159
    near.inputs['To Min'].default_value=1
    near.inputs['To Max'].default_value=0
    nt.links.new(xyz.outputs['Y'],near.inputs[0])
    warmth=nt.nodes.new('ShaderNodeMixRGB');warmth.location=(-78,751)
    warmth.blend_type='MULTIPLY'
    warmth.inputs[2].default_value=(2.085,2.074,2.142,1)
    nt.links.new(near.outputs[0],warmth.inputs[0])
    nt.links.new(roll2.outputs[0],warmth.inputs[1])
    nt.links.new(warmth.outputs[0],mix.inputs[2])
    ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.location=(65,425)
    ao.inputs['Distance'].default_value=.247
    ao.samples=4
    nt.links.new(mix.outputs[0],ao.inputs['Color'])
    # Take some of the weight off the contact patch. A tightly knit
    # floor still carries a soft diffuse reflection between the soles.
    bounce=nt.nodes.new('ShaderNodeMixRGB')
    bounce.location=(306,397)
    bounce.inputs[0].default_value=.293
    nt.links.new(ao.outputs['Color'],bounce.inputs[1])
    nt.links.new(mix.outputs[0],bounce.inputs[2])
    nt.links.new(bounce.outputs[0],bs.inputs['Base Color'])
    bs.location=(558,0)
    nt.nodes.get('Material Output').location=(822,0)
    curve=[(-15,0)]+[(.42+1.5*math.sin(math.pi*i/56),1.5-1.5*math.cos(math.pi*i/56)) for i in range(29)]+[(1.92,9)]
    d=bpy.data.meshes.new('Paper sweep')
    d.from_pydata([(x,y,z) for y,z in curve for x in (-12,12)],[],[(i,i+1,i+3,i+2) for i in range(0,len(curve)*2-2,2)])
    d.materials.append(m)
    for p in d.polygons:p.use_smooth=True
    o=obj(c,'Linen',d,(0,0,-.0002));o.hide_select=True
    focus=(.21,0,.91)
    # Matched across separate Cycles light groups. Each source is a real
    # area light and the studio remains usable from any camera position.
    light(c,'North window',(2.76,-1.98,3.35),focus,2.03,2.19,365.608,(1,0.8463,0.6916))
    light(c,'Fill',(-2.87,-2.90,1.9),focus,3.4,2.65,19.307,(0.8953,0.9313,1))
    light(c,'Silk',(1.28,1.35,2.79),focus,1.43,1.48,246.870,(1,0.9007,0.778))
    light(c,'Eye reflection',(.38,-3.1,1.65),focus,.93,.87,20.286,(1,0.98,0.9536))
    light(c,'Kicker',(1.725,-.44,.55),(.565,0,.415),1.28,1.43,27.605,(1,0.8316,0.6628))
    light(c,'Bounce',(-.92,.17,1.223),(-.12,0,1.27),.79,.62,5.630,(1,0.7919,0.6105))
    light(c,'Lower bounce',(-1.88,-1.62,.813),(.11,0,.54),2.33,1.92,5.410,(1,0.8555,0.6832))
    light(c,'Low silk',(.813,.216,.502),(.42,0,.115),.891,.76,5.844,(1,0.8356,0.6749))
    light(c,'Shell light',(.943,.322,1.646),(.282,-.135,.986),.307,.571,7.709,(1,0.8159,0.6152),71)
    light(c,'Apron bounce',(-.71,-.97,.115),(-.236,.015,.19),1.07,.229,2.781,(1,0.9079,0.803),88)
    light(c,'Ivory card',(.203,-.453,.047),(.234,-.122,.033),.175,.047,0.152,(1,0.791,0.5826),32)
    light(c,'Velvet light',(-.532,-1.24,.98),(.0,0.,.666),1.82,.782,1.374,(1,0.8477,0.6728),126)
    light(c,'Rake',(1.82,-.036,1.667),(-.187,0,1.278),1.46,1.75,25.832,(1,0.8658,0.7497),135)
    light(c,'Gable',(-.956,.352,2.38),(-.245,.0,1.225),1.061,1.159,15.652,(1,0.8346,0.6719),113)
    # A small white reflector lifts the whisker pads under the glasses.
    light(c,'Muzzle fill',(.622,-.452,1.083),(.368,-.105,.857),.242,.231,.277,(1,.944,.904),48.)
    cam=obj(c,'Portrait camera',bpy.data.cameras.new('Tailored orthographic'))
    cam.data.type='ORTHO'
    cam.data.passepartout_alpha=1
    cam.data.clip_start=.01
    sc.camera=cam
    reflections(c)
    return c
def frame(bounds,scale,angle=0):
    x,y,w,h=bounds
    focus=Vector(((x+w/2-300)*U,0,(944-y-h/2)*U))
    cam=sc.camera
    cam.data.ortho_scale=max(w,h)*U
    cam.location=focus+Vector((5*math.sin(math.radians(angle)),-5*math.cos(math.radians(angle)),5*math.tan(math.radians(3.35))))
    aim(cam,focus)
    if opt('distance',''):
        # Compose through a physical lens at fixed focus distance.
        d=U*float(opt('distance','2900'))
        tilt=math.radians(float(opt('pitch','3.35')))
        cam.data.type='PERSP'
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=max(.1,d-.081)
        cam.data.dof.aperture_fstop=float(opt('fstop','9.54'))
        cam.data.dof.aperture_blades=9
        cam.data.lens=cam.data.sensor_width*d/cam.data.ortho_scale
        cam.location=focus+Vector((0,-d*math.cos(tilt),d*math.sin(tilt)))
        aim(cam,focus)
    sc.render.resolution_x=round(w*scale)
    sc.render.resolution_y=round(h*scale)
def render(path):
    sc.render.filepath=str(path)
    log('Rendering',path,sc.render.resolution_x,sc.render.resolution_y)
    bpy.ops.render.render(write_still=True)
