"""Verify the CAD volume common to any two solids carried by the same joint."""
import os,sys
if sys.platform=='win32':
    folder=os.path.dirname(sys.executable)
    dll=os.add_dll_directory(folder)
    sys.path.insert(0,folder)
import FreeCAD as App,Part
from pathlib import Path
from itertools import combinations
import json
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Mechanism'/'study-04'
models=list(folder.glob('Mechanism-*.FCStd'))
if len(models)!=1:raise RuntimeError('Expected exactly one mechanism file in '+str(folder))
doc=App.openDocument(str(models[0].resolve()))
solids=sorted([ob for ob in doc.Objects if hasattr(ob,'PartNumber')],key=lambda ob:ob.PartNumber)
assert len(solids)==206
names={str(i+1).zfill(3):rec['name'] for i,rec in enumerate(json.loads((folder/'register.json').read_text()))}
report=dict(solids=len(solids),sameFramePairs=0,bboxPairs=0,failures=[],peakCommonMM3=0.)
bodies={obj.Name:obj.Shape.copy() for obj in solids}
for a,b in combinations(solids,2):
    if a.ParentAxis!=b.ParentAxis:continue
    report['sameFramePairs']+=1
    sa=bodies[a.Name];sb=bodies[b.Name]
    if not sa.BoundBox.intersect(sb.BoundBox):continue
    report['bboxPairs']+=1
    tag=names[a.PartNumber]+' / '+names[b.PartNumber]
    try:
        piece=sa.common(sb)
        volume=sum(abs(s.Volume) for s in piece.Solids)
        report['peakCommonMM3']=max(report['peakCommonMM3'],volume)
        if volume>1.e-5:report['failures'].append(dict(pair=tag,mm3=volume))
    except Exception as exc:
        report['failures'].append(dict(pair=tag,error=type(exc).__name__))
    if report['bboxPairs']%20==0:print('SEATS',report['bboxPairs'],len(report['failures']),tag,flush=True)
App.closeDocument(doc.Name)
(folder/'seat-check.json').write_text(json.dumps(report,indent=2))
print('SEATS',report,flush=True)
