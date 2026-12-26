"""Mallow. Native, fitted White Rabbit components with groomed fibre coats.

Lofting and implicit shapes use a design grid in 1.75 mm increments. The
surface nets are built here rather than left as opaque voxel modifiers.
"""
import bpy
import bmesh
import numpy as np
from math import sin, cos, pi, tau, sqrt, radians
from mathutils import Vector

MM=.00175
def P(x,y,d=0):
    return ((x-620)*MM,-d*MM,(944-y)*MM)

def _norm(q):
    return q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-8)

def _paint(name,col,rough=.64,metal=0.,coat=0.,sheen=0.,texture=0.):
    name='Mallow | '+name
    if name in bpy.data.materials:return bpy.data.materials[name]
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*col,1)
    m.roughness=rough
    m.metallic=metal
    m.use_nodes=True
    nn=m.node_tree.nodes
    fn=m.node_tree.links.new
    b=nn.get('Principled BSDF')
    for k,v in [('Base Color',(*col,1)),('Roughness',rough),('Metallic',metal),
                ('Coat Weight',coat),('Coat Roughness',.098),('Sheen Weight',sheen)]:
        b.inputs[k].default_value=v
    if texture:
        tex=nn.new('ShaderNodeTexCoord');tex.location=(-1020,150)
        fuzz=nn.new('ShaderNodeTexNoise');fuzz.location=(-810,150)
        fn(tex.outputs['Generated'],fuzz.inputs['Vector'])
        fuzz.inputs['Scale'].default_value=410
        fuzz.inputs['Detail'].default_value=2.3
        fuzz.inputs['Roughness'].default_value=.67
        ramp=nn.new('ShaderNodeValToRGB');ramp.location=(-580,220)
        for i,k in enumerate([1-texture,1+.48*texture]):
            ramp.color_ramp.elements[i].position=.24+.52*i
            ramp.color_ramp.elements[i].color=(*[min(1,x*k) for x in col],1)
        fn(fuzz.outputs['Fac'],ramp.inputs['Fac']);fn(ramp.outputs[0],b.inputs['Base Color'])
        bump=nn.new('ShaderNodeBump');bump.location=(-380,-120)
        bump.inputs['Strength'].default_value=.31
        bump.inputs['Distance'].default_value=.0008
        fn(fuzz.outputs['Fac'],bump.inputs['Height']);fn(bump.outputs['Normal'],b.inputs['Normal'])
    return m

def _put(name,d,mat):
    ob=bpy.data.objects.new('Mallow | '+name,d)
    if mat:d.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    return ob

def _fibres(name,paths,radii,mat):
    n,k=paths.shape[:2]
    hair=bpy.data.hair_curves.new(name)
    hair.add_curves([k]*n)
    hair.attributes['position'].data.foreach_set('vector',np.asarray(paths,dtype=np.float32).ravel())
    rd=hair.attributes.new('radius','FLOAT','POINT')
    rd.data.foreach_set('value',np.asarray(radii,dtype=np.float32).ravel())
    return _put(name,hair,mat)

