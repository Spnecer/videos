"""Assemble the already retargeted duo using Blender library-linked geometry.
Armature objects, actions and capsule fits stay editable in this scene.
Every linked garment, body, anatomy mesh and groom comes from its own file.
"""
import bpy as b, sys, os, hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:]
stage=b.context.scene

def raw(o):
    if o.type=='MESH':
        p=o.data.vertices
        v=np.empty(len(p)*3,'f')
        p.foreach_get('co',v)
        count=len(o.data.polygons)
    elif o.type=='CURVES':
        p=o.data.points
        v=np.empty(len(p)*3,'f')
        o.data.attributes['position'].data.foreach_get('vector',v)
        count=len(o.data.curves)
    else:raise ValueError(o.name)
    return (o.type,len(p),count,hashlib.sha256(v.tobytes()).hexdigest())

def actor(name,actor,folder):
    def group(group):
        return list(o for o in group.all_objects if o.type in ('MESH','CURVES'))
    anatomy=next(c for c in stage.collection.children if c.name.startswith(actor+' / 01'))
    active=group(stage.collection.children[name])+group(anatomy)
    source=folder/(actor+'.blend')
    assert source.is_file()
    before={id(lib) for lib in b.data.libraries}
    with b.data.libraries.load(str(source),link=True) as (available,take):
        take.collections=[c for c in available.collections if c.startswith('01   Anatomy') or c==name]
        assert len(take.collections)==2
    lib=take.collections[0].library
    originals={}
    for col in take.collections:
        for obj in group(col):
            originals.setdefault(raw(obj),[]).append(obj)
    count=0
    for o in active:
        candidates=originals[raw(o)]
        # Matching link shapes can share a vertex layout but retain their own materials.
        if len(candidates)>1:
            same=[c for c in candidates if c.name==o.name or
                  ('piece' in c and c.get('piece')==o.get('piece')) or
                  ('Structure' in c and c.get('Structure')==o.get('Structure'))]
            if same:candidates=same
        src=candidates[0]
        if len(candidates)>1:
            assert len({tuple(m.name for m in g.data.materials if m) for g in candidates})==1,(o.name,len(candidates))
        groups=[v.name for v in o.vertex_groups] if o.type=='MESH' else []
        names=[slot.material.name for slot in o.material_slots if slot.material]
        assert len(names)==len([slot for slot in src.material_slots if slot.material]),(o.name,src.name)
        original=o.data
        o.data=src.data
        if not original.library and original.use_fake_user:original.use_fake_user=False
        assert o.data.library==lib and not o.library
        if o.type=='MESH':assert [g.name for g in o.vertex_groups]==groups,(o.name,groups)
        count+=1
    print('Linked geometry',actor,count,flush=True)
    lib.filepath='//'+source.name
    b.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    assert count>750

def titles():
    labels={'walk':'01   Walking','attention':'02   Attention shift','bachata':'03   Bachata basic'}
    for act in list(b.data.actions):
        if not act.library:
            act.name=act['Character']+' / '+labels[act['Clip']]
            print(act.name)
    stage.frame_set(3)
    b.context.preferences.filepaths.save_version=0

def fix(dest):
    if dest.exists():raise FileExistsError(dest)
    titles()
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print('Pair',dest.name,dest.stat().st_size,flush=True)

def write(dest):
    assert not dest.exists()
    assert Path(b.data.filepath).parent==dest.parent
    actor('Alice','Alice',dest.parent)
    actor('White Rabbit','Rabbit',dest.parent)
    assert len(b.data.libraries)==2
    assert len([arm for arm in b.data.armatures if not arm.library])==2
    assert len([a for a in b.data.actions if not a.library])==6
    note=b.data.texts['START HERE']
    guide=note.as_string();note.clear()
    note.write('WONDERLAND      /      LINKED GEOMETRY\n\n')
    note.write('Keep Alice.blend and Rabbit.blend beside this file. The data for every mesh and groom are linked from them. Edit the source geometry and reload this stage to see the changes. The two sets of animation controls and the six actions in this file are local to the stage. For a fully independent copy, use File → External Data → Make All Paths Relative, make the linked data local, then Save As under a different name.\n\n')
    note.write(guide)
    stage['Geometry']='//Alice.blend and //Rabbit.blend'
    b.context.preferences.filepaths.save_version=0
    b.context.view_layer.update()
    stage.frame_set(3)
    b.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
    print('Linked cast',dest.name,dest.stat().st_size,flush=True)

def verify(expected):
    print('Checking',Path(b.data.filepath).name,flush=True)
    linked=expected=='Linked'
    if linked:
        assert len(b.data.libraries)==2
        for lib in b.data.libraries:
            assert not lib.is_missing and lib.filepath in ('//Alice.blend','//Rabbit.blend'),lib.filepath
    rigs=[o for o in stage.objects if o.type=='ARMATURE']
    assert len(rigs)==(2 if expected in ('Cast','Linked') else 1)
    allparts=[o for o in stage.objects if o.type in ('MESH','CURVES') and ('piece' in o or 'Structure' in o)]
    for o in allparts:
        assert o.data and not o.data.is_missing
        assert bool(o.data.library)==linked,(o.name,o.data.library)
    pose={}
    for rig in rigs:
        actor=rig['Character']
        assert sum(int(x.use_deform) for x in rig.data.bones)==210
        acts=[a for a in b.data.actions if not a.library and a.get('Character',actor)==actor]
        assert len(acts)==3
        pose[actor]=[]
        for a in acts:
            rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
            for i in [3,38,72]:
                stage.frame_set(i)
                b.context.view_layer.update()
                dg=b.context.evaluated_depsgraph_get()
                nodes=[o for o in allparts if o.get('piece') in ('Body','Hair','Paw.L','Skirt','Chain link 13','Shirt','Spectacle frame','Waistcoat','Tailcoat','Sole.L','Face','Foot.L')]
                d=hashlib.sha256()
                for o in sorted(nodes,key=lambda x:x.name):
                    v=o.evaluated_get(dg)
                    if o.type!='MESH':continue
                    p=np.array([v.matrix_world@v.data.vertices[j].co for j in [0,len(v.data.vertices)//2,-1]])
                    assert np.isfinite(p).all()
                    d.update(np.round(p,6).tobytes())
                pose[actor].append((a['Clip'],i,d.hexdigest()[:14]))
            print(actor,a.name,pose[actor][-3:],flush=True)
    invalid=[o.name for o in stage.objects if o.animation_data for c in o.animation_data.drivers if not c.is_valid or not c.driver.is_valid]
    assert not invalid,invalid[:10]
    assert sum('Structure' in o for o in stage.objects)==691*len(rigs)
    print('Verified',expected,len(allparts),len(rigs),'rigs',len(invalid),'invalid drivers',flush=True)
    import json
    if len(argv)>2:
        for k in pose:pose[k]=sorted(pose[k])
        out=Path(argv[2])
        if out.exists():
            ref=json.loads(out.read_text());ref={key:sorted(value) for key,value in ref.items()};assert json.loads(json.dumps(pose))==ref,'Geometry differs between baked and linked cast'
        else:out.write_text(json.dumps(pose))
if __name__=='__main__':
    if argv[0]=='write':write(Path(argv[1]).resolve())
    elif argv[0]=='fix':
        fix(Path(argv[1]).resolve())
        if len(argv)>2:write(Path(argv[2]).resolve())
    else:verify(argv[1])
