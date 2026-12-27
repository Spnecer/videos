"""Build the jointed engineering model with the Python included in portable FreeCAD.
Physical coordinates are millimetres. Each moving group has a local origin so the
same pivots survive CAD placement changes, Blender posing and glTF skinning.
"""
import os,sys

if sys.platform=='win32':
    folder=os.path.dirname(sys.executable)
    dll=os.add_dll_directory(folder)
    sys.path.insert(0,folder)
import FreeCAD as App, Part, MeshPart
import os,sys,json,math,re,time
import numpy as np
from pathlib import Path
from axes import evaluate,rotation,unit
import stops

ROOT=Path(__file__).resolve().parents[1]
study=int(sys.argv[sys.argv.index('--study')+1]) if '--study' in sys.argv else 5
if study not in (3,4,5,6,7,8,9):raise ValueError('Specify study 3 through 9')
if study>=9:import girdle
constant=study>=9 and '--open-head' not in sys.argv
if constant:import crown
if study>=8:import glenoid
if study>=7:import elbow
if study>=6:import wrist
if study>=5:import atlas
OUT=ROOT/'Mechanism'/('study-%02d'%study)
FILE='Mechanism-%02d.FCStd'%study
if '--trial' in sys.argv:OUT=ROOT.parent/'work'/'fit'/sys.argv[sys.argv.index('--trial')+1]
OUT.mkdir(exist_ok=True,parents=True)
if (OUT/FILE).exists():raise FileExistsError(OUT)
input_frames=Path(sys.argv[sys.argv.index('--frames')+1]) if '--frames' in sys.argv else ROOT.parent/'work'/'fit'/'sockets07-alice.json'
schema=json.loads(input_frames.read_bytes())
# Keep the actuated body. Remove posing helpers with no CAD solid, such
# as cloth handles, gaze targets and the eyelid and hair controls.
spec={k:v for k,v in schema['joints'].items() if not k.startswith(('Eye','UpperLid','LowerLid','Brow','Skirt','Hair','Curl','HalfRoll'))}
controls={k:v for k,v in schema['controls'].items() if k in spec}
linked=stops.shoulder_stops() if constant else {}
manifest=dict(joints=spec,controls=controls,unitMM=schema['unitMM'],landmarks=schema['landmarks'])
if linked:manifest['coupledStops']=linked
(OUT/'frames.json').write_text(json.dumps(manifest,indent=1))
layout={k:np.asarray(p) for k,p in schema['landmarks'].items()}
M=schema['unitMM']
F=np.array([1.,-1.,1.])
v=App.Vector
def vector(x):return v(*map(float,x))
def mm(x):return vector(np.asarray(x)*M*F)
def label(key):return re.sub(r'[^A-Za-z0-9]','',key)
def log(*msg):print('KINEMATICS',*msg,flush=True)
def expr(v):return 'vector('+';'.join(str(round(float(x),9)) for x in v)+')'

