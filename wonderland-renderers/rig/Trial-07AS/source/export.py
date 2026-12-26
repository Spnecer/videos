"""Skin and author all motion in GLB. Keep joints at their actual rest landmarks.
Validated attributes use the same coordinates and weights as the Blender meshes.
"""
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector
from forms import *
import struct,json,re
from axes import axes, manifest,evaluate
from movement import CLIPS,get_pose

# Design space --> right handed glTF, with Y up.
SW=np.eye(3)[[0,2,1]]
BL=SW*AXIS[None,:]
def coord(q):return np.array(q)@SW*U
def rot(R):
    q=Matrix((SW@R@SW).tolist()).to_quaternion()
    return np.array([q.x,q.y,q.z,q.w])
def quat(d):
    q=Vector((0,1,0)).rotation_difference(Vector(unit(d)))
    return np.array([q.x,q.y,q.z,q.w])
def transform(mat,p):return mat[:3,:3]@p+mat[:3,3]

class File:
    def __init__(self,a):
        self.a=a;self.nodes={};self.names={};self.bytes=bytearray();self.strands=[]
        self.links={}
        if hasattr(a,'suspension'):
            import chain
            self.rest_links=chain.solve(a.suspension,evaluate(a.spec,axes(a.pattern),{})[0])
        self.g=dict(asset={'version':'2.0','generator':'Wonderland • joint studies'},scene=0,
                    scenes=[{'nodes':[]}],nodes=[],meshes=[],accessors=[],bufferViews=[],
                    buffers=[],materials=[],animations=[])
        for joint,(parent,head,tail) in a.spec.items():
            pos=coord(head-(a.spec[parent][1] if parent else 0))
            extras=dict(joint=joint,tip=coord(tail-head).tolist())
            if joint.startswith('HalfRoll.'):
                extras['followRotation']=['Radius'+joint[-2:],.5]
            self.node(joint,parent,translation=pos.tolist(),extras=extras)
        self.joints=list(a.spec)
        if hasattr(a,'suspension'):
            # Include just the local offsets needed to suspend the watch in
            # an external animation mixer at any time between baked keys.
            desc=a.suspension
            def offset(anchor):
                key,pt=desc[anchor]
                return [key,coord(np.array(pt)-a.spec[key][1]).tolist()]
            track=dict(unit=U,pitch=desc['pitch'],intervals=desc['intervals'],
                       takeup=desc['takeup'],gravity=coord(desc['fall']).tolist(),
                       a=offset('start'),b=offset('end'))
            self.g['nodes'][self.nodes['Watch']]['extras']['suspension']=track
    def rig(self):
        inv=np.repeat(np.eye(4)[None],len(self.joints),0)
        inv[:,3,:3]=-coord([self.a.spec[k][1] for k in self.joints])
        self.g['skins']=[dict(name=self.a.name,joints=[self.nodes[k] for k in self.joints],
            skeleton=self.nodes['Root'],inverseBindMatrices=self.array(inv.reshape(-1,16).astype('f')))]
    def node(self,key,parent,**opts):
        i=len(self.g['nodes']);self.nodes[key]=i
        self.g['nodes'].append(dict(name=key,**opts))
        if parent:self.g['nodes'][self.nodes[parent]].setdefault('children',[]).append(i)
        else:self.g['scenes'][0]['nodes'].append(i)
        return i
    def array(self,arr,target=None,color=False):
        a=np.asarray(arr)
        assert np.isfinite(a).all()
        view=dict(buffer=0,byteOffset=len(self.bytes),byteLength=a.nbytes)
        if target:view['target']=target
        ac=dict(bufferView=len(self.g['bufferViews']),count=len(a),
                componentType={'f':5126,'H':5123,'I':5125,'B':5121}[a.dtype.char],
                type={1:'SCALAR',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1]])
        if color:ac['normalized']=True
        if a.dtype.char=='f' and a.shape[1]!=16:
            ac['min']=a.min(axis=0).tolist();ac['max']=a.max(axis=0).tolist()
        self.g['accessors'].append(ac)
        self.g['bufferViews'].append(view)
        self.bytes.extend(a.tobytes(order='C'))
        self.bytes.extend(b'\0'*(-len(self.bytes)%4))
        return len(self.g['accessors'])-1
    def material(self,m,paint=False):
        key=(m.name,paint)
        if key in self.names:return self.names[key]
        color=([1,1,1,1] if paint else [round(x,5) for x in m.diffuse_color])
        mat=dict(name=m.name,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=color,
            metallicFactor=float(m.metallic),roughnessFactor=float(m.roughness)))
        if color[3]<.999:
            mat['alphaMode']='BLEND'
            mat['doubleSided']=False
        bs=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
        if bs and bs.inputs['Emission Strength'].default_value:
            e=bs.inputs['Emission Strength'].default_value
            mat['emissiveFactor']=[min(1,x*e) for x in bs.inputs['Emission Color'].default_value[:3]]
        self.names[key]=len(self.g['materials'])
        self.g['materials'].append(mat)
        return self.names[key]
    def make_mesh(self,prims,name):
        self.g['meshes'].append(dict(name=name,primitives=prims))
        return len(self.g['meshes'])-1
    def prim(self,attrs,idx,mat):
        return dict(material=mat,attributes={k:self.array(v,34962,k=='COLOR_0') for k,v in attrs.items()},
            indices=self.array(idx.reshape(-1,1).astype('<u2' if np.max(idx)<65535 else '<u4'),34963))
    def part(self,part):
        skin=not isinstance(part.binding,str)
        prims=[]
        for o in part.obs:
            if o.type!='MESH':continue
            d=o.data
            d.calc_loop_triangles()
            pos=field(d.vertices,'co',3)@BL.T
            if not skin:pos-=coord(self.a.spec[part.binding][1])
            normal=unit(field(d.vertices,'normal',3)@BL.T)
            normal[np.linalg.norm(normal,axis=1)<.01]=[0,1,0]
            idx=field(d.loop_triangles,'vertices',3,'i')
            mats=field(d.loop_triangles,'material_index',1,'i')[:,0]
            if getattr(part,'strips',False):
                # Retain one blade in twenty-four for real-time silhouettes.
                ids=np.arange(len(idx))//3%24==0
                idx=idx[ids];mats=mats[ids]
            blush=d.color_attributes.get('Blush')
            attrs={'POSITION':pos.astype('f'),'NORMAL':normal.astype('f')}
            if blush:attrs['COLOR_0']=np.rint(np.clip(field(blush.data,'color',4),0,1)*255).astype('B')
            if skin:
                w=part.weights[o.name]
                jid=np.zeros((len(pos),4),dtype='B')
                weight=np.zeros((len(pos),4),'f')
                offset=np.zeros(len(pos),int)
                for key,val in w.items():
                    keep=np.where(val>0)[0];j=offset[keep]
                    jid[keep,j]=self.joints.index(key)
                    weight[keep,j]=val[keep]
                    offset[keep]+=1
                attrs.update(JOINTS_0=jid,WEIGHTS_0=weight)
                assert np.allclose(weight.sum(axis=1),1)
            for m in np.unique(mats):
                used,ix=np.unique(idx[mats==m].ravel(),return_inverse=True)
                mat=d.materials[int(m)]
                slots=getattr(part,'painted_slots',None)
                paint=bool(blush) and (slots is None or mat.name in slots)
                streams={k:v[used] for k,v in attrs.items() if paint or k!='COLOR_0'}
                prims.append(self.prim(streams,ix,self.material(mat,paint)))
        if any(ob.type=='CURVES' for ob in part.obs):
            from groom_web import append_groom
            append_groom(self,part,prims,BL,np.zeros(3) if skin else coord(self.a.spec[part.binding][1]))
        if not prims:return
        extra=dict(piece=part.name,layer=part.layer,category=part.group,attachment=part.binding)
        opts={'skin':0} if skin else {}
        if hasattr(part,'link_number'):
            extra['link']=part.link_number
            pos,R=self.rest_links[part.link_number-1]
            opts.update(translation=coord(pos).tolist(),rotation=rot(R).tolist())
        id=self.node('Part '+part.name,None if skin else part.binding,mesh=self.make_mesh(prims,part.name),
                     extras=extra,**opts)
        if 'link' in extra:self.links[extra['link']-1]=id
    def segment(self,rec,idx):
        (first,A),(last,B)=rec['anchors'][idx:idx+2]
        r=rec['r']*U
        belly=rec['kind']=='Muscle' and idx==rec['belly']
        length=np.linalg.norm(coord(B)-coord(A))
        m=rec['kind']
        if m=='Muscle' and not belly:r*=.255
        angles=np.arange(12)*tau/12
        pos=[];norm=[];colors=[]
        for j in range(19):
            t=j/18
            rad=r*(.196+.804*sin(pi*t)**1.39 if belly else .98)
            fiber=np.clip(min((t-.085)*11,(.915-t)*11),0,1) if belly else 0.
            rgb=np.array([.77,.545,.299]) if m!='Band' else np.array([.418,.253,.082])
            color=rgb*(1-fiber)+fiber*np.array([.429,.064,.03])
            for i,a in enumerate(angles):
                pos.append((cos(a)*rad,length*t,sin(a)*rad))
                norm.append((cos(a),-.21*cos(t*pi) if belly else 0,sin(a)))
                colors.append([*np.rint(color*(232 if i%2 else 255)),255])
        faces=[]
        for a,b,c,d in grid((19,12)):faces.extend([(a,d,b),(b,d,c)])
        mat=bpy.data.materials.get('Tension') or bpy.data.materials.new('Tension')
        data=dict(POSITION=np.array(pos,'f'),NORMAL=unit(norm).astype('f'),COLOR_0=np.array(colors,'B'))
        prim=self.prim(data,np.array(faces),self.material(mat,True))
        key=rec['name']+' / '+str(idx+1)
        extra=dict(piece=rec['name'],layer='Tissue',category=rec['region'],kind=m,start=first,end=last,origin=coord(A).tolist(),
                   insertion=coord(B).tolist(),rest=length,bulge=bool(belly))
        if belly and rec.get('volumePath'):
            extra['volumePath']=True
            extra['restPath']=sum(np.linalg.norm(coord(b)-coord(a)) for (_,a),(_,b) in zip(rec['anchors'],rec['anchors'][1:]))
        n=self.node(key,first,mesh=self.make_mesh([prim],key),
                  translation=coord(A-self.a.spec[first][1]).tolist(),
                  rotation=quat(coord(B)-coord(A)).tolist(),extras=extra)
        self.strands.append((n,first,A,last,B,length,belly,rec))

    def animation(self,mode,duration):
        anim=dict(name=mode,samplers=[],channels=[])
        times=np.linspace(0,duration,duration*24+1)
        p=self.a.pattern
        inputs=self.array(times[:,None].astype('f'))
        def track(id,path,seq):
            if path=='rotation':
                for i in range(1,len(seq)):
                    if seq[i-1]@seq[i]<0:seq[i]*=-1
            if np.allclose(seq,seq[0],atol=1.e-7):return
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=id,path=path)))
            anim['samplers'].append(dict(input=inputs,output=self.array(seq.astype('f')),interpolation='LINEAR'))
        ctl=axes(p)
        extra=getattr(self.a,'practice',{}).get(mode)
        poses=extra['poses'] if extra else [get_pose(p,mode,t/duration) for t in times]
        vals=[evaluate(self.a.spec,ctl,po) for po in poses]
        for name in self.joints:
            q=np.stack([rot(local[name]) for _,local in vals])
            track(self.nodes[name],'rotation',q)
        track(self.nodes['Root'],'translation',coord([x.get('shift',[0]*3) for x in poses]))
        if self.links:
            import chain
            sequence=[chain.solve(self.a.suspension,m) for m,_ in vals]
            for i,id in self.links.items():
                track(id,'translation',coord([row[i][0] for row in sequence]))
                track(id,'rotation',np.stack([rot(row[i][1]) for row in sequence]))
        for n,start,A,last,B,length,belly,rec in self.strands:
            dirs=[coord(mat[start][:3,:3].T@(transform(mat[last],B)-transform(mat[start],A))) for mat,_ in vals]
            qr=np.stack([quat(d) for d in dirs])
            track(n,'rotation',qr)
            stretch=np.linalg.norm(dirs,axis=1)/length
            width=stretch**(-.425 if belly else 0)
            if belly and rec.get('volumePath'):
                pairs=list(zip(rec['anchors'],rec['anchors'][1:]))
                total=self.g['nodes'][n]['extras']['restPath']
                live=np.array([sum(np.linalg.norm(coord(transform(mat[v],b)-transform(mat[u],a)))
                               for (u,a),(v,b) in pairs) for mat,_ in vals])
                width=np.clip((total/np.maximum(live,1.e-6))**.425,.8,1.3)
            track(n,'scale',np.column_stack([width,stretch,width]))
        self.g['animations'].append(anim)
    def save(self,path):
        self.g['buffers']=[dict(byteLength=len(self.bytes))]
        meta=json.dumps(self.g,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
        meta+=b' '*(-len(meta)%4)
        with open(path,'wb') as stream:
            stream.write(struct.pack('<4sII',b'glTF',2,28+len(meta)+len(self.bytes)))
            stream.write(struct.pack('<I4s',len(meta),b'JSON'))
            stream.write(meta)
            stream.write(struct.pack('<I4s',len(self.bytes),b'BIN\x00'))
            stream.write(self.bytes)
        print('GLB',path,path.stat().st_size,len(self.g['meshes']),'meshes',flush=True)

def write(a,folder):
    folder.mkdir(exist_ok=True,parents=True)
    file=File(a)
    study=hasattr(a,'strands')
    filename='Mechanism' if study else ('Rabbit' if a.rabbit else 'Alice')
    if not study:file.rig()
    for part in a.parts.values():
        if study and part.layer!='Skeleton':continue
        file.part(part)
    if study:
        for record in a.strands:
            for i in range(len(record['anchors'])-1):file.segment(record,i)
    from movement import program
    menu=program(a)
    for k,(label,duration) in menu.items():file.animation(k,duration)
    file.save(folder/(filename+'.glb'))
    extra=manifest(a.pattern)
    extra['motions']=menu
    extra['motionsData']={k:[get_pose(a.pattern,k,t) for t in np.linspace(0,1,duration*24+1)]
                          for k,(label,duration) in CLIPS.items()}
    for k,record in getattr(a,'practice',{}).items():extra['motionsData'][k]=record['poses']
    if study:extra['paths']=a.strands
    (folder/(filename+'.json')).write_text(json.dumps(extra,separators=(',',':'),
        default=lambda q:q.tolist()),encoding='utf-8')
