"""Sample the round metatarsal heads against the toe sockets in reopened CAD.

The ball and its socket share a centre on the transverse hinge axis. Check
the empty space between the complete B-reps as well as the design radii.
"""
import os,sys
if sys.platform=='win32':
    bindir=os.path.dirname(sys.executable)
    dlls=os.add_dll_directory(bindir)
    sys.path.insert(0,bindir)
import FreeCAD as App,Part
import sys,shutil,tempfile,hashlib,json
from pathlib import Path
from forefoot import TOES,RUNNING_FIT,BALL_RADII

study=Path(sys.argv[1])
cad=study/'Mechanism-06.FCStd'
if not cad.exists():cad=study/'Mechanism-05.FCStd'
if not cad.exists():cad=study/'Mechanism-04.FCStd'
unit=json.loads((study/'frames.json').read_bytes())['unitMM']
out=Path(sys.argv[2])
def placed(o):
    shape=o.Shape.copy()
    T=o.Placement
    while o.getParentGeoFeatureGroup():
        o=o.getParentGeoFeatureGroup()
        T=o.Placement.multiply(T)
    shape.Placement=T
    return shape
def face_center(piece,r):
    faces=[f for f in piece.Faces if isinstance(f.Surface,Part.Sphere) and abs(f.Surface.Radius-r)<1.e-6]
    assert faces
    return faces[0].Surface.Center
angles=list(range(-12,29))
results=dict(sha256=hashlib.sha256(cad.read_bytes()).hexdigest(),degrees=angles,unit='mm',
             nominalGap=RUNNING_FIT*unit,seats={},commonChecks=0,distanceChecks=0)
with tempfile.TemporaryDirectory() as dst:
    file=Path(dst)/cad.name
    shutil.copyfile(cad,file)
    doc=App.openDocument(str(file))
    try:
        byname={o.Label:o for o in doc.Objects if hasattr(o,'PartNumber')}
        assert len(byname)==206
        for side in ['L','R']:
            seats=[]
            turn='Toes'+side+'Flex'
            for i,key in enumerate(TOES):
                a='Metatarsal '+str(i+1)+'.'+side
                b=key+' Proximal.'+side
                foot=placed(byname[a])
                head=face_center(foot,unit*BALL_RADII[i])
                seats.append((b,foot,head,unit*(BALL_RADII[i]+RUNNING_FIT)))
                results['seats'][b]=dict(opposite=a,gaps=[],maxCentreError=0.,maxCommonVolumeMM3=0.)
            for angle in angles:
                setattr(doc.Motion,turn,angle)
                doc.recompute()
                for b,foot,head,r in seats:
                    rec=results['seats'][b]
                    toe=placed(byname[b])
                    center=face_center(toe,r)
                    error=(head-center).Length
                    rec['maxCentreError']=max(error,rec['maxCentreError'])
                    assert error<1e-5,(b,angle,error)
                    d=foot.distToShape(toe)[0]
                    rec['gaps'].append(round(d,7))
                    results['distanceChecks']+=1
                    assert abs(d-RUNNING_FIT*unit)<1.e-5,(b,angle,d)
                    if angle in (-12,0,13,24,28):
                        common=foot.common(toe)
                        volume=0. if common.isNull() else sum(abs(o.Volume) for o in common.Solids)
                        results['commonChecks']+=1
                        rec['maxCommonVolumeMM3']=max(rec['maxCommonVolumeMM3'],volume)
                        assert volume<1.e-7,(angle,b,volume)
            setattr(doc.Motion,turn,0.)
            doc.recompute()
            print(side,'checked',len(seats),'sockets at',len(angles),'angles',flush=True)
    finally:
        App.closeDocument(doc.Name)
out.write_text(json.dumps(results,indent=2,allow_nan=False))
print('Nominal clearance',results['nominalGap'],'mm, largest centre drift',
      max(entry['maxCentreError'] for entry in results['seats'].values()),'mm')
