"""Verify the rest mesh, attachment weights, landmarks and axes in model space.

Keep directional decoration (a single clip, watch, fastenings and individual
hairs) independent from the bilateral construction. Pairing never uses a view.
"""
import numpy as np
from mathutils import Matrix
from mathutils.kdtree import KDTree
from forms import xyz,AXIS,U
from axes import axes

M=np.array([-1.,1.,1.])
def other(name):
    if name.endswith('.L'):return name[:-1]+'R'
    if name.endswith('.R'):return name[:-1]+'L'
    return name

def find_mates(v):
    tree=KDTree(len(v))
    for i,pt in enumerate(v):tree.insert(pt,i)
    tree.balance()
    return np.array([tree.find(pt)[1] for pt in v*M])

def pair_meshes(a):
    for name,l in a.parts.items():
        if not name.endswith('.L') or other(name) not in a.parts:continue
        r=a.parts[other(name)]
        if l.layer in ['Skeleton','Tissue']:continue
        left=[o for o in l.obs if o.type=='MESH']
        right=[o for o in r.obs if o.type=='MESH']
        assert len(left)==len(right),name
        for src,target in zip(left,right):
            d=src.data.copy()
            d.name=target.name+' mirror'
            d.transform(Matrix.Diagonal((-1,1,1,1)))
            d.flip_normals()
            d.update()
            target.data=d
    for name in ['Body','Face']:
        if name not in a.parts:continue
        ob=next(o for o in a.parts[name].obs if o.type=='MESH')
        v=xyz(ob)
        mates=find_mates(v)
        distances=np.linalg.norm(v-v[mates]*M,axis=1)
        if distances.max()>.04:raise ValueError((name,float(distances.max()),v[np.argmax(distances)]))
        matched=mates[mates]==np.arange(len(v))
        v[matched]=.5*(v[matched]+v[mates[matched]]*M)
        ob.data.vertices.foreach_set('co',(v*AXIS*U).astype('f').ravel())
        ob.data.update()

def report(a):
    data={'actor':a.name,'joints':{},'meshes':{}}
    c=axes(a.pattern)
    for k,(parent,h,t) in a.spec.items():
        if not k.endswith('.L'):continue
        r=other(k)
        pa,hr,tr=a.spec[r]
        assert pa==other(parent)
        # A forearm guide shares the radius pivot and inherits half the
        # channel angle via a local constraint. It has no editable dial.
        driver='Radius.L' if k=='HalfRoll.L' else k
        if driver!=k:
            for name in (k,r):
                source='Radius'+name[-2:]
                assert name not in c
                assert a.spec[name][0]==a.spec[source][0]
                assert np.allclose(a.spec[name][1:],a.spec[source][1:],atol=1.e-7,rtol=0.)
                lock=a.rig.pose.bones[name].constraints['Half the palm turn']
                assert lock.subtarget==source and lock.target==a.rig
                assert lock.type=='TRANSFORM' and lock.influence==1 and not lock.mute
                assert lock.owner_space==lock.target_space=='LOCAL'
                assert lock.map_from==lock.map_to=='ROTATION'
                assert lock.from_min_y_rot<-1.37 and lock.from_max_y_rot>1.37
                assert abs(2*lock.to_min_y_rot-lock.from_min_y_rot)<1.e-7
                assert abs(2*lock.to_max_y_rot-lock.from_max_y_rot)<1.e-7
        axes_l,axes_r=c[driver],c[other(driver)]
        assert len(axes_l)==len(axes_r)
        axis=max([np.linalg.norm(np.asarray(x[1])+y[1]*M) for x,y in zip(axes_l,axes_r)]+[0])
        assert axis<1.e-7,(k,axis)
        mm=max(np.linalg.norm(h*M-hr),np.linalg.norm(t*M-tr))*U*1000
        data['joints'][k]=dict(errorMM=mm,axisError=float(axis))
        assert mm<.001,(k,mm)
    for name,part in a.parts.items():
        if name.endswith('.R') or part.layer in ['Props','Hair','Skeleton','Tissue','Fur']:continue
        partner=a.parts[other(name)]
        paired=part!=partner
        if not paired and name not in ('Body','Face','Skirt','Waistband','Stockings','Shirt','Tailcoat','Waistcoat','Mouth','Nose','Spectacles'):continue
        for left,right in zip(part.obs,partner.obs):
            if left.type!='MESH':continue
            v=xyz(left)
            ix=np.arange(len(v)) if paired else find_mates(v)
            mm=np.linalg.norm(v*M-xyz(right)[ix],axis=1)*U*1000
            error=0.
            if part.weights:
                r=partner.weights[right.name]
                for key,val in part.weights[left.name].items():
                    error=max(error,np.max(np.abs(val-r.get(other(key),np.zeros(len(v)))[ix])))
            else:assert other(part.binding)==partner.binding
            data['meshes'][name]=dict(vertices=len(v),paired=paired,maxMM=float(mm.max()),meanMM=float(np.mean(mm)),maxWeightError=float(error))
            if paired or name in ('Face','Body'):
                assert mm.max()<.002,(name,float(mm.max()))
                assert error<.002,(name,float(error))
    print('SYMMETRY',a.name,len(data['joints']),'joint pairs',len(data['meshes']),'mesh tests',flush=True)
    return data
