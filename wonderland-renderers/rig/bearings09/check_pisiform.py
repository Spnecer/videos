"""Minimum wrist-carpal clearance at the furthest compound bend.
Run with the Python distributed with FreeCAD. Tests the actual solids."""
import sys
from check_wrist import absolute,shared,actuate
import FreeCAD as App
import json,tempfile,shutil,hashlib,math
from pathlib import Path


def check(folder,output):
    src=folder/'Mechanism-06.FCStd'
    data={'file':src.name,'sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'tests':{}}
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'Out.FCStd'
        shutil.copyfile(src,path)
        doc=App.openDocument(str(path))
        try:
            objects={o.Label:o for o in doc.Objects if hasattr(o,'PartNumber')}
            for side in ['R','L']:
                pisiform=objects['Pisiform.'+side]
                ulna=absolute(objects['Ulna.'+side])
                saved={}
                def trace(turn,curl=55.,deviation=-23.):
                    key=(turn,curl,deviation)
                    if key not in saved:
                        actuate(doc,side,[0,turn,curl,deviation])
                        part=absolute(pisiform)
                        gap=ulna.distToShape(part)[0]
                        volume=shared(ulna,part) if gap<.20 else None
                        print(side,round(turn,6),curl,deviation,round(gap,6),volume,flush=True)
                        saved[key]=dict(turn=turn,curl=curl,deviation=deviation,gapMM=gap,commonMM3=volume)
                    return saved[key]['gapMM']
                # The design-space and CAD-space axial vectors have
                # opposite parity. Check both sides of the actual stop.
                for opposite in [18.,-18.]:
                    trace(0.,55.,opposite)
                    trace(16.313885,55.,opposite)
                for angle in [*range(-78,79,6),-1.,1.,8.,9.,10.]:trace(float(angle))
                mid=min(saved,key=lambda k:saved[k]['gapMM'])[0]
                u,l=min(78.,mid+6.),max(-78.,mid-6.)
                r=.5*(math.sqrt(5)-1.)
                a=u-r*(u-l)
                b=l+r*(u-l)
                for _ in range(18):
                    if trace(a)<trace(b):u,b=b,a;a=u-r*(u-l)
                    else:l,a=a,b;b=l+r*(u-l)
                t=(u+l)*.5
                trace(t)
                trace(t,54.,-23.)
                trace(t,55.,-22.)
                best=min(saved.values(),key=lambda x:x['gapMM'])
                actuate(doc,side,[0,best['turn'],best['curl'],best['deviation']])
                best['commonMM3']=shared(ulna,absolute(pisiform))
                print('Best',side,best,flush=True)
                data['tests'][side]={'closest':best,'samples':list(saved.values())}
                actuate(doc,side,[0,0,0,0])
        finally:App.closeDocument(doc.Name)
    output.write_text(json.dumps(data,indent=2,allow_nan=False))
    assert all(v['closest']['gapMM']>.03 for v in data['tests'].values())


if __name__=='__main__':check(Path(sys.argv[1]),Path(sys.argv[2]))
