"""Verify the rest rig and exported tendons using the actual GLB tracks.

Run with Python and NumPy. Each route is a piecewise line attached to
different rigid frames. Check segment ends against the moving insertions
and check the driven width at the centre of each muscle. Report the
interpolation residual separately from the keyed samples.
"""
from pathlib import Path
import struct,json,os,sys,hashlib
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
import numpy as np

def load_glb(path):
    raw=Path(path).read_bytes()
    marker,version,size,length,kind=struct.unpack_from('<4sIIII',raw)
    assert marker==b'glTF' and version==2 and size==len(raw) and kind==0x4e4f534a
    doc=json.loads(raw[20:20+length])
    def data(i):
        a=doc['accessors'][i];b=doc['bufferViews'][a['bufferView']]
        n={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        assert 'byteStride' not in b and a['componentType']==5126
        block=np.frombuffer(raw,'<f4',a['count']*n,28+length+b.get('byteOffset',0)+a.get('byteOffset',0))
        return block.reshape(-1,n).astype(float)
    return doc,data,hashlib.sha256(raw).hexdigest()

def norm(q):
    return np.sqrt(np.sum(q*q,axis=-1))
def unit(q):
    return q/norm(q)[...,None]
def rot(q,v):
    # Apply [x,y,z,w] in glTF coordinates.
    u=q[...,:3];h=q[...,3:]
    t=2*np.cross(u,v)
    return v+h*t+np.cross(u,t)
def product(p,q):
    u=p[...,:3];v=q[...,:3];s=p[...,3:];t=q[...,3:]
    return np.concatenate([u*t+v*s+np.cross(u,v),s*t-(u*v).sum(axis=-1,keepdims=True)],axis=-1)

def check(path):
    g,accessor,digest=load_glb(path)
    nodes=g['nodes']
    joint={n['extras']['joint']:i for i,n in enumerate(nodes) if n.get('extras',{}).get('joint')}
    parent={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
    segments=np.array([i for i,n in enumerate(nodes) if n.get('extras',{}).get('layer')=='Tissue'])
    items=[nodes[i]['extras'] for i in segments]
    start=np.array([joint[d['start']] for d in items])
    end=np.array([joint[d['end']] for d in items])
    assert np.all([parent[k]==i for k,i in zip(segments,start)])
    rest=np.array([d['rest'] for d in items])
    names=list(dict.fromkeys(d['piece'] for d in items))
    groups=np.array([names.index(d['piece']) for d in items])
    bellies=np.array([bool(d.get('bulge')) for d in items])
    full=np.array([bool(d.get('volumePath')) for d in items])
    assert (len(names),len(segments))==(124,512)
    records={n:np.flatnonzero(groups==i) for i,n in enumerate(names)}
    for ix in records.values():
        for a,b in zip(ix,ix[1:]):
            assert items[a]['end']==items[b]['start']
            assert np.allclose(items[a]['insertion'],items[b]['origin'],rtol=0.,atol=1.e-9)
    baseT=np.asarray([n.get('translation',[0,0,0]) for n in nodes],float)
    baseQ=np.asarray([n.get('rotation',[0,0,0,1]) for n in nodes],float)
    baseS=np.asarray([n.get('scale',[1,1,1]) for n in nodes],float)
    base=baseT.copy()
    for i in joint.values():
        if i in parent:
            assert parent[i]<i
            base[i]+=base[parent[i]]
    target=np.asarray([d['insertion'] for d in items])-base[end]
    assert norm((base[start]+baseT[segments])-np.asarray([d['origin'] for d in items])).max()<1.e-8
    for i in np.flatnonzero(full):
        assert np.isclose(items[i]['restPath'],rest[groups==groups[i]].sum())
    localaxis=np.stack((rest*0,rest,rest*0),axis=-1)
    report=dict(file=Path(path).name,sha256=digest,paths=len(names),segments=len(segments),
        bellies=int(bellies.sum()),wholePathWidth=int(full.sum()),clips={},
        scope='Keyed samples and half-frames. The viewer retargets the insertions live. Values are residuals of the standalone GLB.')
    # Repeat the same four placement probes used in FreeCAD. GLB stores
    # a right-handed Y-up frame with x, height and forward in metres.
    from axes import evaluate
    schema=json.loads(Path(path).with_suffix('.json').read_bytes())
    landmarks=schema['joints']
    controlled=[k for k in landmarks if k in joint]
    assert set(controlled)==set(joint)
    indices=np.asarray([joint[k] for k in controlled])
    unitMM=schema['unitMM']
    basis=np.vstack((np.zeros(3),np.identity(3)*10.))
    points=np.array([landmarks[k][1] for k in controlled])[:,None,:]+basis[None,:,:]
    report['rigFrames']=len(controlled)
    report['probeSpacingMM']=10.*unitMM
    for anim in g['animations']:
        clip=anim['name']
        time=accessor(anim['samplers'][0]['input'])[:,0]
        n=len(time)
        assert np.allclose(time,np.arange(n)/24.)
        # Include the between-key poses that a standalone glTF player computes.
        width=2*n-1
        props={k:np.repeat(v[None,:,:],width,axis=0) for k,v in
            [('translation',baseT),('rotation',baseQ),('scale',baseS)]}
        for c in anim['channels']:
            key=c['target']['path'];i=c['target']['node']
            s=anim['samplers'][c['sampler']]
            assert s.get('interpolation','LINEAR')=='LINEAR'
            v=accessor(s['output'])
            ticks=accessor(s['input'])[:,0]
            assert ticks[0]==time[0] and ticks[-1]==time[-1] and np.all(np.diff(ticks)>0)
            if key=='rotation':
                assert np.all((v[1:]*v[:-1]).sum(axis=-1)>=0)
            if np.array_equal(ticks,time):
                props[key][0::2,i]=v
                props[key][1::2,i]=.5*(v[1:]+v[:-1])
                continue
            # Only tissue may have extra knots. Keep evaluating the same
            # authored frames and half-frames, even on a finer time grid.
            assert i in segments and key in ('rotation','scale')
            original=np.searchsorted(ticks,time)
            assert np.array_equal(ticks[original],time)
            props[key][0::2,i]=v[original]
            mid=.5*(time[1:]+time[:-1])
            right=np.searchsorted(ticks,mid)
            left=right-1
            u=((mid-ticks[left])/(ticks[right]-ticks[left]))[:,None]
            a,b=v[left],v[right]
            if key=='rotation':
                a,b=unit(a),unit(b)
                angle=np.arccos(np.clip(np.sum(a*b,axis=1,keepdims=True),0.,1.))
                # Normalization below cancels the shared sine denominator.
                a=a*np.sinc((1-u)*angle/np.pi)
                b=b*np.sinc(u*angle/np.pi)
            props[key][1::2,i]=(1-u)*a+u*b
        q=unit(props['rotation'])
        t=props['translation'];sc=props['scale'][:,segments]
        guides=[]
        for i in joint.values():
            d=nodes[i]['extras']
            if 'followRotation' in d:
                src,k=d['followRotation'];assert k==.5
                goal=q[:,joint[src]].copy()
                goal[goal[:,3]<0]*=-1
                goal[:,3]+=1.
                delta=np.abs((q[:,i]*unit(goal)).sum(axis=-1))
                guides.append(2.*np.arccos(np.clip(delta,0.,1.))*180/np.pi)
        assert len(guides)==2
        for i in joint.values():
            if i not in parent:continue
            u=parent[i]
            t[:,i]=t[:,u]+rot(q[:,u],t[:,i])
            q[:,i]=product(q[:,u],q[:,i])
        expected=[]
        program=schema['motionsData'][clip]
        assert len(program)==n
        for posed in program:
            T=evaluate(landmarks,schema['controls'],posed)[0]
            m=np.array([T[k] for k in controlled])
            expected.append(points@m[:,:3,:3].transpose(0,2,1)+m[:,None,:3,3])
        expected=np.asarray(expected)[:,:,:,[0,2,1]]*unitMM
        probe=t[::2,indices,None,:]*1000+rot(q[::2,indices,None,:],basis[:,[0,2,1]][None,None,:,:]*unitMM)
        gap=norm(probe-expected)
        f0,j0,p0=map(int,np.unravel_index(gap.argmax(),gap.shape))
        a=t[:,start]+rot(q[:,start],t[:,segments])
        b=t[:,end]+rot(q[:,end],target)
        tip=a+rot(q[:,start],rot(q[:,segments],localaxis*sc))
        error=norm(tip-b)*1000.
        live=norm(b-a)
        radial=np.where(bellies,(rest/live)**.425,1.)
        for i in np.flatnonzero(full):
            stations=groups==groups[i]
            radial[:,i]=np.clip((rest[stations].sum()/live[:,stations].sum(axis=1))**.425,.8,1.3)
        scaleError=np.maximum(abs(sc[:,:,0]-radial),abs(sc[:,:,2]-radial))
        def peak(x,offset):
            rows=x[offset::2];a,b=np.unravel_index(rows.argmax(),rows.shape)
            return [float(rows[a,b]),float(a+1+offset*.5),nodes[segments[b]]['name']]
        row=dict(frames=n,samples=width*len(segments),maxKeyGapMM=peak(error,0),maxBetweenGapMM=peak(error,1),
            maxKeyWidthError=peak(scaleError,0),maxBetweenWidthError=peak(scaleError,1),
            halfTurnErrorDegrees=float(np.max(guides)),maxPlacementMM=[float(gap.max()),f0+1,controlled[j0],p0],muscles={})
        for name in ['Biceps.L','Triceps.L','Gastrocnemius.L','Hallux dorsal cord.L','Hallux plantar cord.L']:
            if name not in records:continue
            idx=records[name];span=1000*live[:,idx].sum(axis=1)
            row['muscles'][name]=dict(restMM=float(rest[idx].sum()*1000),rangeMM=[float(span.min()),float(span.max())])
            b=idx[bellies[idx]]
            if len(b):
                val=sc[:,b,0]
                row['muscles'][name]['widthRange']=[float(val.min()),float(val.max())]
        print(clip,'key',row['maxKeyGapMM'],'midpoint',row['maxBetweenGapMM'],'width',row['maxKeyWidthError'],flush=True)
        report['clips'][clip]=row
    return report
if __name__=='__main__':
    report=check(sys.argv[1])
    out=Path(sys.argv[2])
    out.write_text(json.dumps(report,indent=2,allow_nan=False))
    rows=report['clips'].values()
    assert len(rows)==13 and sum(r['frames'] for r in rows)==1885
    assert max(r['maxKeyGapMM'][0] for r in rows)<.005
    assert max(r['maxKeyWidthError'][0] for r in rows)<.00001
    assert max(r['halfTurnErrorDegrees'] for r in rows)<.0001
    assert max(r['maxPlacementMM'][0] for r in rows)<.005
    print('Checks',sum(r['samples'] for r in rows),flush=True)
