"""Reopen the native rig and follow the take-up track as the watch moves.

Moving links pass the waistcoat through the guide. Check exposed links
for intersections with the jacket and vest, excluding the guided run through the first transition.
The metal meshes at either end are designed to meet the rings.
"""
import bpy,json,sys
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forms import field,U
sc=bpy.context.scene
rig=bpy.data.objects['White Rabbit • rig']
all_parts={o['piece']:o for o in bpy.data.collections['White Rabbit'].all_objects if o.type=='MESH' and 'piece' in o}
meas={}
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
sample=int(args[0]) if args and args[0].isdigit() else 6
labels=['The invitation','Check the time','Count to five']
if 'all' in args:labels=sorted(a.name.split(' • ')[1] for a in bpy.data.actions if a.name.startswith('White Rabbit • '))
for label in labels:
    n=int(bpy.data.actions['White Rabbit • '+label].frame_range[1])
    rig.animation_data.action=bpy.data.actions['White Rabbit • '+label]
    rows=[]
    for f in range(1,n+1,sample):
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        stored=float(bpy.data.objects['Chain • Steps']['stored'])
        linkrows=[];faces=[];indices=[]
        for i in range(1,40):
            if i<stored+1.6:continue
            k='Chain link '+str(i).zfill(2)
            ob=all_parts[k]
            pos=field(ob.data.vertices,'co',3)
            mat=np.array(ob.matrix_world)
            ob.data.calc_loop_triangles()
            tris=field(ob.data.loop_triangles,'vertices',3,'i')
            faces.extend((len(linkrows)+tris).tolist())
            linkrows.extend((pos@mat[:3,:3].T+mat[:3,3]).tolist())
            indices.extend([i]*len(tris))
        tree=BVHTree.FromPolygons(linkrows,faces,all_triangles=True)
        hits={}
        contact={}
        for k in ('Tailcoat','Coat lining','Waistcoat','Pocket watch','Paw.L','Body'):
            ob=all_parts[k].evaluated_get(dg)
            pos=field(ob.data.vertices,'co',3)
            mat=np.array(ob.matrix_world)
            ob.data.calc_loop_triangles()
            tris=field(ob.data.loop_triangles,'vertices',3,'i')
            test=BVHTree.FromPolygons((pos@mat[:3,:3].T+mat[:3,3]).tolist(),tris.tolist(),all_triangles=True)
            if k=='Paw.L':
                bow=all_parts['Winding bow']
                Mb=np.array(bow.matrix_world)
                pts=field(bow.data.vertices,'co',3)@Mb[:3,:3].T+Mb[:3,3]
                bow.data.calc_loop_triangles()
                tb=field(bow.data.loop_triangles,'vertices',3,'i')
                metal=BVHTree.FromPolygons(pts.tolist(),tb.tolist(),all_triangles=True)
                contact['bowTrianglePairs']=len(test.overlap(metal))
                contact['nearestBowVertexMM']=round(min(test.find_nearest(pt)[-1] for pt in pts)*1000,4)
                if not contact['bowTrianglePairs']:print('Open',label,f,contact,flush=True)
            pairs=tree.overlap(test)
            if pairs:hits[k]=sorted(set(indices[a] for a,b in pairs))
        rows.append(dict(frame=f,insideMM=round(stored*5.84*U*1000,3),exposedIntersections=hits,grip=contact))
        if hits:print('Hit',label,f,round(stored,2),hits,flush=True)
    print(label,'checked',len(rows),flush=True)
    meas[label]=rows
Path(bpy.data.filepath).with_suffix('.guide.json').write_text(json.dumps(meas,indent=2))