class Mechanism:
    def __init__(self):
        d=self.doc=App.newDocument("Figure")
        d.Label='Articulated study %02d'%study
        self.v=d.addObject("App::VarSet","Motion")
        self.v.Label='01   Joint angles'
        self.root=d.addObject("App::Part","Armature")
        self.root.Label='02   Kinematic chain'
        self.frames={}; self.records=[];self.shapes={};self.params={}
        self.raw_shapes={};self.seats=[]
        for key,(parent,head,tail) in spec.items():
            body=d.addObject('App::Part','Axis'+label(key))
            body.Label='Axis · '+key
            (self.frames[parent] if parent else self.root).addObject(body)
            body.Placement=App.Placement(mm(np.asarray(head)-spec[parent][1]) if parent else mm(head),App.Rotation())
            commands=[]
            for j,(description,u,lo,hi) in enumerate(controls.get(key,[])):
                name=label(key)+label(description)
                self.params[key,j]=name
                self.v.addProperty('App::PropertyAngle',name,key.replace('.',' '),f'{description}    {lo} to {hi} degrees')
                # Reflection across the forward dimension reverses the axial vector.
                amount=f'min({hi} deg;max({lo} deg;Motion.{name}))'
                if key in linked and linked[key]['axis']==j:
                    amount=stops.expression(amount,linked[key],controls,self.params)
                commands.append('rotation('+expr(-F*u)+';'+amount+')')
            if commands:
                body.setExpression("Placement.Rotation",' * '.join(commands))
            self.frames[key]=body
        d.recompute()
        assert all('Invalid' not in b.State for b in self.frames.values())
    def place(self,key,pose):
        for j,value in enumerate(pose):
            setattr(self.v,self.params[key,j],value)
        self.doc.recompute()
    def bone(self,name,region,joint,shape):
        assert name not in self.shapes,name
        assert shape.isValid() and len(shape.Solids)==1,(name,'solid check')
        if shape.Volume<0:shape.reverse()
        assert shape.Volume>0,name
        if '--unseated' not in sys.argv:
            # Cut an exact seat where two intentionally contacting parts
            # travel on the same frame. Keep the two parts individually editable.
            raw=shape.copy()
            for other,target in self.raw_shapes.get(joint,[]):
                if not target.BoundBox.intersect(raw.BoundBox):continue
                if name.startswith(('Frontal','Occipital','Parietal','Temporal')):continue
                original=shape.Volume
                try:
                    cut=shape.cut(target)
                    pieces=sorted(cut.Solids,key=lambda ob:abs(ob.Volume),reverse=True)
                    if len(pieces)==0 or not cut.isValid():raise ValueError('invalid result')
                    result=pieces[0]
                    if result.Volume<0:result.reverse()
                    removed=original-result.Volume
                    if removed<.0005:continue
                    fraction=result.Volume/original
                    if fraction<.205:raise ValueError('insufficient wall')
                    if len(pieces)>1 and sum(abs(p.Volume) for p in pieces[1:])>result.Volume*.041:raise ValueError('split part')
                    shape=result
                    entry=dict(name=name,seat=other,removedMM3=round(removed,5),retained=round(fraction,6))
                    self.seats.append(entry)
                    log('seat',name,other,round(fraction,3))
                except Exception as exc:
                    raise RuntimeError('CAD seat failed for '+name+' against '+other) from exc
            self.raw_shapes.setdefault(joint,[]).append((name,raw))
        if study>=5 and name=='Sacrum':shape=atlas.sacral_cap(Part,vector,M,shape)
        obj=self.doc.addObject("Part::Feature","Bone"+label(name))
        self.frames[joint].addObject(obj)
        obj.Label=name
        for key,value in [('Region',region),('ParentAxis',joint),('PartNumber',str(len(self.records)+1).zfill(3))]:
            obj.addProperty("App::PropertyString",key,"Register")
            setattr(obj,key,value)
        bearing=study>=5 and name in ('C1 vertebra','Occipital')
        fine=study>=6 and name.startswith(('Radius.','Lunate.'))
        if study>=7 and name.startswith(('Humerus.','Ulna.')):fine=True
        if study>=8 and name.startswith('Scapula.'):fine=True
        if study>=9 and (name.startswith('Clavicle.') or name=='Sternum'):fine=True
        mesh,faces=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.024 if fine else .052 if bearing else .37,
            AngularDeflection=.189 if fine else .216 if bearing else .51,Relative=False).Topology
        xyz=np.asarray([[p.x,p.y,p.z] for p in mesh])/M*F
        # The tessellated reference geometry is still in the shared rest frame.
        self.records.append(dict(name=name,joint=joint,region=region,mm3=round(shape.Volume,3),
            points=xyz.round(5).tolist(),faces=faces))
        local=shape.copy()
        local.translate(-mm(spec[joint][1]))
        obj.Shape=local
        self.shapes[name]=obj
        return obj
    def check(self,pose):
        for key,values in pose.items():
            for j,value in enumerate(values):setattr(self.v,self.params[key,j],float(value))
        self.doc.recompute()
        matrices,_=evaluate(spec,controls,stops.apply(linked,controls,pose))
        worst=0.
        for key,node in self.frames.items():
            target=matrices[key]
            p=placement(node)
            origin=np.asarray(spec[key][1])
            for ref in [np.zeros(3),np.array([3,5,7])]:
                truth=mm(target[:3,:3]@(origin+ref)+target[:3,3])
                worst=max((p.multVec(mm(ref))-truth).Length,worst)
        for key,values in pose.items():
            for j,value in enumerate(values):setattr(self.v,self.params[key,j],0.)
        self.doc.recompute()
        assert worst<.0005,(worst,key)
        return worst

def placement(obj):
    m=obj.Placement
    while obj.getParentGeoFeatureGroup():
        obj=obj.getParentGeoFeatureGroup()
        m=obj.Placement.multiply(m)
    return m

def loft(rows,axis=None,guide=(0,1,0),ruled=False):
    """Loft oval sections. Each row has centre, lateral and sagittal radii."""
    paths=np.asarray([pt for pt,w,h in rows])
    t=unit(paths[-1]-paths[0]) if axis is None else unit(axis)
    helper=unit(guide)
    if abs(helper@t)>.98:helper=unit([1,.01,0])
    x=unit(np.cross(t,helper))
    z=unit(np.cross(x,t))
    wires=[]
    for p,w,h in rows:
        center=mm(p)
        if abs(w-h)<.00001:w=h*1.00001
        curve=Part.Ellipse(center+mm(x*w),center+mm(z*h),center) if w>=h else Part.Ellipse(center+mm(z*h),center-mm(x*w),center)
        # Match the seams if one dimension overtakes the other in the loft.
        edge=curve.toShape(0,math.tau) if w>=h else curve.toShape(-math.pi/2,1.5*math.pi)
        wires.append(Part.Wire([edge]))
    return Part.makeLoft(wires,True,ruled,False,4)

