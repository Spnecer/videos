"""Independent tessellated-surface checks run inside Blender."""
import json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'source07'))
import axes
args=sys.argv[sys.argv.index('--')+1:]
dir03=next((Path(k) for k in args if Path(k).is_dir()),ROOT/'Mechanism'/'study-04')
schema=json.loads((dir03/'frames.json').read_text())
controls=schema['controls']
bones={b['name']:b for b in json.loads((dir03/'bones.json').read_text())}
def tree(record,v):
    return BVHTree.FromPolygons(v.tolist(),record['faces'],all_triangles=True)
def near(t,v):
    x=[t.find_nearest(Vector(p)) for p in v]
    return min(zip([r[3] for r in x],range(len(v))))
for l in ['.L','.R']:
    ulna=bones['Ulna'+l];radius=bones['Radius'+l]
    u=np.array(ulna['points']);r=np.array(radius['points'])
    t=tree(ulna,u)
    key='Radius'+l
    h=np.array(schema['joints'][key][1]);axis=controls[key][0][1]
    obs=[]
    for deg in range(-78,79):
        p=(r-h)@axes.rotation(axis,deg).T+h
        other=tree(radius,p)
        clash=t.overlap(other)
        dist,idx=near(t,p)
        if clash:print('CLASH',l,deg,len(clash),flush=True)
        obs.append([deg,len(clash),round(dist*1.75,4),p[idx].tolist()])
    print(l,'tested',len(obs),'intersections',sum(bool(row[1]) for row in obs),'closest',min(obs,key=lambda d:d[2]),flush=True)
    (dir03/('mesh-check'+l+'.json')).write_text(json.dumps(obs))
