"""Audit moving soft guides against rigid sockets.

Each moving centerline is intersected with the surfaces of neighbouring bones.
Only the path's first and last segment may enter their own bone. Output lengths
are millimetres. This does not certify contact of the entire soft surface.
"""
import json,sys,math,itertools,re
from pathlib import Path
import numpy as np
from axes import evaluate
from check_mounts import Surface,closest
from check_cervical import world,local,hits
from tissue import attachments


def exercise(schema,full):
    root=Path(__file__).resolve().parents[1]
    read=lambda p: json.loads(p.read_bytes())
    lab=root/'Motion-lab-07'
    clips=read(root/'Tailored-07'/'Alice.json')['motionsData']
    for k,item in read(lab/'Library'/'Alice.json').items():
        clips[k]=item['poses']
    clips['fitted']=read(lab/'Dressed-03'/'Alice.json')['suspension']['poses']
    rows=[('neutral',1,{})]+[(k,i+1,p) for k,v in clips.items() for i,p in enumerate(v)]
    names=list(schema['joints'])
    if not full:
        names=[k for k in names if k.split('.')[0] in ('Root','Pelvis','Thigh','Shin','Foot','Toes','Spine','Chest','Clavicle','Scapula','UpperArm','Forearm','Radius','Hand','Neck','Head')]
    spec={k:schema['joints'][k] for k in names}
    mat={k:[] for k in spec}
    for _,_,p in rows:
        t=evaluate(spec,schema['controls'],p)[0]
        for k,r in t.items():mat[k].append(r)
    return rows,{k:np.asarray(v) for k,v in mat.items()}


def audit(src,out,group='large',paths=None,mirror=False):
    schema=json.loads((src/'frames.json').read_bytes())
    routes=json.loads(paths.read_bytes()) if paths else attachments(schema,study=5)
    if group=='large':
        routes=[r for r in routes if re.search(r'deltoid|Biceps|Triceps|Brachialis|Pectoralis|femoris|tibialis|achilles|Vastus|Semitend|Gastrocnemius|Patellar ligament',r['name'],re.I)]
    elif group!='all':routes=[r for r in routes if re.search(group,r['name'],re.I)]
    rows,M=exercise(schema,group!='large')
    factor=schema['unitMM'];model=Surface(src,mirror)
    boxes={k:(np.min([model.name[a][1] for a in v],axis=0),np.max([model.name[a][2] for a in v],axis=0)) for k,v in model.body.items()}
    result={'testedFrames':len(rows),'groups':len(M),'mirror':mirror,'paths':{},'violations':[]}
    def at(i):return [rows[i][0],int(rows[i][1])]
    for item in routes:
        pts=item['anchors'];name=item['name']
        pos=[world(M[f],p) for f,p in pts]
        ends=[model.fit(pts[i][1],model.body[pts[i][0]]) for i in [0,-1]]
        ar=np.array([np.linalg.norm(b-a,axis=1)*factor for a,b in zip(pos,pos[1:])])
        spans=ar.sum(0)
        rec=result['paths'][name]={'ends':ends,'lines':[],'max':float(spans.max()),'min':float(spans.min()),'minSegment':float(ar.min())}
        for j,matrix in M.items():
            if j not in boxes:continue
            localPos=[local(matrix,p) for p in pos]
            lo,hi=boxes[j]
            for line,(a,b) in enumerate(zip(localPos,localPos[1:])):
                mask=np.flatnonzero(np.all(np.maximum(a,b)>=lo,axis=1)&np.all(np.minimum(a,b)<=hi,axis=1))
                if not len(mask):continue
                _,ix,inv=np.unique(np.column_stack([a[mask],b[mask]]).round(8),axis=0,return_index=True,return_inverse=True)
                inv=inv.reshape(-1);ix=mask[ix]
                A=a[ix];B=b[ix]
                for part in model.body[j]:
                    T,lb,ub=model.name[part]
                    use=np.flatnonzero(np.all(np.maximum(A,B)>=lb,axis=1)&np.all(np.minimum(A,B)<=ub,axis=1))
                    if not len(use):continue
                    span={}
                    for key,t in hits(T,A[use],B[use]):span.setdefault(int(use[key]),[]).append(t)
                    # A cable can lie wholly inside a different solid in
                    # the raw simulation. A surface-only test misses these
                    # cases. Without any surface hits it is enough to test
                    # the first endpoint, provided both fit in the box.
                    contained=set()
                    inside=use[np.all((A[use]>=lb)&(A[use]<=ub)&(B[use]>=lb)&(B[use]<=ub),axis=1)]
                    if len(inside):
                        ids=np.asarray([k for k in inside if k not in span],int)
                        if len(ids):
                            origins,back=np.unique(A[ids].round(9),axis=0,return_inverse=True)
                            steps=(ub-lb).max()*np.array([1.37,.07563,-.1171])
                            events={}
                            for key,t in hits(T,origins,origins+steps):
                                events.setdefault(key,set()).add(round(t,9))
                            for k,key in zip(ids,back.reshape(-1)):
                                if len(events.get(key,()))%2:
                                    span[k]=[]
                                    contained.add(k)
                    if not span:continue
                    start=line==0 and part==ends[0]['bone'] and ends[0]['distance']<=0
                    end=line==len(pts)-2 and part==ends[1]['bone'] and ends[1]['distance']<=0
                    lengths=np.zeros(len(ix));bad=np.zeros(len(ix),bool)
                    for k,events in span.items():
                        if k in contained:
                            lengths[k]=ar[line,ix[k]]
                            bad[k]=True
                            continue
                        cut=sorted(set(round(t,8) for t in events))
                        if start:cut=[0]+cut
                        if end:cut=cut+[1]
                        if len(cut)%2:
                            t=closest(T,A[k])[0]
                            if t<0 and not start:cut=[0]+cut
                            else:cut=cut+[1]
                        lengths[k]=ar[line,ix[k]]*sum(r-l for l,r in zip(cut[::2],cut[1::2]))
                        bad[k]=len(cut)>2 or not (end or start)
                    n=lengths[inv]
                    worst=int(np.argmax(n))
                    row={'line':line,'part':part,'seated':start or end,'peak':float(n[worst]),'at':at(mask[worst]),'count':int(np.count_nonzero(n>1.e-6))}
                    if contained:
                        row['insideAtBothEnds']=int(np.count_nonzero(np.isin(inv,list(contained))))
                    if bad.any():
                        row['affected']=int(np.count_nonzero(bad[inv]))
                        result['violations'].append([name,row])
                    rec['lines'].append(row)
        print(name,round(float(spans[0]),2),round(rec['minSegment'],4),[(r['line'],r['part'],round(r['peak'],3),r.get('affected')) for r in rec['lines']],flush=True)
        out.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(len(result['paths']),'paths, crossing events on',len(result['violations']),'segments',flush=True)
    return result


if __name__=='__main__':
    args=sys.argv[1:]
    audit(Path(args[0]),Path(args[1]),args[2] if len(args)>2 else 'large',Path(args[3]) if len(args)>3 and args[3]!='-' else None,'mirror' in args)