def pebble(center,r,tilt=0):
    c=np.array(center)
    w,d,h=r
    u=rotation([0,1,0],tilt)@np.array([0,0,1])
    return loft([(c+u*z*h,w*t,d*t) for z,t in [(-1,.38),(-.78,.79),(-.12,1),(.67,.87),(1,.39)]])

def finger_shaft(a,b,width):
    # Round off both ends of each rigid link inside the sweep envelope
    # of the finger hinges. Preserve the pivot spacing and axial seats.
    ray=b-a;length=np.linalg.norm(ray)
    rows=[]
    for f,section in [(0,.26),(.068,.78),(.166,1.08),(.30,.9),(.52,.72),(.71,.74),(.834,.96),(.932,.68),(1,.281)]:
        radius=min(section*width,.876*(.36+length*f),.865*(.45+length*(1-f)))
        rows.append((a+f*ray,radius,radius))
    return loft(rows)

def shaft(a,b,width=1.,swell=1.,bend=(0,0,0),depth=1.):
    a=np.asarray(a);b=np.asarray(b)
    rows=[]
    for k,r in [(0,1.12),(.063,1.41),(.2,1),(.53,.73),(.77,.85),(.938,1.34),(1,1.02)]:
        m=r*width*(1+(swell-1)*k)
        rows.append((a+(b-a)*k+np.asarray(bend)*math.sin(k*math.pi),m,m*depth))
    return loft(rows)

