"""Sample both deformed silhouettes and real shoulder/garment clearance in a reopened scene."""
import bpy,numpy as np,sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from kinematics import *
from forms import U
from movement import CLIPS
sc=bpy.context.scene
file=Path(bpy.data.filepath)
clips={**CLIPS,'steps':('Side steps',8),'drill':('Footwork',6)}
rigs=[bpy.data.objects[k+' • rig'] for k in ('Alice','White Rabbit')]
groups=[bpy.data.collections[k] for k in ('01 • Costume and body','White Rabbit')]
camera=sc.camera
ratio=sc.render.resolution_x/sc.render.resolution_y
perspective=camera.data.type=='PERSP'
distance=float(camera.get('Aim distance',1.))
view=camera.matrix_world.inverted()
print('Camera',camera.location[:],camera.data.ortho_scale,ratio,flush=True)
def points(collection,dg):
    samples=[]
    for src in collection.all_objects:
        if src.hide_render or src.type!='MESH':continue
        obj=src.evaluated_get(dg)
        verts=obj.data.vertices
        v=np.empty(3*len(verts),dtype='f')
        verts.foreach_get('co',v)
        m=np.asarray(view@obj.matrix_world,dtype='f')
        if perspective:
            cam=v.reshape(-1,3)@m[:3,:3].T+m[:3,3]
            assert cam[:,2].max()<-.001
            samples.append(cam[:,:2]*(-distance/cam[:,2:3]))
        else:
            samples.append(v.reshape(-1,3)@m[:2,:3].T+m[:2,3])
    return np.vstack(samples)/U
def span(a,b):
    # horizontal gap where both meshes occupy the same vertical band
    L=np.full(155,-1e5)
    R=np.full(155,1e5)
    np.maximum.at(L,np.clip(((a[:,1]+620)/8).astype('i'),0,len(L)-1),a[:,0])
    np.minimum.at(R,np.clip(((b[:,1]+620)/8).astype('i'),0,len(L)-1),b[:,0])
    return np.min(R-L)
records={}
for key,(label,sec) in clips.items():
    for rig in rigs:rig.animation_data.action=bpy.data.actions[rig.name.split(' • ')[0]+' • '+label]
    samples=[]
    for frame in range(1,1+sec*24+1,3):
        sc.frame_set(frame)
        dg=bpy.context.evaluated_depsgraph_get()
        left,right=[points(c,dg) for c in groups]
        r=(distance*camera.data.sensor_width/camera.data.lens if perspective else camera.data.ortho_scale)/U*.5
        a=np.min(left[:,0]);b=np.max(right[:,0])
        y=min(left[:,1].min(),right[:,1].min());z=max(left[:,1].max(),right[:,1].max())
        margin=min(r*ratio+a,r*ratio-b,r+y,r-z)
        samples.append([frame,span(left,right),a,b,y,z,margin])
    rows=np.asarray(samples)
    report={'gap':round(float(rows[:,1].min()),2),'frame':int(rows[rows[:,1].argmin(),0]),
            'outer':np.round([rows[:,2].min(),rows[:,3].max(),rows[:,4].min(),rows[:,5].max()],2).tolist(),
            'margin':round(float(rows[:,6].min()),2),'samples':len(samples)}
    print('QA',key,report,flush=True)
    records[key]=report
    (file.parent/(file.stem+'-bounds.json')).write_text(json.dumps(records,indent=2))
