"""Drive the reopened FreeCAD assembly from Alice's animation channels.

Use FreeCAD's Python. Nothing is written to the source file. Translations are
in puppet millimetres. Each frame is compared at four independent points per
joint to test the inherited rotations as well as the origins.
"""
import sys,os
for n in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','TBB_NUM_THREADS'):
    os.environ[n]='1'
sys.dont_write_bytecode=True
if sys.platform=='win32':
    bindir=os.path.dirname(sys.executable)
    dlls=os.add_dll_directory(bindir)
    sys.path.insert(0,bindir)
import FreeCAD as App
import json,sys,os,re,hashlib,shutil,tempfile
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from axes import evaluate
import stops

def safe(text):
    return re.sub(r'[^A-Za-z0-9]','',text)

def operations(doc,schematic):
    frames,actuators={},{}
    for key in schematic['joints']:
        obj=doc.getObject('Axis'+safe(key))
        assert obj and obj.Label=='Axis · '+key,key
        frames[key]=obj
        for i,(name,axis,lo,hi) in enumerate(schematic['controls'][key]):
            prop=safe(key)+safe(name)
            assert hasattr(doc.Motion,prop),prop
            actuators[prop]=(key,i,lo,hi)
    assert len(actuators)==97 and len(frames)==57
    return frames,actuators

def articulate(doc,actuators,pose,scale,previous):
    """The assembly parent is the moving origin for a travelling pose."""
    for prop,(name,idx,lo,hi) in actuators.items():
        channel=pose.get(name,[])
        value=float(channel[idx]) if idx<len(channel) else 0.
        if previous.get(prop)!=value:
            setattr(doc.Motion,prop,value)
            previous[prop]=value
    x,f,z=pose.get('shift',(0.,0.,0.))
    doc.Armature.Placement=App.Placement(App.Vector(scale*x,-scale*f,scale*z),App.Rotation())
    doc.recompute()

def check(study,library,report,stride=1,actor=None,fitted=None):
    models=list(study.glob('Mechanism-*.FCStd'))
    if len(models)!=1:raise RuntimeError('Expected exactly one mechanism file in '+str(study))
    cad=models[0]
    schema=json.loads((study/'frames.json').read_bytes())
    joints,controls=schema['joints'],schema['controls']
    unit=schema['unitMM']
    if actor:
        clips=json.loads(actor.read_bytes())['motionsData']
    else:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'source07'))
        from pose import CLIPS,get_pose
        pattern=SimpleNamespace(rabbit=False,actor=SimpleNamespace(spec=joints))
        clips={k:[get_pose(pattern,k,i/(24*d)) for i in range(24*d+1)] for k,(_,d) in CLIPS.items()}
    for key,rec in json.loads(library.read_bytes()).items():
        if key in ['steps','drill','rise']:clips[key]=rec['poses']
    assert len(clips)==13 and sum(map(len,clips.values()))==1885
    if fitted:
        clips['recorded']=json.loads(library.read_bytes())['suspension']['poses']
        clips['fitted']=json.loads(fitted.read_bytes())['suspension']['poses']
        assert len(clips['recorded'])==len(clips['fitted'])==169
    cuts=[{}]
    for index in (2,3):
        cuts.append({k:[v[index]+(-8. if index==2 else 8.) for v in group] for k,group in controls.items()})
    clips['limits']=cuts
    heads=np.array([v[1] for v in joints.values()],float)
    flip=np.array([1.,-1.,1.])
    markers=np.vstack((np.zeros(3),np.identity(3)*10.))
    offsets=[App.Vector(*(m*flip*unit)) for m in markers]
    def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    stats=dict(sha256={p.name:sha(p) for p in (cad,study/'frames.json',library)},stride=stride,
               frames=len(joints),channels=sum(map(len,controls.values())),positions=0,comparisons=0,
               lengths='mm',probeSpacing=10*unit,clips={})
    if actor:stats['actorSHA256']=sha(actor)
    if fitted:stats['fittedSHA256']=sha(fitted)
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/cad.name
        shutil.copyfile(cad,path)
        doc=App.openDocument(str(path))
        try:
            frames,acts=operations(doc,schema)
            last={}
            for name,motion in clips.items():
                largest=[-1.,'',0,0]
                batch=sorted(set(range(0,len(motion),stride))|{len(motion)-1})
                for t in batch:
                    pose=motion[t]
                    articulate(doc,acts,pose,unit,last)
                    driven=stops.apply(schema.get('coupledStops'),controls,pose)
                    if name!='limits':assert driven==pose,(name,t,'unexpected angle clamp')
                    T=evaluate(joints,controls,driven)[0]
                    matrix=np.asarray([T[k] for k in joints])
                    points=(heads[:,None,:]+markers[None,:,:])@matrix[:,:3,:3].transpose(0,2,1)+matrix[:,None,:3,3]
                    target=points*flip*unit
                    measured=[]
                    world={}
                    for key,obj in frames.items():
                        assert 'Invalid' not in obj.State,key
                        parent=obj.getParentGeoFeatureGroup()
                        base=world[parent.Name] if parent!=doc.Armature else doc.Armature.Placement
                        transform=base.multiply(obj.Placement)
                        world[obj.Name]=transform
                        measured.append([list(transform.multVec(probe)) for probe in offsets])
                    gap=np.linalg.norm(target-np.asarray(measured),axis=2)
                    i,j=map(int,np.unravel_index(gap.argmax(),gap.shape))
                    if gap[i,j]>largest[0]:largest=[float(gap[i,j]),list(joints)[i],t+1,j]
                    stats['positions']+=1
                    stats['comparisons']+=gap.size
                    assert largest[0]<.0005,(name,largest)
                stats['clips'][name]=dict(tested=len(batch),maxMM=largest[0],joint=largest[1],frame=largest[2],probe=largest[3])
                print('FreeCAD',name,len(batch),'max',largest,flush=True)
                report.write_text(json.dumps(stats,indent=2,allow_nan=False))
        finally:
            App.closeDocument(doc.Name)
    assert sha(cad)==stats['sha256'][cad.name]
    print('Placements checked',stats['positions'],stats['comparisons'],flush=True)

if __name__=='__main__':
    check(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 1,
          Path(sys.argv[5]) if len(sys.argv)>5 else None,Path(sys.argv[6]) if len(sys.argv)>6 else None)