def upper(mc,s,l):
    r=np.array([s,1,1])
    S,E,W,D,O=[layout[k] for k in ('shoulder','elbow','wrist','down','out')]
    f=np.array([0,1,0])
    if study>=6:cup,pin=wrist.parts(Part,mm(W*r),mm(D*r),mm(f))
    if study>=7:cuff,post=elbow.parts(Part,mm(E*r),mm(O*r),mm(D*r),mm(f))
    def bone(name,axis,shape):
        if study>=7:
            if name=='Humerus':
                if constant:shape=crown.shape(Part,shape,mm(S*r),mm(D*r),mm(f))
                shape=elbow.extend(shape,cuff)
            if name=='Ulna':shape=elbow.extend(shape,post)
        if study>=6:
            if name=='Radius':shape=wrist.extend(shape,cup)
            if name=='Lunate':shape=wrist.extend(shape,pin)
        return mc.bone(name+l,'Upper limb',axis+l,shape)
    # The recessed inner face clears the pronating radial head and
    # the ulna as the elbow folds. The outer wall carries the joint.
    def cap(t,u,offset,w,d):
        # Keep the shoulder envelope inside the deltoid at full reach.
        flare=np.interp(t,[-9.,-4.,5.,12.,32.],[.634,.632,.64,.656,.993]) if study>=4 else 1.
        if study>=4:
            # Front of the head passes under the armpit in Guard.
            offset-=np.interp(t,[-9.,-3.,8.,14.,26.],[0.,.16,.71,.67,0.])
        t*=flare if t<0 else 1.
        return (S+D*t+O*u+offset*f)*r,w*flare,d*flare
    bone('Humerus','UpperArm',loft([cap(t,u,offset,w,d) for t,u,offset,w,d in [
        (-8.9,0,0,2.52,2.6),(-6.24,-.38,0,6.53,6.7),(-1,-.28,0,9.18,9.3),
        (3,0,0,8.78,8.68),(10,1,0,6.8,6.7),
        (25,1.25,0,5.75,6.1),(68,.7,0,4.7,4.4),(91,-.7,-.15,4.25,4.52),
        (98,-.3,-1.7,5.,4.6),(104,0,-3.55,6.8,4.33),(108,0,-4.75,8.9,3.98),
        (110.9,0,-5.43,8.17,2.52),(112,0,-5.6,5.2,1.29)]],axis=D*r))
    def fore(name,joint,rows):
        def rolling(t,u,z,w,d):
            if study>=4:
                # The back of the elbow is compressed in a deep fold.
                # Retain the wrist and the oblique forearm roll axis.
                if name=='Ulna':
                    k=np.interp(t,[-2.,1.,6.,13.,24.],[1.,.945,.707,.291,0.])
                    u+=.755*k
                    z+=1.46*k
                    w*=1.-.195*k
                    d*=1.-.203*k
                    # Round the proximal cap about the elbow axle. The rear
                    # tip passes beneath the extensor side at full flexion.
                    k0=np.interp(t,[-2.,1.,6.,13.],[1.,.51,.11,0.])
                    k1=np.interp(t,[-2.,1.,6.,13.],[0.,.43,1.,0.])
                    z+=.82*k0-.172*k1
                    d*=1.-.091*k0-.096*k1
                    t+=1.41*k+.413*k0
                    m=np.interp(t,[26.,54.,76.,91.],[0.,1.,.75,0.])
                    u*=1.-.139*m
                    z*=1.-.128*m
                    # Preserve the dorsal bow where the radius passes this
                    # shaft in pronation. Both adjustments vanish at the seats.
                    z-=.487*np.interp(t,[29.,54.,76.,91.],[0.,1.,.75,0.])
                    w*=1.-.079*m
                    d*=1.-.086*m
                else:
                    k=np.interp(t,[16.,26.,49.,74.,91.],[0.,.57,1.,1.,0.])
                    u*=1.-.184*k
                    u+=.482*np.interp(t,[26.,49.,74.,91.],[0.,.97,1.,0.])
                    z*=1.-.129*k
                    w*=1.-.109*k
                    d*=1.-.101*k
                    m=np.interp(t,[1.,4.,9.,16.,78.,91.,96.,100.],[.82,1.,.68,0.,0.,.61,1.,.51])
                    w*=1.-.161*m
                    d*=1.-.194*m
                    cap=np.interp(t,[1.,3.,5.5,9.,16.],[.568,.997,.942,.41,0.])
                    z-=.563*cap
                    u-=.191*cap
                    w*=1.-.548*cap
                    d*=1.-.472*cap
            return (E+D*t+O*u+f*z)*r,w,d
        return bone(name,joint,loft([rolling(*row) for row in rows],axis=D*r))
    fore('Ulna','Forearm',[
        (-2,-3.9,-6.8,2.4,1.5),(1,-3.9,-4.8,4,3.8),(6,-4.1,-2.8,4.85,5.15),
        (13,-4.8,-1.8,4,3.95),(29,-5.7,-2.7,3.05,3.25),
        (54,-5,-4,2.62,2.66),(76,-2.8,-4.8,2.18,2.34),
        (91,-1.1,-4.5,2.1,2.1),(96.8,-.25,-4.1,3.21,3.05),(98.03,-.03,-4.1,2.34,2.12),(98.85,0,-4.1,.94,1.05)])
    fore('Radius','Radius',[
        (1.7,4.65,0,3.32,3.46),(3.1,4.65,0,3.74,3.86),(5.5,4.65,.2,3.57,3.5),
        (9,4.62,.63,2.66,2.78),(16,4.58,2,2.45,2.65),
        (26,5.4,3.95,2.4,2.53),(49,5.72,5.4,2.38,2.67),
        (74,4.3,5.12,2.71,2.61),(91,2.35,4.56,3.27,3.13),
        (96.4,.51,4.17,5.36,3.97),(98.75,.15,4.1,4.24,3.65),(99.75,0,4.1,2.12,2.08)])
    # Rounded seats leave room for the wrist to turn between the forearm and the carpals.
    def local(t,fwd,lat=0):return (W+D*t+O*lat+f*fwd)*r
    for i,name in enumerate(['Scaphoid','Lunate','Triquetrum','Pisiform','Trapezium','Trapezoid','Capitate','Hamate']):
        t=3.0 if i<4 else 7.3
        forward=[5.7,1.2,-3,-5.25,7,2.45,-1.78,-6.38][i]
        lat=[0,0,0,-3.7,0,0,0,0][i]
        bone(name,'Hand',pebble(local(t,forward,lat),(2.09,1.92,1.96),-37*s))
    for j,key in enumerate(['Thumb','Index','Middle','Ring','Little']):
        joint=key+l
        start=np.array(spec[joint][1])
        a=local(9.84,[0,6.93,2.4,-1.92,-6.47][j])
        end=start-.95*D*r
        anchor='Hand'
        if key=='Thumb':
            # Metacarpal 1 rotates with the thumb saddle, independent
            # from the other four fixed rays of the palm.
            anchor='ThumbBase'
            root=np.array(spec[anchor+l][1])
            ray=unit(start-root)
            a=root+.31*ray;end=start-.82*ray
        bone('Metacarpal '+str(j+1),anchor,shaft(a,end,1.218 if j==0 else 1.17,.93))
        for seg,suffix in [('Proximal',''),('Middle','Mid'),('Distal','Tip')]:
            k=key+suffix
            if k+l not in spec:continue
            u,b=np.array(spec[k+l][1:])
            a=u+.36*unit(b-u);end=b-.45*unit(b-u)
            width=1.23 if not suffix else 1.027
            if study>=4 and key=='Little' and suffix=='Tip':
                end-=.455*unit(b-u)
                width=.888
            bone(key+' '+seg,k,finger_shaft(a,end,width))

