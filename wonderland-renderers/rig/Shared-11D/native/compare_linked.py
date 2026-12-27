"""Sample both actors at the SAME frame on the SAME motion and compare
every vertex of the wardrobe and representative full-resolution structures.
No writes to either Blender project.
"""
from pathlib import Path
import numpy as np,sys,json
import bpy as b
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
stage=b.context.scene
def sample():
    mode,folder=argv;folder=Path(folder);folder.mkdir(exist_ok=True,parents=True)
    rigs=[o for o in stage.objects if o.type=='ARMATURE']
    assert len(rigs)==2
    surf=sorted([o for o in stage.objects if o.type=='MESH' and ('piece' in o or o.get('Structure','') in ('Sacrum','Ulna.L','Radius.L','Tibia.R','Parietal.L'))],key=lambda o:o.name)
    print(mode,len(surf),'objects',flush=True)
    if mode=='compare':
        assert all(not lib.is_missing and lib.filepath in ('//Alice.blend','//Rabbit.blend') for lib in b.data.libraries)
        assert all(o.data.library and not o.data.is_missing for o in surf)
    assert len(surf)>150
    for act in ('walk','attention','bachata'):
        for r in rigs:
            action,=[x for x in b.data.actions if not x.library and x['Clip']==act and x['Character']==r['Character']]
            r.animation_data.action=action
            r.animation_data.action_slot=action.slots[0]
        for frame in (3,38,72):
            stage.frame_set(frame)
            b.context.view_layer.update()
            dg=b.context.evaluated_depsgraph_get()
            key=act+'-'+str(frame);path=folder/(key+'.npy')
            points=[];index=[]
            for o in surf:
                e=o.evaluated_get(dg)
                m=np.array(e.matrix_world,dtype='f')
                q=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',q.ravel())
                q=np.einsum('ij,kj->ki',m[:3,:3],q)+m[:3,3]
                assert np.isfinite(q).all()
                points.append(q);index.append((o.name,len(q)))
            p=np.concatenate(points)
            manifest=folder/(key+'.json')
            if mode=='record':
                if path.exists():raise FileExistsError(path)
                np.save(path,p);manifest.write_text(json.dumps(index))
                print('Reference',key,len(p),flush=True)
            else:
                assert json.dumps(index)==manifest.read_text()
                ref=np.load(path,allow_pickle=False)
                err=np.linalg.norm(p-ref,axis=1)*1000.
                row=err.argmax()
                name=index[np.searchsorted(np.cumsum([v for n,v in index]),row,side='right')][0]
                print('Both',key,len(p),'vertices',name,round(float(err.max()),7),'mm',(err>0).sum(),'differences',flush=True)
                if err.max()>.002:
                    for part,bounds in zip(index,np.cumsum([v for n,v in index])):
                        local=err[bounds-part[1]:bounds]
                        if local.max()>.002:print(part[0],local.max())
                    raise ValueError('geometry drift')
    invalid=[o.name for o in stage.objects if o.animation_data for c in o.animation_data.drivers if not c.is_valid or not c.driver.is_valid]
    assert not invalid
    print('Checks passed',mode,flush=True)
sample()
