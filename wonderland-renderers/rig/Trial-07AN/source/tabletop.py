"""Studio still of the loose timepiece, using unmodified copies of all 51 props.

The clasp is threaded over the first link and the watch is posed for a
support. This is a separate arrangement, not a frame of the sliding guide.
The stationary case uses its real lower socket. Layout is in Watch-local mm.
"""
import json, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector, Matrix, Quaternion

def stage(sc,rig,parts,path,field=216):
    layout=json.loads(Path(__file__).with_name('tabletop.json').read_text(encoding='utf-8'))
    nodes={n['node'].removeprefix('Part '):n for n in layout['nodes']}
    def convert(u):return Vector((u[0],-u[2],u[1]))
    def m(v):return convert(v)*.001
    def rotation(q):return Quaternion((q[3],q[0],-q[2],q[1])).to_matrix().to_4x4()
    tr=Matrix.Translation
    # Lay the support plane flat and align the studio lighting to the dial.
    plane=layout['floor']
    axes=Matrix((convert(plane['right']),-convert(plane['towardCamera']),convert(plane['normal'])))
    assert abs(axes.determinant()-1)<1.e-5
    support=axes.to_4x4()@tr(-m(plane['pointMM']))
    from clockwork import REST,DPS
    # Pose all three arbors at one time, clockwise from twelve.
    seconds=10*3600+8*60+38
    pivot=m(layout['centerMM'])
    watch=rig.data.bones['Watch'].head_local
    pelvis=rig.data.bones['Pelvis'].head_local
    props=[]
    try:
        floors=[]
        assert len(parts)==51 and len(nodes)==42 and not(set(nodes)-{o['piece'] for o in parts})
        for o in parts:
            o.hide_render=True
            piece=o['piece']
            # Sharing the mesh preserves every local procedural material.
            copy=bpy.data.objects.new('Table · '+piece,o.data)
            sc.collection.objects.link(copy)
            props.append(copy)
            if piece in nodes:
                node=nodes[piece]
                offset=-pelvis if piece=='Waistcoat clasp' else Vector((0,0,0))
                local=tr(m(node['translationMM']))@rotation(node['rotationXYZW'])@tr(offset)
            else:
                local=tr(-watch)
                joint=o.get('socket')
                if joint in DPS:
                    angle=math.radians((seconds*DPS[joint]-REST[joint])%360)
                    local=tr(pivot)@Matrix.Rotation(angle,4,'Y')@tr(-pivot)@local
            mat=support@local
            copy.matrix_world=mat
            points=np.empty(3*len(o.data.vertices),np.float32)
            o.data.vertices.foreach_get('co',points)
            z=1000*(points.reshape(-1,3)@np.array(mat[2][:3])+mat[2][3])
            floors.append((piece,float(np.min(z))))
        rests=[k for k,z in floors if abs(z)<.002]
        print('Table',len(floors),'pieces',len(rests),'seated. Minimum mm',min(floors,key=lambda p:p[1]),flush=True)
        if len(rests)!=42 or min(z for k,z in floors)<-.002:
            raise ValueError(floors)
        cam=sc.camera
        camera=layout['camera']
        x,y,z,w=camera['rotationXYZW']
        orient=Matrix.Rotation(math.pi/2,4,'X')@Quaternion((w,x,y,z)).to_matrix().to_4x4()
        cam.matrix_world=support@tr(m(camera['positionMM']))@orient
        cam.data.type='ORTHO'
        cam.data.ortho_scale=field*.001
        cam.data.dof.use_dof=False
        sc.render.filepath=str(path)
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)
    finally:
        for copy in props:bpy.data.objects.remove(copy,do_unlink=True)