def lower(mc,s,l):
    r=np.array([s,1,1])
    H,K,A=[layout[k] for k in ('hip','knee','ankle')]
    def bone(name,axis,shape):return mc.bone(name+l,'Lower limb',axis+l,shape)
    def rows(name,joint,pts):
        bone(name,joint,loft([(np.array((x,f,z))*r,w,d) for z,x,f,w,d in pts],axis=(0,0,-1)))
    rows('Femur','Thigh',[
        (480,24,-2,2.42,2.61),(477,24,-2,6.83,6.96),(472,24.1,-2,9.24,8.91),
        (467,25,-2,7.72,7.1),(462,30,-1.7,6.39,6.31),(457,35,-1,7.52,7.47),
        (449,36,-1,8,7.7),(425,35,0,6.6,6.3),(375,32.8,2,5.98,5.7),
        (311,32.7,3.8,6.6,6.8),(290,33,3.8,8.7,8.8),(281,33,5.4,11.9,8.49),
        (275,33,7.12,12.5,7.4),(271,33,8.21,11.78,6.46),(269,33,8.84,8.25,4.35)])
    rows('Tibia','Shin',[
        (265,33,8.72,8.98,4.67),(263,33,8.58,11.7,6.31),(259,32.7,6.91,11.3,6.86),
        (252,32.4,4.94,9.78,7.63),(244,32.2,3,8.5,8),
        (215,31.9,1,6.51,6.78),(155,32.5,-1,5.14,5.2),(85,33,-.4,4.7,4.9),
        (60,33,0,5.5,5.9),(48,32,0,7.3,7.2),(44,31,0,5.95,6.9)])
    if study>=4:
        # Support the long shaft between the rounded ends. A single long
        # interpolation span can pinch the section behind the knee.
        rows('Fibula','Shin',[
            (254,44.92,1.42,2.18,2.51),(249,44.64,.15,2.86,3.38),(239,44.61,-2,2.34,2.7),
            (229,44.48,-2.83,2.19,2.47),(208,44.57,-3.62,2.11,2.4),(188,44.61,-3.94,2.07,2.35),
            (172,44.6,-4,2.05,2.32),(148,44.,-3.83,2.04,2.32),(122,43.32,-3.,2.01,2.26),
            (100,42.85,-2.35,1.98,2.21),(89,42.62,-2,2,2.18),(72,41.55,-1.34,1.78,1.86),
            (61,41.55,-1.05,1.96,2.06),(53,42.38,-1,2.37,2.66),
            (47,43.16,-.63,2.4,2.98),(43.67,43.51,0,1.83,2.34),(41.1,43.75,.22,1.03,1.41)])
        # Keep the cap on the shin. The superior rim rolls back under the
        # skin above the hinge, with a rounder seat over the tibial head.
        rows('Patella','Shin',[
            (271.8,33,16.02,2.1,.42),(270.5,33,16.13,4.,.72),(268,33,16.31,5.75,1.18),
            (264.8,33,16.8,6.49,1.61),(262.7,33,17.1,6.15,1.59),
            (259.,33,16.79,4.12,1.02),(257.85,33,16.4,1.7,.45)])
    else:
        rows('Fibula','Shin',[
            (254,44.95,1.6,2.4,2.8),(249,45.05,.15,3.8,3.9),(239,44.804,-2,2.45,2.7),
            (172,44.6,-4,2.05,2.32),(89,42.62,-2,2,2.18),(53,42.57,-1,2.4,2.7),
            (47,43.85,-.8,2.68,3.26),(43.67,44.4,0,2.04,2.63),(41.1,44.43,.22,1.08,1.48)])
        bone('Patella','Shin',pebble([s*33,19.65,268.2],[6.8,3.61,8.1]))
    def foot(x,f,z):return np.array([s*(35+x),f,z])
    # The fourth shoe has an arched footbed. Round the plantar margins
    # inside the skin, retaining the attachment at the back of the heel.
    heel=((0,-3.04,20.06),(8.99,10.06,7.63)) if study>=4 else ((0,-3.8,19.5),(9.5,11,7.9))
    arch=((6.69,14.,21.01),(4.51,7.08,4.35)) if study>=4 else ((7,14,20),(4.9,7.5,5))
    for name,p,radii in [
        ('Talus',(0,2,34),(6.9,8.6,6.6)),('Calcaneus',*heel),
        ('Navicular',(-3,13,27),(6,4.6,4.8)),('Cuboid',*arch),
        ('Medial cuneiform',(-7.3,20,22),(3.1,4.7,4.1)),('Intermediate cuneiform',(-1.7,20.8,21.8),(2.6,4.6,3.67)),
        ('Lateral cuneiform',(3.7,21,21.2),(2.62,4.51,3.58))]:
        bone(name,'Foot',pebble(foot(*p),radii))
    if study>=4:
        import forefoot
        forefoot.register(bone,s,spec,mm,M,Part,shaft,finger_shaft,loft)
        return
    for j,key in enumerate(['Hallux','Toe II','Toe III','Toe IV','Toe V']):
        x=-11.5+j*5.94;f=42.5-j*.88
        bone('Metatarsal '+str(j+1),'Foot',shaft(foot(x*.67,24,20.7),foot(x,f,14.4),1.7 if j==0 else 1.41))
        lengths=[10.,7.6] if not j else [7.6-j*.45,4.7-j*.28,4.25-j*.13]
        group=['Proximal','Distal'] if not j else ['Proximal','Middle','Distal']
        a=foot(x,f+.65,14.3)
        for size,segment in zip(lengths,group):
            b=a+[0,size,-.32]
            bone(key+' '+segment,'Toes',shaft(a,b,1.88 if not j else 1.22,.84))
            a=b+[0,.61,0]

