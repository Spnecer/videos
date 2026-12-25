"""Bundle the portable library for offline reuse."""
import zipfile,hashlib,sys,json
from pathlib import Path
src=Path(sys.argv[1])
out=Path(sys.argv[2])
items={}
def add(folder,filename):
    items[folder+'/'+filename.name]=filename
for name in ['Alice','Rabbit']:
    for ext in ['.glb','.json']:add('Actors',src/(name+ext))
parts=src/('Parts' if (src/'Parts').is_dir() else 'parts')
for name in json.loads((parts/'index.json').read_text(encoding='utf-8')):
    add('Parts',parts/(name['key']+'.glb'))
add('Parts',parts/'index.json')
if len(sys.argv)>3:
    for ext in ['.glb','.json']:add('Mechanism',Path(sys.argv[3])/('Mechanism'+ext))
readme="""# Wonderland · portable kit 04

[Open the illustrated library](https://spnecer.github.io/videos/wonderland/models/#v=tailored-04) or [read the rig guide](https://github.com/Spnecer/videos/tree/main/wonderland-renderers/rig).

- Actors contains both complete rigged GLBs and their matching joint and clip manifests.
- Parts contains 141 individual GLBs and 10 sets. The index lists the pieces in each set, their owner, layer, file size and number of animation clips.
- Import the GLBs with the default transform, using metres. A skinned piece retains a matching skeleton. A rigid component retains its moving frame. Do not recenter a mesh before refitting it to the original character.
- In the paired performance use the same clip and time on both figures. Frame 97 of The invitation corresponds to 4 seconds. The GLB action name is portrait.
- The mechanism illustrates joint motion with stylized bones and selected tissue paths. Its ranges are animation controls.
- Native Blender files provide denser strands and materials than the portable models. Keep the .json files if you want to use the joint editor code.
"""
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    sums=[]
    for rel,path in items.items():
        b=path.read_bytes()
        z.writestr(rel,b)
        sums.append(hashlib.sha256(b).hexdigest()+'  '+rel)
    z.writestr('CONTENTS.md',readme)
    z.writestr('SHA256SUMS.txt','\n'.join(sums)+'\n')
with zipfile.ZipFile(out) as z:assert z.testzip()==None
print(len(items),out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
