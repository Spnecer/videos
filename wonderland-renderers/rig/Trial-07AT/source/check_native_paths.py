"""Reopen the saved study in Blender and sample its actual constraints and drivers.

Run in background with --disable-autoexec. Expected locations are calculated
from the pose matrices and independent rest landmarks in Mechanism.json.
All lengths in the report use the display scale (1 Blender unit = 1000 mm).
"""
import json,sys,bpy,math
from pathlib import Path
from mathutils import Vector, Quaternion

sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.dont_write_bytecode=True
from forms import world
from axes import evaluate
args=sys.argv[sys.argv.index('--')+1:]
data=json.loads(Path(args[0]).read_text())
out=Path(args[1])
stride=int(args[2]) if len(args)>2 else 13
scene=bpy.context.scene
rig,=[o for o in scene.objects if o.type=='ARMATURE']
bones=rig.data.bones
bl=bpy.data.objects
inv={b.name:b.matrix_local.inverted() for b in bones}
probes={k:[(inv[k]@world([r+v for r,v in zip(row[1],offset)]),Vector([r+v for r,v in zip(row[1],offset)]))
           for offset in [(0,0,0),(10,0,0),(0,10,0),(0,0,10)]] for k,row in data['joints'].items()}
specs=[]
segments=drivers=groups=0
for rec in data['paths']:
    anchors=[(k,inv[k]@world(p)) for k,p in rec['anchors']]
    pieces=[]
    for i,((k,p),(l,q)) in enumerate(zip(anchors,anchors[1:])):
        o=bl[rec['name']+' • '+str(i)]
        assert o.parent==rig and o.parent_bone==k
        con,=o.constraints
        assert con.type=='STRETCH_TO' and con.target.parent_bone==l
        assert con.target.parent==rig and con.influence==1 and not con.mute
        ref=(bones[k].matrix_local@p-bones[l].matrix_local@q).length
        assert abs(ref-con.rest_length)<.000001
        # The mesh is a tube with 19 rings of 12 vertices, including both end rings.
        assert len(o.data.vertices)==19*12
        h=sum((v.co for v in o.data.vertices[-12:]),Vector())/12.
        assert (h-Vector((0,con.rest_length,0))).length<.000001
        belly=rec['kind']=='Muscle' and i==rec['belly']
        grouped=belly and rec.get('volumePath',False)
        if grouped:
            groups+=1
            if any(a!=b for (a,_),(b,_) in zip(anchors,anchors[1:])):
                dr=o.animation_data.drivers
                assert len(dr)==2 and sorted(x.array_index for x in dr)==[0,2]
                for x in dr:
                    assert x.data_path=='scale' and x.driver.is_simple_expression
                drivers+=2
            assert con.volume=='NO_VOLUME'
        pieces.append((o,con.target,h,con.rest_length,belly,grouped))
        segments+=1
    specs.append((rec['name'],anchors,pieces,sum(p[3] for p in pieces)))
assert len(specs)==124 and segments==512
result=dict(paths=len(specs),segments=segments,guidedBellies=groups,widthDrivers=drivers,
            unit='mm at display scale',sampled=0,poses={},worst={},ranges={})
def update(key,val,name):
    if key not in result['worst'] or val>result['worst'][key][0]:
        result['worst'][key]=[float(val),clip,frame,name,unit]
def swing(k):
    bone=rig.pose.bones[k]
    return (bone.parent.bone.matrix_local.inverted()@bone.bone.matrix_local).inverted() @ (bone.parent.matrix.inverted()@bone.matrix)
def sample():
    scene.frame_set(frame)
    W=rig.matrix_world
    mats={b.name:W@b.matrix for b in rig.pose.bones}
    reference=evaluate(data['joints'],data['controls'],data['motionsData'][clip][frame-1])[0]
    for k,points in probes.items():
        m=reference[k]
        bone=rig.pose.bones[k].matrix
        for local,rest in points:
            expected=world(m[:3,:3]@rest+m[:3,3])
            update('placementMM',1000*(bone@local-expected).length,k)
    for l in ['.L','.R']:
        src=swing('Radius'+l).to_quaternion()
        dest=swing('HalfRoll'+l).to_quaternion()
        # Equal weights on the unit 4-sphere give the exact geodesic
        # midpoint after normalisation, including small near-neutral turns.
        src.normalize()
        dest.normalize()
        if src.w<0:src.negate()
        ideal=Quaternion((1.+src.w,src.x,src.y,src.z)).normalized()
        error=min(sum((a-b)**2 for a,b in zip(ideal,dest)),sum((a+b)**2 for a,b in zip(ideal,dest)))
        update('halfRollDegrees',math.degrees(4*math.asin(.5*math.sqrt(error))),'HalfRoll'+l)
    for name,anchors,pieces,neutral in specs:
        pts=[mats[k]@p for k,p in anchors]
        live=sum((u-v).length for u,v in zip(pts,pts[1:]))/unit
        width=max(.8,min(1.3,(neutral/live)**.425))
        for i,(o,t,h,length,belly,grouped) in enumerate(pieces):
            m=o.matrix_world
            update('originMM',1000*(m.translation-pts[i]).length,o.name)
            update('endMM',1000*(m@h-pts[i+1]).length,o.name)
            update('targetMM',1000*(t.matrix_world.translation-pts[i+1]).length,o.name)
            if not grouped:continue
            if o.animation_data:
                assert all(d.driver.is_valid for d in o.animation_data.drivers),o.name
            sx,_,sz=m.to_scale()
            update('width',max(abs(sx/unit-width),abs(sz/unit-width)),o.name)
            if name in ['Biceps.L','Quadriceps.L','Gastrocnemius.L','Triceps.L']:
                r=result['ranges'].setdefault(name,dict(neutralMM=neutral*1000,rangeMM=[1e6,0],width=[10,0]))
                for key,val in (('rangeMM',live*1000),('width',sx/unit)):
                    r[key]=[min(r[key][0],val),max(r[key][1],val)]
    result['sampled']+=1
for clip,(label,duration) in data['motions'].items():
    action,=[x for x in bpy.data.actions if x.name.endswith(' • '+label)]
    rig.animation_data.action=action
    last=duration*24+1
    tests=sorted(set(range(1,last+1,stride)).union([n for n in [1,35,36,49,52,97,109,136,last] if n<=last]))
    result['poses'][clip]=tests
    unit=1.
    for frame in tests:sample()
    print(clip,'sampled',len(tests),'running maxima',result['worst'],flush=True)
clip='rise'
for unit in [.5,1.3]:
    rig.scale=(unit,)*3
    for frame in [1,49]:sample()
out.write_text(json.dumps(result,indent=2,allow_nan=False))
print('Checked',result['sampled'],'poses',segments,'linked segments',drivers,'width drivers',result['ranges'],flush=True)
for k,epsilon in dict(placementMM=.005,originMM=.005,endMM=.005,targetMM=.005,width=.00015,halfRollDegrees=.0002).items():
    assert result['worst'][k][0]<epsilon,(k,result['worst'][k])
