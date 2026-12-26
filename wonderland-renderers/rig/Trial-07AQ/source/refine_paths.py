"""Refine independent glTF muscle/tendon segments without changing the joint tracks.
Usage: python -B refine_paths.py input.glb output.glb --report report.json
The output path must be new. NumPy only. Use with the study-04 export.
"""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[name] = '1'
import argparse, hashlib, json, math, struct
from pathlib import Path
import numpy as np


def norm(v):
    return np.sqrt(np.einsum('...j,...j->...', v, v))


def unit(v):
    return v / norm(v)[..., None]


def product(a, b):
    x, y = a[..., :3], b[..., :3]
    return np.concatenate([a[..., 3:] * y + b[..., 3:] * x + np.cross(x, y),
                           a[..., 3:] * b[..., 3:] - np.sum(x * y, axis=-1, keepdims=True)], axis=-1)


def rotate(q, v):
    xyz = q[..., :3]
    t = 2 * np.cross(xyz, v)
    return v + q[..., 3:] * t + np.cross(xyz, t)


def axis_y(q):
    x, y, z, w = np.moveaxis(q, -1, 0)
    return np.stack((2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w)), -1)


def slerp(a, b, t):
    dot = (a*b).sum(axis=-1, keepdims=True)
    b = np.where(dot < 0, -b, b)
    angle = np.arccos(np.minimum(1, np.abs(dot)))
    # sinc suppresses cancellation near the identity. Normalize the output
    # so the same formula also covers floating point unit-length error.
    theta = angle / np.pi
    return unit(a*((1-t)*np.sinc((1-t)*theta)) + b*(t*np.sinc(t*theta)))


def sample(times, v, t, quaternion=False):
    a = np.clip(np.searchsorted(times, t, side='right') - 1, 0, len(times)-2)
    fraction = ((t - times[a]) / (times[a+1] - times[a])).reshape((-1,)+(1,)*(v.ndim-1))
    if quaternion:
        return slerp(unit(v[a]), unit(v[a+1]), fraction)
    return v[a] + (v[a+1] - v[a]) * fraction


class File:
    def __init__(self, raw):
        marker, version, n, length, kind = struct.unpack_from('<4sIIII', raw, 0)
        assert marker == b'glTF' and version == 2 and n == len(raw) and kind == 0x4e4f534a
        self.g = json.loads(raw[20:20+length])
        binary, kind = struct.unpack_from('<I4s', raw, 20+length)
        assert kind == b'BIN\0' and len(self.g['buffers']) == 1
        self.bin = raw[28+length:]
        assert len(self.bin) == binary
        self.sha = hashlib.sha256(raw).hexdigest()
        self.replace = {}
        self.time_ids = {}
        self.views = self.g['bufferViews']
        self.accessors = self.g['accessors']
        assert len(self.views) == len(self.accessors) == len(set(a['bufferView'] for a in self.accessors))

    def data(self, i):
        a = self.accessors[i]
        view = self.views[a['bufferView']]
        n = {'VEC3':3, 'VEC4':4, 'SCALAR':1}[a['type']]
        assert 'byteStride' not in view and a['componentType'] == 5126 and 'sparse' not in a
        start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(self.bin, '<f4', a['count']*n, start).reshape(-1,n).astype(float)

    def set(self, i, v):
        a = self.accessors[i]
        vi = a['bufferView']
        assert not a.get('byteOffset') and vi not in self.replace
        block = np.asarray(v, dtype='<f4')
        assert np.isfinite(block).all()
        a.update(count=len(block), min=block.min(axis=0).tolist(), max=block.max(axis=0).tolist())
        self.replace[vi] = block.tobytes()

    def timeline(self, time):
        key = time.astype('<f4').tobytes()
        if key not in self.time_ids:
            i = len(self.accessors)
            self.time_ids[key] = i
            self.accessors.append(dict(bufferView=len(self.views), componentType=5126, type='SCALAR'))
            self.views.append(dict(buffer=0))
            self.set(i, time[:,None])
        return self.time_ids[key]

    def dump(self):
        blob = bytearray()
        for i, v in enumerate(self.views):
            if i in self.replace:
                chunk = self.replace[i]
            else:
                start = v.get('byteOffset', 0)
                chunk = self.bin[start:start+v['byteLength']]
            blob.extend(bytes((-len(blob))%4))
            v.update(byteOffset=len(blob), byteLength=len(chunk))
            blob.extend(chunk)
        self.g['buffers'][0]['byteLength'] = len(blob)
        blob.extend(bytes((-len(blob))%4))
        text = json.dumps(self.g, separators=(',',':'), ensure_ascii=False, allow_nan=False).encode()
        text += b' '*((-len(text))%4)
        head = struct.pack('<4sIIII', b'glTF', 2, 28+len(text)+len(blob), len(text), 0x4e4f534a)
        return head + text + struct.pack('<I4s', len(blob), b'BIN\0') + blob


