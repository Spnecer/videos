"""Ganged toe hinges for the fourth mechanism study.

The proximal sockets are concentric with the shared transverse pivot.
Dimensions here are in neutral pattern units. The resulting solids are mm.
"""
import numpy as np

TOES=('Hallux','Toe II','Toe III','Toe IV','Toe V')
RUNNING_FIT=.30
BALL_RADII=(2.02,1.66,1.61,1.55,1.46)

def register(bone,side,profile,mm,multiplier,Part,shaft,finger_shaft,loft):
    def foot(x,f,z):return np.array([side*(35.+x),f,z])
    pivot=np.asarray(profile['Toes'+('.L' if side>0 else '.R')][1],dtype=float)
    assert np.allclose(pivot,foot(0,39.,14.))
    for j,key in enumerate(TOES):
        # The forefoot fans from the cuneiforms and cuboid. Each rounded
        # end lies on the rig's toe axis while the tips retain their taper.
        x=(-11.16,-5.43,.10,5.63,10.97)[j]
        seat=foot(x,pivot[1],pivot[2])
        r=BALL_RADII[j]
        rear=foot((-7.70,-3.72,.21,4.24,8.21)[j],24,20.7)
        stem=shaft(rear,seat,1.7 if j==0 else 1.41,.627)
        head=Part.makeSphere(r*multiplier,mm(seat))
        end=stem.fuse(head).removeSplitter()
        assert len(end.Solids)==1
        bone('Metatarsal '+str(j+1),'Foot',end.Solids[0])
        radius=r+RUNNING_FIT
        cup=Part.makeSphere(radius*multiplier,mm(seat))
        w=1.83 if not j else 1.346-.05*j
        links=['Proximal','Distal'] if not j else ['Proximal','Middle','Distal']
        lengths=[10.66,7.91] if not j else [8.52-.345*j,5.36-.282*j,4.87-.193*j]
        front=seat+np.array((0.,.70,0.))
        for i,(size,segment) in enumerate(zip(lengths,links)):
            tip=front+[side*x*(-.051 if not j else -.026),size,.60 if not j else .42]
            if not i:
                # A shallow cup captures the forward face of the ball.
                # Turn its outer rim down into the shaft with a rounded lip.
                rows=[]
                for step,scale in [(0,1.04),(.24,1.07),(.49,1.046),(1.4,.953),(2.3,.855),(3.8,.697),(size-2.1,.787),(size-1.11,1.02),(size-.36,.884),(size,.415)]:
                    a=step/size
                    center=front+(tip-front)*a
                    rows.append((center,scale*w,.909*scale*w))
                gross=loft(rows,axis=[0.,1.,0.],guide=(0,0,1))
                stem=gross.cut(cup)
                assert len(stem.Solids)==1
                piece=stem.Solids[0]
            else:piece=finger_shaft(front,tip,w*(.945 if i==1 else .798))
            bone(key+' '+segment,'Toes',piece)
            front=tip+[0.,.601,0.]
