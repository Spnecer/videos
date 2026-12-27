"""Compare live hair curves and weighted shell with their analytic joint frames.

Run on the reopened scene. Record the furthest displacement relative to the
rigid cap, the remaining error from the analytic weights, and motion of the
hairpin attachment. All distances in millimetres.
"""
import bpy,json,sys,numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from forms import field,U,AXIS
from locks import weights
sc=bpy.context.scene
rig=bpy.data.objects['Alice • rig']
all_parts=[o for o in bpy.data.collections['Alice'].all_objects if o.get('piece')=='Hair']
clip=next(o for o in bpy.data.collections['Alice'].all_objects if o.get('piece')=='Hair clip' and o.type=='MESH')
def verts(ob):
    d=ob.data
    if ob.type=='CURVES':return field(d.attributes['position'].data,'vector',3)
    return field(d.vertices,'co',3)
def make(ob):
    raw=verts(ob)
    idx=np.unique(np.linspace(0,len(raw)-1,min(len(raw),5800)).astype(int))
    base=raw[idx]
    return (ob,idx,np.column_stack([base,np.ones(len(base))]),weights(base*AXIS/U))
tests=[make(o) for o in all_parts]
assert any(t[0].type=='CURVES' for t in tests)
def tilt(a,k):
    return np.array(a.pose.bones[k].matrix@a.data.bones[k].matrix_local.inverted())[:3,:]
records={}
peak={}
for label in ['The invitation','A second glance','Count to five','Court bow','Guard & reach']:
    act=bpy.data.actions.get('Alice • '+label)
    if not act:continue
    rig.animation_data.action=act
    frames=[int(t) for t in np.linspace(1,int(act.frame_range[1]),13)]
    rec=records[label]={}
    for f in frames:
        sc.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        posed=rig.evaluated_get(deps)
        delta={k:tilt(posed,k) for k in tests[0][-1]}
        def locations(ob,ids=None):
            ev=ob.evaluated_get(deps)
            M=np.asarray(posed.matrix_world.inverted()@ev.matrix_world)
            return verts(ev)[ids]@M[:3,:3].T+M[:3,3] if ids is not None else verts(ev)@M[:3,:3].T+M[:3,3]
        metrics={}
        def sample(key,d):
            err=round(float(np.max(np.linalg.norm(d,axis=1))*1000),6)
            metrics[key]=max(metrics.get(key,0.),err)
            if err>peak.get(key,[-1])[0]:peak[key]=[err,label,f]
        for ob,ix,bind,w in tests:
            ideal=sum(v[:,None]*(bind@delta[k].T) for k,v in w.items())
            actual=locations(ob,ix)
            sample('strandErrorMM' if ob.type=='CURVES' else 'shellErrorMM',actual-ideal)
            sample('travelFromCapMM',actual-bind@delta['Hair'].T)
        cap=delta['Hair']
        sample('barretteErrorMM',locations(clip)-(verts(clip)@cap[:3,:3].T+cap[:3,3]))
        rec[f]=metrics
    print(label,len(frames),'frames',peak,flush=True)
report={'samples':sum(len(t[1]) for t in tests),'peak':peak,'actions':records}
Path(bpy.data.filepath).with_suffix('.curls.json').write_text(json.dumps(report,indent=1))
assert peak['shellErrorMM'][0]<.16 and peak['strandErrorMM'][0]<.006 and peak['barretteErrorMM'][0]<.003
assert peak['travelFromCapMM'][0]>2.0
