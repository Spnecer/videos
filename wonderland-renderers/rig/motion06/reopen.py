"""Reopen a master and compare sampled native bone transforms with the design rig."""
import bpy,numpy as np,sys,json
from mathutils import Matrix,Vector
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from kinematics import *
from forms import U,AXIS,world
from movement import CLIPS
sc=bpy.context.scene
file=Path(bpy.data.filepath)
study='Suspension' in file.name
report={'scene':file.name,'clips':{},'inside':{},'props':{},'extents':{}}
assert all(sc.camera.lock_location) and all(sc.camera.lock_rotation)
cast=['Alice'] if study else ['Alice','Rabbit']
rigs={a:bpy.data.objects[('White Rabbit' if a=='Rabbit' else a)+' • rig'] for a in cast}
actors={a:load(a) for a in cast}
tracks={a:json.loads((ROOT/'Motion-lab-06'/'Library'/(a+'.json')).read_text()) for a in cast}
def activation(a,label):
    rig=rigs[a]
    name=rig.name.split(' •')[0]+' • '+label
    act=bpy.data.actions.get(name)
    if not act:raise ValueError(name)
    rig.animation_data.action=act
    return act
def verify(actor,key,poses):
    rig=rigs[actor]
    joints,controls,_=actors[actor]
    distance=angle=0
    values=[]
    # Coordinates are compared in armature space, independent of stage placement.
    for i in sorted(set(range(0,len(poses),12))|{len(poses)-1}):
        sc.frame_set(i+1)
        p=poses[i].copy()
        if key=='suspension':p['shift']=np.array(p['shift'])+[0,0,66]
        matrices,_=evaluate(joints,controls,p)
        for k,m in matrices.items():
            b=rig.pose.bones.get(k)
            if not b:continue
            base=rig.data.bones[k].matrix_local
            actual=b.matrix@base.inverted()
            rot=np.array(actual.to_3x3())*AXIS[:,None]*AXIS[None,:]
            error=float(np.abs(rot-m[:3,:3]).max())
            x=np.array(b.head)*AXIS/U
            expected=m[:3,:3]@joints[k][1]+m[:3,3]
            dist=float(np.linalg.norm(x-expected)*1.75)
            distance=max(dist,distance)
            angle=max(error,angle)
            values.append((k,i,dist,error))
    record=report['clips'][actor+' '+key]={'tests':len(values),'maxMM':distance,'maxBasisError':angle,'worst':max(values,key=lambda v:v[2])}
    print('QA',actor,key,record,flush=True)
for a in cast:
    rig=rigs[a]
    print('BASE',rig.name,rig.location[:],rig.rotation_euler[:],rig.animation_data.action.name,flush=True)
    for k,item in tracks[a].items():
        label={'steps':'Side steps','drill':'Footwork','suspension':'Suspension test'}[k]
        act=activation(a,label)
        assert abs(act.frame_range[1]-len(item['poses']))<1e-4
        verify(a,k,item['poses'])
if not study:
    props=bpy.data.collections['R / Props'].all_objects
    for act in bpy.data.actions:
        if not act.name.startswith('White Rabbit • '):continue
        label=act.name.split(' • ')[-1]
        on=label in ['The invitation','Check the time']
        activation('Rabbit',label)
        sc.frame_set(39)
        bad=[o.name for o in props if o.hide_render==on or o.hide_viewport==on]
        report['props'][label]={'enabled':on,'objects':len(props),'bad':len(bad)}
        if bad:print('BAD prop',act.name,len(bad),bad[0])
    inside=bpy.data.collections['02 • Inside Alice']
    outer=bpy.data.collections['01 • Costume and body']
    assert inside.hide_render and inside.hide_viewport
    inside.hide_viewport=inside.hide_render=False
    outer.hide_viewport=outer.hide_render=True
    solids=[ob for ob in inside.all_objects if ob.get('socket')]
    filaments=[ob for ob in inside.all_objects if ob.get('Origin')]
    print('ELEMENTS',len(solids),len(filaments),flush=True)
    for o in solids:assert o.parent==rigs['Alice'] and o.parent_type=='BONE'
    activation('Alice','Side steps')
    lengths=[]
    for frame in [1,43,75,97,135,174]:
        sc.frame_set(frame)
        for o in filaments:
            c=next(iter(o.constraints))
            pt=o.matrix_world@Vector((0,c.rest_length,0))
            lengths.append((pt-c.target.matrix_world.translation).length*1000)
    report['inside']={'rigid':len(solids),'segments':len(filaments),'maxGapMM':max(lengths)}
    print('ANATOMY',report['inside'],flush=True)
    inside.hide_viewport=inside.hide_render=True
    outer.hide_viewport=outer.hide_render=False
    for label in ('The invitation','Check the time','Side steps','Footwork','Ballet balance','Guard & reach'):
        acts=[activation(a,label) for a in cast]
        proximity=[]
        for frame in range(1,int(acts[0].frame_range[1])+1,12):
            sc.frame_set(frame)
            ext=[]
            for a in cast:
                rig=rigs[a]
                pts=[(rig.matrix_world@p.head).x for p in rig.pose.bones if not p.name.startswith(('Watch','Hour','Minute','Sweep'))]
                ext.append([min(pts),max(pts)])
            proximity.append(1000*(ext[1][0]-ext[0][1]))
        print('JOINT horizontal gap',label,round(min(proximity),2),flush=True)
        report['extents'][label]=round(min(proximity),2)
(file.parent/(file.stem+'-qa.json')).write_text(json.dumps(report,indent=2))
assert max(e['maxMM'] for e in report['clips'].values())<.005
assert max(e['maxBasisError'] for e in report['clips'].values())<.00001
assert not any(v['bad'] for v in report['props'].values())
if not study:
    assert len(solids)==206 and len(filaments)==110
    assert max(lengths)<.005
print('VERIFIED',file.name)
