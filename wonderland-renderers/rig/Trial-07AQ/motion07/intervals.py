"""Continuous interlink clearance check for the baked, portable watch.

Use Python, NumPy and SciPy on the dense GLB from refine.mjs. Tests rigid
Root-relative links from stop to swivel, assuming glTF LINEAR translation
and shortest-arc spherical interpolation. The separately mounted guide
and watch case are checked by check_links.py at authored keys.
"""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'): os.environ[key]='1'
import hashlib,sys,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

def length(x):return np.linalg.norm(x,axis=-1)
def dot(a,b):return np.einsum('...i,...i->...',a,b)
def unit(q):return q/length(q)[...,None]
def rot(q):return Rotation.from_quat(q).as_matrix()
def turn(a,b):return 2*np.arccos(np.clip(np.abs(dot(a,b)),0.,1.))
def half(a,b):return unit(a+np.where(dot(a,b)[:,None]<0.,-b,b))
def rel(q,r,x):
    inv=rot(q).transpose(0,2,1)
    return inv@rot(r),np.einsum('nij,nj->ni',inv,x)

class Chain:
    def __init__(self,path):
        self.b=path.read_bytes()
        self.off=28+int.from_bytes(self.b[12:16],'little')
        g=self.g=json.loads(self.b[20:self.off-8])
        nodes=g['nodes']
        self.ids={}
        parent={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
        for i,node in enumerate(nodes):
            index=node.get('extras',{}).get('link')
            if index:
                self.ids[40 if index==41 else index%40]=i
                assert nodes[parent[i]]['extras']['joint']=='Root'
                assert not any(k in node for k in ('matrix','scale','skin'))
        assert sorted(self.ids)==list(range(41))
        self.wire=[]
        self.balls={}
        self.bound=[]
        for k in range(41):
            mesh=g['meshes'][nodes[self.ids[k]]['mesh']]
            rad=0.
            for p in mesh['primitives']:
                v=self.arr(p['attributes']['POSITION'])*1000.
                rad=max(rad,length(v).max())
                if k in (0,40) and 'Polished gold' not in g['materials'][p['material']]['name']:
                    c=(v.min(0)+v.max(0))/2.
                    self.balls[k]=(c,length(v-c).max())
                    continue
                # A tube segment and both its triangles lie inside the
                # capsule around the segment between section centres.
                w=12 if k==40 else 10
                rows=v.reshape(-1,w,3)
                ids=self.arr(p['indices']).astype(int).reshape(-1,3)//w
                assert np.all((ids-np.roll(ids,1,axis=1)+1)%len(rows)<3)
                u=rows.mean(1)
                r=length(rows-u[:,None,:]).max()
                assert len(self.wire)==k
                self.wire.append((u,r))
            self.bound.append(rad)
        assert sorted(self.balls)==[0,40]
        for k in range(3,40):
            for x,y in zip(self.wire[k],self.wire[k-2]):assert np.array_equal(x,y)
    def arr(self,i):
        a=self.g['accessors'][i];v=self.g['bufferViews'][a['bufferView']]
        assert 'byteStride' not in v and 'sparse' not in a
        n=a['count'];d={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        start=self.off+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(self.b,t,n*d,start).reshape(n,d).astype(float)
    def tracks(self,anim):
        paths={}
        ids=set(self.ids.values())
        time=None
        for c in anim['channels']:
            i=c['target']['node']
            if i not in ids:continue
            s=anim['samplers'][c['sampler']]
            assert s.get('interpolation','LINEAR')=='LINEAR'
            if time is None:time=s['input']
            assert s['input']==time
            paths[i,c['target']['path']]=self.arr(s['output'])
        t=self.arr(time)[:,0]
        assert np.all(np.diff(t)>0)
        centres=np.empty((len(t),41,3))
        q=np.empty((len(t),41,4))
        for k,i in self.ids.items():
            n=self.g['nodes'][i]
            centres[:,k]=paths.get((i,'translation'),n['translation'])
            q[:,k]=paths.get((i,'rotation'),n['rotation'])
        return t,centres*1000.,unit(q)

def subdivide(p):
    d=np.roll(p,-1,axis=0)-p
    return np.vstack([p,p+.5*d]),length(d).max()*.5

class Pair:
    def __init__(self,chain,k):
        self.k=k
        self.a,ra=chain.wire[k]
        self.b,rb=chain.wire[k+1]
        A,da=subdivide(self.a)
        B,db=subdivide(self.b)
        self.A=cKDTree(A)
        self.B=B
        self.ra=ra;self.rb=rb
        self.da=da;self.db=db
        self.bound=chain.bound[k+1]
        self.start=chain.balls.get(k);self.end=chain.balls.get(k+1)
        self.samples=0;self.splits=0
    def linked(self,q,r,x):
        M,t=rel(q,r,x)
        # One signed crossing of the convex disk bounded by the first
        # wire means the two closed centrelines are threaded at the start.
        origin=self.a.mean(0)
        axes=np.linalg.svd(self.a-origin,full_matrices=False)[2].T
        a=(self.a-origin)@axes
        b=(self.b@M.transpose(0,2,1)+(t-origin)[:,None,:])@axes
        assert np.max(np.abs(a[:,2]))<.0001
        z=b[:,:,2];s=np.roll(z,-1,axis=1)
        i,j=np.where((z<0)!=(s<0))
        c=b[i,j];d=np.roll(b,-1,axis=1)[i,j]-c
        v=c-d*(c[:,2]/d[:,2])[:,None]
        e=np.roll(a,-1,axis=0)-a
        h=np.column_stack([e[:,1],-e[:,0],np.zeros(len(e))])
        h*=np.sign(dot(h,a))[:,None]
        assert (a@h.T-dot(a,h)).max()<1.e-4
        inside=(v@h.T<dot(a,h)).all(axis=1)
        winding=np.bincount(i[inside],weights=np.sign(d[inside,2]),minlength=len(b))
        assert np.all(abs(winding)==1),(self.k,winding)
    def clearance(self,R,t):
        self.samples+=len(t)
        x=self.B@R.transpose(0,2,1)+t[:,None,:]
        d=self.A.query(x)[0].min(axis=1)
        # Each pair of points on two segments is a convex interpolation
        # of the four endpoint differences. Subtract an upper bound on
        # the corresponding variance before taking the square root.
        low=np.sqrt(np.maximum(0,d*d-.25*(self.da**2+self.db**2)))-self.ra-self.rb
        if self.start:
            c,r=self.start
            d=length(x-c).min(axis=1)
            low=np.minimum(low,np.sqrt(np.maximum(0,d*d-.25*self.db**2))-self.rb-r)
        if self.end:
            c,r=self.end
            d=self.A.query(R@c+t)[0]
            low=np.minimum(low,np.sqrt(np.maximum(0,d*d-.25*self.da**2))-self.ra-r)
        return low
    def solve(self,q0,r0,t0,q1,r1,t1,low0,low1,depth=0):
        # Bound acceleration over each unit time interval in the frame
        # of A. Both angular speeds are constant and t is linear in Root.
        a,b=turn(q0,q1),turn(r0,r1)
        acc=a*a*np.maximum(length(t0),length(t1))+2*a*length(t1-t0)+(a+b)**2*self.bound
        # On the straight interpolation the nearest endpoint is at most
        # half the displacement away. The exact trajectory differs from
        # this chord by at most max |acceleration| / 8.
        M0,v0=rel(q0,r0,t0);M1,v1=rel(q1,r1,t1)
        displacement=length(v1-v0)+np.sqrt(.5*np.sum((M1-M0)**2,axis=(1,2)))*self.bound
        lower=np.minimum(low0,low1)-.5*displacement-.125*acc-1.e-5
        refine=lower<.022
        if np.any(refine):
            self.splits+=int(refine.sum())
            if depth>=12 or np.minimum(low0,low1).min()<=0:
                raise ValueError(f'Cannot separate pair {self.k} at depth {depth}, endpoint bounds {low0.min()}, {low1.min()}')
            u,v,x,w,y,z,p,e=[n[refine] for n in (q0,r0,t0,q1,r1,t1,low0,low1)]
            i,j,t=half(u,w),half(v,y),.5*(x+z)
            m=self.clearance(*rel(i,j,t))
            lower[refine]=np.minimum(self.solve(u,v,x,i,j,t,p,m,depth+1),
                self.solve(i,j,t,w,y,z,m,e,depth+1))
        return lower
    def test(self,q,r,t):
        self.linked(q[0],r[0],t[0])
        shape=q.shape[:2]
        q=q.reshape(-1,4);r=r.reshape(-1,4);t=t.reshape(-1,3)
        margin=np.empty(len(q))
        for i in range(0,len(q),2048):
            k=slice(i,i+2048)
            margin[k]=self.clearance(*rel(q[k],r[k],t[k]))
        n=shape[1]
        lower=self.solve(q[:-n],r[:-n],t[:-n],q[n:],r[n:],t[n:],margin[:-n],margin[n:])
        return lower.reshape(-1,n),margin.min()

def analyze(chain,anim,pairs):
    times,C,Q=chain.tracks(anim)
    nonadjacent=float('inf')
    # Centre separations of non-neighbours are quadratic in squared
    # distance. Minimise on each closed interval and subtract both radii.
    for i in range(39):
        delta=C[:,i+2:]-C[:,i:i+1]
        v=delta[:-1];d=delta[1:]-v
        u=np.clip(-dot(v,d)/np.maximum(1.e-24,dot(d,d)),0.,1.)
        margin=length(v+u[...,None]*d)-np.array(chain.bound[i+2:])-chain.bound[i]
        nonadjacent=min(nonadjacent,float(margin.min()))
    assert nonadjacent>0
    worst=float('inf');sampled=float('inf');choice=None
    for p in pairs:
        k=np.arange(p.k,39,2) if p.k in (1,2) else np.array([p.k])
        h,m=p.test(Q[:,k],Q[:,k+1],C[:,k+1]-C[:,k])
        sampled=min(sampled,float(m))
        if h.min()<worst:
            i,j=np.unravel_index(h.argmin(),h.shape)
            worst=float(h[i,j]);choice=dict(link=int(k[j]),intervalSec=times[i:i+2].tolist())
    print(anim['name'],len(times)-1,'intervals',choice['link'],round(worst,6),round(sampled,6),round(nonadjacent,6),flush=True)
    return dict(intervals=len(times)-1,pairs=40*(len(times)-1),adjacentLowerMM=worst,
                limitingInterval=choice,nonAdjacentLowerMM=nonadjacent,knotLowerMM=sampled)

def main(path,out):
    chain=Chain(path)
    pairs=[Pair(chain,k) for k in (0,1,2,39)]
    report=dict(sha256=hashlib.sha256(chain.b).hexdigest(),
        scope='Root-relative chain, stop and swivel only. GLB LINEAR translations and slerp rotations. Conservative millimetre bounds using triangulated tube envelopes, not exact closest distances.',
        motions={a['name']:analyze(chain,a,pairs) for a in chain.g['animations']})
    report['clearanceMM']=min(c['adjacentLowerMM'] for c in report['motions'].values())
    report['pairIntervals']=sum(c['pairs'] for c in report['motions'].values())
    report['additionalSubdivisions']=sum(p.splits for p in pairs)
    print('Bound',report['clearanceMM'],'mm over',report['pairIntervals'],'pair intervals',report['additionalSubdivisions'],'splits')
    out.write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main(*map(Path,sys.argv[1:3]))
