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

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Mechanism'
OUT.mkdir(exist_ok=True)
schema=json.loads((ROOT/'Alice.json').read_text())
spec=schema['joints']
controls=schema['controls']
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
        d.Label="Articulated study 02"
        self.v=d.addObject("App::VarSet","Motion")
        self.v.Label='01   Joint angles'
        self.root=d.addObject("App::Part","Armature")
        self.root.Label='02   Kinematic chain'
        self.frames={}; self.records=[];self.shapes={};self.params={}
        for key,(parent,head,tail) in spec.items():
            body=d.addObject('App::Part','Axis'+label(key))
            body.Label=key
            (self.frames[parent] if parent else self.root).addObject(body)
            body.Placement=App.Placement(mm(np.asarray(head)-spec[parent][1]) if parent else mm(head),App.Rotation())
            commands=[]
            for j,(description,u,lo,hi) in enumerate(controls.get(key,[])):
                name=label(key)+label(description)
                self.params[key,j]=name
                self.v.addProperty('App::PropertyAngle',name,key.replace('.',' '),f'{description}    {lo} to {hi} degrees')
                # Reflection across the forward dimension reverses the axial vector.
                amount=f'min({hi} deg;max({lo} deg;Motion.{name}))'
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
        obj=self.doc.addObject("Part::Feature","Bone"+label(name))
        self.frames[joint].addObject(obj)
        obj.Label=name
        for key,value in [('Region',region),('ParentAxis',joint),('PartNumber',str(len(self.records)+1).zfill(3))]:
            obj.addProperty("App::PropertyString",key,"Register")
            setattr(obj,key,value)
        mesh,faces=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.37,AngularDeflection=.51,Relative=False).Topology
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
        matrices,_=evaluate(spec,controls,pose)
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
    def bone(name,axis,shape):return mc.bone(name+l,'Upper limb',axis+l,shape)
    bone('Humerus','UpperArm',loft([((S+D*t+O*u)*r,w,d) for t,u,w,d in [
        (-8,-1,4,4),(-4,-2,9,10),(3,0,10,9.5),(10,1,8,7.7),
        (25,1.25,5.75,6.1),(68,.7,4.7,4.4),(94,-.7,4.25,4.7),
        (106,0,7,5.5),(111,0,9.45,6.8),(114,0,8.35,5.4)]],axis=D*r))
    def fore(name,joint,rows):
        return bone(name,joint,loft([((E+D*t+O*u+f*z)*r,w,d) for t,u,z,w,d in rows],axis=D*r))
    fore('Ulna','Forearm',[
        (-2,-3.9,-6.8,2.4,1.5),(1,-3.9,-4.8,4,3.8),(6,-4.1,-2.8,4.85,5.15),
        (13,-4.8,-1.8,4,3.95),(29,-5.7,-2.7,3.05,3.25),
        (54,-5,-4,2.62,2.66),(76,-2.8,-4.8,2.18,2.34),
        (92,-1.1,-4.5,2.1,2.1),(100,-.2,-4.1,3.28,3.15),(103,0,-4.1,2.35,2.33)])
    fore('Radius','Radius',[
        (1.7,4.65,0,3.32,3.46),(3.1,4.65,0,3.74,3.86),(5.5,4.65,.2,3.57,3.5),
        (9,4.62,.63,2.66,2.78),(16,4.58,2,2.45,2.65),
        (26,5.4,3.95,2.4,2.53),(49,5.72,5.4,2.38,2.67),
        (74,4.3,5.12,2.71,2.61),(91,2.35,4.56,3.27,3.13),
        (100,.48,4.14,5.54,4.03),(103,0,4.1,5.25,3.93)])
    # A model hinge at the base of each finger, plus two interphalangeal joints.
    def local(t,fwd,lat=0):return (W+D*t+O*lat+f*fwd)*r
    for i,name in enumerate(['Scaphoid','Lunate','Triquetrum','Pisiform','Trapezium','Trapezoid','Capitate','Hamate']):
        t=3.0 if i<4 else 7.3
        forward=[5.7,1.2,-3,-5.25,7,2.45,-1.78,-6.38][i]
        lat=[0,0,0,-3.7,0,0,0,0][i]
        bone(name,'Hand',pebble(local(t,forward,lat),(2.09,1.92,1.96),-37*s))
    for j,key in enumerate(['Thumb','Index','Middle','Ring','Little']):
        joint=key+l
        start=np.array(spec[joint][1])
        a=local(9.5,7.1-j*3.54)
        end=start-.91*D*r
        if key=='Thumb':
            a=local(8,7.9);end=start-[0,1.,0]
        bone('Metacarpal '+str(j+1),'Hand',shaft(a,end,1.36 if j==0 else 1.21,.93))
        for seg,suffix in [('Proximal',''),('Middle','Mid'),('Distal','Tip')]:
            k=key+suffix
            if k+l not in spec:continue
            u,b=np.array(spec[k+l][1:])
            a=u+.36*unit(b-u);end=b-.45*unit(b-u)
            bone(key+' '+seg,k,shaft(a,end,1.19 if not suffix else .99,.83))