class Model:
    def __init__(self, file):
        self.file = file
        nodes = file.g['nodes']
        self.joint = {n['extras']['joint']:i for i,n in enumerate(nodes) if n.get('extras',{}).get('joint')}
        self.parent = {k:i for i,n in enumerate(nodes) for k in n.get('children',[])}
        self.nj = len(self.joint)
        assert list(self.joint.values()) == list(range(self.nj))
        self.segs = np.array([i for i,n in enumerate(nodes) if n.get('extras',{}).get('layer')=='Tissue'])
        self.names = [nodes[i]['name'] for i in self.segs]
        info = [nodes[i]['extras'] for i in self.segs]
        self.start = np.array([self.joint[x['start']] for x in info])
        self.end = np.array([self.joint[x['end']] for x in info])
        assert all(self.parent[k]==a for k,a in zip(self.segs,self.start))
        self.T = np.asarray([n.get('translation',[0,0,0]) for n in nodes],float)
        self.Q = np.asarray([n.get('rotation',[0,0,0,1]) for n in nodes],float)
        self.S = np.asarray([n.get('scale',[1,1,1]) for n in nodes],float)
        bind = self.T.copy()
        for j in self.joint.values():
            if j in self.parent:
                assert self.parent[j]<j
                bind[j] += bind[self.parent[j]]
        self.origin = self.T[self.segs]
        self.tip = np.array([x['insertion'] for x in info]) - bind[self.end]
        self.rest = np.array([x['rest'] for x in info])
        self.bulge = np.array([bool(x.get('bulge')) for x in info])
        self.whole = np.flatnonzero([x.get('volumePath') for x in info])
        self.paths = [[j for j,x in enumerate(info) if x['piece']==info[k]['piece']] for k in self.whole]
        assert len(self.segs)==512 and self.nj>0 and (self.S[:self.nj]==1).all()


class Clip:
    def __init__(self, m, anim):
        self.m = m
        self.name = anim['name']
        sam = anim['samplers']
        self.time = m.file.data(sam[0]['input'])[:,0]
        self.tracks = {}
        self.groups = {}
        for c in anim['channels']:
            i, path = c['target']['node'], c['target']['path']
            s = sam[c['sampler']]
            assert s.get('interpolation','LINEAR')=='LINEAR'
            assert (i<m.nj and path in ('translation','rotation')) or (i in m.segs and path in ('rotation','scale'))
            assert (i,path) not in self.tracks
            self.tracks[i,path] = s
            self.groups.setdefault((s['input'],path),[]).append((i,s['output']))
        self.arrays = []
        for (src,path), group in self.groups.items():
            time = m.file.data(src)[:,0]
            assert time[0]==self.time[0] and time[-1]==self.time[-1] and np.all(np.diff(time)>0.)
            nodes = np.array([i for i,o in group])
            values = np.stack([m.file.data(o) for i,o in group], axis=1)
            assert values.shape[0]==len(time)
            self.arrays.append((time,path,nodes,values))

    def evaluate(self, time):
        m = self.m
        prop = {k:np.broadcast_to(v,(len(time),*v.shape)).copy()
                for k,v in [('translation',m.T),('rotation',m.Q),('scale',m.S)]}
        for t,k,ids,values in self.arrays:
            prop[k][:,ids] = sample(t, values, time, k=='rotation')
        T,Q = prop['translation'],unit(prop['rotation'])
        S = prop['scale'][:,m.segs]
        for j in m.joint.values():
            if j not in m.parent:continue
            p = m.parent[j]
            T[:,j] = T[:,p] + rotate(Q[:,p], T[:,j])
            Q[:,j] = product(Q[:,p], Q[:,j])
        end = T[:,m.end] + rotate(Q[:,m.end],m.tip)
        target = rotate(Q[:,m.start]*[-1,-1,-1,1], end-T[:,m.start])-m.origin
        length = norm(target)
        current = Q[:,m.segs]
        err = norm(target-axis_y(current)*(m.rest*S[:,:,1])[:,:,None])*1000
        radius = np.where(m.bulge, (m.rest/length)**.425, 1.)
        for k, members in zip(m.whole, m.paths):
            radius[:,k] = np.clip((m.rest[members].sum()/length[:,members].sum(axis=1))**.425,.8,1.3)
        return err, current, S, target, length, radius


