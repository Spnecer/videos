"""Verify centerline contacts in the upper neck and back of the mechanical figure.
Columns use forward-positive rig coordinates. Only terminal mounts may enter their
own solid. This is a geometric test on the triangulated solids, in puppet scale.
"""
import numpy as np,json,sys,math,itertools
from pathlib import Path
from check_mounts import Surface,closest
from tissue import attachments
from axes import evaluate
def rows(s):
    file=lambda p:json.loads(Path(p).read_bytes())
    root=Path(__file__).resolve().parents[1]
    src=file(root/'Tailored-07'/'Alice.json')['motionsData']
    lab=root/'Motion-lab-07'
    for k,item in file(lab/'Library'/'Alice.json').items():
        src[k]=item['poses']
    src['fitted']=file(lab/'Dressed-03'/'Alice.json')['suspension']['poses']
    tests=[('neutral',1,{})]+[(k,i+1,p) for k,v in src.items() for i,p in enumerate(v)]
    for i,ang in enumerate(itertools.product([-33,0,33],[-27,0,27],[-48,0,48])):
        tests.append(('limits',i+1,{'Head':ang}))
    selected=['Root','Pelvis','Spine','Chest','Neck','Head','Jaw','Clavicle.L','Clavicle.R','Scapula.L','Scapula.R']
    joints={k:s['joints'][k] for k in selected}
    controls=s['controls']
    M={k:[] for k in selected}
    for _,_,p in tests:
        T=evaluate(joints,controls,p)[0]
        for k,r in T.items():M[k].append(r)
    return tests,{k:np.asarray(v) for k,v in M.items()}

def world(m,p):return np.einsum('tij,j->ti',m[:,:3,:3],p)+m[:,:3,3]
def local(m,x):return np.einsum('tji,tj->ti',m[:,:3,:3],x-m[:,:3,3])
def dot(x,y):return np.einsum('...i,...i->...',x,y)
def hits(T,A,B):
    # Return per-line intersections with the current part.
    lo,hi=np.minimum(A,B),np.maximum(A,B)
    tri=T[np.all(T.min(1)<=hi.max(0),axis=1)&np.all(T.max(1)>=lo.min(0),axis=1)]
    if not len(tri):return []
    one=tri[:,0];u=tri[:,1]-one;v=tri[:,2]-one
    ret=[]
    chunk=max(1,60000//len(tri))
    for j in range(0,len(A),chunk):
        a=A[j:j+chunk,None,:];b=B[j:j+chunk,None,:]
        d=b-a;h=np.cross(d,v);denom=dot(u,h)
        c=a-one;q=np.cross(c,u)
        with np.errstate(invalid='ignore',divide='ignore'):
            x=dot(c,h)/denom;y=dot(d,q)/denom;t=dot(v,q)/denom
        idx,idt=np.nonzero((abs(denom)>1.e-12)&(x>=-1.e-10)&(y>=-1.e-10)&(x+y<=1.+1.e-10)&(t>=0)&(t<=1))
        ret.extend((int(j+k),float(t[k,f])) for k,f in zip(idx,idt))
    return ret
def run(src,dst,kind):
    schema=json.loads((src/'frames.json').read_bytes())
    tests,M=rows(schema);factor=schema['unitMM'];model=Surface(src)
    routes=[r for r in attachments(schema,study=kind) if r['region']=='Trunk' and not r['name'].startswith('Pectoralis')]
    summary={'poses':len(tests),'paths':{},'violations':[]}
    def describe(i):return [tests[i][0],int(tests[i][1])]
    for item in routes:
        pts=item['anchors'];name=item['name']
        stations=[world(M[f],p) for f,p in pts]
        ends=[model.fit(pts[i][1],model.body[pts[i][0]]) for i in [0,-1]]
        ar=np.array([np.linalg.norm(b-a,axis=1)*factor for a,b in zip(stations,stations[1:])])
        path=ar.sum(0);report={'ends':ends,'lines':[]}
        for mode,ii in [('movement',np.arange(2224)),('stops',np.arange(2224,len(tests)))]:
            v=path[ii];a=int(ii[np.argmin(v)]);b=int(ii[np.argmax(v)])
            report[mode]={'min':float(path[a]),'atMin':describe(a),'max':float(path[b]),'atMax':describe(b),'minSegment':float(ar[:,ii].min())}
        summary['paths'][name]=report
        for line,(a,b) in enumerate(zip(stations,stations[1:])):
            for joint,matrix in M.items():
                if joint not in model.body:continue
                aa,bb=local(matrix,a),local(matrix,b)
                q,ix,inv=np.unique(np.concatenate([aa,bb],axis=1).round(8),axis=0,return_index=True,return_inverse=True)
                inv=inv.reshape(-1)
                A=aa[ix];B=bb[ix]
                for part in model.body[joint]:
                    T,lo,hi=model.name[part]
                    use=np.nonzero(np.all(np.maximum(A,B)>=lo,axis=1)&np.all(np.minimum(A,B)<=hi,axis=1))[0]
                    if not len(use):continue
                    span={}
                    for key,t in hits(T,A[use],B[use]):
                        span.setdefault(int(use[key]),[]).append(t)
                    if not span:continue
                    start=line==0 and part==ends[0]['bone'] and ends[0]['distance']<=0
                    end=line==len(pts)-2 and part==ends[1]['bone'] and ends[1]['distance']<=0
                    mm=np.zeros(len(ix));bad=np.zeros(len(ix),bool)
                    for k,events in span.items():
                        cut=sorted(set(round(t,8) for t in events))
                        if start:cut=[0]+cut
                        if end:cut=cut+[1]
                        if len(cut)%2:cut.append(1.)
                        mm[k]=ar[line,ix[k]]*sum(r-l for l,r in zip(cut[::2],cut[1::2]))
                        bad[k]=len(cut)>2 or not (end or start)
                    n=mm[inv]
                    hit=int(np.count_nonzero(n>1.e-6))
                    worst=int(np.argmax(n))
                    row={'line':line,'part':part,'seated':start or end,'peak':float(n[worst]),'at':describe(worst),'count':hit}
                    if bad.any():
                        ids=bad[inv]
                        row['affected']=int(ids[:2224].sum())
                        row['limits']=int(ids[2224:].sum())
                        summary['violations'].append([name,row])
                    report['lines'].append(row)
        print(name,round(float(path[0]),3),round(float(ar.min()),4),[(r['line'],r['part'],round(r['peak'],3),r.get('affected')) for r in report['lines']],flush=True)
    dst.write_text(json.dumps(summary,indent=2,allow_nan=False))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
