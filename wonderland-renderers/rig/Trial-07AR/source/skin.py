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
