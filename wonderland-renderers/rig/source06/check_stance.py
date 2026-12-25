"""Check both planted and travelling ankles against the authored world paths."""
from pathlib import Path
import numpy as np,json,sys
from types import SimpleNamespace
from axes import evaluate,rotation
from pose import get_pose,arc
from stance import route

def check(info,r):
    j=info['joints'];c=info['controls']
    actor=SimpleNamespace(rabbit=r,actor=SimpleNamespace(spec=j))
    peaks={}
    def peak(key,value,i):
        if key not in peaks or value>peaks[key][0]:
            peaks[key]=(round(float(value),7),i)
    for i in range(193):
        t=i/192
        pose=get_pose(actor,'portrait',t)
        W,L=evaluate(j,c,pose)
        for k in pose:
            if k not in c:continue
            for v,(lab,axis,lo,hi) in zip(pose[k],c[k]):
                if v<lo-1e-6 or v>hi+1e-6:
                    peak(k+' '+lab+' limit',max(lo-v,v-hi),i+1)
        for s in (-1,1):
            side='.L' if s==1 else '.R'
            k='Foot'+side;w=W[k]
            _,_,target,turn=route(r,s,arc(t,.39,.61))
            actual=w[:3,:3]@j[k][1]+w[:3,3]
            pred=rotation((0,0,-1),turn)
            delta=np.linalg.norm(actual-target)*1.75
            peak(k+' drift mm',delta,i+1)
            if abs(target[2]-j[k][1][2])<1e-7:peak(k+' support mm',delta,i+1)
            peak(k+' rotation matrix',np.max(np.abs(w[:3,:3]-pred)),i+1)
    return peaks

if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path('work/fit')
    out={}
    for r in [False,True]:
        info=json.loads((root/('sockets06.json' if r else 'sockets06-alice.json')).read_text())
        out[info['name']]=check(info,r)
    print(json.dumps(out,indent=1))
    (root/'stance06.json').write_text(json.dumps(out,indent=1))
