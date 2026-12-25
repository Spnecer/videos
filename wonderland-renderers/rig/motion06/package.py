"""Build the portable character archive from the 06 release and check its contents."""
from pathlib import Path
import json,sys,zipfile,hashlib,copy
root=Path(__file__).resolve().parents[1]
src=root/'Tailored-06'
lab=root/'Motion-lab-06'
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'Wonderland-portable-06.zip'
items={}
def file(dst,path):
    assert dst not in items
    assert path.is_file(),path
    items[dst]=path
def directory(dst,path,names):
    for name in names:file(dst+'/'+name,path/name)
for actor in ('Alice','Rabbit'):
    file('Actors/'+actor+'.glb',lab/'Portable-01'/(actor+'-performance.glb'))
    # Preserve the edition 06 bind data and add the supplemental motion tracks.
    data=json.loads((src/(actor+'.json')).read_text(encoding='utf-8'))
    extra=json.loads((lab/'Library'/(actor+'.json')).read_text(encoding='utf-8'))
    for key,clip in extra.items():
        name={'steps':'Side steps','drill':'Footwork','suspension':'Suspension test'}[key]
        data['motions'][key]=[name,clip['seconds']]
        q=copy.deepcopy(clip['poses'])
        if key=='suspension':
            for p in q:p['shift'][2]+=66
        data['motionsData'][key]=q
    items['Actors/'+actor+'.json']=json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    file('Motion/'+actor+'-motion.glb',lab/'Portable-01'/(actor+'-motion.glb'))
    file('Motion/'+actor+'.json',lab/'Library'/(actor+'.json'))
    file('Checks/'+actor+'-checks.json',src/(actor+'-checks.json'))
directory('Mechanism',root/'Portable',['Mechanism.glb','Mechanism.json'])
file('Motion/Side-steps.bvh',lab/'Library'/'Side-steps.bvh')
file('Checks/validation-base.json',root/'Checks'/'validation06.json')
file('Checks/validation-motion.json',lab/'validation.json')
parts=src/'Parts'
records=json.loads((parts/'index.json').read_text(encoding='utf-8'))
assert len(records)==163 and sum(len(r['names'])==1 for r in records)==152
for r in records:
    name=r['key']+'.glb'
    assert r['size']==(parts/name).stat().st_size
    file('Parts/'+name,parts/name)
file('Parts/index.json',parts/'index.json')
guide="""# Wonderland · portable edition 06

[Open the model library](https://spnecer.github.io/videos/wonderland/models/#v=tailored-06) · [Pose the watch hand](https://spnecer.github.io/videos/wonderland/models/rig/#actor=rabbit&edition=v6&motion=portrait&time=.5&drag=hands) · [Sources](https://github.com/Spnecer/videos/tree/main/wonderland-renderers/rig)

## Import

In Blender, use **File → Import → glTF 2.0**. Open an actor or a single piece from Parts. Keep the imported origin and scale in metres when combining parts. GLB files include their geometry, materials and animation data. The JSON sidecars are for the programmable joint controls.

## Contents

- Actors includes Alice with 12 clips and the White Rabbit with 11. For the portrait, play **portrait** on both rigs and stop at 4 seconds. The posed studio spacing is 0.56 m along the X axis, with Alice on the left.
- Parts contains 152 separate components and 11 grouped sets. Its index identifies the owner, layer, mesh names, clip count and file size for each. Skinned parts keep the original armature. Rigid items retain the joint chain that carries them. When moving a part onto another instance of the same actor, rebind to that instance by matching joint names and rest matrices.
- Motion includes the original side-step BVH, JSON animation channels and two animation-only GLBs. These tracks are already included in the complete actors. The suspension clip in Alice's full GLB has a vertical stage offset. The JSON motion source keeps the simulation coordinates.
- Mechanism is a stylized engineering assembly at puppet scale. The 206 bone components and 66 soft tissue paths illustrate joint relationships. Many components move as a group. The browser does not simulate tissue forces or collisions.
- Checks contains symmetry reports and portable file validation results. SHA256SUMS.txt lists every archived file except itself.

## Posing

The watch and chain appear in the full Rabbit model during **watch** and **portrait**. The links use baked motion in GLB exports. For a live chain solver, open the pose editor or use the Blender source rig. The lining contains a sliding chain stop. Use **See chain only** in the [watch view](https://spnecer.github.io/videos/wonderland/models/rig/#actor=rabbit&edition=v6&motion=portrait&focus=chain&time=.5&drag=hands) to see all 39 links. The guide stores the slack, with a pitch of 10.22 mm. Keep the paw within the chain's reach. In Motion studio, use **Add pose** to build a sequence and **Save motion** to keep a local JSON file.

Blender renders use denser hair, fur, fabric shading and studio lighting. The lightweight portable files use geometry, vertex colours and standard glTF materials.
"""
items['CONTENTS.md']=guide.encode()
def digest(data):return hashlib.sha256(data).hexdigest()
sums={}
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for key,path in sorted(items.items()):
        blob=path if isinstance(path,bytes) else path.read_bytes()
        z.writestr(key,blob)
        sums[key]=digest(blob)
    z.writestr('SHA256SUMS.txt',''.join(value+'  '+key+'\n' for key,value in sums.items()))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(items)+1
    for name,value in sums.items():assert digest(z.read(name))==value
print(out.name,len(items)+1,'files',out.stat().st_size,'bytes',digest(out.read_bytes()))
