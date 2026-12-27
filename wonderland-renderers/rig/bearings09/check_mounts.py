"""Engineering surface measurements on the triangulated puppet at rest."""
import json,sys,math
from pathlib import Path
import numpy as np
from tissue import attachments

def closest(tri,x):
    """Face, edge or vertex closest to x. Return signed distance and nearest point."""
    a,b,c=np.split(tri,3,axis=1)
    a=a[:,0,:];b=b[:,0,:];c=c[:,0,:]
    u=b-a;v=c-a
    cross=np.cross(u,v)
    norm=np.linalg.norm(cross,axis=1)
    ok=norm>1.e-10
    N=cross/np.maximum(norm[:,None],1.e-18)
    best=np.full_like(a,np.inf)
    d=np.full(len(a),np.inf)
    for p,q in ((a,b),(b,c),(c,a)):
        k=q-p
        ratio=np.sum((x-p)*k,axis=1)/np.maximum(1.e-18,np.sum(k*k,axis=1))
        s=p+np.clip(ratio[:,None],0.,1.)*k
        val=np.sum((s-x)**2,axis=1);take=val<d
        best[take]=s[take];d[take]=val[take]
        ok &= np.sum(np.cross(k,x-p)*N,axis=1)>-1.e-10
    s=x-N*np.sum(N*(x-a),axis=1)[:,None]
    best[ok]=s[ok];d[ok]=np.sum((s[ok]-x)**2,axis=1)
    i=int(np.argmin(d))
    # Sum oriented solid angles. A global orientation reversal is harmless.
    w1=a-x;w2=b-x;w3=c-x
    n1,n2,n3=[np.linalg.norm(w,axis=1) for w in (w1,w2,w3)]
    dot=lambda a,b:np.sum(a*b,axis=1)
    numer=dot(w1,np.cross(w2,w3))
    denom=n1*n2*n3+n1*dot(w2,w3)+n2*dot(w3,w1)+n3*dot(w1,w2)
    winding=np.sum(np.arctan2(numer,denom))/(2*np.pi)
    dist=math.sqrt(float(d[i]))*(-1 if abs(winding)>.5 else 1)
    return dist,best[i],N[i],i,winding

class Surface:
    def __init__(self,src,mirror=False):
        self.body={};self.name={}
        records=json.loads((src/'bones.json').read_bytes())
        bones={r['name']:r for r in records}
        for r in records:
            name=r['name']
            tri=np.array(r['points'])[np.asarray(r['faces'],dtype=int)]
            if mirror and name.endswith('.R'):
                l=bones[name[:-2]+'.L']
                tri=np.array(l['points'])[np.asarray(l['faces'],dtype=int)]*[-1.,1.,1.]
            self.name[name]=(tri,tri.min((0,1)),tri.max((0,1)))
            self.body.setdefault(r['joint'],[]).append(name)
    def fit(self,pt,names):
        q=np.array(pt,dtype=float)
        best=np.inf;result=None
        def lower(k):
            tri,lo,hi=self.name[k]
            return np.linalg.norm(np.maximum(lo-q,np.maximum(q-hi,0.)))
        for k in sorted(names,key=lower):
            if lower(k)>max(0.,best)+1.e-10:continue
            val,p,n,i,w=closest(self.name[k][0],q)
            if val<best:
                best=val
                result=dict(bone=k,distance=val*1.75,point=p.tolist(),normal=n.tolist(),triangle=i,winding=float(w))
        return result

def audit(src,report,study):
    data=json.loads((src/'frames.json').read_bytes())
    paths=attachments(data,study=study)
    result=[]
    print('Paths',len(paths))
    native,mirrored=Surface(src),Surface(src,True)
    ends={}
    for row in paths:
        for i in [0,-1]:
            j,p=row['anchors'][i]
            ends.setdefault((j,tuple(p)),[]).append((row['name'],i))
    for (j,p),ls in ends.items():
        rec={'joint':j,'point':p,'paths':ls}
        for k,model in [('native',native),('mirrored',mirrored)]:
            if j in model.body:rec[k]=model.fit(p,model.body[j])
        result.append(rec)
        if 'native' in rec and ('Sternocleido' in ls[0][0] or 'Neck'==j):
            print(ls[0][0],ls[0][1],j,rec['native']['bone'],round(rec['native']['distance'],4),round(rec['mirrored']['distance'],4))
    report.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(len(result),'distinct endpoints')
if __name__=='__main__':audit(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
