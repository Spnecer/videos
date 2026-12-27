"""Inspect the actual animated meshes on stage without modifying the saved scene.

The upper palm and forearm intentionally overlap where they meet. Only test
surfaces which should stay separate. The bow is a contact target, so log
its overlap and nearest separation instead of treating it as a loose prop.
"""
import bpy,json,sys
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from forms import field
sc=bpy.context.scene
options=sys.argv[sys.argv.index('--')+1:]
frames=[int(q) for q in options] if options else [1,17,29,39,49,59,69,76,97,117,129,139,149,159,169,181,193]
tests={
 'Alice':[('Hand.L','Hand.R'),('Hand.L','Skirt'),('Hand.R','Skirt'),
          ('Hand.R','Hair'),('Hand.L','Hair'),('Boot.L','Boot.R')],
 'White Rabbit':[('Paw.L','Winding bow'),('Paw.R','Cotton tail'),('Paw.R','Tailcoat'),
                 ('Paw.L','Tailcoat'),('Foot.L','Foot.R'),('Pocket watch','Tailcoat'),
                 ('Pocket watch','Waistcoat'),('Paw.L','Pocket watch')]
}
out={}
tri={}
for name,pairs in tests.items():
    rig=bpy.data.objects.get(name+' • rig')
    if not rig:continue
    rig.animation_data.action=bpy.data.actions[name+' • The invitation']
    obs={ob['piece']:ob for ob in bpy.data.collections[name].all_objects if ob.type=='MESH' and 'piece' in ob}
    missing=set([v for p in pairs for v in p])-set(obs)
    if missing:print('Not found',missing,flush=True)
    records={}
    for f in frames:
        sc.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        cache={};trees={};hits={}
        def positions(piece):
            if piece not in cache:
                ob=obs[piece].evaluated_get(dg)
                m=np.array(ob.matrix_world)
                pts=field(ob.data.vertices,'co',3)@m[:3,:3].T+m[:3,3]
                cache[piece]=pts*1000
                if (name,piece) not in tri:
                    ob.data.calc_loop_triangles()
                    tri[name,piece]=field(ob.data.loop_triangles,'vertices',3,'i').tolist()
            return cache[piece]
        def tree(k):
            if k not in trees:
                trees[k]=BVHTree.FromPolygons(positions(k).tolist(),tri[name,k],all_triangles=True)
            return trees[k]
        for a,b in pairs:
            if a not in obs or b not in obs:continue
            u,v=positions(a),positions(b)
            if np.any(u.min(0)>v.max(0)) or np.any(v.min(0)>u.max(0)):n=0
            else:n=len(tree(a).overlap(tree(b)))
            hits[a+' vs '+b]=n
        floor=['Foot.L','Foot.R'] if name!='Alice' else ['Sole.L','Sole.R']
        z={k:round(float(positions(k)[:,2].min()),4) for k in floor}
        nearest={}
        if 'Winding bow' in obs:
            nearest['Bow to fur base']=round(min(tree('Paw.L').find_nearest(pt)[-1] for pt in positions('Winding bow')),4)
        hh=' '.join(k+' '+str(n) for k,n in hits.items() if n)
        print(name,f,str(z),hh,nearest,flush=True)
        records[str(f)]=dict(trianglePairs=hits,lowestZmm=z,nearestMM=nearest)
    out[name]=records
Path(bpy.data.filepath).with_suffix('.contacts.json').write_text(json.dumps(out,indent=2))
