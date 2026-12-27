"""Recreate the joint files with FreeCAD's own Python interpreter."""
import sys,json,hashlib,subprocess
from pathlib import Path
from tissue import attachments
from argparse import ArgumentParser

here=Path(__file__).resolve().parent
rig=here.parent
parse=ArgumentParser(description=__doc__)
parse.add_argument("edition",type=int,choices=(9,),nargs='?',default=9)
parse.add_argument("--frames",type=Path,default=rig/"Girdle-09B"/"frames.json")
parse.add_argument("--quick",action="store_true",help="Use the short forearm distance sweep")
args=parse.parse_args()
study=args.edition
output=rig/"Mechanism"/("study-%02d"%study)
file=output/("Mechanism-%02d.FCStd"%study)
if output.exists():raise FileExistsError(output)

def run(name,*args):
    subprocess.run([sys.executable,"-B",str(here/name),*map(str,args)],cwd=here,check=True)

run("machine.py","--study",study,"--frames",args.frames.resolve(),*(["--quick"] if args.quick else []))
data=json.loads((output/"frames.json").read_bytes())
routes=attachments(data,study=study)
with (output/"routes.json").open("x",encoding="utf-8") as f:json.dump(routes,f,indent=2,allow_nan=False)
run("check_seats.py",output)
run("check_shoulder.py",output,output/"socket.json")
run("check_girdle.py",output,output/"girdle.json")
run("check_socket.py",output,"--out",output/"surface.json")
run("check_reach.py",output,"--law","130,.7","--target",".22","--output",output/"reach.json")
run("check_sections.py",output,output/"routes.json",output/"sections.json")
run("check_mounts.py",output,output/"mounts.json",study)
print(file.name,hashlib.sha256(file.read_bytes()).hexdigest())