def lower(mc,s,l):
    r=np.array([s,1,1])
    H,K,A=[layout[k] for k in ('hip','knee','ankle')]
    def bone(name,axis,shape):return mc.bone(name+l,'Lower limb',axis+l,shape)
    def rows(name,joint,pts):
        bone(name,joint,loft([(np.array((x,f,z))*r,w,d) for z,x,f,w,d in pts],axis=(0,0,-1)))
    rows('Femur','Thigh',[
        (478,24,-2,3,4),(473,24,-2,8.8,8.4),(465,27,-2,8.1,7.8),(458,34,-1,8.5,8.2),
        (449,36,-1,8,7.7),(425,35,0,6.6,6.3),(375,32.8,2,5.98,5.7),
        (311,32.7,3.8,6.6,6.8),(286,33,3,9.3,9.4),(276,33,1.8,12.5,11.3),(269,33,1.6,10.6,8.3)])
    rows('Tibia','Shin',[
        (265,33,3,11.7,10),(259,32.7,3,11.3,10.7),(247,32.2,3,8.5,8),
        (215,31.9,1,6.51,6.78),(155,32.5,-1,5.14,5.2),(85,33,-.4,4.7,4.9),
        (60,33,0,5.5,5.9),(48,32,0,7.3,7.2),(44,31,0,5.95,6.9)])
    rows('Fibula','Shin',[
        (254,44,-2,2.4,2.8),(249,44.1,-2,3.8,3.9),(239,44.5,-2,2.45,2.7),
        (172,44.6,-4,2.05,2.32),(89,42.4,-2,2,2.18),(53,42,-1,2.4,2.7),
        (44,42,-.8,3.01,3.6),(39,42,0,2.1,2.75)])
    bone('Patella','Shin',pebble([s*33,16.1,269],[6.8,3.8,8.6]))
    def foot(x,f,z):return np.array([s*(35+x),f,z])
    for name,p,radii in [
        ('Talus',(0,2,34),(6.9,8.6,6.6)),('Calcaneus',(0,-3.8,19.5),(9.5,11,7.9)),
        ('Navicular',(-3,13,27),(6,4.6,4.8)),('Cuboid',(7,14,20),(4.9,7.5,5)),
        ('Medial cuneiform',(-7.3,20,22),(3.1,4.7,4.1)),('Intermediate cuneiform',(-1.7,20.8,21.8),(2.6,4.6,3.67)),
        ('Lateral cuneiform',(3.7,21,21.2),(2.62,4.51,3.58))]:
        bone(name,'Foot',pebble(foot(*p),radii))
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
        joint='Pelvis' if z<538 else 'Spine' if z<596 else 'Chest' if z<645 else 'Neck'
        y=back(z)
        bone(name+' vertebra',joint,loft([([0,y+j,z+t*h],a*w,b*w) for t,j,a,b in [
            (-.496,0,.91,.85),(-.32,0,.897,.81),(-.035,-1.7,1.19,1.16),(.27,.1,.869,.77),(.495,0,.904,.85)]]))
    # Each rib is a curved loft, individually placed on its own thoracic level.
    for i in range(12):
        z=639.2-7.2*i
        w=[21,27,31,34,36,37.25,37.4,36.4,35,32,29,25.8][i]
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
    mc.bone('Sternum','Thorax','Chest',loft([([0,24,z],w,d) for z,w,d in [
        (576,1.5,1.05),(582,4,1.8),(608,4.2,2.2),(620,5.9,2.3),(630,7.2,2.7)]]))
    for s,l in ((1,'.L'),(-1,'.R')):
        mc.bone('Clavicle'+l,'Girdles','Clavicle'+l,loft([([s*x,y,z],w,d) for x,y,z,w,d in [
            (5,20,628,3,3),(12,18,629,3,2.6),(23,11,633,2.5,2.4),(34,6,634,2.5,2.2),(45,0,634,3.6,3.5)]]))
        mc.bone('Scapula'+l,'Girdles','Scapula'+l,loft([([s*x,y,z],w,d) for z,x,y,w,d in [
            (580,22,-21,2.1,1.5),(591,24,-23,7,2.1),(611,26,-21,13,3),
            (619,27,-17,14,3.65),(627,34,-11,11,3.31),(632,39,-6,5,3.7)]]))
        mc.bone('Hip bone'+l,'Girdles','Pelvis',loft([([s*x,y,z],w,d) for z,x,y,w,d in [
            (458,10,-3,7,7),(466,13,-4,9,14),(474,12,-7,7,12),(483,19,-9,10,14),
            (496,22,-6,12.7,18),(505,22,-3,10.5,17),(510,20,-7,6,11)]]))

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
          'Thigh.R':[12,25,-20],'Shin.R':[42],'Foot.R':[23]}
    delta=mc.check(pose)
    log('CAD axis error, mm',delta)
    test=axis_check(mc,3 if '--quick' not in sys.argv else 13)
    log('minimum forearm clearance',min(test,key=lambda q:q[1]))
    report=dict(count=len(mc.records),maxPlacementErrorMM=delta,distancesMM=test)
    (OUT/'control-check.json').write_text(json.dumps(report,indent=2))
    names=[{k:v for k,v in row.items() if k not in ('points','faces')} for row in mc.records]
    for name,value in [('bones',mc.records),('register',names)]:
        (OUT/(name+'.json')).write_text(json.dumps(value,indent=2 if name=='register' else None,separators=(',',':')))
    mc.doc.recompute()
    path=OUT/'Mechanism-02.FCStd'
    mc.doc.saveAs(str(path))
    log('Saved',path)
    App.closeDocument(mc.doc.Name)
    doc=App.openDocument(str(path))
    doc.recompute()
    assert len([ob for ob in doc.Objects if hasattr(ob,'PartNumber')])==206
    assert not [ob.Name for ob in doc.Objects if 'Invalid' in ob.State]
    log('Reopened',len(doc.Objects),'native objects')