def additional(time, levels):
    interval, frac = [], []
    for i in np.flatnonzero(levels):
        n = 2**int(levels[i])
        interval.extend([i]*(n-1))
        frac.extend(j/n for j in range(1,n))
    i = np.asarray(interval, int)
    return (time[i]+np.array(frac)*(time[i+1]-time[i])).astype('<f4').astype(float)


def refine(m, anim, gap, width):
    clip = Clip(m,anim)
    old = clip.time
    assert np.allclose(old, np.arange(len(old))/24)
    assert all(np.array_equal(old, t) for t,_,_,_ in clip.arrays)
    error, _, scale, _, _, radius = clip.evaluate((old[:-1]+old[1:])*.5)
    drift = np.maximum(abs(scale[:,:,0]-radius),abs(scale[:,:,2]-radius))
    # Approximate second-order error under chord subdivision. A separate
    # pass validates the serialized result at 32 or more fractions per key.
    R = np.maximum(error/gap,drift/width)
    levels = np.ceil(.5*np.log2(np.maximum(1., R))).astype(int)
    changed = np.flatnonzero(levels.max(0))
    i,j = np.unravel_index(error.argmax(),error.shape)
    out = dict(originalMidpointMM=[float(error[i,j]),float(i+1.5),m.names[j]], changedSegments=len(changed),
               subdivisions=int(2**int(levels.max())), addedValues=0, changedSamplers=0)
    if not len(changed):return out
    extra = additional(old,levels.max(1))
    _, q, s, vec, length, radius = clip.evaluate(extra)
    for k in changed:
        node = m.segs[k]
        insert = additional(old,levels[:,k])
        sel = np.searchsorted(extra,insert)
        assert np.array_equal(extra[sel],insert)
        times = np.sort(np.r_[old,insert])
        keep = np.searchsorted(times,old)
        added = np.searchsorted(times,insert)
        assert np.all(np.diff(times)>0)
        # Preserve twist by applying the shortest correction to the original
        # interpolated frame. Only its local +Y axis locates the insertion.
        before = q[sel,k]
        a = axis_y(before)
        b = unit(vec[sel,k])
        delta = np.column_stack((np.cross(a,b),1+np.einsum('ij,ij->i',a,b)))
        assert np.min(delta[:,3])>1.
        solved = unit(product(unit(delta),before))
        stretch = np.column_stack((radius[sel,k],length[sel,k]/m.rest[k],radius[sel,k]))
        for path,values in [('rotation',solved),('scale',stretch)]:
            if (node,path) not in clip.tracks:
                original = (m.Q if path=='rotation' else m.S)[node]
                assert np.allclose(original,values,atol=1.e-6,rtol=0.)
                continue
            sampler = clip.tracks[node,path]
            track = np.empty((len(times),values.shape[1]))
            track[keep] = m.file.data(sampler['output'])
            track[added] = values
            if path=='rotation':
                assert np.all((track[1:]*track[:-1]).sum(1)>0)
            sampler['input'] = m.file.timeline(times)
            m.file.set(sampler['output'],track)
            out['addedValues'] += int(len(insert))
            out['changedSamplers'] += 1
    return out


def prove_preservation(before,after):
    a,b = before.g,after.g
    for field in set(a)|set(b):
        if field not in ('buffers','bufferViews','accessors','animations'):
            assert a[field]==b[field],field
    updated = set()
    for x,y in zip(a['animations'],b['animations'],strict=True):
        assert {k:v for k,v in x.items() if k!='samplers'}=={k:v for k,v in y.items() if k!='samplers'}
        assert len(x['samplers'])==len(y['samplers'])==len(x['channels'])
        for c in x['channels']:
            i = c['sampler']
            p,q = x['samplers'][i], y['samplers'][i]
            if p==q:continue
            t = c['target']
            assert a['nodes'][t['node']]['extras']['layer']=='Tissue' and t['path'] in ('rotation','scale')
            assert {**p,'input':q['input']}==q
            oldtime,newtime = before.data(p['input'])[:,0],after.data(q['input'])[:,0]
            kept = np.searchsorted(newtime, oldtime)
            assert np.array_equal(newtime[kept],oldtime)
            assert before.data(p['output']).astype('<f4').tobytes()==after.data(q['output'])[kept].astype('<f4').tobytes()
            updated.add(a['accessors'][p['output']]['bufferView'])
    def buf(f,view):
        v = f.views[view]
        start = v.get('byteOffset',0)
        return f.bin[start:start+v['byteLength']]
    unchanged = 0
    for i,rec in enumerate(before.accessors):
        view = rec['bufferView']
        if view not in updated:
            assert rec==after.accessors[i] and buf(before,view)==buf(after,view)
            unchanged += 1
    return dict(unchangedAccessors=unchanged,updatedAccessors=len(updated),
                addedTimelines=len(after.accessors)-len(before.accessors))


