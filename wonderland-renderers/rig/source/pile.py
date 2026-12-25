"""Short skinned fibres for the jointed parts of the rabbit."""
from forms import *
from fibre import coat_fur

def apply(a):
    for name in ['Body','Foot.L','Foot.R','Paw.L','Paw.R']:
        parent=a.parts[name]
        foot=name.startswith('Foot')
        hand=name.startswith('Paw')
        def groom(q,n,span):
            if foot:return np.array([0,-1.,-.51]),span*(.57+.53*smooth((q[:,2:3]-2)/19))
            if hand:return a.pattern.down*([1.,1.,1.] if name.endswith('.L') else [-1.,1.,1.]),span*.89
            return np.array([0,-.24,-1]),span*(.69+.55*smooth((q[:,2:3]-30)/158))
        # Sample only the exposed leg, foot and paw surfaces.
        fur=coat_fur(parent.obs,.77 if name=='Body' else 1.14,6.27 if name=='Body' else 4.77,
            groom=groom,seed=387,name='Down',width=.265,color=(.844,.718,.555))
        co=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)/U
        roots=co[:,0]
        if name=='Body':
            mask=(roots[:,2]<248)&(np.abs(roots[:,0])<78)
        else:mask=roots[:,2]>(4.9 if foot else 0)
        co=co[mask]
        radius=field(fur.data.attributes['radius'].data,'value',1).reshape(-1,4)[mask]/U
        colors=field(fur.data.attributes['material_index'].data,'value',1,'i').ravel()[mask]
        n=len(co)
        rng=np.random.default_rng(744)
        w=unit(np.cross(co[:,-1]-co[:,0],rng.normal(size=(n,3))))
        w0=w*radius[:,0,None];w1=w*radius[:,1,None]
        # Five points form a bent, tapered blade. The roots bind to precisely
        # the same armature and weight functions as the surface supporting them.
        v=np.stack([co[:,0]-w0,co[:,0]+w0,co[:,1]-w1,co[:,1]+w1,co[:,-1]],axis=1)
        if foot:v[:,:,2]=np.maximum(v[:,:,2],.72)
        f=np.arange(n,dtype='i')[:,None,None]*5+np.array([[0,1,2],[2,1,3],[2,3,4]])
        part=a.piece('Down · '+name,'Fur',parent.binding,'Short fur')
        part.strips=True
        ob=bpy.data.meshes.new('R • '+part.name)
        ob.from_pydata((v.reshape(-1,3)*U).tolist(),[],f.reshape(-1,3).tolist())
        for mat in fur.data.materials:ob.materials.append(mat)
        ob.polygons.foreach_set('material_index',np.repeat(colors,3).astype('i'))
        ob.polygons.foreach_set('use_smooth',np.ones(n*3,bool))
        ob.update()
        part.link(bpy.data.objects.new(ob.name,ob))
        bpy.data.objects.remove(fur,do_unlink=True)
        print('PILE',name,n,flush=True)