def axial(mc):
    def bone(name,joint,obj):return mc.bone(name,'Spine',joint,obj)
    bone('Sacrum','Pelvis',loft([(np.array([0,f,z]),w,d) for z,f,w,d in [
        (470,-22,4,3),(480,-21,9,4),(497,-17,14,6),(510,-13,13,6)]]))
    bone('Coccyx','Pelvis',shaft([0,-22,469],[0,-19,458],2.65,.43))
    levels=[('L'+str(i),515+(5-i)*9.25,8.6,8.15) for i in range(5,0,-1)]
    levels+=[('T'+str(i),560+(12-i)*7.2,6.83,6.15) for i in range(12,0,-1)]
    levels+=[('C'+str(i),646+(7-i)*6.75,5.48,5.57) for i in range(7,0,-1)]
    def back(z):return np.interp(z,[510,554,594,643,690],[-13,-11.2,-19.2,-11,-4])
    for name,z,w,h in levels:
        # Relieve the thoracic joint so the moving chest can extend
        # without the two rigid endplates sharing the same space.
        if name in ('T7','T8'):h=5.07
        joint='Pelvis' if z<538 else 'Spine' if z<596 else 'Chest' if z<645 else 'Neck'
        y=back(z)
        if study>=4 and name.startswith('C'):
            y+=np.interp(z,[646.,652.75,659.5,666.25,673.],[1.16,2.38,1.94,.97,.18])
        if study>=5 and name=='C1':
            assert np.allclose(spec['Head'][1],atlas.PIVOT)
            bone(name+' vertebra',joint,atlas.seat(Part,mm,M,loft))
            continue
        bone(name+' vertebra',joint,loft([([0,y+j,z+t*h],a*w,b*w) for t,j,a,b in [
            (-.496,0,.91,.85),(-.32,0,.897,.81),(-.035,-1.7,1.19,1.16),(.27,.1,.869,.77),(.495,0,.904,.85)]]))
    # Each rib is a curved loft, individually placed on its own thoracic level.
    for i in range(12):
        z=639.2-7.2*i
        w=[21,27,31,34,36,37.25,37.4,36.4,35,32,29,25.8][i]
        if study>=4:w-=np.interp(i,[0,2,4,6,8,11],[0,.58,1.9,1.62,1.74,0])
        f=back(z)+3.
        reach=[2.92,2.977,2.99,2.99,2.99,2.99,2.99,2.76,2.52,2.26,1.96,1.62][i]
        for s,l in ((1,'.L'),(-1,'.R')):
            # Smooth sweep around the chest, with descending floating ribs.
            arc=np.linspace(.18,reach,14)
            path=[mm((s*w*math.sin(t),f+(24-f)*.5*(1-math.cos(t)),z-4.1*t-3*math.sin(t))) for t in arc]
            curve=Part.BSplineCurve();curve.interpolate(path)
            line=Part.Wire([curve.toShape()])
            profile=Part.Wire([Part.makeCircle(M*1.52,path[0],curve.tangent(curve.FirstParameter)[0])])
            shape=line.makePipeShell([profile],True,True)
            mc.bone(f'Rib {i+1}'+l,'Thorax','Chest' if z>=596 else 'Spine',shape)
    breast=loft([([0,24,z],w,d) for z,w,d in [
        (576,1.5,1.05),(582,4,1.8),(608,4.2,2.2),(620,5.9,2.3),(630,7.2,2.7)]])
    if study>=9:breast=girdle.sternum(Part,vector,breast)
    mc.bone('Sternum','Thorax','Chest',breast)
    for s,l in ((1,'.L'),(-1,'.R')):
        # Spherical seats are cut about the shoulder and hip pivots.
        # Neither the rigid heads nor their sockets scale during motion.
        def socket(raw,centre,radius):
            return raw.cut(Part.makeSphere(radius*M,mm(layout[centre]*[s,1,1])))
        if study>=4:
            collar=loft([([s*x,y,z],w,d) for x,y,z,w,d in [
                (10.92,16.78,632.2,2.23,2.14),(13.8,16.22,635.73,2.84,2.35),
                (22,11.9,637.65,2.5,2.4),(29.6,6.65,635.7,2.75,2.36),
                (34.15,3.8,633.8,2.82,2.57),(35.65,3.1,633.7,2.12,1.98)]])
            if study>=9:collar=girdle.clavicle(Part,vector,s,collar)
            mc.bone('Clavicle'+l,'Girdles','Clavicle'+l,collar)
            # Angle each blade around the ribs. The lateral edge sweeps
            # forward under the shoulder while the socket stays on its pivot.
            shoulder=loft([([s*x,y,z],w,d) for z,x,y,w,d in [
                (583.5,19,-20.3,1.9,1.18),(593,18.75,-20.05,5.25,1.7),(611,20.55,-17.6,8.17,2.2),
                (619,22.45,-14.86,8,2.85),(627,32.72,-10,8.35,3.22),(632,38.21,-6,4.73,3.64)]],guide=(-.28*s,1,0))
            blade=socket(shoulder,'shoulder',11.34)
            if study>=8:
                center=mm(layout['shoulder']*[s,1,1])
                n=glenoid.direction(vector,s)
                blade=glenoid.extend(blade,glenoid.piece(Part,center,n,crown.SEAT if constant else glenoid.INNER))
            if study>=9:blade=girdle.sleeve(Part,vector,s,blade)
            mc.bone('Scapula'+l,'Girdles','Scapula'+l,blade)
        else:
            mc.bone('Clavicle'+l,'Girdles','Clavicle'+l,loft([([s*x,y,z],w,d) for x,y,z,w,d in [
                (10.92,16.78,632.2,2.23,2.14),(13.8,16.22,635.73,2.84,2.35),
                (22,13.2,638.78,2.5,2.4),(31,10.32,639.08,2.75,2.36),
                (37.1,8.16,638.29,3.14,3.01),(38.9,7.9,638.22,2.26,1.98)]]))
            shoulder=loft([([s*x,y,z],w,d) for z,x,y,w,d in [
                (580,22,-21,2.1,1.5),(591,24,-23,7,2.1),(611,26,-21,13,3),
                (619,26,-17,12.58,3.65),(627,32.72,-10,8.35,3.22),(632,38.21,-6,4.73,3.64)]])
            mc.bone('Scapula'+l,'Girdles','Scapula'+l,socket(shoulder,'shoulder',11.34))
        hip=loft([([s*x,y,z],w,d) for z,x,y,w,d in [
            (458,10,-3,7,7),(466,13,-4,9,14),(474,12,-7,7,12),(483,19,-9,10,14),
            (496,22,-6,12.7,18),(505,22,-3,10.5,17),(510,20,-7,6,11)]])
        mc.bone('Hip bone'+l,'Girdles','Pelvis',socket(hip,'hip',10.94))

