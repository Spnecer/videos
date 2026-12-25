"""FreeCAD interchange and editable tendon paths."""
import json,bpy,numpy as np
from mathutils import Matrix
from forms import *
from fibre import _paint
from axes import manifest
from tissue import attachments

def import_cad(a,root,study=2):
    folder=root/'Mechanism'
    if study==1:folder=folder/'study-01'
    rows=json.loads((folder/'bones.json').read_text())
    material={
        'Upper limb':_paint('Vellum',(.729,.617,.474),.47,.04,.16),
        'Lower limb':_paint('Porcelain bone',(.747,.652,.486),.53,.036,.14),
        'Skull':_paint('Ivory shell',(.81,.698,.508),.47,.02,.17),
        'Spine':_paint('Spine',(.561,.408,.249),.53,.08,.14),
        'Girdles':_paint('Brass sockets',(.61,.391,.17),.33,.45,.2),
        'Thorax':_paint('Pearl',(.768,.627,.463),.47,.02,.17),
        'Hyoid':_paint('Hyoid',(.58,.413,.264),.52),
        'Middle ear':_paint('Ear',(.42,.215,.08),.29,.43),
        'Radius':_paint('Radius • bronze',(.66,.283,.046),.39,.42,.18),
        'Ulna':_paint('Ulna • verdigris',(.058,.216,.191),.41,.34,.19)
    }
    source={d['name']:d for d in rows}
    for b in rows:
        k=b['name'];region=b['region']
        # Mirror identical CAD solids after tessellation so the triangles correspond too.
        mirrored=k.endswith('.R')
        rec=source[k[:-2]+'.L'] if mirrored else b
        pts=np.asarray(rec['points'])*([-1,1,1] if mirrored else [1,1,1])
        part=a.piece(k,'Skeleton',b['joint'],region)
        m=material.get(k.split('.')[0],material[region])
        part.add(pts,rec['faces'],m,reverse=mirrored)
        o=part.finish()
        o['CAD ID']=b['name']
        o['Volume mm3']=b['mm3']
    a.strands=attachments(manifest(a.pattern))

def bone_parent(obj,rig,key,mat):
    obj.parent=rig;obj.parent_type='BONE';obj.parent_bone=key
    b=rig.data.bones[key]
    obj.matrix_parent_inverse=(b.matrix_local@Matrix.Translation((0,b.length,0))).inverted()
    obj.matrix_basis=mat

def filaments(a):
    """Live native muscles with a stretch constraint from each origin to insertion."""
    c=bpy.data.collections.new('A / Soft tissue')
    a.collection.children.link(c)
    targets=bpy.data.collections.new('Insertion points')
    c.children.link(targets)
    muscle=_paint('Sienna muscle',(.444,.068,.035),.49,.02,.22,.07,.45)
    thread=_paint('Linen tendon',(.812,.601,.326),.49,.09,.13)
    band=_paint('Woven band',(.285,.209,.118),.63,.02,.12)
    for data in a.strands:
        name=data['name']
        cc=bpy.data.collections.new('Path / '+name)
        c.children.link(cc)
        for i,((first,A),(last,B)) in enumerate(zip(data['anchors'],data['anchors'][1:])):
            u=world(A);v=world(B)
            length=(v-u).length
            target=bpy.data.objects.new(name+' • end '+str(i),None)
            targets.objects.link(target)
            target.empty_display_size=.002
            target.empty_display_type='SPHERE'
            target.hide_set(True)
            bone_parent(target,a.rig,last,Matrix.Translation(v))
            belly=data['kind']=='Muscle' and i==data['belly']
            r=data['r']*U*(.255 if not belly and data['kind']=='Muscle' else 1)
            rows=[]
            for j in range(19):
                t=j/18
                radius=r*(.196+.804*sin(pi*t)**1.39 if belly else .98)
                rows.append([(radius*cos(x),t*length,radius*sin(x)) for x in cycles(12)])
            d=bpy.data.meshes.new(name)
            faces=grid((19,12),True,True)
            d.from_pydata([q for row in rows for q in row],[],faces)
            d.materials.append(band if data['kind']=='Band' else thread)
            if belly:d.materials.append(muscle)
            for k,poly in enumerate(d.polygons):
                poly.use_smooth=True
                if belly and 3<=k//12<15:poly.material_index=1
            d.update()
            o=bpy.data.objects.new(name+' • '+str(i),d)
            cc.objects.link(o)
            mat=Matrix.Translation(u)@(v-u).to_track_quat('Y','Z').to_matrix().to_4x4()
            bone_parent(o,a.rig,first,mat)
            con=o.constraints.new('STRETCH_TO')
            con.target=target;con.rest_length=length;con.keep_axis='SWING_Y'
            con.volume='VOLUME_XZX' if belly else 'NO_VOLUME'
            if belly:con.bulge=.85
            o['Origin']=first;o['Insertion']=last
    a.muscles=c
    bpy.context.view_layer.update()
