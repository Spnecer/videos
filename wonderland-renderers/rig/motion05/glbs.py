"""Animation-only glTF layers and a combined copy of each original v5 model.
Run with Blender -b --factory-startup -P motion05/glbs.py.
"""
import json,sys,struct,copy
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from kinematics import ROOT,load,evaluate
from export import File,coord,rot
library=ROOT/'Motion-lab-05'/'Library'
out=ROOT/'Motion-lab-05'/'Portable-01'
out.mkdir(parents=True,exist_ok=True)

def read(actor):
    data=(ROOT/'Tailored-05'/(actor+'.glb')).read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+length])
    content=bytearray(data[28+length:])
    assert len(content)==doc['buffers'][0]['byteLength']
    return doc,content

def base(doc,content,full):
    handle=File.__new__(File)
    if full:
        handle.g=copy.deepcopy(doc)
        handle.bytes=bytearray(content)
        return handle
    nodes=copy.deepcopy([n for n in doc['nodes'] if 'joint' in n.get('extras',{})])
    for i,n in enumerate(nodes):
        assert n['name']==doc['nodes'][i]['name']
        if 'children' in n:
            children=[c for c in n['children'] if c<len(nodes)]
            if children:n['children']=children
            else:n.pop('children')
    handle.g=dict(asset={'version':'2.0','generator':'Wonderland motion studio'},scene=0,
                  scenes=[dict(nodes=[0])],nodes=nodes,animations=[],bufferViews=[],accessors=[])
    handle.bytes=bytearray()
    return handle

def write(handle,path):
    g=handle.g
    g['buffers']=[dict(byteLength=len(handle.bytes))]
    body=json.dumps(g,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    body+=b' '*(-len(body)%4)
    with path.open('wb') as f:
        f.write(struct.pack('<4sII',b'glTF',2,28+len(body)+len(handle.bytes)))
        f.write(struct.pack('<I4s',len(body),b'JSON'))
        f.write(body)
        f.write(struct.pack('<I4s',len(handle.bytes),b'BIN\x00'))
        f.write(handle.bytes)
    print(path.name,path.stat().st_size,[(anim['name'],len(anim['channels'])) for anim in g['animations']],flush=True)

def add(handle,name,seconds,tracklist):
    g=handle.g
    times=np.linspace(0,seconds,len(tracklist[0][2]),dtype=np.float32)
    inp=handle.array(times[:,None])
    anim=dict(name=name,samplers=[],channels=[])
    for id,kind,arr in tracklist:
        assert len(arr)==len(times)
        idx=handle.array(arr.astype('f'))
        anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=id,path=kind)))
        anim['samplers'].append(dict(input=inp,output=idx,interpolation='LINEAR'))
    g['animations'].append(anim)

def props(handle):
    # glTF 2.0 core has no visibility track. Stow prop roots at negligible
    # scale instead of leaving an unanimated chain floating in an athletic take.
    g=handle.g
    times=handle.array(np.array([[0],[1]],dtype='f'))
    vanish=handle.array(np.full((2,3),1.e-6,dtype='f'))
    for anim in g['animations']:
        if anim['name'] in ('watch','portrait'):continue
        sample=len(anim['samplers'])
        anim['samplers'].append(dict(input=times,output=vanish,interpolation='STEP'))
        for i,node in enumerate(g['nodes']):
            d=node.get('extras',{})
            if d.get('joint')=='Watch' or d.get('link'):
                anim['channels'].append(dict(sampler=sample,target=dict(node=i,path='scale')))
for actor in ('Alice','Rabbit'):
    doc,content=read(actor)
    j,c,info=load(actor)
    full=base(doc,content,True)
    layer=base(doc,content,False)
    index={node['name']:n for n,node in enumerate(layer.g['nodes'])}
    clips=json.loads((library/(actor+'.json')).read_text())
    for name,r in clips.items():
        poses=r['poses']
        if name=='suspension':
            for pose in poses:pose['shift'][2]+=66
        local=[evaluate(j,c,p)[1] for p in poses]
        tracks=[(index['Root'],'translation',coord([p['shift'] for p in poses]))]
        for k in j:
            if k=='Watch' or not any(k in p for p in poses):continue
            q=np.stack([rot(m[k]) for m in local])
            for i in range(1,len(q)):
                if q[i-1]@q[i]<0:q[i]*=-1
            if np.allclose(q,[0.,0.,0.,1.],atol=1.e-7):continue
            tracks.append((index[k],'rotation',q))
        for handle in [full,layer]:add(handle,name,r['seconds'],tracks)
    if actor=='Rabbit':props(full)
    write(full,out/(actor+'-performance.glb'))
    write(layer,out/(actor+'-motion.glb'))
