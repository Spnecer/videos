"""Portable tapered strips sampled from the actual native groom.

Each selected strand follows its Blender control polygon in 3D. A transported
frame holds its two edges apart without requiring a billboard or a per-frame
shader. Hair and the ear lining share their underlying skin. Cheeks, chin and tail are rigid.
"""
from forms import field,U,unit,bpy
import numpy as np

def append_groom(file,part,prims,transform,anchor):
    sources=[ob.data for ob in part.obs if ob.type=='CURVES' and len(ob.data.curves)]
    if not sources:return
    pinna=part.binding[1] if part.binding[0]=='pinna' else 0
    assert isinstance(part.binding,str) or part.name=='Hair' or pinna
    hair=part.name=='Hair'
    fur=part.name=='Face'
    n_total=sum(len(src.curves) for src in sources)
    # Choose across all materials so that sparse highlight shades survive.
    # Preserve enough space in the GLB to load both skinned figures together.
    ratio=min(1.,(1392 if hair else 8720 if fur else 3930 if pinna else 1470)/n_total)
    rng=np.random.default_rng(12884 if hair else 70304)
    mat=bpy.data.materials.new('Auburn filaments' if hair else 'Ivory filaments')
    mat.roughness=.68 if hair else .8
    shade=file.material(mat,True)
    batch=[];offset=0;count=0
    def flush():
        nonlocal offset
        if not batch:return
        p,n,c,f=[np.concatenate(stacks,axis=0) for stacks in zip(*batch)]
        attrs=dict(POSITION=p.astype('f'),NORMAL=n.astype('f'),COLOR_0=c.astype('B'))
        if hair or pinna:
            import locks
            attrs.update(locks.web(file,p,pinna))
        prims.append(file.prim(attrs,f,shade))
        batch.clear();offset=0
    def blocks():
        for src in sources:
            coords=field(src.attributes['position'].data,'vector',3)
            guide=None
            if hair and hasattr(part,'ribbon_rest'):
                ids,rest=part.ribbon_rest[src.name]
                guide=coords.copy()
                guide[ids]=rest
            sizes=field(src.attributes['radius'].data,'value',1).ravel()
            ids=src.attributes.get('material_index')
            ids=field(ids.data,'value',1,'i').ravel() if ids else np.zeros(len(src.curves),'i')
            colours=np.array([list(m.diffuse_color) for m in src.materials])[ids,:3]
            if hair:
                variation=field(src.attributes['Lock tint'].data,'value',1).ravel()
                colours=colours*(1.+variation[:,None])
                pairs=part.ribbon_pairs[src.name]
            start=row=0
            runs=list(src.get('runs',[len(src.curves),len(coords)//len(src.curves)]))
            for group,(n,k) in enumerate(zip(runs[::2],runs[1::2])):
                assert k>1
                if hair:
                    # Sample complete mirrored pairs. Preserve source strand
                    # order within each lock and the exact taper on each side.
                    sizes_by_lock=pairs[group]
                    assert 2*sum(sizes_by_lock)==n
                    base=0;rows=[]
                    for length in sizes_by_lock:
                        strand=base+np.arange(length)
                        rows.append(np.column_stack([strand,strand+length]))
                        base+=2*length
                    take=max(1,round(n*ratio/2.))
                    selected=np.concatenate(rows)[np.sort(rng.choice(n//2,take,replace=False))].ravel()
                    point=start+k*selected[:,None]+np.arange(k)
                    assert np.array_equal(coords[point[::2]]*[-1.,1.,1.],coords[point[1::2]])
                    assert np.array_equal(sizes[point[::2]],sizes[point[1::2]])
                else:
                    selected=np.sort(rng.choice(n,max(1,round(n*ratio)),replace=False))
                steps=np.arange(k)
                if hair and k>25:
                    # Preserve sharp turns that would bridge the comb on a
                    # straight strip. Keep the same samples within each run.
                    mid=steps[1:-1:2]
                    odd=start+selected[:,None]*k+mid
                    q=coords[odd]
                    near=np.abs(np.abs(q[...,0])-68.86*U)<14*U
                    near&=(np.abs(q[...,1]+32.82*U)<17*U)&(np.abs(q[...,2]-774.69*U)<14*U)
                    bend=np.linalg.norm(q-.5*(coords[odd-1]+coords[odd+1]),axis=2)
                    keep=mid[np.any(near&(bend>3.5*U),axis=0)]
                    steps=np.unique(np.r_[steps[::2],keep,k-1])
                chosen=start+selected[:,None]*k+steps
                yield coords[chosen],sizes[chosen],colours[row+selected],None if guide is None else guide[chosen]
                start+=n*k
                row+=n
            assert row==len(src.curves) and start==len(coords)
    for tab,width,colors,guide in blocks():
        count+=len(tab)
        p=tab@transform.T-anchor
        n,k=p.shape[:2]
        # Transport on the unswept strand so untouched tips and seated
        # roots keep their original orientation along the whole ribbon.
        rest=p if guide is None else guide@transform.T-anchor
        tangents=unit(np.gradient(rest,axis=1))
        initial=rng.standard_normal((n,3))
        if hair:
            # Reflection reverses a cross product, swapping the two ribbon
            # edges while preserving front-facing normals on both sides.
            initial[1::2]=initial[::2]*[-1.,1.,1.]
        edge=[unit(np.cross(tangents[:,0],initial))]
        for i in range(1,k):
            t=tangents[:,i]
            e=edge[-1]
            edge.append(unit(e-t*(e*t).sum(1,keepdims=True)))
        across=np.stack(edge,axis=1)
        if guide is not None:
            tangents=unit(np.gradient(p,axis=1))
            move=np.any(p!=rest,axis=2)
            t=tangents[move]
            e=across[move]
            across[move]=unit(e-t*(e*t).sum(1,keepdims=True))
        normal=unit(np.cross(across,tangents))
        normal[np.linalg.norm(normal,axis=-1)<.01]=[0.,1.,0.]
        width=width*(1.93 if hair else 2.36 if pinna else 1.53)
        if hair:
            # Thin the pale wisps over the forehead without thinning the
            # long curls. Use the same tapered ribbons all round the head.
            x=np.abs(tab[:,:,0])/U
            front=-tab[:,:,1]/U;z=tab[:,:,2]/U
            mask=np.clip((47.-x)/12.,0.,1.)*np.clip((front-27.)/17.,0.,1.)
            mask*=np.clip((z-744.)/29.,0.,1.)*np.clip((822.-z)/24.,0.,1.)
            width*=1.-.58*mask
        wing=across*width[:,:,None]
        tone=rng.uniform(.813,1.12,(n,1,1))*np.linspace(.718,1.04,k)[None,:,None]
        if hair:
            tone[1::2]=tone[::2]
            # Follow the same clipped root and sunlit tip dye as the curves.
            along=np.linspace(0.,1.,k)
            tint=np.stack([np.interp(along,[0,.28,.672,1],stops) for stops in (
                (.637,.838,1.065,1.316),(.634,.836,1.152,1.515),(.619,.897,1.395,2.053))],axis=1)
            tone=tone*tint[None,:,:]/np.linspace(.718,1.04,k)[None,:,None]
        paint=np.ones((n,k,4),'B')*255
        paint[:,:,:3]=np.rint(255*np.clip(tone*colors[:,None,:],0.,1.)).astype('B')
        # Separate batches to keep 16-bit indices usable on mobile devices.
        span=62000//(2*k)
        if hair:span-=span%2
        for first in range(0,n,span):
            last=min(n,first+span);q=slice(first,last)
            m=last-first
            if offset+2*k*m>=65535:flush()
            v=np.stack([p[q]-wing[q],p[q]+wing[q]],axis=2).reshape(-1,3)
            normals=np.repeat(normal[q].reshape(-1,3),2,axis=0)
            col=np.repeat(paint[q].reshape(-1,4),2,axis=0)
            a=offset+2*np.arange(k*m).reshape(m,k)[:,:-1].ravel()
            f=(a[:,None]+np.array([0,1,2,1,3,2])).reshape(-1,3)
            batch.append((v,normals,col,f))
            offset+=len(v)
    flush()
    print('WEB FIBRES',part.name,count,'of',n_total,flush=True)