def verify(m,anim,substeps):
    clip = Clip(m,anim)
    n = len(clip.time)
    parts = np.arange(substeps)/substeps
    t = np.r_[np.ravel(clip.time[:-1,None]+np.diff(clip.time)[:,None]*parts),clip.time[-1]]
    stats = dict(frames=n,segments=len(m.segs),samples=len(t)*len(m.segs))
    for ix in range(0,len(t),208):
        y = t[ix:ix+208]
        e,_,s,_,_,r = clip.evaluate(y)
        w = np.maximum(abs(s[:,:,0]-r),abs(s[:,:,2]-r))
        active = (np.arange(ix,ix+len(y))%substeps)!=0
        for label,X,mask in [('maxBetweenGapMM',e,active),('maxKeyGapMM',e,~active),
                             ('maxBetweenWidthError',w,active),('maxKeyWidthError',w,~active)]:
            if not mask.any():continue
            A = X[mask]
            j,k = np.unravel_index(A.argmax(),A.shape)
            val = float(A[j,k])
            if val>stats.get(label,[-1.])[0]:
                stats[label]=[val,float(1+(ix+np.flatnonzero(mask)[j])/substeps),m.names[k]]
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--report',type=Path)
    parser.add_argument('--substeps',type=int,default=32)
    parser.add_argument('--gap',type=float,default=.012,help='design target for insertions in mm')
    parser.add_argument('--width',type=float,default=.00005,help='design target for radial scale')
    args=parser.parse_args()
    if args.output.exists() or (args.report and args.report.exists()):
        parser.error('Use new output paths only')
    if not (0.<args.gap<.05 and 0.<args.width<.01 and args.substeps>=8):
        parser.error('Expected 0 < gap < .05, 0 < width < .01, substeps >= 8')
    source=args.source.read_bytes()
    m=Model(File(source))
    print('Input',m.file.sha,flush=True)
    records={}
    for anim in m.file.g['animations']:
        row=refine(m,anim,args.gap,args.width)
        records[anim['name']]=row
        print(anim['name'],row,flush=True)
    output=m.file.dump()
    b=File(output)
    preserve=prove_preservation(File(source),b)
    print('Bytes',len(source),len(output),'growth',len(output)-len(source),preserve,flush=True)
    report=dict(inputSHA256=m.file.sha,outputSHA256=b.sha,inputBytes=len(source),outputBytes=len(output),
                substeps=args.substeps,designGapMM=args.gap,designWidth=args.width,
                scope='Sampled GLB SLERP and linear TRS. All tissue segment tips against their actual joint targets. No continuous guarantee.',
                preservation=preserve,clips=records)
    dense=Model(b)
    for anim in b.g['animations']:
        row=records[anim['name']]
        row.update(verify(dense,anim,args.substeps))
        print(anim['name'],'between',row['maxBetweenGapMM'],'width',row['maxBetweenWidthError'],flush=True)
    report['samples']=sum(v['samples'] for v in records.values())
    for k in ('maxBetweenGapMM','maxKeyGapMM','maxBetweenWidthError','maxKeyWidthError'):
        clip=max(records,key=lambda n:records[n][k][0])
        report[k]=[clip,*records[clip][k]]
    print('Measured gap',report['maxBetweenGapMM'],'mm from',report['samples'],'segment samples',flush=True)
    if report['maxBetweenGapMM'][1]>=.05 or report['maxKeyGapMM'][1]>=.005:
        raise ValueError('Measured gap above limit. Reduce --gap and retry.')
    with args.output.open('xb') as f:f.write(output)
    if args.report:
        with args.report.open('x',encoding='utf-8') as f:json.dump(report,f,indent=2,allow_nan=False)


if __name__=='__main__':main()