def coat_fur(objs,density=.5,length=3,direction=(0,0,-1),seed=7853,
             color=(.855,.739,.57),groom=None,name='Wrist fluff',width=.148,crown=None):
    """Area-weighted mesh sampling and tapered fibres. Return one CURVES object."""
    rng=np.random.default_rng(seed)
    locs=[]; normals=[]
    for obj in objs:
        if obj.type!='MESH':continue
        ms=obj.data
        tr=np.empty(len(ms.loop_triangles)*3,np.int32)
        ms.loop_triangles.foreach_get('vertices',tr)
        tr=tr.reshape((-1,3))
        v=np.empty(len(ms.vertices)*3,np.float32)
        nv=np.empty_like(v)
        ms.vertices.foreach_get('co',v);ms.vertices.foreach_get('normal',nv)
        matrix=np.array(obj.matrix_world)
        xyz=(v.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3])/MM
        normal=_norm(nv.reshape(-1,3)@np.linalg.pinv(matrix[:3,:3]))
        areas=np.linalg.norm(np.cross(xyz[tr[:,1]]-xyz[tr[:,0]],xyz[tr[:,2]]-xyz[tr[:,0]]),axis=1)*.5
        count=int(areas.sum()*density)
        if not count:continue
        samples=tr[rng.choice(len(tr),count,p=areas/areas.sum())]
        a,b=rng.uniform(size=(2,count,1))
        w=np.hstack((1-np.sqrt(a),np.sqrt(a)*(1-b),np.sqrt(a)*b))
        locs.append(np.einsum('ijn,ij->in',xyz[samples],w))
        normals.append(_norm(np.einsum('ijn,ij->in',normal[samples],w)))
    if not locs:return None
    co=np.vstack(locs)
    no=np.vstack(normals)
    count=len(co)
    flow=np.broadcast_to(direction,co.shape)
    span=np.full((count,1),float(length))
    if groom:flow,span=groom(co,no,span)
    # Fine turbulent clumping, brushed slightly out from the normal.
    flow=flow+.20*np.sin(co[:,(2,0,1)]*.49+co*.32)+.16*rng.normal(size=co.shape)
    tangent=_norm(flow-no*(flow*no).sum(axis=1,keepdims=True))
    span=span*np.clip(rng.lognormal(-.04,.26,size=(count,1)),.5,2.1)
    stray=rng.uniform(size=(count,1))>.906
    span=np.where(stray,span*1.52,span)
    lift=np.clip(rng.normal(.54,.18,size=(count,1)),.21,1)
    sway=rng.normal(size=co.shape)
    paths=[]
    for t in (0,.39,.73,1.):
        rise=(1-(1-t)**1.8)*lift-.110
        paths.append(co+span*(no*rise+tangent*(t*.89)+sway*(t*t*.085)))
    pts=np.stack(paths,axis=1)*MM
    radii=MM*width*rng.uniform(.72,1.16,size=(count,1))*np.array([.88,1,.61,.039])
    m=_paint('Fibre • '+name,tuple(min(.99,c*1.10) for c in color),rough=.73,sheen=.14)
    result=_fibres(name,pts,radii,m)
    if not name.startswith('Ear fringe'):
        # A few darker guard hairs and chalky tips survive the film denoiser.
        result.data.materials.append(_paint('Oat guard hair • cheek' if name in ('Face and cheek ruff','Chin down') else 'Oat guard hair',(.426,.331,.236) if name in ('Face and cheek ruff','Chin down') else (.423,.311,.199),rough=.79,sheen=.07))
        cheeks=name in ('Face and cheek ruff','Chin down')
        pale=(.932,.823,.72) if cheeks else (.997,.956,.894)
        result.data.materials.append(_paint('Fine guard hair • cheek' if cheeks else 'Fine guard hair',pale,rough=.63,sheen=.05))
        tone=result.data.attributes.new('material_index','INT','CURVE')
        toss=rng.uniform(size=count)
        if name=='Face and cheek ruff' and crown is not None:
            # Shade fibres at their original roots before the orbital fit.
            x=np.abs(co[:,0])
            f=-co[:,1]
            d=crown-co[:,2]
            def ease(t):
                t=np.clip(t,0.,1.)
                return t*t*(3.-2.*t)
            orbit=np.exp(-((x-26.58)/15.)**2-((d+13.)/13.)**2)*np.clip((f-22.)/18.,0.,1.)
            pad=np.exp(-((x-9.)/12.)**2-((d-30.)/15.)**2)*ease((f-75.)/12.)*ease(x/8.)
            cheek=np.exp(-((x-26.58)/15.)**2-((d-34.)/13.)**2)*ease((f-52.)/22.)
            fold=np.exp(-((d-41.)/13.)**2)*ease((f-48.)/23.)*ease((90.-f)/10.)
            jaw=ease((d-14.)/31.)*ease((85.-f)/38.)
            rear=ease((x-42.)/20.)*ease((40.-f)/24.)*ease((d-4.)/13.)
            brow=ease((-d-18.)/20.)*ease((f-9.)/25.)
            a=np.clip(.238+.15*orbit+.51*jaw+.25*rear-.17*pad-.08*brow+.27*fold+.219*cheek,.031,.85)
            b=np.clip(.825+.085*orbit+.13*jaw+.065*rear-.34*pad-.145*brow+.086*fold+.066*cheek,a,1.)
            # A lighter tip over the rounded pad meets the warmer cheeks
            # gradually, staying clear of the short orbit fibres.
            pad=ease((f-72.)/14.)*ease((45.-d)/9.)
            hi=np.exp(-((x-15.)/24.)**2-((d-24.)/19.)**2)*np.clip((f-50.)/18.,0.,1.)
            a+=pad*(np.maximum(.094,.299-.183*hi)-a)
            b+=pad*(np.maximum(.538,.865-.32*hi)-b)
        elif name=='Chin down':a,b=.29,.881
        elif name=='Down':a,b=.137,.825
        else:a,b=.095,.758
        if name=='Face and cheek ruff' and crown is not None:
            # Store a shared colour bias for locks of adjacent hair. Root space
            # carries the pattern through every jaw, neck and head movement.
            grid=np.random.default_rng(815).standard_normal((47,47,47))
            p=co/1.07
            base=np.floor(p).astype(np.int32)
            near=ease(p-base)
            grain=np.zeros(count)
            for i,j,k in np.ndindex(2,2,2):
                u,v,w=((base+(i,j,k))%47).T
                weight=np.prod(np.where((i,j,k),near,1.-near),axis=1)
                grain+=grid[u,v,w]*weight
            patch=ease((x-8.)/16.)*ease((d+1.)/11.)*ease((51.-d)/12.)*ease((f+50.)/31.)
            toss+=.17*grain*patch
        tags=np.where(toss<a,1,np.where(toss>b,2,0)).astype(np.int32)
        if name=='Chin down' or (name=='Face and cheek ruff' and crown is not None):
            result.data.materials.append(_paint('Roan guard hair',(.204,.155,.112),rough=.80,sheen=.058))
            fraction=.269 if name=='Chin down' else (.326*jaw+.085*rear)*np.clip(1.-.61*grain,.11,2.01)
            tags[np.random.default_rng(1297).random(count)<fraction]=3
        tone.data.foreach_set('value',tags)
    return result

