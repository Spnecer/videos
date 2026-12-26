"""Surface tools. Work in a right-facing character's local space.
x points to the character's left, f forwards, z up. No camera information enters a pattern.
"""
import bpy, bmesh, numpy as np
from math import sin,cos,pi,tau,sqrt,exp,radians,atan2
from mathutils import Vector
import fibre
from linen import spline

U=.00175
AXIS=np.array([1.,-1.,1.])
def world(v): return Vector(np.asarray(v)*AXIS*U)
def unit(v):
    a=np.asarray(v,dtype=float)
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-10)
def smooth(t):
    x=np.clip(t,0.,1.)
    return x*x*(3-2*x)
def side(s):return '.L' if s>0 else '.R'
def pair(label,s): return label+side(s)
def cycles(n): return [tau*i/n for i in range(n)]
def lerp(a,b,t):return np.array(a)*(1-t)+np.array(b)*t
def field(data,key,n,dtype=np.float32):
    a=np.empty(len(data)*n,dtype=dtype)
    data.foreach_get(key,a)
    return a.reshape(-1,n)
def xyz(o):
    return field(o.data.vertices,'co',3)*AXIS/U

def circle(c,rx,rz=None,n=36,axis=1):
    a=np.arange(n)*tau/n
    v=np.zeros((n,3))
    v[:,(axis+2)%3]=rx*np.cos(a)
    v[:,(axis+1)%3]=(rz if rz!=None else rx)*np.sin(a)
    return v+np.array(c)
def grid(size,around=True,cap=False,loop=False):
    h,w=size
    r=np.arange(h*w).reshape(h,w)
    a=np.stack([r,np.roll(r,-1,1),np.roll(np.roll(r,-1,0),-1,1),np.roll(r,-1,0)],axis=2)
    if not loop:a=a[:-1]
    if not around:a=a[:,:-1]
    res=a.reshape(-1,4).tolist()
    if cap and not loop:res.extend([r[0,::-1].tolist(),r[-1].tolist()])
    return res

def frame(path,loop=False,axis=(0,1,0)):
    p=np.asarray(path)
    tangent=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0) if loop else np.gradient(p,axis=0))
    u=np.cross(tangent,axis)
    bad=np.linalg.norm(u,axis=1)<.01
    u[bad]=np.cross(tangent[bad],(1,0,0))
    u=unit(u)
    return u,np.cross(tangent,u)

class Part:
    """One named, detachable asset, assembled as a single multi-material mesh."""
    def __init__(self,actor,name,layer,binding,collection,group):
        self.actor=actor
        self.name=name
        self.layer=layer
        self.binding=binding
        self.collection=collection
        self.group=group
        self.v=[];self.f=[];self.m=[];self.slots=[]
        self.obs=[];self.colors=None
        self.weights={}
    def add(self,v,f,m,reverse=False):
        if m not in self.slots:self.slots.append(m)
        mi=self.slots.index(m)
        base=len(self.v)
        self.v.extend(np.asarray(v).reshape(-1,3).tolist())
        self.f.extend([[base+j for j in (r[::-1] if reverse else r)] for r in f])
        self.m.extend([mi]*len(f))
        return self
    def surface(self,rows,m,around=True,cap=False,loop=False,reverse=False):
        rows=np.asarray(rows)
        return self.add(rows,grid(rows.shape[:2],around,cap,loop),m,reverse)
    def ball(self,c,r,m,n=20,k=None,basis=None):
        n+=n%2
        k=k or n//2
        u=np.linspace(0,tau,n,endpoint=False)[None,:]
        v=np.linspace(-pi/2+.005,pi/2-.005,k+1)[:,None]
        rows=np.stack((np.cos(u)*np.cos(v),np.sin(u)*np.cos(v),np.broadcast_to(np.sin(v),(k+1,n))),axis=2)*r
        if basis is not None:rows=rows@basis
        return self.surface(rows+c,m,cap=True)
    def tube(self,path,r,m,n=8,k=1,loop=False,axis=(0,1,0),aspect=1.):
        if self.layer!='Props' and not self.name.endswith(('.L','.R')):n+=n%2
        v=np.column_stack((path,np.broadcast_to(r,(len(path),))))
        if k>1:v=np.asarray(spline(v,k,loop))
        p=v[:,:3]
        u,b=frame(p,loop,axis)
        a=np.arange(n)[None,:,None]*tau/n
        rows=p[:,None]+(u[:,None]*np.cos(a)+b[:,None]*np.sin(a)*aspect)*np.maximum(.006,v[:,3,None,None])
        return self.surface(rows,m,cap=True,loop=loop)
    def wire(self,p,r,m,**kw):
        return self.tube(p,r,m,loop=True,**kw)
    def link(self,o):
        for c in list(o.users_collection):
            if c!=self.collection:c.objects.unlink(o)
        if o.name not in self.collection.objects:self.collection.objects.link(o)
        o['piece']=self.name;o['layer']=self.layer;o['category']=self.group
        self.obs.append(o)
        return o
    def solid(self,fn,lo,hi,step,m):
        # The grid is centred on the mirror plane. The exact same floating-point
        # samples are reflected on both halves, including the centre row.
        maximum=np.ceil(np.array(hi)/step).astype(int)
        minimum=np.floor(np.array(lo)/step).astype(int)
        a=minimum*step
        o=fibre._field(self.name,a,(maximum+.3)*step,step,fn,m,
            lambda p: np.stack((620+p[:,0],944-p[:,2],p[:,1]),axis=1))
        o.name=self.actor.prefix+' • '+self.name
        return self.link(o)
    def finish(self,recalc=True):
        if not self.v:return self.obs[0] if self.obs else None
        name=self.actor.prefix+' • '+self.name
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata((np.array(self.v)*AXIS*U).tolist(),[],self.f)
        for m in self.slots:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',np.array(self.m,dtype=np.int32))
        mesh.update()
        if recalc:
            bm=bmesh.new();bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(mesh);bm.free()
        mesh.polygons.foreach_set('use_smooth',np.ones(len(self.f),bool))
        for key,values in getattr(self,'point_values',{}).items():
            layer=mesh.attributes.new(name=key,type='FLOAT',domain='POINT')
            layer.data.foreach_set('value',np.asarray(values,np.float32).ravel())
        if self.colors is not None:
            ca=mesh.color_attributes.new(name='Blush',type='FLOAT_COLOR',domain='POINT')
            ca.data.foreach_set('color',np.asarray(self.colors,np.float32).ravel())
        mesh.update()
        self.v=[];self.f=[];self.m=[];self.slots=[]
        return self.link(bpy.data.objects.new(name,mesh))

class Character:
    def __init__(self,rabbit=False):
        self.rabbit=rabbit
        self.name='White Rabbit' if rabbit else 'Alice'
        self.prefix='R' if rabbit else 'A'
        self.collection=bpy.data.collections.new(self.name)
        bpy.context.scene.collection.children.link(self.collection)
        self.layers={};self.parts={};self.spec={};self.clips={}
        self.skins={}
    def piece(self,name,layer,bone,group=None):
        assert name not in self.parts,name
        if layer not in self.layers:
            c=bpy.data.collections.new(self.prefix+' / '+layer)
            self.collection.children.link(c)
            self.layers[layer]=c
        c=bpy.data.collections.new(self.prefix+' / '+name)
        self.layers[layer].children.link(c)
        part=Part(self,name,layer,bone,c,group or name)
        self.parts[name]=part
        return part
    def finish(self):
        for part in self.parts.values():part.finish()
