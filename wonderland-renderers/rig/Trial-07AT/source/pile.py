"""Short skinned fibres for the jointed parts of the rabbit."""
from forms import *
from fibre import coat_fur

def apply(a):
    for name in ['Body','Foot.L','Foot.R','Paw.L','Paw.R']:
        parent=a.parts[name]
        foot=name.startswith('Foot')
        hand=name.startswith('Paw')
        def groom(q,n,span):
            if foot:
                # Comb the cuff of fur down over the top of the foot and
                # shorten the hairs on the inside of the paired toes.
                ankle=smooth((q[:,2:3]-23.)/21.)*smooth((.7+q[:,1:2]+34.)/19.)
                inside=smooth((21.-np.abs(q[:,0:1]))/11.)
                flow=np.array([0,-1.,-.63])+ankle*np.array([0,.66,-.55])
                return flow,span*(.584+.655*smooth((q[:,2:3]-2)/19))*(1.-.41*inside)*(1.-.16*ankle)
            if hand:
                s=1 if name.endswith('.L') else -1
                axis=a.pattern.down*[s,1.,1.]
                root=a.spec['Hand'+('.L' if s==1 else '.R')][1]
                reach=(q*AXIS-root)@axis
                return axis,span*(.346-.203*smooth((reach[:,None]-3)/15))
            inner=smooth((11.-np.abs(q[:,0:1]))/10.)
            return np.array([0,-.24,-1]),span*(.817+.197*smooth((q[:,2:3]-30)/158))*(1.-.91*inner)
        # Sample only the exposed leg, foot and paw surfaces.
        fur=coat_fur(parent.obs,1.14 if name=='Body' else 1.32,5.74 if name=='Body' else 6.21,
            groom=groom,seed=387,name='Down',width=.116 if hand else .162,color=(.857,.673,.504) if hand else (.842,.66,.48) if foot else (.742,.499,.318))
        co=field(fur.data.attributes['position'].data,'vector',3).reshape(-1,4,3)/U
        roots=co[:,0]
        if name=='Body':
            mask=(roots[:,2]<295)&(np.abs(roots[:,0])<78)
        else:mask=roots[:,2]>(4.9 if foot else 0)
        co=co[mask]
        radius=field(fur.data.attributes['radius'].data,'value',1).reshape(-1,4)[mask]/U
        colors=field(fur.data.attributes['material_index'].data,'value',1,'i').ravel()[mask]
        n=len(co)
        # Comb channels follow the creases between the three lobes of the
        # foot. Darker guard fibres sit in the grooves where the toes meet.
        if foot:
            x, y, z = co[:, 0].T
            f = -y
            u = np.abs(np.abs(x)-39.)
            seam = np.exp(-((u-8.55)/2.37)**2)*smooth((f-44.)/24.)
            cap = smooth((f-8.)/41.)*smooth((z-10.)/21.)
            # Feather the rim near the ankle. Shorten existing fibres, no new length.
            rim = smooth((z-28.)/17.)*(1.-smooth((f-9.)/26.))
            keep = (1.-.693*seam)*(1.-.18*cap)*(1.-.21*rim)
            co[:, 1:] = co[:, :1]+(co[:, 1:]-co[:, :1])*keep[:, None, None]
            colors[np.random.default_rng(671).uniform(size=len(co)) < .902*seam] = 1
        if name=='Body':
            q=co[:,0]
            # A thin layer under the coat keeps the outside of each thigh
            # clear of the lining as the legs spread in Ballet balance.
            covered=smooth((np.abs(q[:,0])-43.)/12.)*smooth((q[:,2]-224.)/24.)*smooth((3.-q[:,1])/19.)
            # Keep the inner ankle short. A slightly longer outer coat
            # softens the transition from the hock to the heel.
            shin=smooth((q[:,2]-63.)/23.)*smooth((133.-q[:,2])/19.)*smooth((np.abs(q[:,0])-41.)/14.)
            co[:,1:]=co[:,:1]+(co[:,1:]-co[:,:1])*(1.-.35*covered+.245*shin)[:,None,None]
            shadow=smooth((182.-q[:,2])/106.)*smooth((q[:,2]-26.)/21.)
            colors[np.random.default_rng(621).uniform(size=n)<.45*shadow]=1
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