def _mesh(name,verts,faces,m,polish=0):
    d=bpy.data.meshes.new(name)
    d.from_pydata([P(*v) for v in verts],[],faces)
    d.update()
    bm=bmesh.new()
    bm.from_mesh(d)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    for i in range(polish):
        bmesh.ops.smooth_vert(bm,verts=list(bm.verts),factor=.37,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(d);bm.free()
    d.polygons.foreach_set('use_smooth',[True]*len(faces))
    d.update()
    return _put(name,d,m)

def _field(name,lo,hi,step,fun,mat,transform=lambda p:p):
    """Construct a closed quad surface from a smooth union of volume fields."""
    lo=np.array(lo)
    ax=[np.arange(a,b,step,dtype=np.float64).astype(np.float32) for a,b in zip(lo,hi)]
    field=fun(*np.ix_(*ax)).astype(np.float32)
    assert min(min(field.take([0,-1],axis=i).ravel()) for i in range(3))>0,name
    shape=tuple(i-1 for i in field.shape)
    ids=-np.ones(shape,np.int32)
    signs=field<0
    edges=[];hit=np.zeros(shape,np.int16);co=np.zeros(shape+(3,),np.float64)
    for a in range(3):
        e=np.eye(3,dtype=np.int32)[a]
        u=np.roll(e,1);v=np.roll(e,2)
        ijk=np.column_stack(np.where(np.diff(signs,axis=a)))
        f0=field[tuple(ijk.T)]
        f1=field[tuple((ijk+e).T)]
        q=(f0/(f0-f1))[:,None]
        xyz=ijk+q*e
        corners=np.stack([ijk,ijk-u,ijk-u-v,ijk-v],axis=1)
        edges.append(corners)
        for j in range(4):
            ii=tuple(corners[:,j].T)
            co[ii]+=xyz;hit[ii]+=1
    active=hit>0
    ids[active]=np.arange(np.count_nonzero(active))
    xyz=transform(lo+step*co[active]/hit[active,None])
    ix=np.vstack(edges)
    faces=ids[tuple(ix.transpose(2,0,1))].tolist()
    return _mesh(name,xyz,faces,mat,polish=2)

def _merge(a,b,k):
    return np.minimum(a,b)-.25*k*np.maximum(0,1-np.abs(a-b)/k)**2

def _ell(v,q,f=1):
    x,y,z=v;cx,cy,cz,rx,ry,rz=q
    return (np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2)-1)*min(rx,ry,rz)*f
