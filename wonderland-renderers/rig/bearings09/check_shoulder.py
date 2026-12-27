"""Exercise the shoulder socket on both sides, including extreme poses."""
from check_wrist import App,absolute,placement,shared
from check_elbow import report
import sys,json,hashlib,shutil,tempfile,itertools
from pathlib import Path
import numpy as np
from axes import evaluate
import stops
import glenoid


def move(doc,side,q):
    for base,val in zip(('Clavicle@Elevate','Clavicle@Reach','Scapula@Upwardrotation',
                          'UpperArm@Lift','UpperArm@Reach','UpperArm@Roll'),q):
        setattr(doc.Motion,base.replace('@',side),float(val))
    doc.recompute()


def audit(folder,out):
    src,=folder.glob('Mechanism-*.FCStd')
    if src.name=='Mechanism-09.FCStd' and '--open-head' not in sys.argv:
        import crown
        seat=crown.SEAT
    else:seat=glenoid.INNER
    schema=json.loads((folder/'frames.json').read_bytes())
    V=App.Vector
    def point(p):return V(p[0],-p[1],p[2])*schema['unitMM']
    result=dict(document=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                innerMM=seat,outerMM=glenoid.OUTER,halfAngleDeg=glenoid.ANGLE,
                braceMM=glenoid.STAY,samples=[])
    angles=[(0,0,0,0,0,0),(0,0,0,-43,-43,70.292894),(0,0,0,86,130,-83),
            (-10,-14,-8,0,0,0),(24,24,36,0,0,0),(4,-4,18,23,-22,58)]
    angles+=list(itertools.product((24,),(-14,),(36,),(-43,86),(-43,130),(-83,82)))
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'Shoulder.FCStd'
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
                fore='Forearm.'+s
                joint=np.array(schema['joints'][upper][1])
                elbow=np.array(schema['joints'][fore][1])
                blade=objs[shoulder]
                hum=objs['Humerus.'+s]
                p=point(joint)
                locked=placement(blade).inverse().multVec(p)
                tissue=placement(hum).inverse().multVec(p)
                for q in angles:
                    move(doc,s,q)
                    first=placement(blade).multVec(locked)
                    second=placement(hum).multVec(tissue)
                    pose={collar:q[:2],shoulder:q[2:3],upper:q[3:]}
                    driven=stops.apply(schema.get('coupledStops'),schema['controls'],pose)
                    m=evaluate(schema['joints'],schema['controls'],driven)[0]
                    expected=point(m[upper][:3,:3]@joint+m[upper][:3,3])
                    tip=point(m[upper][:3,:3]@elbow+m[upper][:3,3])
                    actual=placement(objs['Ulna.'+s].getParentGeoFeatureGroup()).Base
                    drift=max((first-second).Length,(first-expected).Length,(second-expected).Length)
                    distal=(tip-actual).Length
                    a,b=absolute(blade),absolute(hum)
                    hit=report(a,b)
                    row=dict(side=s,angles=q,effective=driven[upper],pivotMM=drift,elbowMM=distal,contact=hit)
                    result['samples'].append(row)
                    out.write_text(json.dumps(result,indent=2,allow_nan=False))
                    print(s,q,drift,distal,hit,flush=True)
                    assert max(drift,distal)<1e-5,row
                    assert max(hit['commonMM3'],hit['intersectionMM'],hit['points'])<1e-6,row
                move(doc,s,[0]*6)
        finally:App.closeDocument(doc.Name)
    result['maxPivotDriftMM']=max(row['pivotMM'] for row in result['samples'])
    result['maxElbowDriftMM']=max(row['elbowMM'] for row in result['samples'])
    out.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(len(result['samples']),'positions',result['maxPivotDriftMM'],result['maxElbowDriftMM'])


if __name__=='__main__':audit(Path(sys.argv[1]),Path(sys.argv[2]))