def cranium(mc):
    """Segmented mechanical dome, orbital surrounds, jaws and ear chain.
    Shapes are deliberately stylised to fit the proportions of the puppet.
    """
    def bone(name,obj,frame='Head',region='Skull'):return mc.bone(name,region,frame,obj)
    c=mm([0,-3,760])
    for key,lo,hi,low,top in [('Frontal',-52,52,1,89.7),
                             ('Parietal.L',52,136,-11,89.7),('Parietal.R',224,308,-11,89.7),
                             ('Occipital',136,224,-51,89.7),
                             ('Temporal.L',52,136,-49,-11.65),('Temporal.R',224,308,-49,-11.65)]:
        obj=Part.makeSphere(47*M,c,v(0,0,1),low,top,hi-lo-.75)
        obj.rotate(c,v(0,0,1),lo-89.625)
        if key.startswith('Temporal'):
            side=1 if key.endswith('.L') else -1
            obj=obj.cut(Part.makeSphere(8.93*M,mm((side*34,7.12,730.3))))
        if study>=5 and key=='Occipital':obj=atlas.head(Part,mm,M,loft,obj)
        bone(key,obj)
    bone('Sphenoid',pebble((0,18,749),(34,11,8)))
    bone('Ethmoid',pebble((0,37,749),(6,8.5,10)))
    bone('Vomer',pebble((0,40,730),(1.72,7.3,9.1)))
    for s,l in ((1,'.L'),(-1,'.R')):
        bone('Maxilla'+l,loft([([s*x,y,z],w,d) for z,x,y,w,d in [
            (719,11,38,10.4,6.1),(723,12,39,11.4,7.71),(728,16,38,10.81,7.62),
            (733,19,37,11.05,6.74),(738,21,34,11.4,5.51)]]))
        bone('Zygomatic'+l,loft([([s*x,y,z],w,d) for z,x,y,w,d in [
            (731,31,26,4.2,6.1),(736,34.4,25.9,6.8,10.25),(744,38,22,6,9),(754,39,20,4.1,6.21),(761,36,19,3.8,3.7)]]))
        for name,(x,f,z),dims in [('Nasal',(3.7,48.25,743),(3.38,4,8.9)),
            ('Lacrimal',(10.1,41,748),(2.2,3,5)),('Palatine',(8.4,26.8,722),(6.1,5.1,3.2)),
            ('Inferior nasal concha',(5.8,38.3,733.8),(2.48,4.3,2.4))]:
            bone(name+l,pebble([x*s,f,z],dims))
        for j,key in enumerate(['Malleus','Incus','Stapes']):
            bone(key+l,pebble([(44-j*2.7)*s,-2,728+1.01*j],[.947,.79,1.31]),region='Middle ear')
    for jaw in (True,False):
        path=[mm([s*x,y,z]) for s in (-1,1) for x,y,z in
              ([(34,7,732),(32,13,713),(23,33,707),(6,40,704)][::int(-s)]
               if jaw else [(8,-2,684),(7,5,683),(3,10,682)][::int(-s)])]
        curve=Part.BSplineCurve();curve.interpolate(path)
        rail=Part.Wire([curve.toShape()])
        profile=Part.Wire([Part.makeCircle(M*(5.2 if jaw else 1.53),path[0],curve.tangent(curve.FirstParameter)[0])])
        shape=rail.makePipeShell([profile],True,True)
        if jaw:bone('Mandible',shape,'Jaw')
        else:bone('Hyoid',shape,'Neck','Hyoid')

