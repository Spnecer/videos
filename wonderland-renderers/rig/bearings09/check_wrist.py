"""Reopen the FreeCAD assembly and exercise both wrist seats.

Run in the Python supplied with the portable FreeCAD build. Real driving
properties, shapes and placement matrices are used. Lengths are mm.
"""
import os,sys
if sys.platform=='win32':
    sysdir=os.path.dirname(sys.executable)
    dll=os.add_dll_directory(sysdir)
    sys.path.insert(0,sysdir)
import FreeCAD as App,Part
import sys,os,math,json,tempfile,shutil,itertools,hashlib
from pathlib import Path
import numpy as np
from axes import evaluate
import wrist


def placement(obj):
    m=obj.Placement
    while obj.getParentGeoFeatureGroup():
        obj=obj.getParentGeoFeatureGroup()
        m=obj.Placement.multiply(m)
    return m


def absolute(item):
    result=item.Shape.copy()
    result.Placement=placement(item)
    return result


def shared(a,b):
    s=a.common(b)
    return 0. if s.isNull() else sum(abs(c.Volume) for c in s.Solids)


def actuate(doc,side,q):
    for name,value in zip(('Forearm'+side+'Bend','Radius'+side+'Palmturn',
                          'Hand'+side+'Curl','Hand'+side+'Deviation'),q):
        setattr(doc.Motion,name,value)
    doc.recompute()


def distance(v,z):
    return float((v-z).Length)


def reopen(folder,out):
    src=folder/'Mechanism-06.FCStd'
    schema=json.loads((folder/'frames.json').read_bytes())
    unit=schema['unitMM']
    V=App.Vector
    def point(v):return V(v[0],-v[1],v[2])*unit
    margins=wrist.margins()
    result={'document':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
            'limits':margins,'samples':[]}
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'Arm.FCStd'
        shutil.copyfile(src,path)
        doc=App.openDocument(str(path))
        try:
            objects={o.Label:o for o in doc.Objects if hasattr(o,'PartNumber')}
            assert len(objects)==206 and all(o.Shape.isValid() and len(o.Shape.Solids)==1 and o.Shape.Volume>0 for o in objects.values())
            result['solids']=len(objects)
            for s in ['L','R']:
                name='Hand.'+s
                w=np.array(schema['joints'][name][1])
                arm=schema['controls']['Radius.'+s][0]
                curl,deviation=schema['controls'][name]
                bend=schema['controls']['Forearm.'+s][0]
                assert curl[2:]==[-52,55] and deviation[2:]==[-23,18] and arm[2:]==[-78,78]
                assert bend[2:]==[0,139]
                lunar=objects['Lunate.'+s]
                radius=objects['Radius.'+s]
                ulnar=objects['Ulna.'+s]
                anchor=point(w)
                # The local features can carry their own moving offsets.
                # The origin belongs to the hand frame, not the solid.
                point_r=placement(radius).inverse().multVec(anchor)
                point_l=placement(lunar).inverse().multVec(anchor)
                assert distance(placement(lunar.getParentGeoFeatureGroup()).Base,anchor)<1e-7
                for i,(x,y) in enumerate(itertools.product([0.,-52.,55.],[0.,-23.,18.])):
                    angle=[0.,-78.,78.][i%3]
                    elbow=[0.,73.,139.][(i//3+i%3)%3]
                    cmd=[elbow,angle,x,y]
                    actuate(doc,s,cmd)
                    a=absolute(radius)
                    b=absolute(lunar)
                    c=absolute(ulnar)
                    ra=placement(radius).multVec(point_r)
                    rb=placement(lunar).multVec(point_l)
                    M=evaluate(schema['joints'],schema['controls'],{'Forearm.'+s:[elbow],
                               'Radius.'+s:[angle],name:[x,y]})[0][name]
                    target=point(M[:3,:3]@w+M[:3,3])
                    error=max(distance(ra,rb),distance(ra,target),distance(rb,target))
                    assert error<1.e-6
                    expected=math.degrees(math.acos(math.cos(math.radians(x))*math.cos(math.radians(y))))
                    theoretical=min(margins['radialClearanceMM'],wrist.INNER*math.sin(math.radians(wrist.APERTURE-expected))-wrist.STEM)
                    gap=float(a.distToShape(b)[0])
                    vol=shared(a,b)
                    clear=shared(c,b)
                    row=dict(side=s,bend=elbow,turn=angle,curl=x,deviation=y,tilt=expected,centerErrorMM=error,
                             expectedClearanceMM=theoretical,distanceMM=gap,commonMM3=vol,ulnaLunateMM3=clear)
                    result['samples'].append(row)
                    print(s,*cmd,'gap',round(gap,7),'common',vol,clear,'drift',error,flush=True)
                    assert abs(gap-theoretical)<.00001 and vol<.000001 and clear<.000001,row
                actuate(doc,s,[0,0,0,0])
        finally:App.closeDocument(doc.Name)
    result['maxPivotDriftMM']=max(q['centerErrorMM'] for q in result['samples'])
    result['minClearanceMM']=min(q['distanceMM'] for q in result['samples'])
    out.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(len(result['samples']),'positions, min gap',result['minClearanceMM'],'max drift',result['maxPivotDriftMM'])


if __name__=='__main__':reopen(Path(sys.argv[1]),Path(sys.argv[2]))
