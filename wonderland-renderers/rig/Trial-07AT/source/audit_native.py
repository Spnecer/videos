"""Audit self-contained Blender data before distributing a studio master."""
import bpy,sys,json
from pathlib import Path
src=Path(bpy.data.filepath)
paths=sorted(set(bpy.utils.blend_paths(absolute=False,local=True,packed=False)))
warnings=[]
for path in paths:
    if path and not path.startswith('//'):warnings.append('External dependency')
for name in ['libraries','sounds','movieclips','fonts']:
    items=getattr(bpy.data,name)
    for it in items:
        if name=='fonts' and it.name=='Bfont':continue
        if it.filepath and not getattr(it,'packed_file',None):warnings.append('Unpacked '+name)
for o in [*bpy.data.objects,*bpy.data.cameras,*bpy.data.armatures,*bpy.data.curves]:
    if not o.animation_data:continue
    for f in o.animation_data.drivers:
        if not f.driver.is_simple_expression:warnings.append('Driver '+o.name)
out={'project':src.name,'includes':{n:len(getattr(bpy.data,n)) for n in ('actions','armatures','collections','objects','materials','meshes','hair_curves') if hasattr(bpy.data,n)},
     'externalPaths':len(paths),'hasRelativeOutput':bpy.context.scene.render.filepath.startswith('//'),
     'missing':warnings[:10]}
print(json.dumps(out))
assert not warnings
if '--' in sys.argv and 'proof' in sys.argv:
    temp=Path(__file__).resolve().parents[2]/'work'/'fit'/('unpacked-'+src.name)
    bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=False,relative_remap=False,copy=True)
(src.with_suffix('.audit.json')).write_text(json.dumps(out,indent=2))
