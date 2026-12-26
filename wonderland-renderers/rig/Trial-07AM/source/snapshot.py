"""Freeze a Wonderland GLB pose for the C++ and Rust offline renderers.

Run with ordinary Python 3 and numpy. Rebuild clean static primitives with
positions and normals in metres and no armature, skeleton or camera offset.
"""
import json,struct,sys,math
from pathlib import Path
import numpy as np
from axes import evaluate
from chain import solve

U=.00175
SW=np.eye(3)[[0,2,1]]
def unpack(src):
    raw=Path(src).read_bytes()
    magic,version,length,meta,tag=struct.unpack_from('<4sIIII',raw)
    assert magic==b'glTF' and version==2 and length==len(raw) and tag==0x4e4f534a
    j=json.loads(raw[20:20+meta])
    def a(i):
        rec=j['accessors'][i];v=j['bufferViews'][rec['bufferView']]
        n={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}[rec['type']]
        typ={5121:'B',5123:'<u2',5125:'<u4',5126:'<f4'}[rec['componentType']]
        return np.frombuffer(raw,typ,count=rec['count']*n,offset=28+meta+v.get('byteOffset',0)+rec.get('byteOffset',0)).reshape(-1,n)
    return j,a

def write_pose(src,file,clip,t,studio=False):
    g,get=unpack(src)
    info=json.loads(Path(src).with_suffix('.json').read_text(encoding='utf-8'))
    joints=info['joints']
    poses=info['motionsData'][clip]
    pose=poses[round((len(poses)-1)*t)]
    mats,_=evaluate(joints,info['controls'],pose)
    links=solve(info['suspension'],mats) if info.get('suspension') else []
    skin=[g['nodes'][n]['extras']['joint'] for n in g['skins'][0]['joints']]
    transforms=np.stack([mats[k] for k in skin])
    out=dict(asset={'version':'2.0','generator':'Wonderland | still'},scene=0,
             scenes=[dict(nodes=[])],nodes=[],materials=g['materials'],accessors=[],bufferViews=[],meshes=[],buffers=[])
    buf=bytearray()
    def array(src_id,values=None):
        data=get(src_id) if values is None else values.astype('<f4')
        acc=g['accessors'][src_id].copy()
        view=g['bufferViews'][acc['bufferView']].copy()
        acc['bufferView']=len(out['bufferViews'])
        if values is not None:
            acc['min']=data.min(0).tolist();acc['max']=data.max(0).tolist()
        view['byteOffset']=len(buf)
        out['bufferViews'].append(view)
        out['accessors'].append(acc)
        buf.extend(data.tobytes())
        buf.extend(b'\0'*(-len(buf)%4))
        return len(out['accessors'])-1
    for node in g['nodes']:
        if 'mesh' not in node:continue
        d=node['extras'];key=d['attachment']
        if d['layer']=='Props' and links and clip not in ('watch','portrait','count'):continue
        primitives=[]
        mesh=g['meshes'][node['mesh']]
        for prim in mesh['primitives']:
            # The CPU comparison rasterizers composite opaque surfaces only.
            # Do not let an unblended lens mask the iris or the clock dial.
            if g['materials'][prim['material']].get('alphaMode')=='BLEND':continue
            a=prim['attributes']
            op=get(a['POSITION'])@SW/U;on=get(a['NORMAL'])@SW
            if 'skin' in node:
                ix=get(a['JOINTS_0'])
                weight=get(a['WEIGHTS_0'])
                tx=np.einsum('ijmn,ij->imn',transforms[ix],weight)
                p=np.einsum('ijk,ik->ij',tx[:,:3,:3],op)+tx[:,:3,3]
                n=np.einsum('ijk,ik->ij',tx[:,:3,:3],on)
            else:
                if d.get('link'):
                    c,r=links[d['link']-1];op=op@r.T+c;on=on@r.T
                else:op+=np.asarray(joints[key][1])
                p=op@mats[key][:3,:3].T+mats[key][:3,3]
                n=on@mats[key][:3,:3].T
            n/=np.maximum(1.e-10,np.linalg.norm(n,axis=1,keepdims=True))
            if studio and links:p[:,2]-=.86  # Rabbit floor mark in stage units
            attrs=dict(POSITION=array(a['POSITION'],p@SW*U),NORMAL=array(a['NORMAL'],n@SW))
            if 'COLOR_0' in a:attrs['COLOR_0']=array(a['COLOR_0'])
            primitives.append(dict(indices=array(prim['indices']),attributes=attrs,material=prim['material']))
        if not primitives:continue
        out['scenes'][0]['nodes'].append(len(out['nodes']))
        out['nodes'].append(dict(mesh=len(out['meshes']),name=d['piece']))
        out['meshes'].append(dict(name=mesh['name'],primitives=primitives))
    out['buffers']=[dict(byteLength=len(buf))]
    header=json.dumps(out,separators=(',',':'),allow_nan=False).encode()
    header+=b' '*(-len(header)%4)
    with file.open('xb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(header)+len(buf),len(header),0x4e4f534a))
        f.write(header)
        f.write(struct.pack('<II',len(buf),0x004e4942))
        f.write(buf)
    print(file.name,len(out['meshes']),'pieces',flush=True)

if __name__=='__main__':
    source,dest,clip,t,*options=sys.argv[1:]
    if options and options!=['--studio07']:raise ValueError(options)
    dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
    for name in ['Alice','Rabbit']:
        write_pose(Path(source)/(name+'.glb'),dest/('Alice.glb' if name=='Alice' else 'White-Rabbit.glb'),clip,float(t),bool(options))
