"""Exercise the pin, humeral saddle and adjacent rotating radius in FreeCAD.

The native contact tests use intersections and sections. Several of the long
lofts here have seams near a bearing. A minimum distance search by itself can
report zero at a spurious extremum or miss a small interior intersection.
The separate triangle check measures each minimum on the exported surfaces.
"""
from check_wrist import App,absolute,placement,actuate,shared
import sys,shutil,tempfile,hashlib,json
from pathlib import Path
import numpy as np
import elbow
from axes import evaluate


def report(a,b):
    common=shared(a,b)
    section=a.section(b)
    length=sum(e.Length for e in section.Edges)
    return dict(commonMM3=common,intersectionMM=length,points=len(section.Vertexes))


def inspect(folder,out):
    src=folder/'Mechanism-07.FCStd'
    schema=json.loads((folder/'frames.json').read_bytes())
    unit=schema['unitMM']
    V=App.Vector
    def point(q):return V(q[0],-q[1],q[2])*unit
    margins=elbow.margins()
    result={'document':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
            'limits':margins,'samples':[]}
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'Hinge.FCStd'
        shutil.copyfile(src,path)
        doc=App.openDocument(str(path))
        try:
            objects={o.Label:o for o in doc.Objects if hasattr(o,'PartNumber')}
            assert len(objects)==206 and all(o.Shape.isValid() and len(o.Shape.Solids)==1 and o.Shape.Volume>0 for o in objects.values())
            result['solids']=len(objects)
            for s in 'LR':
                fore='Forearm.'+s
                ra='Radius.'+s
                pivot=np.array(schema['joints'][fore][1])
                axis=np.array(schema['controls'][fore][0][1])
                u=objects['Ulna.'+s]
                h=objects['Humerus.'+s]
                r=objects[ra]
                assert schema['controls'][fore][0][2:]==[0,139]
                assert schema['controls'][ra][0][2:]==[-78,78]
                anchor=point(pivot)
                assert (placement(u.getParentGeoFeatureGroup()).Base-anchor).Length<1.e-7
                # Both rigid bodies carry exactly the same line, including
                # the ends beyond the barrel. Audit all three positions.
                stops=[point(pivot+axis*k/unit) for k in (-6.,0.,2.)]
                fixed=[placement(h).inverse().multVec(p) for p in stops]
                fork=[placement(u).inverse().multVec(p) for p in stops]
                top=absolute(h)
                for angle,roll in ((0,0),(.1,-78),(17,78),(42,-55),(67.5,35),
                                    (90,0),(105,78),(116.65,-78),(126,0),(137,78),(139,-78)):
                    actuate(doc,s,[angle,roll,0,0])
                    a,b=absolute(u),absolute(r)
                    errors=[]
                    for x,y,z in zip(stops,fixed,fork):
                        a1=placement(h).multVec(y)
                        a2=placement(u).multVec(z)
                        errors.extend([(a1-x).Length,(a2-x).Length,(a2-a1).Length])
                    m=evaluate(schema['joints'],schema['controls'],{fore:[angle],ra:[roll]})[0]
                    hand=placement(objects['Lunate.'+s].getParentGeoFeatureGroup()).Base
                    w=np.array(schema['joints']['Hand.'+s][1])
                    hand_error=(hand-point(m[fore][:3,:3]@w+m[fore][:3,3])).Length
                    # Measure the carried wrist after both rotations.
                    target=point(m[ra][:3,:3]@w+m[ra][:3,3])
                    error=max(errors+[(hand-target).Length])
                    contacts=dict(humerusUlna=report(top,a),humerusRadius=report(top,b))
                    row=dict(side=s,bend=angle,turn=roll,axisDriftMM=max(errors),
                             wristDriftMM=(hand-target).Length,wristOrbitMM=hand_error,pairs=contacts)
                    print(s,angle,roll,'drift',error,'pairs',contacts,flush=True)
                    result['samples'].append(row)
                    out.write_text(json.dumps(result,indent=2,allow_nan=False))
                    assert all(p['commonMM3']<1.e-6 and p['intersectionMM']<1.e-6 and p['points']==0 for p in contacts.values()),row
                    assert error<1.e-6,row
                actuate(doc,s,[0,0,0,0])
        finally:App.closeDocument(doc.Name)
    result['maxPivotDriftMM']=max(q['axisDriftMM'] for q in result['samples'])
    result['maxWristDriftMM']=max(q['wristDriftMM'] for q in result['samples'])
    out.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(len(result['samples']),'positions, axis drift',result['maxPivotDriftMM'],'distal drift',result['maxWristDriftMM'])


if __name__=='__main__':inspect(Path(sys.argv[1]),Path(sys.argv[2]))
