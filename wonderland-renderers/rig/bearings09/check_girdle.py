"""Check both new collarbone articulations in the reopened FreeCAD document.

All distances in mm. Each of the two medial bearings has a cone-shaped
mouth. Bound the rod's entire angular envelope, then place the real solids
at the stops, an interior pose and intermediate settings. Also test the
joint farther from the midline, where the blade spins about its axle.
"""
from check_wrist import App,absolute,placement,shared
from check_elbow import report
from check_shoulder import move
import girdle
import numpy as np
import sys,math,json,shutil,tempfile,hashlib,itertools
from pathlib import Path
from axes import evaluate


def limit():
    n=np.array([-10.,4.5,29.3]);n/=np.linalg.norm(n)
    # Right in glTF world axes. Left has identical dot products by reflection.
    # Each projection error is bounded by the angular mesh radius. The two
    # rotations together can move a unit vector no more than one full step.
    step=.10
    x,y,z=n
    elev=np.radians(np.arange(-100,241)*step)[:,None]
    reach=np.radians(np.arange(-140,241)*step)[None,:]
    u=x*np.cos(reach)+z*np.sin(reach)
    w=-x*np.sin(reach)+z*np.cos(reach)
    dots=np.cos(elev)*(x*u+y*y)+np.sin(elev)*y*(x-u)+z*w
    tilt=math.degrees(math.acos(dots.min()))+step
    assert 0<tilt<girdle.OPEN
    radius=girdle.BORE
    result=dict(tiltBoundDeg=tilt,
        radialGapMM=radius-girdle.BALL,
        postGapMM=radius*math.sin(math.radians(girdle.OPEN-tilt))-girdle.POST,
        retentionMM=girdle.BALL-radius*math.sin(math.radians(girdle.OPEN)),
        thrustGapMM=girdle.AXIAL_PLAY,
        axleGapMM=girdle.PLAY,
        ridgeDepthMM=girdle.RIDGE-(girdle.PIVOT+girdle.PLAY))
    assert min(result.values())>.08
    return result


def audit(folder,out):
    src,=folder.glob('Mechanism-*.FCStd')
    schema=json.loads((folder/'frames.json').read_bytes())
    V=App.Vector
    def point(p):return V(p[0],-p[1],p[2])*schema['unitMM']
    result=dict(document=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),bounds=limit(),samples=[])
    angles=[(0,0,0),(-1.9,24,16),(2,-9,24),(17,12,30),(10,22,10),(24,24,0)]
    angles+=list(itertools.product((-10,24),(-14,24),(-8,36)))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'Collar.FCStd'
        shutil.copyfile(src,path)
        doc=App.openDocument(str(path))
        try:
            objs={o.Label:o for o in doc.Objects if hasattr(o,'PartNumber')}
            assert len(objs)==206
            for name,obj in objs.items():
                shape=obj.Shape
                assert shape.isValid() and len(shape.Solids)==1 and shape.Volume>0,name
            result['solids']=len(objs)
            for s in 'RL':
                collar='Clavicle.'+s
                shoulder='Scapula.'+s
                upper='UpperArm.'+s
                sternum=objs['Sternum']
                clavicle=objs[collar]
                blade=objs[shoulder]
                inside,_,_,axle,_=girdle.frame(lambda p:V(*p),1 if s=='L' else -1)
                assert (inside-point(schema['joints'][collar][1])).Length<1.e-7
                ax=point(schema['joints'][shoulder][1])
                assert (ax-axle(-29.75)).Length<1.e-7
                witnesses=[]
                for body,other,p in ((sternum,clavicle,inside),(clavicle,blade,axle(-13.5)),(clavicle,blade,axle(7.))):
                    witnesses.append((body,other,placement(body).inverse().multVec(p),placement(other).inverse().multVec(p)))
                for q in angles:
                    move(doc,s,(*q,0.,0.,0.))
                    pose={collar:q[:2],shoulder:q[2:3]}
                    m=evaluate(schema['joints'],schema['controls'],pose)[0]
                    j=schema['joints'][upper][1]
                    tip=point(m[upper][:3,:3]@j+m[upper][:3,3])
                    actual=placement(objs['Humerus.'+s].getParentGeoFeatureGroup()).Base
                    drift=[(placement(a).multVec(u)-placement(b).multVec(v)).Length for a,b,u,v in witnesses]
                    errors=drift+[(tip-actual).Length]
                    tests={}
                    a=absolute(clavicle)
                    for key,obj in (('medial',sternum),('lateral',blade),('first rib',objs['Rib 1.'+s])):
                        tests[key]=report(a,absolute(obj))
                    row=dict(side=s,angles=q,pivotMM=errors,contact=tests)
                    result['samples'].append(row)
                    out.write_text(json.dumps(result,indent=2,allow_nan=False))
                    print(s,q,max(errors),tests,flush=True)
                    assert max(errors)<1.e-5,row
                    assert max(max(hit['commonMM3'],hit['intersectionMM'],hit['points']) for hit in tests.values())<1.e-6,row
                move(doc,s,[0]*6)
        finally:App.closeDocument(doc.Name)
    result['maxPivotDriftMM']=max(max(row['pivotMM']) for row in result['samples'])
    out.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(len(result['samples']),'positions',result['maxPivotDriftMM'],result['bounds'])


if __name__=='__main__':audit(Path(sys.argv[1]),Path(sys.argv[2]))
