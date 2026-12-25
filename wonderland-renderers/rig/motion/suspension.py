"""Simulate a marionette under gravity in Blender's rigid body world.

The hand-sized, linked collision proxies drive the existing rigid segments.
Only the pelvis is supported by a moving handle. Every other proxy is dynamic.
"""
import bpy,bmesh,sys,math,json
import numpy as np
from pathlib import Path
from mathutils import Quaternion,Vector,Matrix
sys.path.insert(0,str(Path(__file__).parent))
from kinematics import *

args=sys.argv[sys.argv.index('--')+1:]
TAG=args[0] if args else 'Swing-01'
OUT=ROOT/'Motion-lab'/TAG
OUT.mkdir(exist_ok=True,parents=True)
JOINTS,C,INFO=load()
S=bpy
S.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='Suspended puppet'
sc.render.fps=24
duration=7
sc.frame_start=1;sc.frame_end=24*duration+1
sc.gravity=[0,0,-9.81]
sc.unit_settings.system='METRIC'
bpy.ops.rigidbody.world_add()
rb=sc.rigidbody_world
rb.substeps_per_frame=92
rb.solver_iterations=65
rb.time_scale=1
rb.use_split_impulse=True
rb.point_cache.frame_start=1;rb.point_cache.frame_end=sc.frame_end
bodies={};relation={};rest={};points={};hinges={}
U=.00175
F=np.array([1.,-1.,1.])
HEIGHT=.177
def p(x):return Vector(x*U*F+[0,0,HEIGHT])
def to_model(x):return (np.array(x)-[0,0,HEIGHT])*F/U
def material(key,rgb):
    m=bpy.data.materials.new(key);m.diffuse_color=(*rgb,1);m.roughness=.47
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=m.diffuse_color
    return m
bronze=material('Brass',(.55,.23,.043))
porcelain=material('Porcelain',(.78,.67,.491))
verdigris=material('Verdigris',(.035,.262,.245))
support=material('Support',(.114,.077,.064))
def active(ob):
    if bpy.context.view_layer.objects.active:bpy.context.view_layer.objects.active.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob

def segment(key,parent,base,tip,r,mass,mat,style='CAPSULE'):
    a=p(np.array(base));b=p(np.array(tip))
    radius=r*U
    h=(b-a).length
    mid=(a+b)*.5
    ds=bpy.data.meshes.new(key)
    bm=bmesh.new()
    if style=='CAPSULE':
        bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=radius)
        for v in bm.verts:v.co.z+=(.5*h if v.co.z>0 else -.5*h)
    elif style=='SPHERE':
        bmesh.ops.create_icosphere(bm,subdivisions=3,radius=radius)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ds);bm.free()
    ob=bpy.data.objects.new(key,ds)
    ds.materials.append(mat)
    for poly in ds.polygons:poly.use_smooth=True
    sc.collection.objects.link(ob)
    ob.location=mid
    ob.rotation_mode='QUATERNION'
    if (b-a).length>1e-6:ob.rotation_quaternion=(b-a).to_track_quat('Z','Y')
    active(ob)
    bpy.ops.rigidbody.object_add(type='ACTIVE')
    rigid=ob.rigid_body
    rigid.collision_shape=style
    rigid.mass=mass;rigid.friction=.54;rigid.restitution=.026
    rigid.use_margin=True;rigid.collision_margin=.0005
    rigid.linear_damping=.23;rigid.angular_damping=.586
    rigid.use_deactivation=False
    rigid.kinematic=not parent
    bodies[key]=ob;relation[key]=parent
    if parent:points[key]=p(JOINTS[key][1])
    return ob

def figure():
    segment('Pelvis',None,(-18,-1,483),(18,-1,483),24,2.4,support)
    segment('Spine','Pelvis',(0,0,523),(0,0,573),24,1.8,porcelain)
    segment('Chest','Spine',(0,0,583),(0,0,623),31,1.94,bronze)
    segment('Neck','Chest',(0,0,639),(0,0,684),12,.32,porcelain)
    segment('Head','Neck',(0,0,747),(0,0,747),54,1.43,porcelain,'SPHERE')
    for s,k in ((1,'.L'),(-1,'.R')):
        for name,parent,rad,mass,mat in [
            ('UpperArm','Chest',13,.58,porcelain),
            ('Forearm','UpperArm',11,.413,verdigris),
            ('Hand','Forearm',11,.204,bronze),
            ('Thigh','Pelvis',17,1.85,porcelain),
            ('Shin','Thigh',14,1.12,verdigris),
            ('Foot','Shin',12,.317,bronze)]:
            _,a,b=JOINTS[name+k]
            parent=parent if parent in ['Chest','Pelvis'] else parent+k
            if name=='Foot':
                a=np.array([s*35,-4,25]);b=np.array([s*35,50,21])
            elif name=='Hand':
                a=a*.76+b*.24;b=a*.13+b*.87
            else:
                along=unit(b-a)
                a=a+along*rad*.64;b=b-along*rad*.64
            segment(name+k,parent,a,b,rad,mass,mat)

