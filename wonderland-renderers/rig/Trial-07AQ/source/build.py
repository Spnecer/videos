"""Generate Blender rigs and the skinned browser build from the same rest shapes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from stage import *
import body,bind
from forms import Character
CAST=[]
for rabbit in (False,True):
    if (rabbit and 'alice' in args) or (not rabbit and 'rabbit' in args):continue
    a=Character(rabbit)
    a.pattern=p=body.Pattern(a)
    log(a.name,'base')
    p.create_base()
    import axes
    if 'body' in args and 'manifest' in args:
        (ROOT/('Rabbit.json' if rabbit else 'Alice.json')).write_text(json.dumps(axes.manifest(p),indent=1),encoding='utf-8')
    if 'machine' in args:
        import cage
        study=int(opt('study',2))
        cage.import_cad(a,ROOT,study)
        if study>=4:
            # Keep the three exercises identical to those used to verify
            # placements and skin clearance in the reopened CAD assembly.
            practice=ROOT/'Mechanism'/'study-04'/'practice.json'
            if practice.is_file():
                a.practice=json.loads(practice.read_text())
                assert {k:len(v['poses']) for k,v in a.practice.items()}==dict(steps=193,drill=145,rise=97)
            else:
                sys.path.insert(0,str(ROOT/'motion07'))
                from rise import rise
                from performances import leg,soft_hand,steps,drill,clip
                rig_data=(a.spec,axes.axes(p),axes.manifest(p))
                a.practice={'steps':clip('Alice','steps',8,steps,rig_data),
                            'drill':clip('Alice','drill',6,drill,rig_data),
                            'rise':rise(a.spec,rig_data[1],leg,soft_hand)}
    elif 'body' not in args:
        import heads
        heads.build(a)
        if (not rabbit) and ('hair' in args or 'base' not in args):
            import coiffure
            coiffure.build(a)
        if 'base' not in args:
            import wardrobe
            wardrobe.build(a)
    a.finish()
    if rabbit:
        from fit_lengths import change_legs
        if 'Shirt' in a.parts:
            from pocket import fit_lining
            fit_lining(a)
        change_legs(a)
    if rabbit and 'base' not in args and 'body' not in args and 'plain' not in args:
        import pile
        pile.apply(a)
    if rabbit:
        from fit_lengths import finish_hocks
        finish_hocks(a)
    if 'machine' not in args:
        import symmetry
        symmetry.pair_meshes(a)
    log(a.name,'fitting',len(a.parts),'assets',len(a.spec),'joints')
    rig=bind.armature(a)
    bind.bind(a)
    if 'machine' not in args:
        qa=symmetry.report(a)
        folder=ROOT/opt('folder','Measurements')
        folder.mkdir(exist_ok=True,parents=True)
        (folder/(('Rabbit' if rabbit else 'Alice')+'-checks.json')).write_text(json.dumps(qa,indent=2),encoding='utf-8')
    if 'machine' in args:
        cage.filaments(a)
        a.layers['Body'].hide_render=True
        a.layers['Body'].hide_viewport=True
        if 'bare' in args:
            a.muscles.hide_render=True
            a.muscles.hide_viewport=True
    if 'export' in args:
        import export
        export.write(a,ROOT/opt('folder','Portable'))
    if 'actions' in args:
        import movement
        program=movement.program(a)
        for key in program:
            a.clips[key]=movement.animate(a,key)
        which=opt('clip','turn')
        a.rig.animation_data.action=a.clips[which]
        sc.frame_end=24*program[which][1]+1
        sc.frame_set(int(opt('frame',1)))
    CAST.append(a)
    log('Ready',a.name,sum(len(o.data.vertices) for p in a.parts.values() for o in p.obs if o.type=='MESH'),'vertices')

from finish_cloth import finish as shade_cloth
shade_cloth(bpy.data.materials)
studio=setup()
def arrange(angle=0):
    gap=float(opt('gap',435))
    for i,a in enumerate(CAST):
        a.rig.location.x=((.5 if a.rabbit else -.5)*gap*U if 'mark' in args else 0) if len(CAST)==1 else (i-.5)*gap*U
        a.rig.location.z=-U*(.86 if a.rabbit else 5.38) if ('body' in args or 'base' in args or a.rabbit) else 0
        a.rig.rotation_euler.z=math.radians(-angle)
    w,h=(960,938) if len(CAST)>1 else ((540,745) if CAST[0].rabbit else (610,925))
    cx,cz=0,396 if len(CAST)>1 else (315 if CAST[0].rabbit else 399)
    if 'body' in args and len(CAST)>1:cz=350;h=800
    if 'machine' in args:cz=408;h=900
    if opt('crop',''):cx,cz,w,h=map(float,opt('crop','').split(','))
    frame([300+cx-w*.5,944-cz-h*.5,w,h],float(opt('scale',.75)))
    bpy.context.view_layer.update()
arrange(float(opt('angle',0)))
name=opt('out','fit')
if 'save' in args:
    sc.render.filepath='//Renders/'+('Mechanism-' if 'machine' in args else 'Wonderland-')
    bpy.ops.wm.save_as_mainfile(filepath=str(CHECK/(name+'.blend')),compress=True,relative_remap=False)
# A diagnostic window renders the same lens and geometry as the complete plate.
if opt('window',''):
    bx,by,bw,bh=map(float,opt('window','').split(','))
    sc.render.use_border=True
    sc.render.use_crop_to_border=True
    sc.render.border_min_x=bx/853
    sc.render.border_max_x=(bx+bw)/853
    sc.render.border_min_y=1-(by+bh)/973
    sc.render.border_max_y=1-by/973
if not 'skip' in args:render(CHECK/(name+'.png'))
