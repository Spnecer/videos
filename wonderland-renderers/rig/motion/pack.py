"""Package the edition 04 motion add-on and verify each record."""
import hashlib,zipfile
from pathlib import Path
src=Path(__file__).resolve().parent
lab=src.parent/'Motion-lab'
files={'README.md':src/'README.md'}
for key in ['Portable-01','Library']:
    for path in (lab/key).iterdir():
        if path.suffix in ('.glb','.json','.bvh'):files[key+'/'+path.name]=path
for item in ['check-bvh.json','validation.json','Swing-03/checks.json','Performance-01/Suspension-01-qa.json',
             'Performance-01/Performance-01-bounds.json','Performance-02/Performance-02-bounds.json','Performance-02/Performance-02-qa.json']:
    files['Checks/'+item]=lab/item
checks={k:hashlib.sha256(v.read_bytes()).hexdigest() for k,v in files.items()}
out=lab/'Wonderland-motion-01.zip'
with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for key,v in files.items():z.write(v,key)
    z.writestr('SHA256SUMS.txt',''.join(f'{v}  {k}\n' for k,v in sorted(checks.items())))
with zipfile.ZipFile(out) as z:
    assert not z.testzip()
    assert all(hashlib.sha256(z.read(k)).hexdigest()==sha for k,sha in checks.items())
print(out.name,len(files)+1,'entries',out.stat().st_size,hashlib.sha256(out.read_bytes()).hexdigest())