def connections():
    basis_flip=-F[:,None]
    for key,point in points.items():
        par=relation[key]
        ch=C[key]
        axes=triad(ch)
        frame=basis_flip*axes
        ob=bpy.data.objects.new('Joint • '+key,None)
        ob.empty_display_type='ARROWS'
        ob.empty_display_size=.052
        sc.collection.objects.link(ob)
        ob.location=point
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=Matrix(frame.tolist()).to_quaternion()
        active(ob)
        bpy.ops.rigidbody.constraint_add(type='GENERIC')
        con=ob.rigid_body_constraint
        # Blender's generic constraint measures the inverse relative frame.
        # Put the moving end first so its XYZ angles follow the rig's order.
        con.object1=bodies[key];con.object2=bodies[par];con.disable_collisions=True
        con.use_override_solver_iterations=True;con.solver_iterations=72
        for i,k in enumerate('xyz'):
            setattr(con,'use_limit_lin_'+k,True)
            setattr(con,'limit_lin_'+k+'_lower',0.)
            setattr(con,'limit_lin_'+k+'_upper',0.)
            setattr(con,'use_limit_ang_'+k,True)
            if i>=len(ch):lo=hi=0
            else:
                _,axis,low,high=ch[i]
                lo,hi=max(-67,low),min(67,high)
                # The suspension permits a compact subset of each authoring range.
                if key in ['Spine','Chest','Neck','Head']:lo,hi=-6,6
                if key.startswith('UpperArm'):lo,hi=[(-32,62),(-30,60),(-32,32)][i]
                if key.startswith('Thigh'):lo,hi=[(-5,21),(-20,40),(-19,19)][i]
                if key.startswith(('Foot','Hand')):lo*=.74;hi*=.74
                if np.dot(axis,axes[:,i])<0:lo,hi=-hi,-lo
            setattr(con,'limit_ang_'+k+'_lower',radians(lo))
            setattr(con,'limit_ang_'+k+'_upper',radians(hi))
        hinges[key]=ob
    bpy.context.view_layer.update()
def drive(t):
    # Small changes to the pivot are the only powered motion in this example.
    a=math.exp(-((t-1.42)/.26)**2)
    b=math.exp(-((t-2.29)/.295)**2)
    q=math.exp(-((t-3.28)/.24)**2)
    swing=math.exp(-((t-4.18)/.27)**2)
    return Vector((.149*a-.134*b,-.171*q+.14*swing,.032*(a+b)+.083*q+.042*swing))
figure()
connections()
active(bodies['Pelvis'])
bpy.context.view_layer.update()
rest={k:o.matrix_world.copy() for k,o in bodies.items()}
locals_={k:{i:rest[i].inverted()@v for i in [k,relation[k]]} for k,v in points.items()}
for i in range(sc.frame_end):
    ob=bodies['Pelvis']
    ob.location=rest['Pelvis'].translation+drive(i/24)
    ob.keyframe_insert('location',frame=1+i)
sc.frame_set(1)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(TAG+'.blend')),compress=True)
frames=[]
locations=[]
errors={k:[] for k in points}
clamp={k:[] for k in points}
rotation_loss={k:[] for k in points}
delta={k:[] for k in bodies}
for i in range(1,sc.frame_end+1):
    sc.frame_set(i)
    bpy.context.view_layer.update()
    world={k:ob.matrix_world.copy() for k,ob in bodies.items()}
    turns={k:np.asarray((w@rest[k].inverted()).to_3x3())*F[None,:]*F[:,None] for k,w in world.items()}
    output={'shift':(np.asarray(world['Pelvis'].translation-rest['Pelvis'].translation)*F/U).tolist()}
    for key in points:
        parent=relation[key]
        def pivot(k):return world[k]@locals_[key][k]
        errors[key].append((pivot(parent)-pivot(key)).length*1000)
        rot=turns[parent].T@turns[key]
        vec=angles(rot,C[key]);bounded=limit(vec,C[key])
        clamp[key].append(float(max(abs(vec-bounded))))
        rotation_loss[key].append(turn_error(rot,unpack(bounded,C[key])))
        output[key]=bounded.round(5).tolist()
    posed,_=evaluate(JOINTS,C,output)
    for k,obj in world.items():
        base=to_model(rest[k].translation)
        center=posed[k][:3,:3]@base+posed[k][:3,3]
        delta[k].append(float(np.linalg.norm(center-to_model(obj.translation))*1.75))
    frames.append(output)
    locations.append({k:[list(row) for row in obj] for k,obj in world.items()})
summary={}
for k in points:
    rec=summary[k]=dict(driftMM=round(max(errors[k]),5),clampDeg=round(max(clamp[k]),5),
                         lossDeg=round(max(rotation_loss[k]),5),centerErrorMM=round(max(delta[k]),5),
                         low=np.round(np.min([v[k] for v in frames],0),3).tolist(),
                         high=np.round(np.max([v[k] for v in frames],0),3).tolist())
    print(k,*rec.values())
report={'bodies':len(bodies),'connections':len(points),'frames':len(frames),'checks':summary}
(OUT/'checks.json').write_text(json.dumps(report,indent=2))
(OUT/'sample.json').write_text(json.dumps(dict(seconds=duration,frequency=24,poses=frames),separators=(',',':')))
(OUT/'world.json').write_text(json.dumps(locations,separators=(',',':')))
print('Recorded',len(frames),'frames',flush=True)
