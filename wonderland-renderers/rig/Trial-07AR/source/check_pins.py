"""Verify every metal fitting against the actual deformed fabric in Blender.

Each fastener owns one rigid local transform. A nearby cloth vertex is
selected once on the rest mesh and tracked through the action. Its measured
offset in fastener space tests the attachment, even in a bent elbow pose.
"""
import bpy,json,sys
import numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from forms import field
sc=bpy.context.scene
out={}
def host(k):
    if k.startswith('Cufflink') or k.startswith('Sleeve stud'):return 'Cuff'+k[-2:]
    if k.startswith('Shirt stud'):return 'High collar' if k.endswith('01') else 'Shirt'
    if k.startswith('Coat button'):return 'Tailcoat'
    if k.startswith('Waistcoat button'):return 'Waistcoat'
def local_points(mesh):
    return field(mesh.data.vertices,'co',3).astype(float)
def transformed(x,m):
    return x@m[:3,:3].T+m[:3,3]
def check(who):
    rig=bpy.data.objects.get(who+' • rig')
    if not rig:return
    parts={o['piece']:o for o in bpy.data.collections[who].all_objects if o.type=='MESH' and 'piece' in o}
    rows={}
    tracks={}
    for k,obj in parts.items():
        garment=host(k)
        if not garment:continue
        assert obj.parent_type=='BONE' and obj.parent==rig and not obj.modifiers,k
        q=local_points(obj)
        center=q.mean(0)
        rest=local_points(parts[garment])
        dist=np.linalg.norm(rest-center,axis=1)
        idx=int(dist.argmin())
        tracks[k]=(idx,rest[idx])
        rows[k]=dict(parent=obj.parent_bone,support=garment,nearestRestMM=round(1000*dist[idx],5),peakSlipMM=0.,maxOrthonormalError=0.)
    assert len(rows)==(9 if who=='Alice' else 17),(who,len(rows))
    actions=[a for a in bpy.data.actions if a.name.startswith(who+' • ') and a.name.count(' • ')==1]
    samples=0
    for act in actions:
        rig.animation_data.action=act
        a,b=act.frame_range
        for f in np.unique(np.linspace(a,b,13).round().astype(int)):
            sc.frame_set(int(f))
            dg=bpy.context.evaluated_depsgraph_get()
            mesh={}
            for k,rec in rows.items():
                key=rec['support']
                if key not in mesh:
                    cloth=parts[key].evaluated_get(dg)
                    mesh[key]=transformed(local_points(cloth),np.asarray(cloth.matrix_world))
                M=np.asarray(parts[k].evaluated_get(dg).matrix_world)
                idx,q=tracks[k]
                delta=float(np.linalg.norm(mesh[key][idx]-transformed(q,M))*1000)
                angular=float(np.abs(M[:3,:3].T@M[:3,:3]-np.eye(3)).max())
                assert np.linalg.det(M[:3,:3])>0.9999
                rec['maxOrthonormalError']=max(rec['maxOrthonormalError'],round(angular,9))
                if delta>rec['peakSlipMM']:
                    rec.update(peakSlipMM=round(delta,6),peakAt=[act.name,int(f)])
            samples+=1
    assert samples>=117,samples
    out[who]=dict(samples=samples,clips=len(actions),pieces=rows)
    for k,rec in rows.items():print(who,k,rec['support'],rec['peakSlipMM'],rec.get('peakAt',''),flush=True)
for who in ('Alice','White Rabbit'):check(who)
assert out
Path(bpy.data.filepath).with_suffix('.pins.json').write_text(json.dumps(out,indent=2))
assert max(e['maxOrthonormalError'] for v in out.values() for e in v['pieces'].values())<.00003
assert max(e['peakSlipMM'] for v in out.values() for e in v['pieces'].values())<.12
