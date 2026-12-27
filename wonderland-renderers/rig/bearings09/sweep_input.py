"""Prepare one fixed and one moving triangle set in neutral millimetres.

The binary format is local to the continuous sweep tool. One row of four
3-vectors (bend pivot, bend axis, twist pivot, twist axis), four limits
in radians, then two uint32 counts each followed by nine doubles per face.
"""
import json,sys,struct,hashlib
from pathlib import Path
import numpy as np

def generate(folder,out):
    frame=json.loads((folder/'frames.json').read_bytes())
    bones=json.loads((folder/'bones.json').read_bytes())
    parts={v['name']:v for v in bones}
    unit=frame['unitMM']
    out.mkdir(exist_ok=False)
    manifest={'hash':hashlib.sha256((folder/'bones.json').read_bytes()).hexdigest(),'pairs':{}}
    def axis(id):
        value,d,l,h=frame['controls'][id][0]
        u=np.array(d,float)
        return (np.array(frame['joints'][id][1])*unit, u/np.linalg.norm(u),np.radians([l,h]))
    def emit(side,first,second,bend,roll):
        tag=first+'-'+second+side
        a,ax,ab=axis(bend+side)
        b,bx,cd=axis(roll+side) if roll else (a,ax,(0.,0.))
        with (out/(tag+'.bin')).open('xb') as f:
            f.write(np.concatenate([a,ax,b,bx,ab,cd]).astype('<f8').tobytes())
            dims=[]
            for name in (first,second):
                m=parts[name+side]
                t=np.array(m['points'],float)[m['faces']]*unit
                assert t.ndim==3 and t.shape[1:]==(3,3) and np.isfinite(t).all()
                f.write(struct.pack('<I',len(t)))
                f.write(t.astype('<f8').tobytes())
                dims.append(len(t))
        manifest['pairs'][tag]=dict(faces=dims,bend=bend,roll=roll,angles=list(np.degrees([*ab,*cd])))
        print(tag,*dims,flush=True)
    for side in ['.L','.R']:
        emit(side,'Humerus','Ulna','Forearm',None)
        emit(side,'Humerus','Radius','Forearm','Radius')
        emit(side,'Ulna','Radius','Radius',None)
    (out/'input.json').write_text(json.dumps(manifest,indent=2,allow_nan=False))

if __name__=='__main__':generate(Path(sys.argv[1]),Path(sys.argv[2]))
