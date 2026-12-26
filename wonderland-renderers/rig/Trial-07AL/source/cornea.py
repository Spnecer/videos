"""One closed eye surface. Pigment and reflections share the sphere and pivot."""
from math import sin,cos,pi,tau,asin,exp,sqrt
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

def inlay(ob,ctr,front,across,above,side,rabbit,radius,size,white,rim,iris,pupil,glow):
    # Tessellate the pupil, iris fibres, limbus and glints together on a common
    # disc. There are no independent shells to cut through the rolling lids.
    pupil_r=.659 if rabbit else .596
    glints=[(.292*side,.353,(.437 if rabbit else .554)/size),
            (-.425*side,.164,.139/size),(.474*side,.558,.206/size)]
    # Cut a round glint into the pupil so its edge stays smooth from all
    # angles. The inlay follows the eyeball without an offset shell.
    if rabbit:glints.append((-.28*side,.018,.115))
    verts=[];edges=[]
    n=128
    def circle(x,y,r,num,bind=False):
        start=len(verts)
        for i in range(num):
            a=tau*i/num
            p=x+r*cos(a);q=y+r*sin(a)
            if not bind and any((p-u)**2+(q-v)**2<(s+.023)**2 for u,v,s in glints):
                continue
            verts.append(Vector((p,q)))
        if bind:edges.extend((start+i,start+(i+1)%num) for i in range(num))
        return list(range(start,len(verts)))
    verts.append(Vector((0.,0.)))
    for r,count in [(.14,16),(.27,32),(.39,48),(.48,56),(.574,84)]:
        circle(0,0,r,count)
    circle(0,0,pupil_r,n,True)
    for k in (.694,.742,.785,.824,.881,.944):
        if k*.929>pupil_r+.014:circle(0,0,k*.929,n)
    circle(0,0,.929,n,True)
    boundary=circle(0,0,1.,n,True)
    for x,z,w in glints:
        circle(x,z,w,24 if w>.05 else 12,True)
    xy,_,f,ids,_,_=delaunay_2d_cdt(verts,edges,[],0,1e-6)
    assert all(len(q)==1 for q in ids) and len(verts)==len(xy)
    # Map CDT results back to construction order for exact shared seams.
    f=np.array([[ids[i][0] for i in tri] for tri in f],int)
    q=np.asarray(verts,dtype=float)
    u,v=q.T
    r=np.hypot(u,v)
    depth=np.sqrt(radius*radius-(r*size)**2)
    vertices=list(ctr+depth[:,None]*front+size*(u[:,None]*across+v[:,None]*above))
    center=q[f].mean(axis=1)
    rho=np.linalg.norm(center,axis=-1)
    mats=np.select([rho<pupil_r,rho<.929],[3,2],default=1)
    for x,z,w in glints:
        mats[np.linalg.norm(center-[x,z],axis=-1)<w]=4
    faces=f.tolist()
    colors=[]
    for rad,t in zip(r,np.arctan2(v,u)):
        k=rad/.929
        if pupil_r-1e-4<=rad<=.9291:
            shade=.953-.33*sin(t)
            fibre=.188*sin(35*t+5*k)+.143*cos(53*t-4*k)+.176*sin(14*t+1.6)+.1*sin(57*t+10*k)
            light=.88+.398*exp(-((k-.759+.024*cos(11*t))/.093)**2)
            light-=.37*exp(-((1-k)/.115)**2)
            light+=fibre*(.6+.4*sin(k*29+t))
            color=np.array(iris.diffuse_color[:3])*shade*light
            colors.append([*color,1.])
        else:colors.append(list((pupil if rad<pupil_r else rim).diffuse_color))

    # Join to the white of the eye with a shared edge around the limbus.
    # A single pole closes the back and avoids a stack of tiny end caps.
    meridian=np.arange(n)*tau/n
    rays=np.cos(meridian)[:,None]*across+np.sin(meridian)[:,None]*above
    for theta in np.linspace(asin(size/radius),pi,26)[1:-1]:
        idx=list(range(len(vertices),len(vertices)+n))
        vertices.extend(ctr+radius*(cos(theta)*front+sin(theta)*rays))
        for i in range(n):
            j=(i+1)%n
            faces.append([boundary[i],idx[i],idx[j],boundary[j]])
        boundary=idx
    tip=len(vertices)
    vertices.append(ctr-radius*front)
    faces.extend([boundary[i],tip,boundary[(i+1)%n]] for i in range(n))
    ob.slots=[white,rim,iris,pupil,glow]
    ob.v=np.asarray(vertices).tolist()
    ob.f=faces
    ob.m=mats.tolist()+[0]*(len(faces)-len(mats))
    ob.colors=colors+[list(white.diffuse_color)]*(len(vertices)-len(colors))
    ob.painted_slots={iris.name}
    nodes=iris.node_tree.nodes
    if 'Iris pigment' not in nodes:
        pigment=nodes.new('ShaderNodeVertexColor')
        pigment.layer_name='Blush';pigment.name='Iris pigment'
        pigment.location=(-316,287)
        iris.node_tree.links.new(pigment.outputs['Color'],nodes['Principled BSDF'].inputs['Base Color'])
    assert len(ob.v)==len(ob.colors)
    return ob
