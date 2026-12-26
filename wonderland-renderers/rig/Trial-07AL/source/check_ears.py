"""Verify the evaluated ear meshes and every groom layer in a reopened blend."""
import bpy,numpy as np,sys,json
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from forms import field,U,AXIS
from locks import ear_weights
sc=bpy.context.scene
rig=bpy.data.objects['White Rabbit • rig']
all_parts=[o for o in bpy.data.collections['White Rabbit'].all_objects if o.get('piece') in ('Ear.L','Ear.R')]
joints={k:[None,np.asarray(rig.data.bones[k].head_local)*AXIS/U,np.asarray(rig.data.bones[k].tail_local)*AXIS/U]
        for k in ('Ear.R','Ear.L','EarTip.R','EarTip.L')}
def entries(obj):
    s=1 if obj['piece'].endswith('.L') else -1
    if obj.type=='CURVES':
        points=field(obj.data.attributes['position'].data,'vector',3)
    else:points=field(obj.data.vertices,'co',3)
    if obj.type=='CURVES':
        # Include both roots and tips on every sampled fibre.
        ids=np.unique(np.linspace(0,len(points)//4-1,min(320,len(points)//4)).astype(int))
        ix=(4*ids[:,None]+[0,1,2,3]).ravel()
    else:ix=np.arange(len(points))
    points=points[ix]
    w=ear_weights(joints,s,points*AXIS/U)
    return obj,ix,np.column_stack([points,np.ones(len(ix))]),w
tests=[entries(o) for o in all_parts]
assert len([t for t in tests if t[0].type=='MESH'])==2
assert len([t for t in tests if t[0].type=='CURVES'])>=8
def delta(r,k):
    return np.array(r.pose.bones[k].matrix@r.data.bones[k].matrix_local.inverted())[:3,:]
keys={};worst={}
for action in sorted([a for a in bpy.data.actions if a.name.startswith('White Rabbit • ')],key=lambda a:a.name):
    label=action.name.split(' • ')[1]
    rig.animation_data.action=action
    count=int(action.frame_range[1])
    if 'every' in sys.argv:frames=range(1,count+1)
    else:frames=sorted(set([1, count, (count+1)//2, *range(9,count,16)]))
    rows=keys[label]={}
    for t in frames:
        sc.frame_set(t)
        dg=bpy.context.evaluated_depsgraph_get()
        posed=rig.evaluated_get(dg)
        motion={k:delta(posed,k) for k in joints}
        row=rows[t]={}
        for ob,idx,rest,w in tests:
            ev=ob.evaluated_get(dg)
            if ev.type=='CURVES':
                # Direct reads are quicker than copying all points in large clumps.
                vals=ev.data.attributes['position'].data
                v=np.array([vals[int(i)].vector[:] for i in idx])
            else:v=field(ev.data.vertices,'co',3)[idx]
            M=np.asarray(posed.matrix_world.inverted()@ev.matrix_world)
            actual=v@M[:3,:3].T+M[:3,3]
            ideal=sum(weights[:,None]*(rest@motion[k].T) for k,weights in w.items())
            def check(key,signal):
                mm=round(float(np.max(np.linalg.norm(signal,axis=1))*1000),6)
                row[key]=max(row.get(key,0.),mm)
                if mm>worst.get(key,[-1])[0]:worst[key]=[mm,label,t,ob.name]
            check('strandErrorMM' if ob.type=='CURVES' else 'shellErrorMM',actual-ideal)
            check('bendMM',actual-rest@motion[ob['piece']].T)
    print(label,len(rows),'frames',worst,flush=True)
report={'pointsPerCheck':sum(len(t[1]) for t in tests),'peak':worst,'actions':keys}
Path(bpy.data.filepath).with_suffix('.ears.json').write_text(json.dumps(report,indent=1))
assert worst['strandErrorMM'][0]<.006 and worst['shellErrorMM'][0]<.065
assert worst['bendMM'][0]>6.
