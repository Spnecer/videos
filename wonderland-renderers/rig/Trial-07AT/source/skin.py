"""Smooth the skin along real mesh edges and transfer it to attached fur.

Points on facing fingers may be closer than two neighbours on one finger.
Relaxing over the topology keeps those neighbouring fingers independent.
"""
import numpy as np
from forms import field,xyz,smooth
from digits import coordinates
from mathutils.bvhtree import BVHTree

def four(a):
    keep=np.argsort(-a,axis=1,kind='stable')[:,4:]
    np.put_along_axis(a,keep,0.,axis=1)
    a[a<.00005]=0.
    return a/a.sum(axis=1,keepdims=True)
def paw_saddle(u,f,v,x0,names,side):
    def ease(a):
        s=np.clip(a,0.,1.);return s*s*(3.-2.*s)
    x=x0.copy()
    def col(k):return names.index(k+side)
    I,J,K=map(col,['Index','IndexMid','IndexTip'])
    T,U=map(col,['Thumb','ThumbTip'])
    # Dimensions are in model space. The web is diagonal, so the
    # hand-to-finger transition is measured in each local section.
    base,width,slope,tilt=23.76058,11.63502,1.18770,.09653
    front,span,distal,blend,seat=19.58706,12.86674,26.54188,9.55738,.82040
    # Carry the saddle over to the base of the index before the two
    # finger rays separate. Keep the four leading influences continuous.
    hand=col('Hand')
    start=6.9+3.1*ease((v-13.)/5.4)
    influence=ease((f-start)/(11.47-start))*ease((v-4.)/8.)
    frac=ease(.5+(f-base-slope*(u+6.)-tilt*(v-21.))/width)
    frac*=1.-ease((v-23.)/6.45)
    total=ease((v-4.3)/14.7)
    total=total+(1.-total)*ease((f-14.)/6.4)*ease((v-5.)/6.)
    x*=1.-influence[:,None]
    x[:,hand]+=(1.-total)*influence
    roll=ease((v-7.5)/5.5)
    a=ease((v-max(13.1,front-.5*span))/span)
    b=ease((v-max(19.2,distal-.5*blend))/blend)
    fixed=np.stack([1.-a,a-b,b],axis=1)
    near=np.clip((x0[:,[I,J,K]]).sum(1),0.,1.)
    factor=(1.-seat)*ease((near-.12)/.5)*ease((v-13.25)/4.3)
    native=x0[:,[I,J,K]]/np.maximum(1.e-6,near[:,None])
    targets=np.column_stack([(1.-frac)[:,None]*(fixed+(native-fixed)*factor[:,None]),frac*(1.-roll),frac*roll])
    idx=[I,J,K,T,U]
    x[:,idx]+=influence[:,None]*total[:,None]*targets
    # Spread the centre knuckle over its neighbouring rings. Stop at
    # both webs, so the watch-bearing pads keep their own skin.
    M,N,O=map(col,['Middle','MiddleMid','MiddleTip'])
    part=x[:,[M,N,O]].sum(axis=1)
    mix=.755*ease((v-8.)/6.)*ease((30.5-v)/4.)*ease((part-.09)/.47)
    a=ease((v-14.)/14.5)
    b=ease((v-23.7)/8.1)
    y=part[:,None]*np.column_stack([1.-a,a-b,b])
    x[:,[M,N,O]]+=mix[:,None]*(y-x[:,[M,N,O]])
    return four(x)

def spread(p,side,o,w):
    vertices=xyz(o)
    if p.rabbit:vertices[:,2]-=47.
    u,f,v=coordinates(p,side,vertices)
    edges=field(o.data.edges,'vertices',2,'i')
    a,b=edges.T
    weights=1./np.maximum(.275,np.linalg.norm(vertices[a]-vertices[b],axis=1))
    row=np.concatenate([a,b])
    col=np.concatenate([b,a])
    weights=np.tile(weights,2)
    weights/=np.bincount(row,weights)[row]
    x0=np.stack(list(w.values()),axis=1)
    x=x0.copy()
    # Protect the distal nail beds. Fade the relaxation across the hand,
    # extending farther at the split between the thumb and index finger.
    thumb=smooth((f-(15.24 if p.rabbit else 13.95))/3.73)
    stop=(32.1-4.91*thumb if p.rabbit else 42.37-15.31*thumb)
    strength=smooth((stop-v)/5.4)
    blend=strength[:,None]
    for i in range(78):
        avg=np.column_stack([np.bincount(row,weights*q[col]) for q in x.T])
        x+=.723*(avg-x)*blend
        if i%7==6:x=four(x)
    x=four(x)
    if p.rabbit:
        x=paw_saddle(u,f,v,x,list(w),'.L' if side>0 else '.R')
    return {k:q for k,q in zip(w,x.T) if np.any(q)}
def on_fur(part,ob):
    # Recover the centre of each blade at its base. The root follows
    # the barycentric combination of the three supporting skin vertices.
    v=xyz(part.obs[0])
    base=part.obs[0]
    base.data.calc_loop_triangles()
    faces=field(base.data.loop_triangles,'vertices',3,'i')
    tree=BVHTree.FromPolygons(v.tolist(),faces.tolist(),all_triangles=True)
    pts=xyz(ob).reshape(-1,5,3)[:,:2].mean(1)
    ids=np.array([tree.find_nearest(pt)[2] for pt in pts])
    ix=faces[ids]
    a,b,c=v[ix].transpose(1,0,2)
    b=b-a;c=c-a;r=pts-a
    def inner(x,y):return (x*y).sum(1)
    bb,bc,cc,br,cr=inner(b,b),inner(b,c),inner(c,c),inner(b,r),inner(c,r)
    det=np.maximum(bb*cc-bc**2,1.e-12)
    alpha=(br*cc-cr*bc)/det
    beta=(cr*bb-br*bc)/det
    frac=np.maximum(np.stack([1.-alpha-beta,alpha,beta],axis=1),0.)
    w=part.weights[base.name]
    blend=four(np.column_stack([inner(v[ix],frac) for v in w.values()]))
    return {k:np.repeat(q,5) for k,q in zip(w,blend.T) if np.any(q)}
