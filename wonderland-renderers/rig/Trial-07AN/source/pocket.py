"""Cut a bound watch-chain opening into the actual brocade panels.

The cloth is parametrized by azimuth and trunk height. The outline of the
watch pocket lives in the garment's local x,z plane before the hock recut.
Keep the surrounding quads, stitch the opening into their boundary and
discard the interior. No transparent material or render mask is involved.
"""
from forms import *
from mathutils.geometry import delaunay_2d_cdt
from collections import Counter

def fit_lining(actor):
    """Leave a channel between fitted linen and the brocade facing.

    The symmetric torso and its shirt share a smooth front profile. Preserve
    the existing side seams, armholes, shoulder line and sleeve attachments.
    Run before binding or adding the short pile, in the unraised pattern.
    """
    for name in ('Body','Shirt'):
        for ob in actor.parts[name].obs:
            if ob.type!='MESH':continue
            q=xyz(ob)
            x,f,z=q.T
            h=smooth((z-247.)/22.)*smooth((402.-z)/26.)
            w=smooth((f-9.)/27.)*smooth((62.-np.abs(x))/20.)
            q[:,1]-=8.42*h*w
            ob.data.vertices.foreach_set('co',(q*AXIS*U).astype(np.float32).ravel())
            ob.data.update()

def panel(waist,rows,brocade,cloth,thread,binding):
    n,m=48,128
    zvalues=np.linspace(248,399,n)
    # A rectangle in the front panel, outside the return-path envelope.
    u0,u1,v0,v1=0,12,7,20
    vertices=[]
    faces=[]
    index={}
    def ref(i,j):
        k=(i,j%m)
        if k not in index:
            index[k]=len(vertices)
            vertices.append(rows[i][j%m])
        return index[k]
    for i in range(n-1):
        for j in range(m):
            if v0<=i<v1 and u0<=j<u1:continue
            faces.append([ref(i,j),ref(i,j+1),ref(i+1,j+1),ref(i+1,j)])
    border=([(v0,j) for j in range(u0,u1)]+[(i,u1) for i in range(v0,v1)]+
            [(v1,j) for j in range(u1,u0,-1)]+[(i,u0) for i in range(v1,v0,-1)])
    points=[Vector((j*tau/m*72,zvalues[i])) for i,j in border]
    vertex_ids=[ref(i,j) for i,j in border]
    def loop(first,length):return [(first+i,first+(i+1)%length) for i in range(length)]
    edges=loop(0,len(points))
    # Invert the brocade map, including the shallow V in the bottom edge.
    def invert(x,z):
        height=z
        angle=atan2(x,71.)
        for _ in range(10):
            a=brocade(height,angle)
            angle+=(x-a[0])/71.
            height+=z-a[2]
        return height,angle
    co,si=cos(radians(54)),sin(radians(54))
    def ring_point(t,extra):
        u=(14.5+extra)*cos(t)
        v=(8.6+extra)*sin(t)
        return invert(18.1+co*u-si*v,291.4+si*u+co*v)
    edge_count=80
    lip=[]
    origin=len(points)
    for count,extra in [(edge_count,0.),(64,1.44),(44,3.54)]:
        if not extra:edges+=loop(len(points),count)
        for t in cycles(count):
            z,a=ring_point(t,extra)
            assert v0<(z-248)*(n-1)/151<v1 and u0<a*m/tau<u1
            points.append(Vector((a*72,z)))
            vertex_ids.append(len(vertices))
            vertices.append(brocade(z,a))
            if not extra:lip.append(brocade(z,a,.35))
    # Scatter a few interior field samples outside the last reinforcement.
    for i in range(v0+1,v1):
        for j in range(u0+1,u1):
            p=Vector((j*tau/m*72,zvalues[i]))
            if min((p-x).length for x in points)<1.86:continue
            x,_,z=rows[i][j]
            x-=18.1;z-=291.4
            if ((co*x+si*z)/19.65)**2+((co*z-si*x)/13.75)**2<=1:continue
            points.append(p)
            vertex_ids.append(ref(i,j))
    verts,_,tri,source,_,_=delaunay_2d_cdt(points,edges,[],0,1e-6,True)
    assert len(verts)==len(points) and all(len(p)==1 for p in source)
    for cell in tri:
        ids=[source[j][0] for j in cell]
        if all(origin<=x<origin+edge_count for x in ids):continue
        faces.append([vertex_ids[x] for x in ids])
    # The only free borders are the hem, the neck and the new opening.
    seen=Counter(tuple(sorted((u,v))) for f in faces for u,v in zip(f,f[1:]+f[:1]))
    assert max(seen.values())==2 and sum(n==1 for n in seen.values())==m*2+edge_count
    assert all(seen[tuple(sorted((vertex_ids[i],vertex_ids[j])))]==1 for i,j in loop(origin,edge_count))
    from armscye import fit
    fit(waist,vertices,faces,cloth,binding)
    # The fixed brass ferrule covers the short unstitched end on the bias.
    a,b=24,48
    waist.tube(lip[b:]+lip[:a],.32,thread,n=8)
    hem=[]
    for low,high in [(.06,.06),(-.31,-.12),(-.92,-.25)]:
        row=[]
        for t in cycles(edge_count):
            z,a=ring_point(t,0.)
            f=min(1.,max(0.,(brocade(z,a)[2]-290)/5.))
            row.append(brocade(z,a,low+(high-low)*f*f*(3.-2.*f)))
        hem.append(row)
    waist.surface(hem,binding)
    # Turn the far edge of the binding into the pocket. The near end
    # stays shallow beside the eyelet, with the upper return left open.
    # Join to the existing hem vertices so the fold shares their skin.
    ix=np.arange(55,75)
    fan=smooth((ix-66)/9.)
    width=.14+8.01*smooth((ix-55)/5.)*smooth((74-ix)/6.)
    start=np.asarray(hem[-1])[ix]
    prior=len(waist.v)-edge_count+ix
    for k in range(1,7):
        t=k/6.
        depth=t*width
        x=depth*(-.09+.22*fan-.19*sin(pi*t))
        after=len(waist.v)+np.arange(len(ix))
        waist.v.extend((start+np.column_stack((x,-depth,np.zeros_like(x)))).tolist())
        strip=np.column_stack((prior[:-1],prior[1:],after[1:],after[:-1]))
        waist.f.extend(strip.tolist())
        waist.m.extend([waist.slots.index(thread)]*len(strip))
        prior=after
    # Turn the inner edge back behind the sliding links. Form a shallow
    # curved lining so the shirt is not exposed through the pocket.
    stations=np.arange(56,73)
    knots=stations[::2]
    fan=smooth((stations-66.)/6.)
    target=np.column_stack([np.interp(stations,knots,v) for v in (
        [16.,15.,16.,17.,19.,21.5,24.,25.5,27.],
        [69.,67.,65.,64.,62.6,61.,60.5,60.,60.],
        [277.,279.,283.,287.,291.,295.,298.,301.,305.])])
    target+=fan[:,None]*np.array([2.,-1.,0.])
    curl=smooth((stations-66.)/5.)
    bow=np.column_stack((.64*curl,-.48-1.66*curl,-.55*curl))
    # Keep both ends short of the clasp when the waist twists.
    stations,target,bow=stations[1:-1],target[1:-1],bow[1:-1]
    prior=prior[stations-55]
    start=np.asarray(waist.v)[prior]
    for k in range(1,7):
        t=k/6.
        row=start+t*(target-start)+sin(pi*t)*bow
        after=len(waist.v)+np.arange(len(stations))
        waist.v.extend(row.tolist())
        strip=np.column_stack((prior[:-1],prior[1:],after[1:],after[:-1]))
        waist.f.extend(strip.tolist())
        waist.m.extend([waist.slots.index(thread)]*len(strip))
        prior=after