def check_forearm_solids(mc):
    # A positive distToShape on two non-convex lofts can overlook a
    # crossing between the shafts. At the close end of the turn, check
    # the B-rep intersections independently of the extrema solver.
    def absolute(o):
        shape=o.Shape.copy()
        shape.Placement=placement(o)
        return shape
    result=[]
    for side in ('.L','.R'):
        base=absolute(mc.shapes['Ulna'+side])
        for angle in [*range(-78,-69),-50,0,50,78]:
            mc.place('Radius'+side,[angle])
            swept=absolute(mc.shapes['Radius'+side])
            volume=abs(base.common(swept).Volume)
            seam=sum(e.Length for e in base.section(swept).Edges)
            assert volume<1.e-6 and seam<1.e-6,(side,angle,volume,seam)
            result.append(dict(side=side[1],degrees=angle,commonMM3=volume,intersectionMM=seam))
        mc.place('Radius'+side,[0])
    log('Non-intersecting radius positions',len(result))
    return result

def axis_check(mc,step=3):
    ray=mc.shapes['Radius.L']
    ulna=mc.shapes['Ulna.L']
    def absolute(o):
        k=o.Shape.copy()
        k.Placement=placement(o)
        return k
    b=absolute(ulna)
    results=[]
    for d in range(-78,79,step):
        mc.place('Radius.L',[d])
        a=absolute(ray)
        gap=a.distToShape(b)[0]
        results.append([d,round(gap,6)])
        if gap<.15:log('clearance',d,round(gap,4))
    mc.place('Radius.L',[0])
    return results

if __name__=='__main__':
    mc=Mechanism()
    for fn,args in [(upper,[1,'.L']),(upper,[-1,'.R']),(lower,[1,'.L']),(lower,[-1,'.R']),(axial,[]),(cranium,[])]:
        fn(mc,*args)
        log(fn.__name__,len(mc.records),'bones',sum(len(r['points']) for r in mc.records),'vertices')
    mc.doc.recompute()
    assert len(mc.shapes)==206
    pose={'Chest':[-1,4,10],'UpperArm.L':[23,44,-30],'Forearm.L':[100],'Radius.L':[70],
          'Thigh.R':[12,25,-20],'Shin.R':[42],'Foot.R':[23],
          'Toes.R':[21.] if study>=4 else [0.],'Toes.L':[-10.] if study>=4 else [0.]}
    pose.update({'ThumbBase.L':[19.,23.,11.], 'Thumb.L':[17.], 'ThumbTip.L':[26.],
                 'ThumbBase.R':[14.,19.,8.], 'Thumb.R':[12.], 'ThumbTip.R':[23.],
                 'Middle.L':[18.,1.5], 'MiddleMid.L':[35.], 'MiddleTip.L':[17.]})
    delta=mc.check(pose)
    log('CAD axis error, mm',delta)
    test=axis_check(mc,1 if '--quick' not in sys.argv else 13)
    log('minimum OCC distToShape estimate',min(test,key=lambda q:q[1]))
    report=dict(count=len(mc.records),maxPlacementErrorMM=delta,distancesMM=test,seats=mc.seats)
    if study>=4:
        report['forearmIntersections']=check_forearm_solids(mc)
        report['caution']='distancesMM samples distToShape on the left. It may miss interior extrema of lofts. See surface and solid checks.'
    (OUT/'control-check.json').write_text(json.dumps(report,indent=2))
    names=[{k:v for k,v in row.items() if k not in ('points','faces')} for row in mc.records]
    for name,value in [('bones',mc.records),('register',names)]:
        (OUT/(name+'.json')).write_text(json.dumps(value,indent=2 if name=='register' else None,separators=(',',':')))
    mc.doc.recompute()
    path=OUT/FILE
    mc.doc.saveAs(str(path))
    log('Saved',path)
    App.closeDocument(mc.doc.Name)
    doc=App.openDocument(str(path))
    doc.recompute()
    solids=[ob for ob in doc.Objects if hasattr(ob,'PartNumber')]
    assert len(solids)==206 and all(ob.Shape.isValid() and len(ob.Shape.Solids)==1 and ob.Shape.Volume>0 for ob in solids)
    assert not [ob.Name for ob in doc.Objects if 'Invalid' in ob.State]
    log('Reopened',len(doc.Objects),'native objects')
