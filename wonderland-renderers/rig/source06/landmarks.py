"""Export rest sockets and an authored grip for a kinematic inspection."""
from pathlib import Path
import numpy as np,json,sys
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import body,axes,chain,fit_lengths
from forms import Character
from movement import get_pose
a=Character(True)
p=a.pattern=body.Pattern(a)
p.detail_bones()
axes.add_articulation(p)
spec=a.suspension=chain.suspension(p)
grip,c=np.array(spec['grip']),np.array(spec['pivot'])
a.spec['Watch']=('Hand.L',grip,c)
for key in ['Hour','Minute','Sweep']:
    a.spec[key]=('Watch',c+[0,8,0],c+[0,20,0])
fit_lengths.change_legs(a)
info=axes.manifest(p)
info['sample']=get_pose(p,'portrait',.5)
path=src.parent.parent/'work'/'fit'/'sockets06.json'
path.write_text(json.dumps(info,indent=1))
a=Character(False)
p=a.pattern=body.Pattern(a)
p.detail_bones()
axes.add_articulation(p)
a.spec['Hair']=('Head',np.array([0.,-37,788]),np.array([0.,-43,818.]))
info=axes.manifest(p)
info['sample']=get_pose(p,'portrait',.5)
path.with_name('sockets06-alice.json').write_text(json.dumps(info,indent=1))
