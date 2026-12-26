"""Check both 27-piece hands in hand space, against rigid CAD surfaces.

Run with Blender in background mode. Optionally supply a trial directory,
a numeric stride, and 'all' for the imported motion layers as well.
"""
import json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from types import SimpleNamespace
from itertools import combinations
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'source07'))
from axes import evaluate
from pose import get_pose,CLIPS
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
folder=next((Path(k) for k in args if Path(k).is_dir()),root/'Mechanism'/'study-04')
stride=next((int(k) for k in args if k.isnumeric()),1)
schema=json.loads((folder/'frames.json').read_text())
controls=schema['controls']
bones={b['name']:b for b in json.loads((folder/'bones.json').read_text())}
dummy=SimpleNamespace(rabbit=False,actor=SimpleNamespace(spec=schema['joints']))
poses={k:[(t+1,get_pose(dummy,k,t/(24*d))) for t in range(0,d*24+1,stride)] for k,(_,d) in CLIPS.items()}
if 'all' in args:
    library=Path(args[args.index('--library')+1]) if '--library' in args else root/'Motion-lab-07'/'Library'/'Alice.json'
    extra=json.loads(library.read_text())
    if '--rise' in args:extra['rise']=json.loads(Path(args[args.index('--rise')+1]).read_text())
    for k in ['steps','drill']+(['rise'] if 'rise' in extra and (folder/'Mechanism-04.FCStd').exists() else []):
        poses[k]=list(enumerate(extra[k]['poses'],1))[::stride]
summary={'framesEachHand':sum(map(len,poses.values())),'stride':stride,'sides':{}}
for l in ['.L','.R']:
    parts={name:b for name,b in bones.items() if name.endswith(l) and b['region']=='Upper limb' and b['joint'] not in ['UpperArm'+l,'Forearm'+l,'Radius'+l]}
    assert len(parts)==27,len(parts)
    spec={k:([None]+v[1:] if k=='Hand'+l else v) for k,v in schema['joints'].items() if k in {b['joint'] for b in parts.values()}}
    ctr={k:controls[k] for k in spec if k!='Hand'+l}
    pts={k:np.array(b['points']) for k,b in parts.items()}
    keys=list(pts)
    pairs=np.array(list(combinations(range(len(keys)),2)))
    a,b=pairs.T
    results={};seen={};n=0;bad=0;overallPeak=0
    for clip,seq in poses.items():
        stats=dict(overlapFrames=0,pairs={},maxPairs=0)
        for f,p in seq:
            sig=tuple((k,tuple(np.round(p[k],7))) for k in ctr if k in p)
            if sig not in seen:
                mat=evaluate(spec,ctr,p)[0]
                v=[]
                for name in keys:
                    r=mat[parts[name]['joint']]
                    v.append(pts[name]@r[:3,:3].T+r[:3,3])
                lo=np.array([p.min(0) for p in v]);hi=np.array([p.max(0) for p in v])
                near=pairs[((hi[a]>=lo[b])&(hi[b]>=lo[a])).all(1)]
                hits={};trees={}
                def tree(i):
                    if i not in trees:trees[i]=BVHTree.FromPolygons(v[i].tolist(),parts[keys[i]]['faces'],all_triangles=True)
                    return trees[i]
                for i,j in near:
                    count=len(tree(i).overlap(tree(j)))
                    if count:hits[keys[i]+' / '+keys[j]]=count
                seen[sig]=hits
            hits=seen[sig];n+=1
            if hits:
                bad+=1;stats['overlapFrames']+=1
                for pair,count in hits.items():
                    entry=stats['pairs'].setdefault(pair,dict(frame=f,trianglePairs=count))
                    if count>entry['trianglePairs']:entry.update(frame=f,trianglePairs=count)
                stats['maxPairs']=max(stats['maxPairs'],sum(hits.values()))
        results[clip]=stats
        print('HAND',l,clip,stats['overlapFrames'],'of',len(seq),'peak',stats['maxPairs'],list(stats['pairs'])[:9],flush=True)
    summary['sides'][l]=dict(posesChecked=n,uniqueHands=len(seen),overlapFrames=bad,clips=results)
    print('HAND',l,'total',bad,'of',n,'distinct',len(seen),flush=True)
(folder/('hand-check'+('-quick' if stride!=1 else '')+'.json')).write_text(json.dumps(summary,indent=2))
