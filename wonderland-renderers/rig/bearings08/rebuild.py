"""Recreate the joint files with FreeCAD's own Python interpreter."""
import sys,json,hashlib,subprocess
from pathlib import Path
from tissue import attachments
from argparse import ArgumentParser

here=Path(__file__).resolve().parent
rig=here.parent
parse=ArgumentParser(description=__doc__)
parse.add_argument("edition",type=int,choices=(5,6,7,8))
parse.add_argument("--frames",type=Path,default=rig/"Shoulder-08D"/"frames.json")
parse.add_argument("--quick",action="store_true",help="Use the short forearm distance sweep")
args=parse.parse_args()
study=args.edition
output=rig/"Mechanism"/("study-%02d"%study)
file=output/("Mechanism-%02d.FCStd"%study)
if file.exists():raise FileExistsError(file)

def run(name,*args):
    subprocess.run([sys.executable,"-B",str(here/name),*map(str,args)],cwd=here,check=True)

run("machine.py","--study",study,"--frames",args.frames.resolve(),*(["--quick"] if args.quick else []))
data=json.loads((output/"frames.json").read_bytes())
routes=attachments(data,study=study)
with (output/"routes.json").open("x",encoding="utf-8") as f:json.dump(routes,f,indent=2,allow_nan=False)
run("check_seats.py",output)
if study==6:run("check_wrist.py",output,output/"wrist.json")
if study==7:run("check_elbow.py",output,output/"elbow.json")
if study==8:
    run("check_shoulder.py",output,output/"socket.json")
    run("check_sections.py",output,output/"routes.json",output/"sections.json")
print(file.name,hashlib.sha256(file.read_bytes()).hexdigest())
