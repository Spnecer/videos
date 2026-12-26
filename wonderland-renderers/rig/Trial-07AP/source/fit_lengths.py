"""Change the lengths of both hocks in the rest assembly before binding.
Feet, trunk, arms, clothing, timepiece and head retain their own dimensions.
The lower-leg cross-sections use the same material stations when lengthened.
"""
import numpy as np
from forms import U,field
SOURCE=[0.,54.,138.,210.,690.]
FITTED=[0.,54.,161.,257.,737.]
RISE=47.
def raise_points(q,leg):
    x=np.array(q,dtype=float)
    if leg:x[...,2]=np.interp(x[...,2],SOURCE,FITTED)
    else:x[...,2]+=RISE
    return x
def material_stations(q,zone):
    q=q.copy()
    if zone[0] in ('foot','leg','body'):q[:,2]=np.interp(q[:,2],FITTED,SOURCE)
    else:q[:,2]-=RISE
    return q
def change_legs(a):
    assert a.rabbit
    for part in a.parts.values():
        if hasattr(part,'link_number'):continue
        leg=part.name in ['Body','Foot.L','Foot.R']
        for ob in part.obs:
            if ob.type=='MESH':data,att=ob.data.vertices,'co'
            elif ob.type=='CURVES':data,att=ob.data.attributes['position'].data,'vector'
            else:raise ValueError(ob.type)
            v=field(data,att,3)
            if leg:v[:,2]=np.interp(v[:,2]/U,SOURCE,FITTED)*U
            else:v[:,2]+=RISE*U
            data.foreach_set(att,v.ravel())
            if ob.type=='MESH':ob.data.update()
    for name,(parent,h,t) in list(a.spec.items()):
        if name=='Root':continue
        leg=name.split('.')[0] in ['Thigh','Shin','Foot','Toes']
        a.spec[name]=(parent,raise_points(h,leg),raise_points(t,leg))
    if hasattr(a,'suspension'):
        lock=a.suspension
        for k in ('pivot','grip'):lock[k]=raise_points(lock[k],False).tolist()
        for k in ('start','end'):lock[k][1]=raise_points(lock[k][1],False).tolist()
    a.pattern.recut=True

def finish_hocks(a):
    """Round the hind legs and pads in their fitted, neutral dimensions.
    Apply the same rest map to the coat of down and its supporting skin.
    The leg blend height and the transverse toe hinge stay unchanged.
    """
    def ease(t):
        t=np.clip(t,0.,1.)
        return t*t*(3.-2.*t)
    for name in ('Body','Foot.L','Foot.R'):
        for prefix in ('','Down · '):
            part=a.parts.get(prefix+name)
            if part is None:continue
            for ob in part.obs:
                if ob.type!='MESH':continue
                vertices=ob.data.vertices
                points=field(vertices,'co',3)/U
                x,y,z=points.T
                f=-y
                if name=='Body':
                    # Add fullness at the outside and rear of each lower
                    # thigh. Fade to zero before the hip/coat seam.
                    bulge=ease((z-93.)/57.)*ease((209.-z)/44.)
                    bulge*=ease((np.abs(x)-32.)/23.)*ease((28.-f)/27.)
                    x+=np.sign(x)*4.*bulge
                    y+=1.3*bulge
                else:
                    # Roll the end of each pad down and forward, keeping
                    # the planted points fixed and the side toes shorter.
                    span=1.-.55*ease((np.abs(np.abs(x)-39.)-8.)/11.)
                    y-=5.5*ease((f-74.)/20.)*span
                    z*=1.-.30*ease((f-75.)/20.)*span*ease((32.-z)/18.)
                    if prefix:z[:]=np.maximum(z,.72)
                vertices.foreach_set('co',(points*U).astype(np.float32).ravel())
                ob.data.update()
